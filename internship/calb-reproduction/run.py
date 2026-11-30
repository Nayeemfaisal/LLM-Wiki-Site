"""Reproducible same-session CALB TS/EIS DRT comparison, revision 2026-11-30.
Run: python run.py --record 0 --out results --verify-reference
No access to a private workspace, server, original research code, or MATLAB is needed.
"""

from pathlib import Path
import argparse, csv, hashlib, json, platform, sys
from datetime import datetime, timedelta
import numpy as np
import scipy
from scipy.optimize import lsq_linear
from openpyxl import load_workbook
import openpyxl
import impedance
from impedance.validation import linKK
from impedance import validation as impedance_validation

# impedance 1.7.1 constructs expressions containing NumPy scalar reprs.
# NumPy 2 prefixes those reprs with np.float64; expose np in that trusted
# numerical evaluator. No model equation or input observation is changed.
impedance_validation.circuit_elements["np"] = np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
SOURCE_SHA = "b32d100d7a7f6bfbb2d04040e079bd1d336743eb9ddf2b2b453046a9ae58e36e"
SETTINGS = {
    "tau_min_s": 0.001,
    "tau_max_s": 10000.0,
    "tau_points": 111,
    "lambda": 0.0001,
    "lambda_sensitivity": [0.00001, 0.001],
    "relaxation_fit_duration_s": 600.0,
    "minimum_relaxation_age_s": 1.0,
    "solver": "scipy.optimize.lsq_linear",
    "solver_method": "bvls",
    "solver_tolerance": 1e-12,
    "maximum_iterations": 10000,
    "regularizer": "second differences of gamma with respect to ln(tau)",
    "data_weighting": "divide residual block by square root of its number of scalar observations",
    "eis_model": "R_inf + j*omega*L + integral gamma/(1+j*omega*tau) dln(tau)",
    "ts_model": "U_inf + I_p * integral gamma*(1-exp(-T_p/tau))*exp(-t/tau) dln(tau)",
    "ts_baseline": "free constant U_inf; no drift term",
    "temperature_sensor": "Aux_Temperature_1 (C)",
    "maximum_mean_temperature_difference_c": 1.0,
    "lin_kk": {
        "c": 0.85,
        "max_M": 20,
        "fit_type": "complex",
        "add_cap": True,
        "residual_screen_limit": 0.08,
    },
}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def write_csv(path, headers, rows):
    with Path(path).open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(headers)
        w.writerows(rows)


def extract(workbook, record, out):
    if sha(workbook) != SOURCE_SHA:
        raise ValueError(
            "Workbook SHA-256 differs from the supplied public source. Use the supplied workbook; new sources require a new provenance/configuration record."
        )
    w = load_workbook(workbook, read_only=True, data_only=True)
    try:
        it = w["Channel-3_1"].iter_rows(values_only=True)
        headers = next(it)
        rows = list(it)
        ix = {h: i for i, h in enumerate(headers)}
        eit = w["ACIM_chan_3"].iter_rows(values_only=True)
        eh = next(eit)
        er = list(eit)
        ex = {h: i for i, h in enumerate(eh)}
    finally:
        w.close()
    ids = sorted({int(r[ex["EIS_Test_ID"]]) for r in er})
    if record not in ids:
        raise ValueError(f"EIS record must be one of {ids}")
    selected = [r for r in er if int(r[ex["EIS_Test_ID"]]) == record]
    cycle = int(selected[0][ex["Cycle_ID"]])
    eis_time = float(selected[0][ex["Test_Time"]])
    ocv = float(selected[0][ex["OCV"]])
    t = np.array([float(r[ix["Test Time (s)"]]) for r in rows])
    cur = np.array([float(r[ix["Current (A)"]]) for r in rows])
    v = np.array([float(r[ix["Voltage (V)"]]) for r in rows])
    temp = np.array([float(r[ix[SETTINGS["temperature_sensor"]]]) for r in rows])
    step = np.array([int(r[ix["Step Index"]]) for r in rows])
    cyc = np.array([int(r[ix["Cycle Index"]]) for r in rows])
    pulse = np.where((cyc == cycle) & (step == 5))[0]
    rest = np.where((cyc == cycle) & (step == 6))[0]
    if not len(pulse) or not len(rest):
        raise ValueError(
            "Corresponding discharge step 5 and relaxation step 6 are missing."
        )
    if not (pulse[-1] < rest[0] and t[rest[-1]] < eis_time):
        raise ValueError("Pulse/rest/EIS order is inconsistent.")
    if np.max(abs(cur[rest])) > 0.1:
        raise ValueError(
            "Relaxation current exceeds 0.1 A; this example assumes open-circuit relaxation."
        )
    # Rest onset is the first logged zero-current sample; transition is bracketed by the final pulse sample.
    origin = t[rest[0]]
    duration = origin - t[pulse[0]]
    ip = float(np.median(cur[pulse]))
    elapsed = t[rest] - origin
    fit = rest[
        (elapsed >= SETTINGS["minimum_relaxation_age_s"])
        & (elapsed <= SETTINGS["relaxation_fit_duration_s"])
    ]
    if len(fit) < 20:
        raise ValueError("Not enough relaxation samples in the configured window.")
    if not np.all(np.diff(t[fit]) > 0):
        raise ValueError("Relaxation time must be strictly increasing.")
    if np.std(cur[pulse]) / abs(ip) > 0.01:
        raise ValueError(
            "Pulse current is not sufficiently constant for this finite-pulse kernel."
        )
    window = np.where((t >= t[pulse[0]] - 60) & (t <= t[rest[-1]]))[0]
    write_csv(
        out / "ts_window.csv",
        [
            "time_since_rest_start_s",
            "current_a",
            "voltage_v",
            "temperature_c",
            "test_time_s",
            "timestamp_local_unspecified_zone",
            "step_index",
            "cycle_index",
            "source_excel_row",
        ],
        [
            [
                t[k] - origin,
                cur[k],
                v[k],
                temp[k],
                t[k],
                rows[k][ix["Date Time"]],
                step[k],
                cyc[k],
                k + 2,
            ]
            for k in window
        ],
    )
    freq = np.array([float(r[ex["Frequency"]]) for r in selected])
    z = np.array(
        [complex(float(r[ex["Zreal"]]), float(r[ex["Zimg"]])) for r in selected]
    )
    if (
        np.any(freq <= 0)
        or len(np.unique(freq)) != len(freq)
        or not np.all(np.isfinite(z))
    ):
        raise ValueError("Invalid or duplicate EIS frequencies.")
    write_csv(
        out / "eis_spectrum.csv",
        ["frequency_hz", "z_real_ohm", "z_imag_ohm"],
        zip(freq, z.real, z.imag),
    )
    nearest = int(np.argmin(abs(t - eis_time)))
    anchor = datetime.strptime(
        str(rows[nearest][ix["Date Time"]]), "%Y/%m/%d %H:%M:%S.%f"
    )
    eis_stamp = anchor + timedelta(seconds=float(eis_time - t[nearest]))
    pre = np.where((t >= t[pulse[0]] - 60) & (t < t[pulse[0]]))[0]
    meta = {
        "dataset_doi": "10.17632/ycx459r5c3.2",
        "dataset_authors": [
            "Simone Fasolato",
            "Nicola Blasuttigh",
            "Giacomo Galuppini",
            "Davide M. Raimondo",
        ],
        "dataset_licence": "CC BY 4.0",
        "source_url": "https://data.mendeley.com/public-files/datasets/ycx459r5c3/files/340a1de6-76ef-4ad8-bf34-534bebd84b6b/file_downloaded",
        "source_sha256": sha(workbook),
        "source_original_filename": "L148N58A_59294_CH3_EIS_T25_Channel_3_Wb_1.xlsx",
        "cell_id": "59294",
        "nominal_temperature_c": 25,
        "eis_record_index": record,
        "workbook_cycle_id": cycle,
        "pulse_step": 5,
        "relaxation_step": 6,
        "source_pulse_excel_rows": [int(pulse[0] + 2), int(pulse[-1] + 2)],
        "source_rest_excel_rows": [int(rest[0] + 2), int(rest[-1] + 2)],
        "pulse_start_test_time_s": float(t[pulse[0]]),
        "rest_start_test_time_s": float(origin),
        "pulse_end_last_sample_test_time_s": float(t[pulse[-1]]),
        "pulse_duration_to_first_rest_sample_s": float(duration),
        "pulse_transition_bracket_s": float(origin - t[pulse[-1]]),
        "pulse_current_a": ip,
        "pulse_current_std_a": float(np.std(cur[pulse])),
        "pulse_start_timestamp": str(rows[pulse[0]][ix["Date Time"]]),
        "relaxation_start_timestamp": str(rows[rest[0]][ix["Date Time"]]),
        "relaxation_end_timestamp": str(rows[rest[-1]][ix["Date Time"]]),
        "eis_record_test_time_s": eis_time,
        "eis_record_timestamp_inferred_from_shared_clock": eis_stamp.isoformat(),
        "timestamp_timezone": "Not specified by the workbook; no UTC claim",
        "eis_record_time_semantics": "One timestamp repeated for all frequencies; per-frequency acquisition times are unavailable",
        "gap_after_logged_rest_to_eis_record_s": float(eis_time - t[rest[-1]]),
        "eis_ocv_v": ocv,
        "last_logged_rest_voltage_v": float(v[rest[-1]]),
        "rest_end_minus_eis_ocv_v": float(v[rest[-1]] - ocv),
        "pre_pulse_rest_voltage_v": float(np.median(v[pre])),
        "fit_samples": int(len(fit)),
        "fit_age_range_s": [float(t[fit[0]] - origin), float(t[fit[-1]] - origin)],
        "fit_temperature_c": {
            "min": float(temp[fit].min()),
            "max": float(temp[fit].max()),
            "mean": float(temp[fit].mean()),
        },
        "nearest_logged_temperature_to_eis_c": float(temp[nearest]),
        "nearest_logged_temperature_delta_time_s": float(t[nearest] - eis_time),
        "nominal_soc_fraction": 1 - 0.2 * cycle,
        "soc_basis": "Protocol-derived 20% discharge per EIS cycle at nominal 58 Ah. No direct SOC field is recorded; coulomb count, capacity, hysteresis and logging gaps limit equality.",
        "pulse_removed_charge_ah": float(
            abs(np.trapezoid(cur[pulse], t[pulse])) / 3600
        ),
        "cell_state_match": "Same cell, session, protocol cycle and nominal temperature; state equivalence remains conditional, not proven. The unlogged interval and single EIS record timestamp are explicit limits.",
        "source_link_to_historical_section_11": "../../sources/downloads/summary/40-outputs-experiments-calb-l148n58a-02-section-results-section-11-time-series-vs-eis-2d-comparison-section-11-summary-json.json",
        "historical_section_11_relationship": "New same-session reanalysis, not a numerical reproduction of the older cross-session HPPC comparison.",
    }
    meta["canonical_input_sha256"] = {
        "ts_window.csv": sha(out / "ts_window.csv"),
        "eis_spectrum.csv": sha(out / "eis_spectrum.csv"),
    }
    meta["fit_to_eis_temperature_difference_c"] = (
        meta["fit_temperature_c"]["mean"] - meta["nearest_logged_temperature_to_eis_c"]
    )
    meta["temperature_comparability_gate_passed"] = (
        abs(meta["fit_to_eis_temperature_difference_c"])
        <= SETTINGS["maximum_mean_temperature_difference_c"]
    )
    meta["scientific_state_match_verified"] = False
    meta["additional_state_limit"] = (
        "Measured relaxation temperature differs from the EIS-adjacent sample. Ambient 25 C must not be substituted for measured cell temperature."
    )
    (out / "pair_metadata.json").write_text(json.dumps(meta, indent=2) + "\n")
    return t[fit] - origin, v[fit], ip, duration, freq, z, meta


def read_canonical_inputs(ts_file, eis_file, metadata_file, out):
    meta = json.loads(Path(metadata_file).read_text())
    for name, path in [("ts_window.csv", ts_file), ("eis_spectrum.csv", eis_file)]:
        expected = meta.get("canonical_input_sha256", {}).get(name)
        if not expected or sha(path) != expected:
            raise ValueError(
                f"{name} does not match its metadata SHA-256. Use the supplied matching CSV/metadata set; new inputs require a reviewed metadata record."
            )
    with Path(ts_file).open(newline="") as f:
        reader = csv.DictReader(f)
        required = [
            "time_since_rest_start_s",
            "current_a",
            "voltage_v",
            "temperature_c",
        ]
        missing = [x for x in required if x not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(
                "Missing TS columns: "
                + ", ".join(missing)
                + ". Example: results/ts_window.csv"
            )
        rows = list(reader)
    values = np.array([[float(r[k]) for k in required] for r in rows])
    if not np.all(np.isfinite(values)):
        raise ValueError("TS input contains nonfinite values.")
    selection = (
        (values[:, 0] >= SETTINGS["minimum_relaxation_age_s"])
        & (values[:, 0] <= SETTINGS["relaxation_fit_duration_s"])
        & (abs(values[:, 1]) <= 0.1)
    )
    selected = values[selection]
    if len(selected) < 20 or not np.all(np.diff(selected[:, 0]) > 0):
        raise ValueError("Insufficient or unordered relaxation samples.")
    with Path(eis_file).open(newline="") as f:
        reader = csv.DictReader(f)
        required = ["frequency_hz", "z_real_ohm", "z_imag_ohm"]
        missing = [x for x in required if x not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(
                "Missing EIS columns: "
                + ", ".join(missing)
                + ". Example: results/eis_spectrum.csv"
            )
        rows = list(reader)
    e = np.array([[float(r[k]) for k in required] for r in rows])
    freq = e[:, 0]
    if (
        not np.all(np.isfinite(e))
        or np.any(freq <= 0)
        or len(np.unique(freq)) != len(freq)
    ):
        raise ValueError("EIS input must be finite, with unique positive frequencies.")
    for source, name in [
        (ts_file, "ts_window.csv"),
        (eis_file, "eis_spectrum.csv"),
        (metadata_file, "pair_metadata.json"),
    ]:
        target = out / name
        if Path(source).resolve() != target.resolve():
            target.write_bytes(Path(source).read_bytes())
    return (
        selected[:, 0],
        selected[:, 2],
        float(meta["pulse_current_a"]),
        float(meta["pulse_duration_to_first_rest_sample_s"]),
        freq,
        e[:, 1] + 1j * e[:, 2],
        meta,
    )


def grid():
    tau = np.geomspace(
        SETTINGS["tau_min_s"], SETTINGS["tau_max_s"], SETTINGS["tau_points"]
    )
    h = np.log(tau[1] / tau[0])
    weights = np.full(len(tau), h)
    weights[[0, -1]] *= 0.5
    D = np.diff(np.eye(len(tau)), n=2, axis=0) / h**2
    return tau, weights, D


def solve(A, y, D, free_columns, lower, lam):
    penalty = np.c_[np.zeros((len(D), free_columns)), D]
    aug = np.vstack([A / np.sqrt(len(y)), np.sqrt(lam) * penalty])
    b = np.r_[y / np.sqrt(len(y)), np.zeros(len(D))]
    fit = lsq_linear(
        aug,
        b,
        bounds=(lower, np.full(A.shape[1], np.inf)),
        method=SETTINGS["solver_method"],
        tol=SETTINGS["solver_tolerance"],
        max_iter=SETTINGS["maximum_iterations"],
    )
    if not fit.success:
        raise RuntimeError("DRT solver did not converge: " + fit.message)
    return fit.x, {
        "success": bool(fit.success),
        "iterations": int(fit.nit),
        "optimality": float(fit.optimality),
        "message": fit.message,
    }


def fit_eis(f, z, tau, w, D, lam):
    omega = 2 * np.pi * f
    K = w[None, :] / (1 + 1j * omega[:, None] * tau[None, :])
    M = np.c_[np.ones(len(f)), 1j * omega * 1e-6, K]
    A = np.vstack([M.real, M.imag])
    y = np.r_[z.real, z.imag]
    x, info = solve(A, y, D, 2, np.zeros(len(tau) + 2), lam)
    pred = M @ x
    return (
        x[2:],
        pred,
        {
            "r_inf_ohm": float(x[0]),
            "inductance_h": float(x[1] * 1e-6),
            "complex_rmse_ohm": float(np.sqrt(np.mean(abs(pred - z) ** 2))),
            "solver": info,
        },
    )


def fit_ts(t, v, ip, duration, tau, w, D, lam):
    K = (
        (1 - np.exp(-duration / tau[None, :]))
        * np.exp(-t[:, None] / tau[None, :])
        * w[None, :]
    )
    A = np.c_[np.ones(len(t)), K]
    y = (v - v[-1]) / ip
    lower = np.r_[-np.inf, np.zeros(len(tau))]
    x, info = solve(A, y, D, 1, lower, lam)
    pred = v[-1] + ip * (A @ x)
    return (
        x[1:],
        pred,
        {
            "u_infinity_v": float(v[-1] + ip * x[0]),
            "voltage_rmse_v": float(np.sqrt(np.mean((pred - v) ** 2))),
            "solver": info,
        },
    )


def run(record, out, verify_reference=False, workbook=None, canonical_inputs=None):
    out = Path(out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    if canonical_inputs:
        t, v, ip, duration, f, z, meta = read_canonical_inputs(*canonical_inputs, out)
        if int(meta["eis_record_index"]) != record:
            raise ValueError("CLI record and metadata record differ.")
    else:
        wb = workbook or ROOT / "data/L148N58A_59294_EIS_T25.xlsx"
        t, v, ip, duration, f, z, meta = extract(wb, record, out)
    tau, w, D = grid()
    gE, pE, mE = fit_eis(f, z, tau, w, D, SETTINGS["lambda"])
    gT, pT, mT = fit_ts(t, v, ip, duration, tau, w, D, SETTINGS["lambda"])
    M, mu, kk_z, kr, ki = linKK(
        f,
        z,
        **{k: v for k, v in SETTINGS["lin_kk"].items() if k != "residual_screen_limit"},
    )
    kk_norm = float(np.sqrt(np.mean(kr**2 + ki**2)))
    kk = {
        "method": "impedance.validation.linKK",
        "version": impedance.__version__,
        "settings": SETTINGS["lin_kk"],
        "rc_elements": int(M),
        "mu": float(mu),
        "normalized_complex_rms_residual": kk_norm,
        "advisory_screen_pass": kk_norm <= SETTINGS["lin_kk"]["residual_screen_limit"],
        "scope": "Finite-frequency Lin-KK residual screen; a low residual does not independently establish stationarity, linearity or identical TS/EIS state.",
    }
    (out / "lin_kk_summary.json").write_text(json.dumps(kk, indent=2) + "\n")
    write_csv(
        out / "lin_kk_residuals.csv",
        ["frequency_hz", "normalized_real_residual", "normalized_imag_residual"],
        zip(f, kr, ki),
    )
    write_csv(
        out / "drt_curves.csv",
        ["tau_s", "gamma_eis_ohm_per_ln_tau", "gamma_ts_ohm_per_ln_tau"],
        zip(tau, gE, gT),
    )
    write_csv(
        out / "eis_reconstruction.csv",
        [
            "frequency_hz",
            "measured_real_ohm",
            "measured_imag_ohm",
            "fitted_real_ohm",
            "fitted_imag_ohm",
        ],
        zip(f, z.real, z.imag, pE.real, pE.imag),
    )
    write_csv(
        out / "ts_reconstruction.csv",
        ["relaxation_age_s", "measured_voltage_v", "fitted_voltage_v"],
        zip(t, v, pT),
    )
    dt = float(np.median(np.diff(t)))
    lo = max(2 * dt, 1 / (2 * np.pi * max(f)))
    hi = min(max(t) / 3, 1 / (2 * np.pi * min(f)))
    mask = (tau >= lo) & (tau <= hi)
    bands = []
    for a, b in [(lo, min(5.0, hi)), (max(lo, 5.0), hi)]:
        sel = (tau >= a) & (tau <= b)
        if b > a and sel.sum() > 1:
            e = float(np.trapezoid(gE[sel], np.log(tau[sel])))
            s = float(np.trapezoid(gT[sel], np.log(tau[sel])))
            bands.append(
                {
                    "tau_start_s": a,
                    "tau_stop_s": b,
                    "eis_area_ohm": e,
                    "ts_area_ohm": s,
                    "ts_to_eis_area_ratio": s / e if e else None,
                }
            )
    sensitivity = []
    for lam in SETTINGS["lambda_sensitivity"]:
        e, _, me = fit_eis(f, z, tau, w, D, lam)
        s, _, mt = fit_ts(t, v, ip, duration, tau, w, D, lam)
        write_csv(
            out / f"drt_lambda_{lam:g}.csv",
            ["tau_s", "gamma_eis_ohm_per_ln_tau", "gamma_ts_ohm_per_ln_tau"],
            zip(tau, e, s),
        )
        sensitivity.append(
            {
                "lambda": lam,
                "eis_rmse_ohm": me["complex_rmse_ohm"],
                "ts_rmse_v": mt["voltage_rmse_v"],
                "eis_overlap_area_ohm": float(np.trapezoid(e[mask], np.log(tau[mask]))),
                "ts_overlap_area_ohm": float(np.trapezoid(s[mask], np.log(tau[mask]))),
            }
        )
    summary = {
        "analysis_date": "2026-11-30",
        "scope": "New reproducible same-session CALB example. Technical repeatability is distinct from proof of identical physical state, DRT uniqueness or agreement with the historical Section 11 algorithm.",
        "eis_points": len(f),
        "ts_samples": len(t),
        "settings": SETTINGS,
        "eis_fit": mE,
        "ts_fit": mT,
        "conservative_overlap_tau_s": [lo, hi],
        "overlap_grid_points": int(mask.sum()),
        "overlap_curve_rmse_ohm_per_ln_tau": float(
            np.sqrt(np.mean((gE[mask] - gT[mask]) ** 2))
        ),
        "overlap_shape_correlation": float(np.corrcoef(gE[mask], gT[mask])[0, 1]),
        "bands": bands,
        "sensitivity": sensitivity,
        "lin_kk": kk,
        "state_match_status": "Exploratory comparison only: measured temperature gate fails and exact SOC/state is unverified; see pair_metadata.json",
        "temperature_difference_c": meta["fit_to_eis_temperature_difference_c"],
        "scientific_state_match_verified": False,
        "versions": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "scipy": scipy.__version__,
            "openpyxl": openpyxl.__version__,
            "matplotlib": matplotlib.__version__,
            "impedance": impedance.__version__,
        },
        "reference_check": None,
    }
    if verify_reference:
        if record != 0:
            raise ValueError("The supplied numerical reference is for record 0 only.")
        ref = np.genfromtxt(
            ROOT / "reference/drt_curves.csv", delimiter=",", skip_header=1
        )
        actual = np.c_[tau, gE, gT]
        if not np.allclose(ref, actual, atol=1e-7, rtol=0.001):
            raise AssertionError(
                "Curve differs from the supplied numerical reference (atol 1e-7 ohm per ln(tau), rtol 0.1%)."
            )
        summary["reference_check"] = {
            "passed": True,
            "atol": 1e-7,
            "rtol": 0.001,
            "note": "New implementation reference generated 30 November; not independent experimental validation.",
        }
    (out / "summary.json").write_text(
        json.dumps(summary, indent=2, allow_nan=False) + "\n"
    )
    # Shared axes, reconstruction and residuals are all exported for inspection.
    plt.rcParams.update({"font.size": 11})
    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.semilogx(tau, gE * 1000, label="EIS-derived DRT")
    ax.semilogx(tau, gT * 1000, label="Relaxation-derived DRT")
    ax.axvspan(lo, hi, color="grey", alpha=0.12, label="Conservative common window")
    ax.set(
        xlabel="Time constant tau (s)",
        ylabel="gamma (mOhm per natural-log tau)",
        title=f"CALB 59294 | nominal 25 C | record {record} | exploratory",
    )
    ax.legend()
    ax.grid(alpha=0.2)
    fig.tight_layout()
    fig.savefig(out / "drt_full_grid.png", dpi=200)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.semilogx(tau, gE * 1000, "o-", label="EIS-derived DRT", markersize=3)
    ax.semilogx(tau, gT * 1000, "o-", label="Relaxation-derived DRT", markersize=3)
    ax.set_xlim(lo, hi)
    ax.set_ylim(0, max(gE[mask].max(), gT[mask].max()) * 1200)
    ax.set(
        xlabel="Time constant tau (s)",
        ylabel="gamma (mOhm per unit natural-log tau)",
        title=f"CALB 59294 | record {record} | common-window comparison",
    )
    ax.legend()
    ax.grid(alpha=0.2)
    fig.tight_layout()
    fig.savefig(out / "drt_comparison.png", dpi=200)
    fig.savefig(out / "drt_comparison.pdf")
    plt.close(fig)
    fig, ax = plt.subplots(2, 2, figsize=(10, 7))
    ax[0, 0].plot(z.real * 1000, -z.imag * 1000, "o", label="Measured")
    ax[0, 0].plot(pE.real * 1000, -pE.imag * 1000, "-", label="Fit")
    ax[0, 0].set(
        xlabel="Real Z (mOhm)", ylabel="-Imaginary Z (mOhm)", title="EIS reconstruction"
    )
    ax[0, 0].legend()
    ax[0, 1].semilogx(f, (pE - z).real * 1e6, "o-", label="Real")
    ax[0, 1].semilogx(f, (pE - z).imag * 1e6, "o-", label="Imaginary")
    ax[0, 1].set(
        xlabel="Frequency (Hz)", ylabel="Residual (microOhm)", title="EIS residuals"
    )
    ax[0, 1].legend()
    ax[1, 0].plot(t, v, label="Measured")
    ax[1, 0].plot(t, pT, label="Fit")
    ax[1, 0].set(
        xlabel="Time since first rest sample (s)",
        ylabel="Voltage (V)",
        title="Relaxation reconstruction",
    )
    ax[1, 0].legend()
    ax[1, 1].plot(t, (pT - v) * 1000)
    ax[1, 1].set(
        xlabel="Relaxation age (s)",
        ylabel="Residual (mV)",
        title="Time-domain residuals",
    )
    fig.tight_layout()
    fig.savefig(out / "reconstruction_residuals.png", dpi=200)
    plt.close(fig)
    return summary


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record", type=int, default=0)
    ap.add_argument("--out", type=Path, default=ROOT / "results")
    ap.add_argument("--verify-reference", action="store_true")
    ap.add_argument("--ts-csv", type=Path)
    ap.add_argument("--eis-csv", type=Path)
    ap.add_argument("--metadata", type=Path)
    args = ap.parse_args()
    provided = [args.ts_csv, args.eis_csv, args.metadata]
    if any(provided) and not all(provided):
        ap.error("Provide --ts-csv, --eis-csv and --metadata together.")
    try:
        r = run(
            args.record,
            args.out,
            args.verify_reference,
            canonical_inputs=provided if all(provided) else None,
        )
        print(
            json.dumps(
                {
                    "status": "completed_with_state_warning",
                    "record": args.record,
                    "eis_rmse_ohm": r["eis_fit"]["complex_rmse_ohm"],
                    "ts_rmse_v": r["ts_fit"]["voltage_rmse_v"],
                    "reference_check": r["reference_check"],
                    "output": str(args.out),
                },
                indent=2,
            )
        )
    except (ValueError, AssertionError, RuntimeError) as e:
        print("ERROR:", str(e), file=sys.stderr)
        raise SystemExit(2)
