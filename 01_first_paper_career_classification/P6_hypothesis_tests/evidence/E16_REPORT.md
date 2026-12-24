# E16 — Misclassification analysis

**Status:** ACCEPTED AND FROZEN for downstream use · **Audit:** PASS (15 assertions, 0 failed) · **Outputs:** 384 files

Analysis-only stage: **no model is fitted, refitted, tuned, reselected or re-evaluated**, and TEST predictions are read from the frozen E10 artefacts.

## 1. Purpose

Export and describe the extreme errors for all four algorithms. Strictly post-hoc and descriptive.

## 2. Exact inputs

- `03_raw_E10/e10_final_models/predictions/*_test_pred.csv` - all 64 cells, **including LOGREG**
- `final_feature_sets.json`; the E02 `X` and `keys` (for the player name)
- `e14_shap/shap_importance.csv` and the 48 raw `shap_values/*.npz`

## 3. Procedure actually executed

**All 64 cells examined.** For each test row, membership in the three frozen shapes was evaluated independently and every matching row was emitted once per shape it matched, labelled with that shape. Shape C overlaps A by construction and the overlap is deliberately retained.

**Per case the full record is preserved:** `wyscout_id`, player name, position, horizon, algorithm, true and predicted class, all three probabilities, the player value for **every** feature in that dataset final selected set, and `shap_drivers`.

**`shap_drivers`** for RF/XGB/MLP is the top 3 features by **absolute SHAP for the true class**, rendered `feature(signed_shap)` in descending absolute order. For LOGREG it is the literal string `SHAP = N/A`.

**Ordering** is the frozen one: dataset, algorithm, shape A-B-C, then ascending signed-integer `wyscout_id`. Percentages use the realized test size of that dataset as the denominator.

**One readable case file per case** (380 files), each carrying its shape definition, the full feature table and a "descriptive only" reading section.

## 4. Audit and gate results

| # | Assertion | Verdict | Detail |
|---:|---|---|---|
| 1 | SHAP arrays available for all 48 RF/XGB/MLP cells | **PASS** | 48 cells |
| 2 | all 64 (dataset, algorithm) cells examined, including LOGREG | **PASS** | 64 |
| 3 | error rates recorded for every (cell, shape): 64 x 3 = 192 rows | **PASS** | 192 |
| 4 | percentages use the REALIZED test size of that dataset as the denominator | **PASS** | n_test ranges 27..163 |
| 5 | every shape-A case also appears as shape C - the overlap is kept, never de-duplicated | **PASS** | A=38 B=174 C=168; A is a subset of C: True |
| 6 | every row carries its shape label | **PASS** | 380 case rows |
| 7 | shap_drivers is EXACTLY the literal "SHAP = N/A" for every LOGREG row | **PASS** | 137 LOGREG case rows |
| 8 | shap_drivers is non-empty for every RF/XGB/MLP row | **PASS** | 243 RF/XGB/MLP case rows |
| 9 | Logistic Regression was NOT added to the SHAP experiment to fill this column | **PASS** | LOGREG carries probabilities and feature values but no attribution, and the absence is recorded explicitly |
| 10 | every case carries the player value for EVERY feature in that dataset final set | **PASS** | checked on all 380 rows |
| 11 | one readable case file per case | **PASS** | 380 case files |
| 12 | every interpretation carries a "descriptive only" marker | **PASS** | the Reading section of every case file |
| 13 | Figure H2 written with counts as a percentage of the realized test set | **PASS** | H2_error_counts.png |
| 14 | no model was refitted, altered, re-tuned or re-evaluated | **PASS** | stored E10 predictions and stored E14 SHAP values only |
| 15 | error cases never feed back into feature selection, model selection or reporting choices | **PASS** | this stage writes only descriptive artefacts |

## 5. Output inventory

384 files, each with its SHA-256 recorded in `audit/E16_OUTPUT_INVENTORY.csv`.

| Path | Bytes |
|---|---:|
| `error_case_files/-105042_MID_RS1_2_XGB_B.md` | 2348 |
| `error_case_files/-105042_MID_RS1_LOGREG_B.md` | 1612 |
| `error_case_files/-105042_MID_RS1_MLP_B.md` | 1687 |
| `error_case_files/-119381_DEF_RS1_LOGREG_B.md` | 1735 |
| `error_case_files/-52062_FWD_RS1_LOGREG_B.md` | 1831 |
| `error_case_files/-52062_FWD_RS1_MLP_B.md` | 1914 |
| `error_case_files/-61091_MID_RS1_2_LOGREG_B.md` | 2246 |
| `error_case_files/-61091_MID_RS1_2_MLP_B.md` | 2338 |
| `error_case_files/-61091_MID_RS1_3_LOGREG_B.md` | 2394 |
| `error_case_files/102647_MID_RS1_2_MLP_C.md` | 2326 |
| `error_case_files/102647_MID_RS1_2_XGB_A.md` | 2333 |
| `error_case_files/102647_MID_RS1_2_XGB_C.md` | 2356 |
| `error_case_files/102647_MID_RS1_3_LOGREG_C.md` | 2408 |
| `error_case_files/102647_MID_RS1_3_MLP_C.md` | 2480 |
| `error_case_files/102647_MID_RS1_3_RF_A.md` | 2483 |
| `error_case_files/102647_MID_RS1_3_RF_C.md` | 2506 |
| `error_case_files/102647_MID_RS1_3_XGB_C.md` | 2515 |
| `error_case_files/102647_MID_RS1_5_MLP_C.md` | 2487 |
| `error_case_files/102647_MID_RS1_5_RF_C.md` | 2528 |
| `error_case_files/102647_MID_RS1_5_XGB_C.md` | 2505 |
| `error_case_files/102647_MID_RS1_LOGREG_C.md` | 1638 |
| `error_case_files/102647_MID_RS1_MLP_C.md` | 1718 |
| `error_case_files/102647_MID_RS1_RF_A.md` | 1689 |
| `error_case_files/102647_MID_RS1_RF_C.md` | 1712 |
| `error_case_files/102647_MID_RS1_XGB_C.md` | 1714 |
| `error_case_files/102697_FWD_RS1_2_RF_C.md` | 2259 |
| `error_case_files/102697_FWD_RS1_2_XGB_C.md` | 2261 |
| `error_case_files/102697_FWD_RS1_3_MLP_C.md` | 2354 |
| `error_case_files/102859_DEF_RS1_LOGREG_B.md` | 1750 |
| `error_case_files/102859_DEF_RS1_XGB_B.md` | 1836 |
| `error_case_files/115167_DEF_RS1_3_LOGREG_B.md` | 2324 |
| `error_case_files/115167_DEF_RS1_3_MLP_B.md` | 2407 |
| `error_case_files/115167_DEF_RS1_5_LOGREG_B.md` | 2457 |
| `error_case_files/115167_DEF_RS1_5_MLP_B.md` | 2529 |
| `error_case_files/119_FWD_RS1_2_MLP_C.md` | 2243 |
| `error_case_files/119_FWD_RS1_2_RF_C.md` | 2251 |
| `error_case_files/119_FWD_RS1_2_XGB_C.md` | 2237 |
| `error_case_files/119_FWD_RS1_3_MLP_C.md` | 2334 |
| `error_case_files/134454_MID_RS1_LOGREG_B.md` | 1784 |
| `error_case_files/138653_FWD_RS1_2_MLP_C.md` | 2317 |
| `error_case_files/138653_FWD_RS1_2_RF_C.md` | 2309 |
| `error_case_files/138653_FWD_RS1_2_XGB_C.md` | 2287 |
| `error_case_files/138653_FWD_RS1_3_MLP_C.md` | 2356 |
| `error_case_files/138653_FWD_RS1_MLP_C.md` | 1950 |
| `error_case_files/138653_FWD_RS1_RF_C.md` | 1932 |
| `error_case_files/138653_FWD_RS1_XGB_C.md` | 1940 |
| `error_case_files/141340_MID_RS1_3_LOGREG_B.md` | 2392 |
| `error_case_files/141340_MID_RS1_5_LOGREG_B.md` | 2405 |
| `error_case_files/141340_MID_RS1_5_MLP_B.md` | 2487 |
| `error_case_files/141970_FWD_RS1_2_LOGREG_B.md` | 2178 |
| `error_case_files/141970_FWD_RS1_2_MLP_B.md` | 2268 |
| `error_case_files/141970_FWD_RS1_3_LOGREG_B.md` | 2252 |
| `error_case_files/154068_MID_RS1_3_LOGREG_B.md` | 2388 |
| `error_case_files/154068_MID_RS1_5_LOGREG_B.md` | 2406 |
| `error_case_files/154068_MID_RS1_5_MLP_B.md` | 2493 |
| `error_case_files/154068_MID_RS1_LOGREG_B.md` | 1616 |
| `error_case_files/155095_DEF_RS1_2_LOGREG_B.md` | 2049 |
| `error_case_files/155095_DEF_RS1_2_MLP_B.md` | 2121 |
| `error_case_files/155095_DEF_RS1_3_LOGREG_B.md` | 2317 |
| `error_case_files/155095_DEF_RS1_LOGREG_B.md` | 1759 |
| `error_case_files/155095_DEF_RS1_MLP_B.md` | 1846 |
| `error_case_files/155095_DEF_RS1_XGB_B.md` | 1837 |
| `error_case_files/155101_MID_RS1_2_RF_B.md` | 2329 |
| `error_case_files/155101_MID_RS1_3_LOGREG_B.md` | 2390 |
| `error_case_files/155101_MID_RS1_XGB_B.md` | 1709 |
| `error_case_files/161784_DEF_RS1_2_LOGREG_C.md` | 2056 |
| `error_case_files/161784_DEF_RS1_2_MLP_A.md` | 2152 |
| `error_case_files/161784_DEF_RS1_2_MLP_C.md` | 2175 |
| `error_case_files/161784_DEF_RS1_2_RF_C.md` | 2154 |
| `error_case_files/161784_DEF_RS1_2_XGB_A.md` | 2124 |
| `error_case_files/161784_DEF_RS1_2_XGB_C.md` | 2147 |
| `error_case_files/161784_DEF_RS1_3_MLP_A.md` | 2399 |
| `error_case_files/161784_DEF_RS1_3_MLP_C.md` | 2422 |
| `error_case_files/161784_DEF_RS1_3_RF_C.md` | 2426 |
| `error_case_files/161784_DEF_RS1_3_XGB_C.md` | 2424 |
| `error_case_files/161784_DEF_RS1_5_MLP_A.md` | 2527 |
| `error_case_files/161784_DEF_RS1_5_MLP_C.md` | 2550 |
| `error_case_files/161784_DEF_RS1_5_RF_A.md` | 2547 |
| `error_case_files/161784_DEF_RS1_5_RF_C.md` | 2570 |
| `error_case_files/161784_DEF_RS1_5_XGB_C.md` | 2569 |
| … 304 more | |

## 6. Numerical findings

**380 qualifying cases across all 64 (dataset x algorithm) cells, all four algorithms included.**

| Shape | definition | cases |
|---|---|---:|
| A | true Superstar -> predicted Regular | 38 |
| B | true Regular -> predicted Superstar | 174 |
| C | true Superstar -> predicted not Superstar (includes A) | 168 |

**Shape C overlaps shape A by construction and was never de-duplicated** - verified: every shape-A case also appears as a shape-C case. This mirrors the source study three export files.

Shape B (Regular predicted as Superstar) is the most common extreme error at 174 cases, against 38 for shape A. Error rates are expressed as a percentage of each dataset **realized** test size, which ranges 27-163 rows.

**SHAP driver contract:** 137 LOGREG case rows carry the literal `SHAP = N/A`; all 243 RF/XGB/MLP rows carry concrete top-3 signed attributions for the true class. Logistic Regression was **not** added to the SHAP experiment to fill this column - it remains the benchmark and stays outside the SHAP comparison, exactly as in the source paper, and its absence is recorded explicitly rather than left blank.

## 7. Anomalies and undefined cases

- None. Every case traces to an existing E10 prediction row.

## 8. Deviations from the frozen plan

- **None.**

## 9. Acceptance

**E16 is ACCEPTED and frozen for downstream use.** E18 collects Table H and Figure H2. Nothing found here may alter any model, feature set, threshold or reporting criterion.

