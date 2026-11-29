# Internship: achievements and direct evidence

**Nayeem Faisal · TH Augsburg · Public grading material**

[Run the examples](https://nayeemfaisal.github.io/LLM-Wiki-Site/internship/test-bench/) · [Download the synthetic CSV](../synthetic-data/processed_synthetic_battery_data.csv) · [Review kit ZIP](../downloads/THA_Professor_Review_Kit.zip) · [Full source archive](../downloads/Nayeem_Faisal_THA_Internship_Moodle_Submission.zip)

| Delivered artifact | Checkable output | Direct evidence |
|---|---|---|
| Local CSV processing worker | 6 rows; mean current −0.75 A; mean voltage 3.666667 V | [Code](../../demo-api-hpc/worker.py) · [Input](../test-bench/examples/synthetic_timeseries.csv) · [Recorded output](../test-bench/expected-results.json) |
| EIS structural screening | Valid 5-row spectrum accepted; duplicate frequency rejected | [Original checker](../../demo-api-hpc/eis_intake.py) · [Browser check](../test-bench/analysis.mjs) · [Valid CSV](../test-bench/examples/synthetic_eis.csv) · [Invalid CSV](../test-bench/examples/eis_duplicate_frequency.csv) |
| Reproducible API/worker handoff | Documented job submission, status and result routes; local subprocess runner | [API source](../../demo-api-hpc/app.py) · [Run instructions](../../demo-api-hpc/README.md) |
| Dataset organisation | CALB manifest: 264 records, 11 cells, 8 protocols | [Manifest CSV](../../calb/data/manifest.csv) · [Protocol table](../../calb/data/protocol_summary.csv) |
| Scientific evaluation record, with shared-project attribution | Cambridge: 20,594 rows / 88 cells; RMSE 1.13903 → 1.12003; 1.67% improvement, below 5% threshold | [Original result JSON](../../cross-dataset/data/cambridge_validation_results.json) · [KK summary](../../cross-dataset/data/kramer_kronig_validation_summary.json) |
| Related CSV/RUL application included in internship review | Runs 100 XGBoost trees on supplied cycle features | [Original/adapted source](../csv-prototype/README.md) · [Model](../csv-prototype/models/nayeem-rul-xgboost.json) · [One-click test](../test-bench/) |
| Synthetic data and generation source made reviewable | 3,093 archived rows; audit found 637 negative-duration rows; 2,456-row subset provided; notebook source preserved | [CSV](../synthetic-data/processed_synthetic_battery_data.csv) · [Notebook](../synthetic-data/RUL_Estimation_and_data_generation.ipynb) · [Provenance](../synthetic-data/PROVENANCE.json) |

## What to upload

- **Time series:** `time_s,current_a,voltage_v,temperature_c` → statistics and voltage trace.
- **EIS:** `frequency_hz,z_real_ohm,z_imag_ohm` → structural report and Nyquist view. This does not run KK or DRT.
- **RUL cycles:** all nine numeric model features → predictions. Optional `RUL` labels allow a file-level comparison. Synthetic labels are not measured ground truth.

## Boundaries

Current browser checks were added on 29 November to make existing work inspectable. The archived report is unchanged. Scientific evaluation records include team work; they do not establish sole authorship. The thesis-origin RUL prototype and synthetic archive remain clearly attributed. No new independent battery validation, remote HPC run or passed grade is claimed.

[Report](../submission/documents/THA_Final_Internship_Report.pdf) · [Presentation](../submission/documents/THA_Internship_Scientific_Presentation.pdf) · [24 work packages](Weekly-work.md) · [824-file evidence index](../submission/EVIDENCE_INDEX.csv)
