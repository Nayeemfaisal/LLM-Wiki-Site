"""Build the corrected English report from current, exposed numerical outputs.
Requires reportlab. Run run.py first; no private reviewed PDF is needed or embedded.
"""

from pathlib import Path
import json
from xml.sax.saxutils import escape
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    PageBreak,
    Table,
    TableStyle,
    Image,
    KeepTogether,
    Preformatted,
)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
S = json.loads((RESULTS / "summary.json").read_text())
M = json.loads((RESULTS / "pair_metadata.json").read_text())
K = S["lin_kk"]
import numpy as np

curves = np.genfromtxt(RESULTS / "drt_curves.csv", delimiter=",", skip_header=1)
overlap = (curves[:, 0] >= S["conservative_overlap_tau_s"][0]) & (
    curves[:, 0] <= S["conservative_overlap_tau_s"][1]
)
main_area_eis = np.trapezoid(curves[overlap, 1], np.log(curves[overlap, 0])) * 1000
main_area_ts = np.trapezoid(curves[overlap, 2], np.log(curves[overlap, 0])) * 1000
OUT = ROOT / "documents"
OUT.mkdir(exist_ok=True)
styles = {
    "title": ParagraphStyle(
        "Title",
        fontName="Helvetica-Bold",
        fontSize=24,
        leading=28,
        spaceAfter=16,
        textColor=colors.black,
    ),
    "h1": ParagraphStyle(
        "H1", fontName="Helvetica-Bold", fontSize=17, leading=21, spaceAfter=12
    ),
    "h2": ParagraphStyle(
        "H2",
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=15,
        spaceBefore=9,
        spaceAfter=6,
    ),
    "body": ParagraphStyle(
        "Body", fontName="Helvetica", fontSize=11, leading=14.7, spaceAfter=9
    ),
    "small": ParagraphStyle(
        "Small", fontName="Helvetica", fontSize=9.3, leading=12, spaceAfter=6
    ),
    "cell": ParagraphStyle("Cell", fontName="Helvetica", fontSize=9.5, leading=12),
    "head": ParagraphStyle("Head", fontName="Helvetica-Bold", fontSize=9.5, leading=12),
    "code": ParagraphStyle(
        "Code", fontName="Courier", fontSize=9.2, leading=12, spaceAfter=12
    ),
    "caption": ParagraphStyle(
        "Caption", fontName="Helvetica", fontSize=9.5, leading=12, spaceAfter=10
    ),
}
story = []


def p(t, style="body"):
    story.append(Paragraph(t, styles[style]))


def head(t):
    p(t, "h2")


def page(t):
    if story:
        story.append(PageBreak())
    p(t, "h1")


def cell_wording(value):
    text = str(value)
    replacements = [
        ("Sections 1 and 4", "B1 and B3"),
        ("Sections 2-8", "B3-B5 and Annex C1"),
        ("Section 3 and pair_metadata.json", "B4 and pair_metadata.json"),
        ("Section 1 distinguishes", "B1 distinguishes"),
        ("Section 1 gives", "B1 gives"),
        ("Section 2 identifies", "B4 identifies"),
        ("Sections 1 and 9", "B1 and B4"),
        ("Sections 4-7", "B3-B5"),
        ("Sections 3, 7 and 8", "B4-B5"),
        ("Section 7 spells", "B5 spells"),
        ("Section 11 defines", "Annex C4 defines"),
        ("Section 11 summarises", "Annex C4 summarises"),
        ("Section 14", "B7"),
        ("Section 10 separates", "B4 separates"),
    ]
    for old, new in replacements:
        text = text.replace(old, new)
    return (
        text.replace("User-confirmed", "Author reported")
        .replace("Source-linked", "Source linked")
        .replace("–", "-")
    )


def table(headers, rows, widths):
    data = [[Paragraph(escape(str(x)), styles["head"]) for x in headers]] + [
        [Paragraph(escape(cell_wording(x)), styles["cell"]) for x in row]
        for row in rows
    ]
    t = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
    t.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eeeeee")),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#bbbbbb")),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(t)
    story.append(Spacer(1, 10))


def code(t):
    story.append(Preformatted(t, styles["code"]))


def fig(name, width, height, caption):
    story.append(Image(str(RESULTS / name), width=width, height=height))
    p(caption, "caption")


page("Corrected internship report")
story.append(
    Image(str(ROOT / "data/tha-logo.png"), width=110, height=34, hAlign="LEFT")
)
story.append(Spacer(1, 16))
p("Battery time series and impedance DRT comparison", "title")
p(
    "<b>Nayeem Faisal</b><br/>International Information Systems<br/>Technische Hochschule Augsburg<br/>Internship period 16 June to 30 November 2026<br/>Corrective revision 30 November 2026<br/>For review by Prof. Dr. Fiorentino Valerio Conte"
)
head("Purpose and current conclusion")
p(
    "The central task is to associate a battery time series (TS) with an electrochemical impedance spectrum (EIS) from the same cell, derive a distribution of relaxation times (DRT) from each, and compare the curves on a common time-constant axis. The earlier handover did not supply an executable chain for that task. This revision supplies a real CALB workbook, both inversions, settings, reference curves and commands that can be run without the original private workspace."
)
p(
    "<b>The calculations are reproducible, but identical physical cell state is not established.</b> The selected same-session record has a measured temperature difference of 2.194 C and a logging gap before the EIS record. The results are therefore labelled exploratory. A numerical-reference pass must not be interpreted as physical validation or a revised grade."
)
table(
    ["New inspectable output", "Observed value"],
    [
        ("Cell and selected EIS record", "CALB 59294, record 0, workbook cycle 1"),
        ("Measured data used", "40 impedance points and 599 relaxation samples"),
        ("Reconstruction errors", "EIS 28.086 microohm; relaxation 0.343865 mV"),
        ("Common tau interval", "2.0 to 15.91374 seconds"),
        (
            "Import correction",
            "Wrong-schema 80-row CSV is rejected with named missing columns",
        ),
    ],
    [190, 326],
)
p(
    "Original dataset: Fasolato, Blasuttigh, Galuppini and Raimondo, Mendeley Data v2, DOI 10.17632/ycx459r5c3.2. New code and analysis are dated 30 November; original shared results retain their attribution. [1-2]",
    "small",
)

page("1 Project objective and terminology")
p(
    "The work should deliver more than a file summary. A successor must be able to identify the two source measurements, justify their association, run both DRT calculations, inspect residuals and compare the results. Here, combining TS and EIS means representing both independent analyses on the same tau axis. It does not mean concatenating a time sample and a frequency sample or asserting that the two curves must agree."
)
table(
    ["Term", "Meaning in this report"],
    [
        (
            "TS",
            "Time series: current, terminal voltage and measured cell temperature indexed by logged time.",
        ),
        (
            "EIS",
            "Electrochemical impedance spectroscopy: measured complex impedance Z = Re Z + j Im Z indexed by excitation frequency.",
        ),
        (
            "DRT",
            "Distribution of relaxation times: a regularised representation of the response across time constants tau, measured in seconds.",
        ),
        (
            "ETL",
            "Extract, transform, load: read source fields, map units and names, and save inspectable canonical files. No raw measurement is silently changed.",
        ),
        (
            "API",
            "Application programming interface: local HTTP endpoints that accept a job request and return status or result JSON.",
        ),
        (
            "Worker",
            "The Python program invoked by the local API. The original worker calculates current, voltage and temperature summaries; it does not calculate a DRT.",
        ),
        (
            "Audit and provenance",
            "A recorded check and a trace of source origin: file ID, SHA-256, worksheet, row numbers, units, selection rule and settings.",
        ),
        (
            "Reference check",
            "Repeatability against a supplied numerical output from this implementation. It is not independent experimental ground truth.",
        ),
    ],
    [104, 412],
)
head("What a row represents")
p(
    "In the TS CSV, one row is one logged time sample. In the EIS CSV, one row is one frequency point within a spectrum, not another cell. A manifest entry is an archived file identified by cell, protocol, stage and nominal temperature. A machine-learning matrix row is an aggregated observation vector; several rows may share one cell. These counts must not be described as independent experimental replicates."
)

page("2 Source data and exact pair selection")
p(
    "The supplied original workbook is <b>data/L148N58A_59294_EIS_T25.xlsx</b>. Its original public filename is L148N58A_59294_CH3_EIS_T25_Channel_3_Wb_1.xlsx. The source belongs to Mendeley Data version 2, file ID 340a1de6-76ef-4ad8-bf34-534bebd84b6b. The verified SHA-256 is recorded below and in pair_metadata.json. [1]"
)
p("b32d100d7a7f6bfbb2d04040e079bd1d336743eb9ddf2b2b453046a9ae58e36e", "small")
table(
    ["Field", "Selected input"],
    [
        (
            "Cell and nominal chamber condition",
            "59294 and 25 C, identified by public source path and workbook name",
        ),
        ("Time-series worksheet", "Channel-3_1, workbook Cycle Index 1"),
        ("Discharge window", "Step Index 5; Excel rows 14195 through 14915"),
        ("Relaxation window", "Step Index 6; Excel rows 14916 through 20316"),
        (
            "Fitted relaxation samples",
            "599 samples at ages 2.0004 through 600 s after the first logged zero-current sample",
        ),
        (
            "EIS worksheet and record",
            "ACIM_chan_3; EIS_Test_ID 0; Cycle_ID 1; 40 frequency points",
        ),
        (
            "Pulse current and duration",
            "Median -58.00171 A; 720.0314 s to the first logged rest sample",
        ),
        (
            "Current transition precision",
            "Last pulse sample and first rest sample are 1.0309 s apart",
        ),
        (
            "Input selection rule",
            "First available EIS record by record order; use its own cycle and preceding discharge/rest steps",
        ),
    ],
    [168, 348],
)
p(
    "The selection rule was not based on which curves looked most similar. The new example uses the conditioning discharge and relaxation in the EIS session itself. It is a different extraction from the older Section 11 HPPC comparison. The archived Section 11 figure and numerical summary remain historical shared project evidence, not a numerical reference for this new implementation."
)

page("3 Cell state association and its limits")
p(
    "The record supports same-cell and same-session association. The protocol begins from a charged cell, discharges for approximately 12 minutes and then rests before EIS. For the first cycle, this supports approximately 80% <i>nominal</i> state of charge. The integrated logged discharge is 11.58423 Ah, close to 20% of the nominal 58 Ah capacity. No directly measured SOC column is available. [1-2]"
)
table(
    ["Comparison", "Measured or recorded evidence", "Interpretation"],
    [
        (
            "Voltage",
            "Last logged rest 3.958640 V; EIS OCV 3.959110737 V; difference -0.470737 mV",
            "Close OCV supports proximity; it does not prove equal SOC or ageing state.",
        ),
        (
            "Temperature",
            "Relaxation fit mean 27.44474 C, range 26.86614-27.98298 C; EIS-adjacent sample 25.25112 C",
            "Mean difference 2.19362 C exceeds the declared 1 C criterion.",
        ),
        (
            "Time",
            "Rest begins 29 May 2024 at 11:52:17.160; logged rest ends 13:22:16.161; inferred EIS record time 15:52:19.9948",
            "9003.8347 s after the last logged rest sample; no measurements are invented across the gap.",
        ),
        (
            "Clock semantics",
            "One EIS record time repeated for all frequencies; timezone not specified",
            "Record time is not a known start time or per-frequency acquisition time.",
        ),
        (
            "Excitation",
            "About 58 A discharge; EIS AC amplitude 0.1 A RMS",
            "Large-signal and small-signal responses may differ; the source does not isolate the cause.",
        ),
    ],
    [88, 240, 188],
)
p(
    "<b>Association verdict: exploratory comparison only.</b> Nominal chamber temperature must not replace measured cell temperature. The computation deliberately reports scientific_state_match_verified = false and completed_with_state_warning. A closer-controlled acquisition would be needed to turn this example into a verified same-state validation."
)

page("4 DRT methods and numerical settings")
p(
    "A DRT is an inverse estimate. Measurements cover finite time/frequency intervals and contain noise; many distributions may reconstruct them similarly. Nonnegativity and a smoothness penalty stabilise the chosen solution. The same grid is used for both inversions, but the two distributions are fitted independently. [3-4]"
)
head("Frequency domain")
code(
    "Z(omega) = R_inf + j*omega*L\n           + integral gamma_EIS(ln tau)/(1+j*omega*tau) dln tau"
)
p(
    "The real and imaginary observations are stacked. The fitted variables are R_inf in ohm, L in henry and nonnegative gamma values in resistance units per unit natural-log tau. The series-inductance column is internally expressed in microhenry for scaling, then converted back to henry. All 40 measured points are retained."
)
head("Finite pulse relaxation")
code(
    "V(t) = U_inf + I_p * integral gamma_TS(ln tau)\n       * (1-exp(-T_p/tau)) * exp(-t/tau) dln tau"
)
p(
    "I_p is the signed measured discharge current; T_p is the observed pulse duration. The constant U_inf is free. The voltage is referenced to the final fitted sample to improve conditioning and reconstructed in volts. The finite-pulse factor avoids treating a 720 s pulse as an infinitely long step. A linear, approximately time-invariant response and an initially relaxed state are assumptions, not proven facts for this large conditioning discharge."
)
table(
    ["Setting", "Value"],
    [
        ("Tau grid", "111 logarithmically spaced points from 0.001 to 10,000 s"),
        ("Quadrature", "Trapezoidal weights in natural log tau"),
        ("Penalty", "Second derivative of gamma with respect to ln tau"),
        ("Objective", "Mean squared data residual + lambda times squared penalty norm"),
        ("Regularisation", "Main lambda 1e-4; sensitivity 1e-5 and 1e-3"),
        (
            "Solver",
            "SciPy lsq_linear, bvls, tolerance 1e-12, maximum 10,000 iterations",
        ),
    ],
    [144, 372],
)
p(
    "The lambda values are explicit demonstration settings, not an automatically optimised choice or parameters selected to force TS/EIS agreement. Solver failure stops the calculation. [5]",
    "small",
)

page("5 Reproduce the full calculation")
p(
    "Use Python 3.12, tested with 3.12.14. Start in the calb-reproduction directory in the corrected ZIP. The workbook and all required analysis code are included. There is no MATLAB, cloud service, API key or private source-code dependency."
)
code(
    "python3 -m venv .venv\nsource .venv/bin/activate\npython -m pip install -r requirements.txt\npython run.py --record 0 --out results --verify-reference\npython -m unittest discover -s tests -v"
)
p(
    "On Windows, create the environment with <b>py -3.12 -m venv .venv</b> and activate it with <b>.venv\\Scripts\\activate</b>. After activation, use the environment's python executable. requirements.txt pins the exact tested NumPy, SciPy, openpyxl, Matplotlib and impedance.py versions."
)
head("Follow the output chain")
table(
    ["Stage", "Inspect this output"],
    [
        (
            "Read and identify",
            "The original workbook hash is checked before extraction.",
        ),
        (
            "Extract and associate",
            "ts_window.csv, eis_spectrum.csv and pair_metadata.json retain units, source rows and matching limits.",
        ),
        (
            "Calculate independently",
            "Both DRT curves, fitted EIS and fitted relaxation are saved as CSV.",
        ),
        (
            "Check reconstruction",
            "reconstruction_residuals.png and numerical residual CSVs expose fit errors.",
        ),
        (
            "Compare",
            "drt_comparison.png and summary.json expose the common interval, band areas and sensitivity.",
        ),
        (
            "Check repeatability",
            "The record-0 curve is compared against reference/drt_curves.csv at declared tolerances.",
        ),
    ],
    [139, 377],
)
p(
    "Expected status: <b>completed_with_state_warning</b>. Expected reference check: <b>passed</b>. The warning is a substantive state-comparability finding, not an execution failure."
)
head("Repeat another measurement pair")
code("python run.py --record 1 --out runs/record_1")
p(
    "This chooses EIS record 1 and its corresponding cycle, discharge and relaxation steps. Record 1 has been run as a separate check. New cells or workbooks require a new reviewed source hash, field mapping and state metadata; a changed workbook is rejected rather than silently treated as the reference source."
)

page("6 Results on a common time constant axis")
fig(
    "drt_comparison.png",
    510,
    306,
    "Figure 1. Two independently fitted DRT curves, zoomed to the conservative common interval. Full-grid values and drt_full_grid.png are also supplied. The comparison is exploratory because the measured-temperature criterion fails.",
)
p(
    "The conservative overlap is 2.0 to 15.91374 s: the lower limit uses twice the median TS sampling interval, and the upper limit uses 1/(2*pi*f_min). Only 15 grid points lie within it. Outside this overlap, both data types do not resolve the same time scales equally well."
)
table(
    [
        "Actual grid points within band",
        "EIS integrated resistance",
        "TS integrated resistance",
        "TS / EIS",
    ],
    [
        ("Approximately 2-5 s", "0.049241 mOhm", "0.074194 mOhm", "1.507"),
        ("Approximately 5-15.91 s", "0.163210 mOhm", "0.171633 mOhm", "1.052"),
    ],
    [162, 120, 124, 110],
)
p(
    "Within the common interval, shape correlation is 0.976009 and pointwise gamma RMSE is 0.026105 mOhm per unit ln tau. Similar shape does not imply equal amplitude: the shorter band differs by about 51%, while the slower band differs by about 5%. The result does not identify which physical process causes the differences. Temperature, pulse amplitude, SOC history, unlogged time and inverse-method assumptions remain possible contributors."
)
p(
    "These are outputs of the new 30 November implementation. They do not replace the older Section 11 verdict or prove independent physical validation. Integrated band values use the actual grid points that fall inside each nominal band.",
    "small",
)

page("7 Reconstruction and Kramers Kronig screening")
fig(
    "reconstruction_residuals.png",
    510,
    357,
    "Figure 2. Measured and reconstructed EIS and relaxation voltage, with residuals. Small reconstruction residuals do not guarantee a unique or physically correct DRT.",
)
p(
    "EIS complex RMSE is <b>28.08591 microohm</b>; relaxation voltage RMSE is <b>0.343865 mV</b>. The main EIS fit gives R_inf = 0.730718 mOhm and L = 25.5855 nH. The fitted constant U_inf is 3.9620204 V."
)
p(
    "A separate Lin-KK check uses impedance.py 1.7.1, c = 0.85, maximum 20 RC elements, complex fit and an added series capacitance. It selects 14 elements and gives normalised complex RMS residual <b>0.0070897</b>, below the declared advisory limit 0.08. [6]"
)
p(
    "Kramers-Kronig relations concern consistency with causal, stable linear response. A finite-frequency numerical screen can identify inconsistencies; a low residual alone does not establish stationarity, exact linearity or equal state between TS and EIS. The screen is separate from the DRT fit and from the historical cross-dataset KK implementation. Its settings and residuals are supplied in lin_kk_summary.json and lin_kk_residuals.csv."
)

page("8 Sensitivity and repeatability checks")
table(
    [
        "Lambda",
        "EIS RMSE microohm",
        "TS RMSE mV",
        "EIS overlap area mOhm",
        "TS overlap area mOhm",
    ],
    [
        (
            f"{S['sensitivity'][0]['lambda']:.0e}",
            f"{S['sensitivity'][0]['eis_rmse_ohm']*1e6:.4f}",
            f"{S['sensitivity'][0]['ts_rmse_v']*1e3:.6f}",
            f"{S['sensitivity'][0]['eis_overlap_area_ohm']*1e3:.6f}",
            f"{S['sensitivity'][0]['ts_overlap_area_ohm']*1e3:.6f}",
        ),
        ("1e-4", "28.0859", "0.343865", f"{main_area_eis:.6f}", f"{main_area_ts:.6f}"),
        (
            f"{S['sensitivity'][1]['lambda']:.0e}",
            f"{S['sensitivity'][1]['eis_rmse_ohm']*1e6:.4f}",
            f"{S['sensitivity'][1]['ts_rmse_v']*1e3:.6f}",
            f"{S['sensitivity'][1]['eis_overlap_area_ohm']*1e3:.6f}",
            f"{S['sensitivity'][1]['ts_overlap_area_ohm']*1e3:.6f}",
        ),
    ],
    [65, 103, 98, 125, 125],
)
p(
    "Changing lambda changes both the fit residual and the recovered overlap resistance. The reference freezes one declared calculation, not an objectively unique distribution. No post-hoc lambda selection is used to maximise agreement between curves."
)
head("What the automated checks establish")
table(
    ["Check", "What is verified"],
    [
        (
            "Known two-RC synthetic response",
            "Both inversion implementations reconstruct simulated EIS and finite-pulse relaxation and recover broad resistance bands within stated tolerances.",
        ),
        (
            "Modified input hash",
            "A changed source workbook is rejected before analysis.",
        ),
        (
            "Record 0 numerical reference",
            "Both computed curves agree with the supplied reference at absolute tolerance 1e-7 ohm per unit ln tau and relative tolerance 0.1%.",
        ),
        (
            "Another pair",
            "Record 1 runs using its corresponding cycle and produces independent output files.",
        ),
        (
            "Wrong-schema import",
            "An 80-row cycle-feature file fails; the response names missing measurement columns and the correct example.",
        ),
        (
            "Finite measurement values",
            "Blank, nonnumeric and nonfinite measurement values are rejected.",
        ),
    ],
    [143, 373],
)
p(
    "The known-truth test uses a near-unregularised setting for noise-free synthetic data, stated in the test source; it is not the regularisation setting used for measured CALB data. Automated checks are not a substitute for the human successor trial requested by the supervisor. The trial form is included and remains unfilled."
)

page("9 Corrected import and local API behaviour")
p(
    "The summary worker expects a time-series schema with current_a, voltage_v and temperature_c. The example also contains time_s. Cycle_Index and RUL are cycle-level features; frequency_hz and impedance columns describe EIS. Neither file type supplies the required current, voltage and temperature measurements."
)
head("Correct format")
code("time_s,current_a,voltage_v,temperature_c\n0,0.0,3.702,25.0\n1,-1.2,3.681,25.1")
p(
    "For the six-row sample_battery.csv, mean current is -0.75 A, mean voltage is 3.6666667 V and mean temperature is 25.1166667 C. A wrong-schema file is now rejected, even when it contains 80 valid CSV rows. No null measurement summary is labelled successful."
)
head("Wrong format response")
code(
    "status: failed\nMissing measurement columns:\n  current_a, voltage_v, temperature_c\nExpected a battery time-series CSV.\nUse sample_battery.csv:\n  time_s,current_a,voltage_v,temperature_c"
)
p(
    "The command-line worker exits with nonzero status and saves an error JSON. The API returns HTTP 400 before starting an incompatible job. A missing file or a file outside the local demo directory is also rejected. Measurements containing blank, nonnumeric or nonfinite values fail with the column and first offending CSV line."
)
head("Run and inspect the local API")
code(
    "cd demo-api-hpc\npython -m pip install -r requirements.txt\npython -m uvicorn app:app --port 8090\n# Open http://127.0.0.1:8090/docs"
)
p(
    "POST /jobs accepts an input_csv filename; GET /jobs/{job_id} returns status and GET /jobs/{job_id}/result returns the stored JSON. The worker runs locally as a separate Python process. This is not remote HPC execution. For both DRT calculations, use calb-reproduction/run.py, not the summary worker."
)

page("10 Contribution ownership and AI assistance")
p(
    "Nayeem Faisal is the author of this internship report. The CALB acquisition belongs to the dataset authors identified in references [1-2]. The older Section 11 comparisons and cross-dataset result files are shared project artifacts. They are cited as project evidence and are not presented as proof of sole authorship or of an independently reproduced original algorithm."
)
p(
    "The 30 November corrective implementation adds an inspectable source-to-output chain: a source-hash gate, a same-session selection rule, canonical exports with source row numbers, independent TS and EIS inversions, residuals, Lin-KK screening, sensitivity outputs, numerical-reference checks and import-failure tests. These additions are dated as revision work rather than backdated to earlier internship weeks."
)
p(
    "AI assistance was used for code development, documentation, translation and software checks in this revision. The code, settings, input hashes and outputs are supplied so that claims can be inspected independently. Scientific interpretation, personal contribution statements and final academic acceptance require review by the author and supervisor. No new approval or grade is asserted."
)
head("What remains distinct")
table(
    ["Record", "Correct use"],
    [
        (
            "Measured CALB data",
            "Original public acquisition with source attribution and file hash.",
        ),
        (
            "New numerical reference",
            "Current solver output for repeatability; not external ground truth.",
        ),
        (
            "Synthetic two-RC data",
            "Known simulated response for method checks; not measured battery data.",
        ),
        (
            "Thesis-origin CSV/RUL prototype",
            "Related application with its original provenance; not a substitute for the DRT task.",
        ),
        (
            "Older research archive",
            "Preserved historical report and evidence package; not silently overwritten.",
        ),
    ],
    [149, 367],
)
head("Conclusion about the central objective")
p(
    "The executable technical handover is now supplied. Physical same-state validation remains limited by the measured temperature mismatch, acquisition history and incomplete timing metadata. The revised report distinguishes these two outcomes instead of declaring the full scientific objective achieved from a successful software run."
)

page("11 Literature and ancillary machine learning context")
head("Literature used in the implemented method")
p(
    "The pulse-evaluation paper [3] motivates interpreting relaxation voltage as contributions from multiple RC time constants. The implemented kernel includes the finite pulse duration. The EIS DRT paper [4] explains the need for regularisation in a finite, noisy inverse problem. SciPy documentation [5] specifies the bounded least-squares solver used here. The Lin-KK documentation [6] describes the separate consistency screen. These references are linked explicitly rather than referring to an unspecified literature review."
)
head("Definitions for the earlier feature-based model")
p(
    "The older cross-dataset supervised model is background work, not the central DRT method. Its voltage coefficient means the <b>coefficient of variation</b>, std(V)/abs(mean(V)); it is dimensionless and describes relative voltage spread. It is not a physical voltage-transfer coefficient. Current integrals such as charge throughput carry units of Ah when computed as integral abs(I) dt / 3600. A combination of feature values does not establish their individual predictive value; no ablation demonstrating that value is supplied here."
)
p(
    "The 20 output dimensions are 20 scalar impedance targets: real and negative-imaginary impedance at each of ten frequencies, 0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10, 20 and 40 Hz. Each component has unit ohm. A development evaluation means data whose results have already been seen while designing the method; it is not a pristine independent test."
)
p(
    "The archived Cambridge scaffold trained on 489 rows and scored 20,594 rows across 88 held-out cells. Its recorded overall RMSE changes from 1.13903 to 1.12003 ohm, about 1.67%, below the declared 5% margin. The strongly negative R-squared remains a limitation. These are historical shared result files, not new runs or evidence that the paired CALB DRT problem has been solved. [7]"
)
p(
    "A manifest count of 264 describes archived CALB file entries, not 264 independent cells. The public inventory spans 11 processed cells and eight protocol labels. A large count of time samples, frequency points or aggregated vectors cannot substitute for independent cell-level replication."
)

page("12 Responses to review issues")
table(
    ["Issue in reviewed version", "Correction and inspectable location"],
    [
        (
            "Central objective was diluted",
            "Sections 1 and 4 define paired TS/EIS DRT calculation and comparison as the main task; ML is ancillary.",
        ),
        (
            "No executable end-to-end example",
            "Sections 2-8 and calb-reproduction/run.py connect the supplied original workbook to both curves and residuals.",
        ),
        (
            "Pair state and timing unclear",
            "Section 3 and pair_metadata.json expose source rows, cycle, inferred times, nominal SOC, measured temperature mismatch and logging gap.",
        ),
        (
            "What is a manifest entry or row",
            "Section 1 distinguishes file entries, time samples, EIS frequency points and aggregated model vectors.",
        ),
        (
            "ETL, audit and provenance undefined",
            "Section 1 gives concrete definitions and Section 2 identifies file ID, SHA-256 and worksheet rows.",
        ),
        (
            "Worker, API and test terms unclear",
            "Sections 1 and 9 explain the program flow, local routes, example input and expected responses in plain language.",
        ),
        (
            "Figure and implementation unreadable",
            "Sections 4-7 provide readable equations, standalone commands, large plots and exported numerical CSVs.",
        ),
        (
            "How quality conclusions were reached",
            "Sections 3, 7 and 8 provide measured comparisons, residual definitions, screen settings and sensitivity rather than an aggregate success claim.",
        ),
        (
            "Kramers Kronig meaning unclear",
            "Section 7 spells out the method, software version, settings, residual and its limits.",
        ),
        (
            "Voltage coefficient, charge throughput and output dimensions unclear",
            "Section 11 defines the quantities and units and states that added feature value is unproven without ablation.",
        ),
        (
            "Literature review not located",
            "Section 11 summarises the sources actually used; full references are in Section 14.",
        ),
        (
            "Own contribution and AI role unclear",
            "Section 10 separates original data, shared historical work, new revision code and AI assistance.",
        ),
    ],
    [182, 334],
)

page("13 Handover acceptance and remaining work")
table(
    ["Issue", "Current status"],
    [
        (
            "False successful import of incompatible 80-row CSV",
            "Corrected in worker and API; CLI and HTTP regression tests are supplied.",
        ),
        (
            "Both curves cannot be produced from delivered inputs",
            "Supplied workbook and run.py now generate both curves with fixed settings and a numerical reference.",
        ),
        (
            "A new pair cannot be repeated",
            "Record 1 has a documented invocation and has been run separately.",
        ),
        (
            "Same physical state is not proved",
            "Still a scientific limitation. Temperature gate fails; exact SOC and per-frequency acquisition times remain unavailable.",
        ),
        (
            "DRT uniqueness and generalisation",
            "Not established by one pair or low residuals. Sensitivity and synthetic checks expose only limited numerical evidence.",
        ),
        (
            "Independent successor trial",
            "Not yet performed with a human successor. HANDOVER_TRIAL.md records the tasks and provides blank fields for actual results.",
        ),
    ],
    [180, 336],
)
p(
    "A successor should be able to run record 0, locate the original input rows, explain the state warning, inspect both residual plots, pass the reference check, run record 1 and recover from the wrong-schema import using the example. This is an acceptance exercise to be performed and recorded, not a completed trial invented for the report."
)
head("Scientifically useful next acquisition")
p(
    "To address the remaining physical limitation, acquire small-signal-compatible pulse and EIS measurements at a controlled SOC and measured cell temperature, with a logged rest interval, capacity estimate, acquisition timestamps and uncertainty. Retain the current comparison as exploratory. Do not tune settings after seeing the curves while continuing to describe the result as an untouched validation."
)
head("Current outcome")
p(
    "The revision fixes the software and documentation gap by supplying the executable calculations. It makes the remaining experimental limitations explicit. Academic acceptance and any reassessment remain with the supervisor."
)

page("14 References and source locations")
refs = [
    (
        "1",
        "Fasolato S, Blasuttigh N, Galuppini G, Raimondo DM. CALB L148N58A dataset, Mendeley Data v2, 23 January 2025. DOI 10.17632/ycx459r5c3.2. Dataset licence CC BY 4.0.",
        "https://data.mendeley.com/datasets/ycx459r5c3/2",
    ),
    (
        "2",
        "Fasolato S et al. A dataset for large prismatic lithium-ion battery cells. Data in Brief 58 (2025) 111301. Protocol context and source instrument descriptions.",
        "https://pmc.ncbi.nlm.nih.gov/articles/PMC11795635/",
    ),
    (
        "3",
        "Determination of the Distribution of Relaxation Times by Means of Pulse Evaluation for Offline and Online Diagnosis of Lithium-Ion Batteries. Batteries 7 (2021) 36.",
        "https://doi.org/10.3390/batteries7020036",
    ),
    (
        "4",
        "Ciucci F and Chen C. Analysis of Electrochemical Impedance Spectroscopy Data Using the Distribution of Relaxation Times. Electrochimica Acta (2015).",
        "https://doi.org/10.1016/j.electacta.2015.03.123",
    ),
    (
        "5",
        "SciPy documentation. scipy.optimize.lsq_linear. The tested implementation version is recorded in requirements.txt and summary.json.",
        "https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.lsq_linear.html",
    ),
    (
        "6",
        "impedance.py documentation. Lin-KK validation; based on Schonleber et al., Electrochimica Acta 131 (2014) 20-27. Tested package 1.7.1.",
        "https://impedancepy.readthedocs.io/en/latest/validation.html",
    ),
    (
        "7",
        "Public shared project result: cross-dataset/data/cambridge_validation_results.json, preserved in the research repository.",
        "https://github.com/Nayeemfaisal/LLM-Wiki-Site/blob/main/cross-dataset/data/cambridge_validation_results.json",
    ),
]
for n, t, u in refs:
    p(f'<b>[{n}]</b> {escape(t)}<br/><link href="{u}">{escape(u)}</link>', "small")
head("Local source map")
p(
    "calb-reproduction/run.py and requirements.txt identify the executable method. results/pair_metadata.json identifies the selected source rows and state limits. reference/drt_curves.csv provides the numerical reference. demo-api-hpc/worker.py and app.py contain the corrected import behaviour. The reviewed supervisor PDF is retained privately; it is not embedded in the public source package.",
    "small",
)

weeks = json.loads((ROOT / "data/weekly_work_packages.json").read_text())
for start, end in [(0, 12), (12, 24)]:
    page(f"Appendix weekly work allocation {start+1} to {end}")
    if start == 0:
        p(
            "The ranges below preserve the earlier author-confirmed work-package allocation. They are not verified dates of completion or a certified record of working hours. The new corrective implementation is explicitly dated 30 November and is not backdated into this schedule. This table does not replace an official internship certificate.",
            "small",
        )
    table(
        ["Week and allocation", "Work package", "Evidence status"],
        [
            (f"W{x['number']:02d}\n{x['range']}", x["workload"]["title"], x["evidence"])
            for x in weeks[start:end]
        ],
        [111, 278, 127],
    )
    p(
        "Original allocation and source links are retained in the public weekly record. New technical outputs are linked separately from historical shared project evidence.",
        "small",
    )

page("Supervisor review of the corrected submission")
p(
    "<b>Author</b> Nayeem Faisal<br/><b>Programme</b> International Information Systems<br/><b>Institution</b> Technische Hochschule Augsburg<br/><b>Internship period</b> 16 June to 30 November 2026<br/><b>Revision date</b> 30 November 2026"
)
head("For review by")
p("Prof. Dr. Fiorentino Valerio Conte")
p(
    "This signature area is blank. It does not imply that the revision has been accepted or that a previous assessment has changed."
)
head("Review comments or required corrections")
for _ in range(4):
    p("________________________________________________________________________")
story.append(Spacer(1, 26))
p("Place and date  __________________________________________________________")
story.append(Spacer(1, 36))
p("Supervisor signature  _____________________________________________________")
p("Prof. Dr. Fiorentino Valerio Conte", "small")
story.append(Spacer(1, 30))
p("Student signature and date  _________________________________________________")
p("Nayeem Faisal", "small")


# Required two-part structure: concise internship report, detailed project documentation,
# then a usage/data annex. The reviewed grade/annotation PDF is never embedded.
segments = []
block = []
for item in story:
    if isinstance(item, PageBreak):
        segments.append(block)
        block = []
    else:
        block.append(item)
segments.append(block)
assert len(segments) == 18


def retitle(items, title):
    return [Paragraph(title, styles["h1"])] + items[1:]


segments[0] = retitle(segments[0], "Part A Internship report")
# Build the short internship narrative in the required sequence.
story = []
page("A2 Expected outcome at the end of the internship")
p(
    "The expected outcome is a usable handover for a successor: given a documented TS/EIS measurement pair from one CALB cell, the successor should be able to inspect why it was selected, generate a DRT from each input, compare the curves and determine what the comparison does and does not support."
)
table(
    ["Acceptance item", "Delivered evidence", "Current status"],
    [
        (
            "Locate and understand data",
            "Original public workbook, source ID, SHA-256, worksheet rows, canonical CSVs and units",
            "Supplied",
        ),
        (
            "Associate a measurement pair",
            "Same-cell/session/cycle selection plus SOC, timestamp, temperature and protocol record",
            "Association supplied; physical equivalence unverified",
        ),
        (
            "Run both DRT calculations",
            "Pinned Python environment, source code, fixed settings, reference CSV and plots",
            "Runs and reference check passes",
        ),
        (
            "Repeat another pair",
            "Record 1 command using a different cycle in the same workbook",
            "Automated run completed",
        ),
        (
            "Recover from an import error",
            "Wrong-schema 80-row regression case; explicit missing-column message and sample file",
            "Corrected and tested",
        ),
        (
            "Use the handover independently",
            "Trial form for a successor unfamiliar with the project",
            "Human trial remains to be performed",
        ),
    ],
    [132, 256, 128],
)
p(
    "These criteria distinguish a completed software calculation from a validated physical comparison. The existing measurements do not establish identical temperature and exact SOC. The report therefore does not claim that the entire scientific objective has been achieved."
)
head("Location of the detailed outcome")
p(
    "Part B provides the project goals, motivation, method choice, implementation, results, conclusion and references. Annex C gives the data directory and formats, installation, two examples, commands, outputs, export and troubleshooting. The signature area follows the annex."
)

page("A3 Work performed methods and result summary")
table(
    ["Task performed", "Method used", "Evidence or short result"],
    [
        (
            "Organise source information",
            "Identify file entries, cell IDs, protocols, units and provenance",
            "264 CALB manifest file entries; not 264 cells",
        ),
        (
            "Implement local processing",
            "Local HTTP job interface invokes a Python summary worker",
            "Six-row time series reproduces current, voltage and temperature statistics",
        ),
        (
            "Screen EIS file structure",
            "Check columns, finite values, positive frequencies and duplicates",
            "Valid fixture accepted; invalid cases rejected",
        ),
        (
            "Complete the corrective DRT handover",
            "Extract a same-session pair; fit regularised nonnegative frequency and finite-pulse models",
            "40 EIS points and 599 relaxation samples produce two inspectable DRT curves",
        ),
        (
            "Evaluate the output",
            "Reconstruct both measurements; inspect residuals, Lin-KK and regularisation sensitivity",
            "EIS RMSE 28.086 microohm; TS RMSE 0.343865 mV",
        ),
        (
            "Compare curves",
            "Use a common log-tau axis and integrate stated bands",
            "TS/EIS resistance ratio 1.507 at about 2-5 s and 1.052 at about 5-15.91 s",
        ),
        (
            "Improve handover reliability",
            "Pin versions, include commands, reference output and regression cases",
            "Fresh-environment test and human-trial form are supplied separately",
        ),
    ],
    [132, 190, 194],
)
p(
    "The new corrective implementation is dated 30 November 2026. Earlier shared CALB and cross-dataset results are retained with their original status and attribution. AI assistance in this revision is disclosed in Part B. No private research acquisition is presented as the author's own measurement campaign."
)
p(
    "The detailed numerical results, assumptions and limitations belong in the project documentation below. This section is only the internship summary."
)

page("A4 Problems solutions and final handover")
table(
    ["Problem encountered", "Action taken", "Remaining limit"],
    [
        (
            "Original package stopped before the central DRT task",
            "Added original workbook, extraction and association code, both inversions, reference curve and commands",
            "New method is not the exact historical Section 11 implementation",
        ),
        (
            "Same nominal temperature was insufficient",
            "Reported measured cell temperatures and a declared 1 C comparison criterion",
            "Mean measured difference is 2.194 C; physical-state gate fails",
        ),
        (
            "Timing and SOC could be overinterpreted",
            "Recorded single EIS timestamp semantics, logging gap and protocol-derived SOC",
            "Exact SOC and per-frequency acquisition times remain unknown",
        ),
        (
            "80 incompatible rows were called processed",
            "Worker and API now reject missing measurement fields and point to sample_battery.csv",
            "New sources still need a defined schema",
        ),
        (
            "A low residual could be mistaken for scientific success",
            "Separated repeatability, reconstruction, consistency screening and physical-state validation",
            "One pair cannot establish generalisation or DRT uniqueness",
        ),
        (
            "Successor could need undisclosed code",
            "Supplied direct dependencies, method sources, two examples, export formats and troubleshooting",
            "Independent human trial remains unperformed",
        ),
    ],
    [139, 228, 149],
)
head("Outcome")
p(
    "The corrected handover now executes from the supplied inputs to both DRT curves and a comparison. It also reports why the selected measurements cannot be declared identical physical states. This is the defensible current result. Acceptance and any reassessment remain with the supervisor."
)
p(
    "Use the corrected handover ZIP and the report as the current submission. The older 24 November source archive remains historical evidence. Public access is for inspecting the work, not proof that the revision has been approved."
)
main_extra = story[:]

# The detailed project report follows the requested goals/motivation/approach/
# implementation/results/conclusion/references sequence.
segments[1] = retitle(segments[1], "Part B Project documentation")
segments[1].insert(
    1,
    Paragraph(
        "Project goal: produce independently runnable TS-derived and EIS-derived DRT curves for a traceable same-cell pair. Motivation: a file match or convincing figure alone is insufficient if the next researcher cannot recreate the analysis. The selected approach makes source choice, numerical assumptions, errors and scientific limits inspectable.",
        styles["body"],
    ),
)
segments[1][1] = Paragraph(
    "<b>B1 Project goals.</b> Supply independently runnable TS-derived and EIS-derived DRT curves for a traceable same-cell pair, with source inputs, numerical settings, reconstruction checks and interpretable differences.",
    styles["body"],
)
segments[1][2] = Paragraph(
    "<b>B2 Motivation behind the project.</b> A matching filename or convincing figure is insufficient if the next researcher cannot recreate the analysis. The practical problem is to carry measurements from two domains into a common relaxation-time representation while exposing source choice, assumptions and physical-state limits.",
    styles["body"],
)
segments[4] = retitle(segments[4], "B3 Selected approach and alternatives")
segments[4].insert(
    1,
    Paragraph(
        "A transparent regularised RC representation was selected because it exposes the kernels and settings for both domains and supports reproducible residual checks. A raw FFT would require additional window and excitation assumptions. A fixed small equivalent circuit would require choosing its topology. Machine learning would need labelled paired training data and independent validation. None of these alternatives removes the need to justify cell state.",
        styles["body"],
    ),
)
segments[2] = retitle(segments[2], "B4 Implementation source data and pair selection")
segments[3] = retitle(segments[3], "B4 Implementation state matching and challenges")
segments[9] = retitle(segments[9], "B4 Implementation import correction and API")
segments[10] = retitle(segments[10], "B4 Contribution ownership and AI assistance")
segments[6] = retitle(segments[6], "B5 Results on a common time constant axis")
segments[7] = retitle(segments[7], "B5 Reconstruction and Kramers Kronig checks")
segments[8] = retitle(segments[8], "B5 Results sensitivity and repeatability")
segments[13] = retitle(segments[13], "B6 Conclusion lessons and next steps")
segments[13].insert(
    1,
    Paragraph(
        "Key lessons: cell identity and nominal chamber temperature do not establish equal physical state; a parsed CSV can still be unusable for its intended task; a small residual does not establish a unique DRT; and a usable handover needs inputs, executable commands, numerical references and a documented failure path. These conclusions follow from the measured temperature mismatch, inverse-problem sensitivity and corrected import regression case.",
        styles["body"],
    ),
)
segments[14] = retitle(segments[14], "B7 References and bibliography")
segments[5] = retitle(segments[5], "Annex C1 Installation and runnable examples")
segments[11] = retitle(
    segments[11], "Annex C4 Literature and ancillary feature definitions"
)
segments[12] = retitle(segments[12], "Annex C5 Review issues and correction locations")
# Extra usage annex covers input, export and troubleshooting explicitly.
story = []
page("Annex C2 Data structure formats and usage")
p(
    "The calb-reproduction directory contains data/ for original inputs, reference/ for the frozen numerical curve, results/ for the first measured example, results-record-1/ for the second example, tests/ for checks and documents/ for this report. run.py implements processing. requirements.txt gives exact versions. The package also contains demo-api-hpc/ for the separate local summary service."
)
table(
    ["Input or output", "Format and processing"],
    [
        (
            "Original acquisition",
            "data/L148N58A_59294_EIS_T25.xlsx; source workbook retained without filtering or resampling",
        ),
        (
            "Time-series example",
            "results/ts_window.csv; columns include time_since_rest_start_s, current_a, voltage_v, temperature_c, original timestamp, step, cycle and source row",
        ),
        (
            "EIS example",
            "results/eis_spectrum.csv; frequency_hz, z_real_ohm, z_imag_ohm",
        ),
        (
            "Pair description",
            "results/pair_metadata.json; source hashes, selected windows, pulse parameters, cell state evidence and uncertainty",
        ),
        (
            "DRT outputs",
            "results/drt_curves.csv; tau_s and both gamma columns in ohm per unit natural-log tau",
        ),
        (
            "Reference",
            "reference/drt_curves.csv; repeatability output of this implementation, not external truth",
        ),
    ],
    [146, 370],
)
head("Provide the matching CSV files to the processor")
p(
    "The workbook route extracts these CSVs automatically. To process the supplied CSV examples directly, pass the TS, EIS and matching metadata together. A different CSV must not be silently associated with the original metadata hash."
)
code(
    "python run.py --record 0 --ts-csv results/ts_window.csv \\\n  --eis-csv results/eis_spectrum.csv \\\n  --metadata results/pair_metadata.json \\\n  --out runs/csv_example --verify-reference"
)
p(
    "These backslashes are shell line continuations on macOS/Linux. On Windows, enter the command on one line. A reference pass should match the workbook route. For a second measurement pair, use --record 1 with a separate output folder as shown in Annex C1."
)

page("Annex C3 Interpret export and troubleshoot")
head("Read and export the result")
p(
    "First read summary.json and pair_metadata.json: the completed_with_state_warning status means the calculation ran while the physical-state comparison remains limited. Inspect drt_comparison.png in the common interval and drt_full_grid.png for the untruncated grid. Read reconstruction_residuals.png before interpreting any peak. Compare resistance integrated over specified tau bands; do not equate correlation with identical amplitude."
)
p(
    "CSV and JSON files are written automatically to the --out directory. Open drt_curves.csv in Python, MATLAB, R or a spreadsheet for further analysis, preserving column units and metadata. The PNG/PDF figures can be inserted into a report. The separate local summary worker can be tested with python worker.py sample_battery.csv result.json; its result JSON is already an export. It does not compute a DRT."
)
table(
    ["Problem or message", "Action"],
    [
        (
            "Missing measurement columns",
            "Use demo-api-hpc/sample_battery.csv for the summary worker. It needs current_a, voltage_v and temperature_c, not RUL or EIS columns.",
        ),
        (
            "Missing module",
            "Activate the documented environment and install the requirements.txt belonging to that tool.",
        ),
        (
            "Workbook SHA-256 differs",
            "Restore the supplied original workbook. A new workbook needs a reviewed source and schema mapping; do not bypass the source check.",
        ),
        (
            "CSV does not match metadata hash",
            "Use the TS/EIS/metadata set produced by the same extraction. Do not mix record 0 and record 1 files.",
        ),
        (
            "Record 1 reference check requested",
            "The supplied reference is record 0 only. Run record 1 in its own output folder without --verify-reference.",
        ),
        (
            "Solver does not converge",
            "Check finite values, ordering, source/configuration and pinned versions. Preserve the error instead of reporting a completed result.",
        ),
        (
            "Temperature or state warning",
            "The computation may be repeatable while physical comparability is not. Inspect measured temperatures and history; collect a better-controlled pair rather than hiding the warning.",
        ),
        (
            "Expected curve differs",
            "Check versions and settings against reference metadata, retain the numerical difference and investigate. Do not overwrite the reference just to obtain a pass.",
        ),
    ],
    [148, 368],
)
usage_extra = story[:]
# Cross-references use part/annex names, not old section numbering.
for items in segments:
    for i, item in enumerate(items):
        if isinstance(item, Paragraph):
            text = (
                item.text.replace("Sections 1 and 4", "B1 and B3")
                .replace("Sections 2-8", "B3-B5 and Annex C1")
                .replace(
                    "Section 3 and pair_metadata.json", "B4 and pair_metadata.json"
                )
                .replace("Section 1 distinguishes", "B1 distinguishes")
                .replace("Section 1 gives", "B1 gives")
                .replace("Section 2 identifies", "B4 identifies")
                .replace("Sections 1 and 9", "B1 and B4")
                .replace("Sections 4-7", "B3-B5")
                .replace("Sections 3, 7 and 8", "B4-B5")
                .replace("Section 7 spells", "B5 spells")
                .replace("Section 11 defines", "Annex C4 defines")
                .replace("Section 11 summarises", "Annex C4 summarises")
                .replace("Section 14", "B7")
                .replace("Section 10 separates", "B4 separates")
            )
            if text != item.text:
                items[i] = Paragraph(text, item.style)
combined = segments[0] + [PageBreak()] + main_extra
for index in [1, 4, 2, 3, 9, 10, 6, 7, 8, 13, 14, 5]:
    combined += [PageBreak()] + segments[index]
combined += [PageBreak()] + usage_extra
for index in [11, 12, 15, 16, 17]:
    combined += [PageBreak()] + segments[index]
story = combined


def frame(c, d):
    c.setFont("Helvetica", 8)
    c.drawString(
        48,
        24,
        "Nayeem Faisal | TH Augsburg internship | Corrective revision 30 November 2026",
    )
    c.drawRightString(564, 24, str(d.page))


path = OUT / "THA_Internship_Report_Corrected_2026-11-30.pdf"
SimpleDocTemplate(
    str(path),
    pagesize=(612, 792),
    leftMargin=48,
    rightMargin=48,
    topMargin=43,
    bottomMargin=43,
    title="Corrected internship report on paired TS and EIS DRT comparison",
    author="Nayeem Faisal",
).build(story, onFirstPage=frame, onLaterPages=frame)
print(path)
