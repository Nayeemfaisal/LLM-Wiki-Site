# Archived synthetic battery-cycle data

**3,093 rows · Synthetic cycle-level features · Not a time series or an EIS spectrum**

[Download the full CSV](processed_synthetic_battery_data.csv) · [Run it in the browser](../test-bench/) · [Generation notebook](RUL_Estimation_and_data_generation.ipynb) · [Provenance and SHA-256](PROVENANCE.json)

This is the existing processed synthetic CSV from the author’s local thesis research archive, included as related prototype/testing material in the internship grading package. It was not generated again for this publication. The original leading index column is preserved; the review tool ignores it.

The notebook uses SDV GaussianCopulaSynthesizer, fits to real cycle data, requests an initial synthetic population, then sorts/filters the generated data. Its original code is preserved; execution outputs and metadata were cleared. The available processed file contains **3,093 rows**, irrespective of the larger initial sampling request in the notebook. It is not a newly validated battery experiment.

To inspect the notebook, open it in Jupyter. A faithful generation rerun requires the original approved real input CSV (`Final Database.csv` in the notebook), compatible dependencies and the original execution context; an identical synthetic draw is not guaranteed. Original dependency names are in `requirements-original.txt`. The real-data source documented by the archive is [Battery Remaining Useful Life (RUL), Ignacio Viñuales, Kaggle](https://www.kaggle.com/datasets/ignaciovinuales/battery-remaining-useful-life-rul). Retain original dataset attribution and applicable terms.

For browser inference, use the nine numeric features listed in the model artifact: cycle index, discharge timing, voltage-decrement timing, maximum discharge voltage, minimum charge voltage, time at 4.15 V, constant-current time, charging time and total time. `RUL` is an optional supplied comparison label. Synthetic `RUL` is generated data, not measured experimental ground truth. This dataset is separate from the Cambridge pulse-to-EIS validation.

## Reproducible quality audit (29 November)

[Audit JSON](QUALITY_AUDIT.json): **637 rows contain a negative `Time at 4.15V (s)` value**. The original file is preserved so this limitation is visible. A derived [2,456-row nonnegative-duration subset](synthetic_cycles_nonnegative_times.csv) excludes rows with any negative duration feature. This mechanical filter is new review preparation, not a historical achievement or a complete physical validation. It does not establish cell identity, independent devices or scientifically valid synthetic targets.

Reproduce the audit: `python3 internship/synthetic-data/audit_synthetic.py` from the repository root.
