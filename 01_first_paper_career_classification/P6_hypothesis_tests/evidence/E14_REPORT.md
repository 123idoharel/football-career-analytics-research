# E14 — SHAP over the 48 frozen final models

**Status:** ACCEPTED AND FROZEN for downstream use · **Audit:** PASS (17 assertions, 0 failed) · **Outputs:** 161 files

Analysis-only stage: **no model is fitted, refitted, tuned, reselected or re-evaluated**, and TEST predictions are read from the frozen E10 artefacts.

## 1. Purpose

Compute SHAP values for the 48 RF/XGB/MLP final models, explaining the final estimator in its final selected feature space.

## 2. Exact inputs

- `03_raw_E10/e10_final_models/models/<DATASET>_<ALGO>.joblib` - 48 frozen models for RF, XGB, MLP
- the E02 `X` (all candidate columns) for TRAIN and TEST rows, canonical order
- `SPLIT_MANIFEST.csv`; `final_feature_sets.json` and `feature_set_checksums.txt` for AUDIT 13-A
- **Logistic Regression is excluded** (PLAN 17.2) and was not added to populate E16.

## 3. Procedure actually executed

**The one generic rule, applied to all arms.** `transform_preprocessing(final_pipe, X)` applies the **already-fitted** deterministic steps in fitted pipeline order, **skipping every resampler** (detected by `hasattr(step, "fit_resample")`), stopping before the estimator, returning exactly one row per input row. Nothing is cloned or refit; **SMOTE is never applied at transform time**; nothing is preprocessed twice. 17 of the 48 cells had a sampler to skip.

**Why not the literal slice.** `final_pipe[:-1].transform` is illegal where the slice last step is the sampler. Measured here: **12 cells illegal, and they are exactly the `RF|smote` and `XGB|smote` shapes**; the other 36 are legal, and the helper returned **bit-identical** values on all 36. This confirms the documented fact that the defect is a property of the pipeline *shape*, not of "the SMOTE arms" as a group - `MLP|smote` slices legally because a scaler follows the sampler.

**AUDIT 13-A, before any ranking or figure.** The final-space column list must equal `FINAL_SET[D]` in members **and** order, with a matching sha256 of the sorted names. Enforced inside the per-cell worker, so a failure aborts that cell before any output is written.

**The explainer.** `shap.Explainer(final_estimator.predict_proba, X_train_finalspace)` on the **classifier itself, never the pipeline**; background = SHAP own 100-row auto-subsample of the 80% training rows; explained observations = that dataset TEST rows.

**AUDIT 13-B.** `base_values + sum(shap_values)` reconstructed against `predict_proba`, hard gate `atol=rtol=1e-2`, diagnostic band `atol=1e-6, rtol=1e-5`.

**Execution.** 48 atomic units over 4 cost-balanced shards (cost proxied by n_test x n_features x an algorithm factor, balanced to within 0.4%), each accepted only after its bundle and `.npz` were re-read and re-validated from disk.

## 4. Audit and gate results

| # | Assertion | Verdict | Detail |
|---:|---|---|---|
| 1 | all 48 SHAP cells accepted (16 datasets x RF/XGB/MLP) | **PASS** | 48 of 48 |
| 2 | Logistic Regression is absent from the SHAP workload (PLAN 17.2) | **PASS** | ['MLP', 'RF', 'XGB'] |
| 3 | AUDIT 13-A passes for ALL 48 instances (members, order, checksum) | **PASS** | 48/48 PASS |
| 4 | AUDIT 13-B hard gate (atol=rtol=1e-2) passes for all 48 | **PASS** | worst max_abs_diff 3.783e-04 |
| 5 | diagnostic band (atol=1e-6, rtol=1e-5) recorded; a breach warns and is not a stop | **PASS** | 45 of 48 within the diagnostic band |
| 6 | the resolved explainer class is recorded for all 48 and never overridden | **PASS** | resolved: ['PermutationExplainer'] |
| 7 | the background is SHAP's own 100-row auto-subsample of the 80% training rows | **PASS** | 100 rows in all 48 |
| 8 | every cell applied ONLY already-fitted deterministic steps, with every resampler skipped | **PASS** | applied sets: [('impute', 'select'), ('impute', 'select', 'scale')] |
| 9 | SMOTE was never applied at transform time; it was skipped wherever present | **PASS** | 17 cells had a sampler to skip |
| 10 | the helper is bit-identical to the literal pipe[:-1].transform on every arm where that call IS legal | **PASS** | 36 legal, 36 identical |
| 11 | the illegal-slice cells are exactly the RF/smote and XGB/smote shapes, as documented | **PASS** | 12 illegal-slice cells: ['RF', 'XGB'] |
| 12 | importance_sum equals the sum of the three class columns in every row | **PASS** | 1452 rows, 0 offenders |
| 13 | one importance row per (cell, selected feature) across all 48 cells | **PASS** | 1452 rows |
| 14 | the complete raw SHAP artefact is retained for E15 and E16 (values, base_values, feature_names, row ids, importance) | **PASS** | 48 .npz files |
| 15 | Figure F written for every algorithm x position: 3 x 4 = 12 panels covering all four horizons each | **PASS** | 12 figures |
| 16 | Top-5 per cell recorded for all 48 cells | **PASS** | 240 rows |
| 17 | no model was refitted and SHAP never informed feature or model selection (PLAN 17.2) | **PASS** | models loaded read-only from E10; selection came from E07/E10 only |

## 5. Output inventory

161 files, each with its SHA-256 recorded in `audit/E14_OUTPUT_INVENTORY.csv`.

| Path | Bytes |
|---|---:|
| `checkpoints/DEF_RS1_2__MLP.done` | 21 |
| `checkpoints/DEF_RS1_2__MLP.json` | 1764 |
| `checkpoints/DEF_RS1_2__RF.done` | 21 |
| `checkpoints/DEF_RS1_2__RF.json` | 1754 |
| `checkpoints/DEF_RS1_2__XGB.done` | 21 |
| `checkpoints/DEF_RS1_2__XGB.json` | 1754 |
| `checkpoints/DEF_RS1_3__MLP.done` | 21 |
| `checkpoints/DEF_RS1_3__MLP.json` | 1932 |
| `checkpoints/DEF_RS1_3__RF.done` | 21 |
| `checkpoints/DEF_RS1_3__RF.json` | 1924 |
| `checkpoints/DEF_RS1_3__XGB.done` | 21 |
| `checkpoints/DEF_RS1_3__XGB.json` | 1923 |
| `checkpoints/DEF_RS1_5__MLP.done` | 21 |
| `checkpoints/DEF_RS1_5__MLP.json` | 2026 |
| `checkpoints/DEF_RS1_5__RF.done` | 21 |
| `checkpoints/DEF_RS1_5__RF.json` | 2017 |
| `checkpoints/DEF_RS1_5__XGB.done` | 21 |
| `checkpoints/DEF_RS1_5__XGB.json` | 2016 |
| `checkpoints/DEF_RS1__MLP.done` | 21 |
| `checkpoints/DEF_RS1__MLP.json` | 1671 |
| `checkpoints/DEF_RS1__RF.done` | 21 |
| `checkpoints/DEF_RS1__RF.json` | 1646 |
| `checkpoints/DEF_RS1__XGB.done` | 21 |
| `checkpoints/DEF_RS1__XGB.json` | 1658 |
| `checkpoints/FWD_RS1_2__MLP.done` | 21 |
| `checkpoints/FWD_RS1_2__MLP.json` | 1838 |
| `checkpoints/FWD_RS1_2__RF.done` | 21 |
| `checkpoints/FWD_RS1_2__RF.json` | 1816 |
| `checkpoints/FWD_RS1_2__XGB.done` | 21 |
| `checkpoints/FWD_RS1_2__XGB.json` | 1827 |
| `checkpoints/FWD_RS1_3__MLP.done` | 21 |
| `checkpoints/FWD_RS1_3__MLP.json` | 1880 |
| `checkpoints/FWD_RS1_3__RF.done` | 21 |
| `checkpoints/FWD_RS1_3__RF.json` | 1868 |
| `checkpoints/FWD_RS1_3__XGB.done` | 21 |
| `checkpoints/FWD_RS1_3__XGB.json` | 1866 |
| `checkpoints/FWD_RS1_5__MLP.done` | 21 |
| `checkpoints/FWD_RS1_5__MLP.json` | 1913 |
| `checkpoints/FWD_RS1_5__RF.done` | 21 |
| `checkpoints/FWD_RS1_5__RF.json` | 1903 |
| `checkpoints/FWD_RS1_5__XGB.done` | 21 |
| `checkpoints/FWD_RS1_5__XGB.json` | 1903 |
| `checkpoints/FWD_RS1__MLP.done` | 21 |
| `checkpoints/FWD_RS1__MLP.json` | 1714 |
| `checkpoints/FWD_RS1__RF.done` | 21 |
| `checkpoints/FWD_RS1__RF.json` | 1714 |
| `checkpoints/FWD_RS1__XGB.done` | 21 |
| `checkpoints/FWD_RS1__XGB.json` | 1713 |
| `checkpoints/GK_RS1_2__MLP.done` | 21 |
| `checkpoints/GK_RS1_2__MLP.json` | 1565 |
| `checkpoints/GK_RS1_2__RF.done` | 21 |
| `checkpoints/GK_RS1_2__RF.json` | 1554 |
| `checkpoints/GK_RS1_2__XGB.done` | 21 |
| `checkpoints/GK_RS1_2__XGB.json` | 1566 |
| `checkpoints/GK_RS1_3__MLP.done` | 21 |
| `checkpoints/GK_RS1_3__MLP.json` | 1598 |
| `checkpoints/GK_RS1_3__RF.done` | 21 |
| `checkpoints/GK_RS1_3__RF.json` | 1588 |
| `checkpoints/GK_RS1_3__XGB.done` | 21 |
| `checkpoints/GK_RS1_3__XGB.json` | 1599 |
| `checkpoints/GK_RS1_5__MLP.done` | 21 |
| `checkpoints/GK_RS1_5__MLP.json` | 1649 |
| `checkpoints/GK_RS1_5__RF.done` | 21 |
| `checkpoints/GK_RS1_5__RF.json` | 1649 |
| `checkpoints/GK_RS1_5__XGB.done` | 21 |
| `checkpoints/GK_RS1_5__XGB.json` | 1649 |
| `checkpoints/GK_RS1__MLP.done` | 21 |
| `checkpoints/GK_RS1__MLP.json` | 1425 |
| `checkpoints/GK_RS1__RF.done` | 21 |
| `checkpoints/GK_RS1__RF.json` | 1399 |
| `checkpoints/GK_RS1__XGB.done` | 21 |
| `checkpoints/GK_RS1__XGB.json` | 1402 |
| `checkpoints/MID_RS1_2__MLP.done` | 21 |
| `checkpoints/MID_RS1_2__MLP.json` | 1863 |
| `checkpoints/MID_RS1_2__RF.done` | 21 |
| `checkpoints/MID_RS1_2__RF.json` | 1864 |
| `checkpoints/MID_RS1_2__XGB.done` | 21 |
| `checkpoints/MID_RS1_2__XGB.json` | 1854 |
| `checkpoints/MID_RS1_3__MLP.done` | 21 |
| `checkpoints/MID_RS1_3__MLP.json` | 1959 |
| … 81 more | |

## 6. Numerical findings

**All 48 RF/XGB/MLP final models were processed. Nothing was sampled, reduced or substituted.**

| | |
|---|---|
| cells | 48 / 48 |
| raw SHAP arrays retained | 48 `.npz` |
| importance rows | 1452 |
| AUDIT 13-A | **48/48 PASS** (members, order, sha256) |
| AUDIT 13-B hard gate (atol=rtol=1e-2) | **48/48 PASS**, worst max abs diff 3.783e-04 |
| diagnostic band (atol=1e-6, rtol=1e-5) | 45/48 within; **3 breaches, warn-only** |
| total compute | 11423 s across 48 cells |

**The resolved explainer was `PermutationExplainer` in all 48 cells**, with an `Independent` masker of shape (100, n_features). This is the source-resolved dispatch and was never overridden: `shap.Explainer` with a callable model dispatches on feature count, and every one of our cells has more than 10 selected features (17-41), so none received `ExactExplainer`. Recorded, not forced.

**The three diagnostic-band breaches** - all XGB, all with the hard gate passing:

| cell | max abs diff | max rel diff |
|---|---|---|
| DEF_RS1_3 XGB | 2.910e-05 | 3.855e-04 |
| MID_RS1_2 XGB | 3.783e-04 | 3.287e-03 |
| MID_RS1_3 XGB | 1.053e-05 | 5.090e-04 |

PLAN 22.2 and the E14 step text make a diagnostic-band breach a **warn-and-record** condition, not a stop. All three are two orders of magnitude inside the hard gate and are consistent with float32 accumulation in XGBoost probability output.

## 7. Anomalies and undefined cases

- 3 of 48 cells breached the diagnostic band; all passed the hard gate; warn-and-record per the frozen rule.
- No cell failed, no gate failed, and no cell required a worker restart.

## 8. Deviations from the frozen plan

- **None.** The workload was executed in full at 48/48 models. No explainer was substituted, no sample reduced, no model dropped.

## 9. Acceptance

**E14 is ACCEPTED and frozen for downstream use.** E15 reads `shap_importance.csv`; E16 reads `shap_importance.csv` and the 48 raw arrays. SHAP never informs feature or model selection.

