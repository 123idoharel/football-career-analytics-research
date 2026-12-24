# P5 — final models

**Purpose.** Fit the final models on the full development partition using the hyperparameters
selected in P4, and produce the 64 fitted model objects (4 positions x 4 history depths x
4 algorithm families) that the SHAP and hypothesis-testing work in P6 consumes.

**Implementation.** [`implementation/`](implementation/) — `e10_run.py` drives the fit,
`e10_worker.py` fits one unit, `e10_gate.py` enforces the entry conditions, `e10_collect.py`
and `e10_reconcile.py` assemble the results, `e10_verify.py` re-checks them, `e10_test.py`
holds the unit tests.

**Outputs.** [`outputs/`](outputs/) — the 64 fitted models as `.joblib`, with per-model
`final_hyperparameters` records and the fit metadata under `checkpoints/`.

**Inputs** ← [`../P4_outer_cv/outputs/`](../P4_outer_cv/outputs/) (selected hyperparameters)
and [`../P3_split_folds_machinery/outputs/`](../P3_split_folds_machinery/outputs/) (the
modelling data and fold plan)
**Outputs** → [`../P6_hypothesis_tests/`](../P6_hypothesis_tests/)

**Documentation.** This stage carries no README of its own; its purpose, entry conditions and
verification are documented in [`evidence/`](evidence/) and in the methodology chapters under
[`../P9_paper/`](../P9_paper/).
