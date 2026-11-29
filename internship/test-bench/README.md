# Run the delivered work

[Open the public review tool](https://nayeemfaisal.github.io/LLM-Wiki-Site/internship/test-bench/)

| Select input type | Required columns | Supplied example | Expected output |
|---|---|---|---|
| Battery time series | `time_s,current_a,voltage_v,temperature_c` | `examples/synthetic_timeseries.csv` | 6 rows, mean current −0.75 A, mean voltage 3.666667 V |
| EIS spectrum | `frequency_hz,z_real_ohm,z_imag_ohm` | `examples/synthetic_eis.csv` | 5 valid rows, zero duplicate frequencies, structural readiness true |
| EIS negative test | Same three EIS columns | `examples/eis_duplicate_frequency.csv` | 6 rows, 1 duplicate frequency, structural readiness false |
| Cycle-level RUL | All nine features in the model JSON | `../synthetic-data/processed_synthetic_battery_data.csv` | 3,093 rows processed; prediction summary and comparison to synthetic target labels |
| Cycle-level RUL | Same nine features | `../csv-prototype/data/battery-rul-sample.csv` | 80 rows; file-level RMSE about 2.03 cycles; not independent validation |

Click a **Run** button, or download the CSV and upload it after selecting its input type. Processing stays in the browser. The review tool limits input to 25 MB / 100,000 rows. JSON output can be downloaded. The displayed plot may subsample points; statistics use all supplied rows within the limit.

Run `node internship/test-bench/test.mjs` from the repository root. It verifies valid/duplicate/nonfinite/missing-column EIS cases, time-series summary and blank rejection, synthetic-file row count, and real-source example model inference. The resulting `expected-results.json` records the current software outputs. These checks do not rerun the historical scientific experiments.

For local browser use run `python3 -m http.server 8091` from the repository root and open http://localhost:8091/internship/test-bench/.

The browser EIS check follows the original `demo-api-hpc/eis_intake.py` contract; it does not perform a Kramers–Kronig test or DRT inversion. RUL uses the existing thesis-origin exported model. Synthetic labels and in-source examples cannot establish independent predictive performance. The new test bench is dated 29 November, not backdated as a historical experiment.
