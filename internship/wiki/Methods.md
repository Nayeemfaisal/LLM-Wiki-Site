# Methods and reproduction

## Task and process

The research task connects battery time-domain records with impedance-oriented analysis: inventory datasets and identifiers, normalise protocols and units, expose processing through a local API/worker contract, validate EIS structure, screen scientific consistency, and evaluate transfer using fixed dataset boundaries.

The local FastAPI prototype stores jobs and invokes a Python worker. Its scheduler replacement point is documented; verified remote HPC execution is not claimed. The EIS intake requires finite numeric frequency/real/imaginary columns, positive frequencies and no duplicate frequencies. This is a structural check, separate from Kramers–Kronig consistency.

CALB records are organised by cell, temperature and protocol. Cross-dataset features and impedance targets are audited before evaluation. The frozen Cambridge test keeps all Cambridge cells outside training. KNN uses training-only preparation and a global-mean blend, with a fixed baseline and improvement threshold. Details and immutable references are in the report.

## Reproduce the supplied software checks

From `internship/submission`, run:

```sh
python3 verify_package.py
python3 reproduction/run_checks.py
```

These standard-library checks exercise a valid synthetic EIS fixture, duplicate frequency, nonfinite impedance, missing real-impedance column and the six-row worker CSV. They test software behaviour; they do not rerun the historic scientific experiments. The recorded reproduction in the reviewed report is dated 24 November 2026.

For the browser prototype, run `npm ci && npm test && npm run build` in `internship/csv-prototype`, then `python3 -m http.server 8091`. Full historical datasets, private servers and the original model-training environment are outside the reviewed public source snapshot.
