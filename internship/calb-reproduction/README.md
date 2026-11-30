# Reproduce one CALB time series and EIS comparison

**Revision 30 November 2026.** This directory supplies the original public workbook, extraction and matching code, both DRT solvers, a Lin-KK screen, fixed settings, reference curves and numerical checks. It replaces the missing executable handover. It does not retrospectively change the original internship results or prove identical physical cell state.

## Run from beginning to end

Use Python 3.12 (tested with 3.12.14). No MATLAB, private dataset, cloud account or original team code is required. From this directory:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run.py --record 0 --out results --verify-reference
python -m unittest discover -s tests -v
```

On Windows, use `py -3.12 -m venv .venv` and `.venv\Scripts\activate` instead of the first two lines. Use `python`, not a separate system interpreter, after activation. The solver can print intermediate Lin-KK diagnostics; the final JSON status is authoritative.

Expected final status: **completed_with_state_warning**. Reference check: **passed**. Both curves and reconstruction residuals are computed, but the measured-temperature comparison fails the declared 1 C criterion. A successful computation is not a successful physical-state validation.

To repeat the workflow for another pair in the same workbook:

```sh
python run.py --record 1 --out runs/record_1
```

Record IDs are 0, 1 and 2. The extractor uses the corresponding workbook cycle, preceding discharge step 5 and rest step 6. Record 1 is a new comparison, not the record-0 reference check. To use a different cell or workbook, add a reviewed source hash, schema mapping and state metadata; the current example deliberately rejects an unverified workbook.

## Exact input and selected pair

Input: `data/L148N58A_59294_EIS_T25.xlsx`, SHA-256 `b32d100d7a7f6bfbb2d04040e079bd1d336743eb9ddf2b2b453046a9ae58e36e`.

Original filename: `L148N58A_59294_CH3_EIS_T25_Channel_3_Wb_1.xlsx`, public Mendeley version 2, file ID `340a1de6-76ef-4ad8-bf34-534bebd84b6b`.

- Cell **59294**, nominal chamber temperature **25 C**, workbook cycle **1**.
- Time series: worksheet `Channel-3_1`; discharge step **5**, source Excel rows **14195-14915**; relaxation step **6**, source rows **14916-20316**.
- Pulse current median **-58.00171 A**. Duration from first discharge sample to first zero-current rest sample **720.0314 s**; current transition is bracketed by **1.0309 s**. The duration is an observation-based approximation, not an exact command timestamp.
- Fit uses **599** relaxation samples at ages **2.0004-600 s**. The first zero-current sample defines age zero. `minimum_relaxation_age_s = 1` and logged sampling precision yield the observed first included age.
- Impedance: worksheet `ACIM_chan_3`, **EIS_Test_ID 0**, cycle **1**, **40** frequency points. All frequencies, including the inductive high-frequency points, are retained; the EIS model includes a series inductance.
- EIS record time **29314.1062 s**; inferred local timestamp **2024-05-29 15:52:19.9948**. One record timestamp is repeated for all frequencies, so per-frequency acquisition times are unknown. The clock's timezone is unspecified.

The first EIS record was selected by record order and same-session availability, not by which pair gave the best curve agreement. This is a new example. It is not a bit-for-bit reimplementation of the older Section 11 HPPC comparison.

## Is the cell state comparable

The source identifies the same physical cell, session, nominal chamber temperature and protocol cycle. Protocol history supports an approximately **80% nominal SOC** after the roughly 12-minute discharge. This is a protocol estimate, not a measured SOC label. Integrated discharge is **11.58423 Ah** using logged pulse samples; the first/last unlogged transition contributes uncertainty.

The last logged rest voltage is **3.958640 V**, versus EIS OCV **3.959110737 V**: difference **-0.470737 mV**. This supports voltage proximity, not exact SOC equality. The single EIS record time follows the logged rest by **9003.8347 s**. The logger contains no current/temperature samples throughout that gap; we do not invent them.

The relaxation-fit cell temperature averages **27.44474 C**, range **26.86614-27.98298 C**, versus **25.25112 C** in the logged sample 3.5092 s after the EIS record time. Difference: **2.19362 C**. The declared 1 C comparability criterion fails. Pulse excitation is about 58 A versus 0.1 A RMS for EIS. Large-signal and thermal effects can explain differences; the available record does not isolate their causes. The output is therefore explicitly **exploratory**.

## Methods and fixed settings

Both independent inversions use a common grid of **111 logarithmically spaced tau values from 0.001 to 10,000 s**. The plotted distribution is gamma per unit **natural log tau**; gamma has resistance units. Trapezoidal natural-log grid weights are included in the kernels.

EIS model:

`Z(omega) = R_inf + j*omega*L + integral gamma_EIS(ln tau)/(1 + j*omega*tau) dln tau`

The real and imaginary parts are stacked. `R_inf`, `L` and gamma are nonnegative. Inductance is parameterised in microhenry inside the design matrix for scaling, then reported in henry.

Finite-pulse relaxation model:

`V(t) = U_inf + I_p * integral gamma_TS(ln tau)*(1-exp(-T_p/tau))*exp(-t/tau) dln tau`

`I_p` is signed measured current. Gamma is nonnegative and the constant `U_inf` is free. The fitted response is referenced to the last fitted voltage for numerical conditioning, then converted back to volts. No drift term or SOC-dependent model is silently fitted. The model assumes an initially relaxed, approximately linear time-invariant RC response; a 20%-SOC conditioning discharge only approximates those assumptions.

Both fits minimise the mean squared data residual plus `lambda * ||D2 gamma||^2`, where D2 approximates the second derivative with respect to natural log tau. The fixed main lambda is **1e-4**; **1e-5** and **1e-3** are also reported. These are declared demonstration settings, not an automatically optimised regularisation choice or parameters chosen to maximise curve agreement. SciPy `lsq_linear`, method `bvls`, tolerance **1e-12**, maximum **10,000** iterations is used. Solver failure stops execution.

The conservative common comparison interval is **2.0-15.91374 s**, based on twice the median TS sample spacing and `1/(2*pi*f_min)`. It is a sampling heuristic, not a confidence interval. The raw grid support outside this overlap is not equally resolved by both measurements.

A separate **impedance.py 1.7.1 Lin-KK** screen uses `c=0.85`, `max_M=20`, `fit_type='complex'`, `add_cap=True`. Normalised complex RMS residual is compared with a declared advisory **0.08** limit. This screen is not the DRT fit and is not the same implementation as the historical cross-dataset KK screen. A documented compatibility line exposes NumPy as `np` in impedance.py's internal numerical expression namespace for NumPy-2 scalar representations; it does not change the equations or data.

## What the output shows

- EIS reconstruction complex RMSE: **28.08591 microohm**.
- Relaxation reconstruction RMSE: **0.343865 mV**.
- Lin-KK normalised complex RMS residual: **0.0070897**; the advisory screen passes.
- Common-window shape correlation: **0.976009**, across **15** grid points. This describes two smooth fitted curves, not independent observations or a significance test.
- In approximately **2-5 s**, integrated TS resistance is **1.507 times** EIS resistance; in approximately **5-15.91 s**, the ratio is **1.052**. Only actual grid points within each band are integrated. Similar shape does not imply equal amplitude or identical state.
- Changing lambda alters fitted resistance and residuals; `summary.json` records the sensitivity rather than hiding it.

The supplied reference was generated by this new implementation on 30 November. Re-running checks agreement with that reference at absolute tolerance **1e-7 ohm per unit ln tau** and relative tolerance **0.1%**. It verifies repeatability, not agreement with an external ground truth. The synthetic two-RC test checks recovery against known simulated parameters separately.

## File map

| File | Purpose |
|---|---|
| `data/*.xlsx` | Original public acquisition workbook |
| `run.py` | Extraction, pair association, independent inversions, Lin-KK, plots and reference check |
| `requirements.txt` | Exact tested direct dependency versions |
| `reference/drt_curves.csv` | Numerical reference generated 30 November |
| `results/ts_window.csv` | Source rows with time, current, voltage, measured temperature and timestamps |
| `results/eis_spectrum.csv` | Frequency and measured complex impedance |
| `results/pair_metadata.json` | Matching evidence, dates, state uncertainty and temperature gate |
| `results/drt_curves.csv` | Both DRT curves on one tau grid |
| `results/summary.json` | Settings, solver convergence, errors, overlap, bands, sensitivity and versions |
| `results/reconstruction_residuals.png` | EIS and relaxation reconstructions and residuals |
| `results/lin_kk_summary.json` | Lin-KK settings, residual and narrow interpretation |
| `tests/test_reproduction.py` | Known-truth recovery, reference presence and modified-source rejection |

## Attribution and sources

Data: Fasolato, Blasuttigh, Galuppini and Raimondo, [Mendeley Data version 2](https://data.mendeley.com/datasets/ycx459r5c3/2), DOI **10.17632/ycx459r5c3.2**, CC BY 4.0. The workbook is preserved; derived CSVs and numerical outputs are newly produced. [Dataset paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC11795635/) describes the measurement protocols; the repository's measured current and source metadata, rather than inconsistent processed-folder wording in the article, determine the selected pulse.

Method context: [Pulse evaluation for time-domain DRT](https://doi.org/10.3390/batteries7020036); [EIS DRT and regularisation](https://doi.org/10.1016/j.electacta.2015.03.123); [SciPy bounded least squares](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.lsq_linear.html); [Lin-KK documentation](https://impedancepy.readthedocs.io/en/latest/validation.html).

AI assistance was used to develop and document this corrective implementation and run software checks. Original dataset authors and historical shared project artifacts retain their attribution. The new implementation and its limitations are exposed for independent scientific review. No new supervisor approval or grade is asserted.

## Direct CSV input and export

After the workbook example has generated its canonical files, run the exact same calculation from CSV:

```sh
python run.py --record 0 --ts-csv results/ts_window.csv --eis-csv results/eis_spectrum.csv --metadata results/pair_metadata.json --out runs/csv_example --verify-reference
```

The CSVs and metadata must come from the same extraction; their hashes are checked. TS requires time_since_rest_start_s, current_a, voltage_v and temperature_c. EIS requires frequency_hz, z_real_ohm and z_imag_ohm. The TS window includes pulse/history for provenance; the declared relaxation/current conditions select the fit samples. Metadata supplies signed pulse current and finite duration; those cannot be guessed from an arbitrary relaxation-only CSV. All results are automatically exported as CSV/JSON and PNG/PDF in the requested --out folder.

The corrected report follows the requested structure: Part A is the concise internship report; Part B is the detailed project documentation; Annex C provides installation, examples, input formats, processing commands, output interpretation, exports and troubleshooting. The final page has a blank supervisor signature area.
