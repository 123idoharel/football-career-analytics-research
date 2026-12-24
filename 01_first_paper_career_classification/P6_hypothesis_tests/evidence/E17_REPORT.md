# E17 — Friedman / Holm / Nemenyi

**Status:** ACCEPTED AND FROZEN for downstream use · **Audit:** PASS (14 assertions, 0 failed) · **Outputs:** 36 files

Analysis-only stage: **no model is fitted, refitted, tuned, reselected or re-evaluated**, and TEST predictions are read from the frozen E10 artefacts.

## 1. Purpose

The statistical comparison of the four algorithms on the shared E08 outer folds. TEST is never used.

## 2. Exact inputs

- `02_raw_E08_E09/e08_outer_cv/outer_fold_metrics.csv` — the per-fold **macro** values of `f1` and `roc_auc` only
- `01_execution_checkpoint_E00_E07/e05_folds/cv_plan.csv` — K per dataset
- **No TEST artefact is read by this step.**

## 3. Procedure actually executed

**Two independent families**, Macro F1 and Macro ROC AUC, each corrected separately. No third primary family was introduced.

**Block construction.** For each (family, dataset) a `K_D × 4` matrix whose rows are that dataset's persisted outer validation folds ascending by `fold_index`, and whose columns are LOGREG, RF, XGB, MLP in the frozen order. Because one fold assignment is shared by all four algorithms (E05), each row is a genuinely paired block. Every matrix actually used is persisted under `friedman_input/`.

**The frozen NaN rule.** Any row containing a NaN in any of the four columns is dropped and counted; a dataset that cannot reach 3 usable rows is reported as *not computable* with its reason rather than silently omitted. **0 rows were dropped and all 32 datasets were computable.**

**Holm, implemented explicitly.** Within each family, over that family's computable datasets: sort ascending by `(p, dataset_order_index)` so the order is total; `raw_i = min((m−i+1)·p_(i), 1)`; then enforce monotonicity by a running maximum. Written out in full so no library-specific variant can change the numbers. Both raw and adjusted p-values are reported.

**Nemenyi only under the trigger.** Run where and only where the Holm-adjusted omnibus p < 0.05, at α = 0.10, via `scikit_posthocs.posthoc_nemenyi_friedman`, with a critical-difference diagram computed from the mean ranks over that dataset's shared folds.

## 4. Audit and gate results

| # | Assertion | Verdict | Detail |
|---:|---|---|---|
| 1 | inputs are E08 outer-fold metrics and the E05 cv_plan - NOT the test set | **PASS** | 12768 metric rows, 16 datasets |
| 2 | no TEST artefact is read by this step | **PASS** | outer_fold_metrics.csv and cv_plan.csv only |
| 3 | only the per-fold macro values of f1 and roc_auc are used | **PASS** | 1216 (dataset, algorithm, fold, metric) values |
| 4 | both metric families analysed for all 16 datasets: 2 x 16 = 32 rows | **PASS** | 32 |
| 5 | the blocks are the persisted outer validation folds; the SAME fold rows are used for all four algorithms in every matrix | **PASS** | one matrix per (metric, dataset); rows are folds, columns are the four algorithms in frozen order |
| 6 | block counts equal the E05 cv_plan K minus dropped rows | **PASS** | GK K=8, others K=10; dropped total 0 |
| 7 | BOTH raw and Holm-adjusted p-values are reported for every computable dataset | **PASS** | 32 computable |
| 8 | the two metric families are corrected SEPARATELY | **PASS** | Holm applied within each family over that family computable datasets only |
| 9 | every dropped row and every non-computable dataset is recorded with its reason | **PASS** | 0 non-computable |
| 10 | no additional primary family of tests was introduced | **PASS** | exactly two families: Macro F1 and Macro ROC AUC |
| 11 | Nemenyi was run ONLY where the Holm-adjusted omnibus p < 0.05 | **PASS** | 1 significant -> 1 Nemenyi matrices |
| 12 | a critical-difference diagram accompanies every Nemenyi matrix | **PASS** | 1 CD figures |
| 13 | nothing was fitted at this step | **PASS** | recorded fold metrics only |
| 14 | Table I holds both families x 16 datasets with raw and adjusted p | **PASS** | 32 |

## 5. Output inventory

36 files, each with its SHA-256 recorded in `audit/E17_OUTPUT_INVENTORY.csv`.

| Path | Bytes |
|---|---:|
| `figures/I_critical_difference_roc_auc_FWD_RS1_3.png` | 17453 |
| `friedman_input/f1_DEF_RS1.csv` | 822 |
| `friedman_input/f1_DEF_RS1_2.csv` | 823 |
| `friedman_input/f1_DEF_RS1_3.csv` | 817 |
| `friedman_input/f1_DEF_RS1_5.csv` | 812 |
| `friedman_input/f1_FWD_RS1.csv` | 798 |
| `friedman_input/f1_FWD_RS1_2.csv` | 789 |
| `friedman_input/f1_FWD_RS1_3.csv` | 801 |
| `friedman_input/f1_FWD_RS1_5.csv` | 808 |
| `friedman_input/f1_GK_RS1.csv` | 633 |
| `friedman_input/f1_GK_RS1_2.csv` | 670 |
| `friedman_input/f1_GK_RS1_3.csv` | 658 |
| `friedman_input/f1_GK_RS1_5.csv` | 654 |
| `friedman_input/f1_MID_RS1.csv` | 822 |
| `friedman_input/f1_MID_RS1_2.csv` | 829 |
| `friedman_input/f1_MID_RS1_3.csv` | 807 |
| `friedman_input/f1_MID_RS1_5.csv` | 815 |
| `friedman_input/roc_auc_DEF_RS1.csv` | 804 |
| `friedman_input/roc_auc_DEF_RS1_2.csv` | 799 |
| `friedman_input/roc_auc_DEF_RS1_3.csv` | 801 |
| `friedman_input/roc_auc_DEF_RS1_5.csv` | 802 |
| `friedman_input/roc_auc_FWD_RS1.csv` | 800 |
| `friedman_input/roc_auc_FWD_RS1_2.csv` | 802 |
| `friedman_input/roc_auc_FWD_RS1_3.csv` | 804 |
| `friedman_input/roc_auc_FWD_RS1_5.csv` | 804 |
| `friedman_input/roc_auc_GK_RS1.csv` | 654 |
| `friedman_input/roc_auc_GK_RS1_2.csv` | 627 |
| `friedman_input/roc_auc_GK_RS1_3.csv` | 650 |
| `friedman_input/roc_auc_GK_RS1_5.csv` | 635 |
| `friedman_input/roc_auc_MID_RS1.csv` | 804 |
| `friedman_input/roc_auc_MID_RS1_2.csv` | 803 |
| `friedman_input/roc_auc_MID_RS1_3.csv` | 804 |
| `friedman_input/roc_auc_MID_RS1_5.csv` | 803 |
| `friedman_results.csv` | 2548 |
| `nemenyi_matrices/roc_auc_FWD_RS1_3.csv` | 302 |
| `tables/TABLE_I_statistical_comparison.csv` | 2760 |

## 6. Numerical findings

**Both metric families were analysed for all 16 datasets, and all 32 omnibus tests were computable.** No block was dropped: `n_rows_dropped` is 0 everywhere, so every dataset used its full complement of shared outer folds (K=8 for the four GK datasets, K=10 for the other twelve).

| Family | computable | significant after Holm (α=0.05) | Nemenyi run |
|---|---:|---:|---:|
| Macro F1 | 16 of 16 | 0 of 16 | 0 |
| Macro ROC AUC | 16 of 16 | 1 of 16 | 1 |

**Only one of the 32 omnibus tests survives Holm correction**: roc_auc on FWD_RS1_3 (p_raw=0.0006552, p_holm=0.01048)

**This is a finding, not a failure.** PLAN §22.2 states explicitly that no significant difference anywhere is a valid research result. With 16 omnibus tests per family, uncorrected testing would have been expected to produce roughly one false positive per family — which is precisely why the frozen plan requires the Holm step-down and the publication of **both** raw and adjusted p-values. The honest reading is that, on the shared outer folds, the four algorithms are largely statistically indistinguishable within datasets even where their point estimates differ.

Nemenyi was therefore run exactly once, under its frozen trigger condition, with α = 0.10 and an accompanying critical-difference diagram.

## 7. Anomalies and undefined cases

- No undefined fold metric entered any block: 0 rows dropped across all 32 matrices.
- No dataset was non-computable.

## 8. Deviations from the frozen plan

- **None.** All outputs are exactly as the frozen step specifies: the per-matrix inputs, `friedman_results.csv`, the Nemenyi matrices, Table I and the CD figures.

## 9. Acceptance

**E17 is ACCEPTED and frozen for downstream use.** E18 collects Table I, the CD figures, the block matrices and the Nemenyi output. E17 contributes `CV_AGGREGATE` rows to `results_long.csv` with `class = macro` and `metric_route = 13.1`.

