# Internship CSV-testing prototype

Included at the author’s request as a related application in the internship grading package. The original React prototype and trained model come from [the thesis repository](https://github.com/Nayeemfaisal/thesis-nayeem-faisal). See `PROVENANCE.json` for the immutable source commit and adaptations. This inclusion does not backdate the prototype or turn thesis results into internship experimental results.

[Open the public prototype](https://nayeemfaisal.github.io/LLM-Wiki-Site/internship/csv-prototype/) · [Sample CSV](data/battery-rul-sample.csv) · [Research wiki](../wiki/README.md)

## What it does

- Parses a selected CSV locally in the browser; profiles columns, completeness, duplicates and numeric trends.
- Recognises nine battery-cycle features and executes the bundled XGBoost trees for RUL estimation.
- Provides generic/telemetry inspection for other CSV schemas, and exports analysis or predictions.
- Includes the original component/CSS, portable static source, compact model, sample data and model-export script.

## Run and rebuild

The prebuilt app is committed. From this directory run `python3 -m http.server 8091` and open http://localhost:8091.

To rebuild: `npm ci && npm test && npm run build` (Node.js 22 or newer). No API key, server upload, database or model-training installation is required to run the supplied browser app.

Optional retraining requires numpy, pandas, scikit-learn and xgboost, plus the original approved training CSV: `python3 scripts/export_rul_web_prototype.py --source /path/to/real_battery_cycle_data.csv`. Its source SHA-256 is recorded in the model. Full training acquisitions and third-party datasets are not silently redistributed in this prototype folder.

## Scientific scope

The exported model records a random-row internal holdout; that is not independent battery/device-level validation. The final exported model was refitted on all clean source rows, so the bundled 80-row sample is a demonstration drawn from that source and cannot establish unseen performance. Historical thesis benchmarks in the UI are labelled reference values. The internship’s Cambridge experiment remains a different study.

The UI samples at most the first 100,000 rows. Its file-selection ceiling is not proof of reliable 512 GB ingestion. Derived health/risk labels are illustrative heuristics, not measured state of health or certified maintenance advice. No safety-certified battery-management use is claimed. Browser checks test software behaviour; they do not validate battery predictions.
