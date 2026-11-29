# Results, interpretation and limits

| Evidence | Documented result | Interpretation |
|---|---|---|
| CALB manifest | 264 records, 11 cells, 8 protocols at 10/25/40 °C | Structured inventory, not 264 independent battery experiments |
| KK screening | 20,961 / 21,366 spectra pass the recorded 0.08 residual limit | Advisory consistency screen; dataset-specific failures matter |
| Frozen Cambridge evaluation | 20,594 rows, 88 cells; RMSE 1.13903 baseline → 1.12003 model | About 1.67% improvement, below the predeclared 5% margin: partial support |
| Cambridge R² | Negative for baseline and model | Generalisation remains weak; improvement is not proof of deployment readiness |
| Bounded software demo | 120 training / 30 scoring rows; RMSE 0.009209 → 0.007977 | Small separate demonstration, not the frozen test result |
| Current synthetic EIS checks | Valid input accepted; duplicate/nonfinite/missing-column cases rejected | Structural software checks, not experimental scientific validation |

The external qualification study also records non-support and blocked datasets; these are part of the result. Joint EIS/time-domain DRT fitting, stronger uncertainty analysis, independent device-level RUL validation and verified remote execution remain future work or unverified capabilities. No first-student employment claim, passed grade or completed required-hours certification is asserted.

The CSV/RUL prototype has separate thesis origins and a model generated on 21 November. Its internal random-row holdout and sample predictions do not replace the internship’s frozen cross-dataset test. [Read prototype limitations](../csv-prototype/README.md).
