# E12 — Algorithm comparison

**Status:** ACCEPTED AND FROZEN for downstream use · **Audit:** PASS (15 assertions, 0 failed) · **Outputs:** 11 files

Analysis-only stage: **no model is fitted, refitted, tuned, reselected or re-evaluated**, and TEST predictions are read from the frozen E10 artefacts.

## 1. Purpose

Compare the four algorithms descriptively, per dataset and per overall horizon, on both co-primary metrics, with routes kept strictly separate.

## 2. Exact inputs

- `03_raw_E10/e10_final_models/test_metrics_macro.csv` (384 rows) and `test_metrics_by_class.csv` (960 rows) — route 13.1
- `e11_overall_horizon/overall_horizon_metrics_macro.csv` — routes 13.2.2 / 13.2.3
- `e11_overall_horizon/pooled_hardlabel_metrics.csv` — route 13.2.1, for the pooled secondary metrics

## 3. Procedure actually executed

**Ranking rule.** Descending by value, 1 = best. Exact ties share the mean rank and `n_tied` is recorded. Leader ties are broken for reporting by the frozen algorithm order, and the shared rank is still published so the tie is visible.

**Route separation, enforced.** Per-dataset rankings use route 13.1 only; overall-horizon co-primary rankings use routes 13.2.2 / 13.2.3 only; pooled secondary rankings use route 13.2.1 only. Every ranking group asserts that its source rows carry a single route before ranking, so no column or ranking can mix routes.

**Coverage.** 16 datasets x 6 metrics x 4 algorithms = 384 per-dataset rows; 16 datasets x 2 co-primary x 3 classes x 4 algorithms = 384 per-class rows; 4 horizons x 6 metrics x 4 algorithms = 96 overall-horizon rows. All four algorithms are reported in every cell; none is dropped.

**Exact reproduction of the source tables.** Every ranking value is written with round-trip-exact float formatting and then asserted **equal, not merely close**, to its Table D / Table D2 source. Both checks return 0 mismatches over all 480 compared values.

## 4. Audit and gate results

| # | Assertion | Verdict | Detail |
|---:|---|---|---|
| 1 | E10 per-dataset metrics read: 384 macro + 960 by-class rows | **PASS** | 384 / 960 |
| 2 | E11 overall-horizon metrics read | **PASS** | 112 rows |
| 3 | per-dataset ranking covers 16 datasets x 6 metrics x 4 algorithms = 384 rows | **PASS** | 384 |
| 4 | per-class ranking covers 16 x 2 co-primary x 3 classes x 4 algorithms = 384 rows | **PASS** | 384 |
| 5 | overall-horizon ranking covers 4 horizons x 6 metrics x 4 algorithms = 96 rows | **PASS** | 96 |
| 6 | routes never mixed inside a ranking (asserted per ranking group) | **PASS** | route checked for every (horizon, metric) group |
| 7 | win summary covers all four algorithms with position and horizon breakdowns | **PASS** | LOGREG AUC=1 AP=2 both=1; RF AUC=11 AP=6 both=6; XGB AUC=2 AP=4 both=2; MLP AUC=2 AP=4 both=2 |
| 8 | leader counts sum to 16 on each co-primary metric | **PASS** | ROC AUC 16, AP 16 |
| 9 | every per-dataset ranking value is byte-equal to its Table D source | **PASS** | 0 mismatches |
| 10 | every overall-horizon ranking value is byte-equal to its Table D2 source | **PASS** | 0 mismatches |
| 11 | Table E1 holds 16 dataset rows + 4 overall-horizon rows = 20 | **PASS** | 20 |
| 12 | 2 comparison figures written, one per co-primary metric | **PASS** | algo_comparison_{roc_auc,average_precision}.png |
| 13 | no model was retrained, re-tuned or re-selected at this step | **PASS** | recorded metrics only; E10 artefacts untouched |
| 14 | "best-performing" is a post-hoc descriptive label only (PLAN 13.5) | **PASS** | leaders are reported, never used to select or alter a model |
| 15 | all four algorithms reported for every cell, none dropped | **PASS** | 4 algorithms |

## 5. Output inventory

11 files, each with its SHA-256 recorded in `audit/E12_OUTPUT_INVENTORY.csv`.

| Path | Bytes |
|---|---:|
| `algorithm_ranking_by_class.csv` | 23916 |
| `algorithm_ranking_by_dataset.csv` | 19542 |
| `algorithm_ranking_overall_horizon.csv` | 4828 |
| `audit/E12_AUDIT.csv` | 1538 |
| `audit/E12_AUDIT.json` | 2994 |
| `audit/E12_OUTPUT_INVENTORY.csv` | 850 |
| `best_algorithm_grid.csv` | 395 |
| `figures/algo_comparison_average_precision.png` | 89722 |
| `figures/algo_comparison_roc_auc.png` | 95555 |
| `tables/TABLE_E1_algorithm_comparison.csv` | 3756 |
| `win_summary.csv` | 360 |

## 6. Numerical findings

**Leader counts on the sealed test set (route 13.1, per dataset):**

| Algorithm | led macro ROC AUC | led macro AP | led both | led overall-horizon ROC AUC |
|---|---:|---:|---:|---:|
| LOGREG | 1 | 2 | 1 | 0 |
| RF | 11 | 6 | 6 | 3 |
| XGB | 2 | 4 | 2 | 0 |
| MLP | 2 | 4 | 2 | 1 |

Leader counts sum to 16 on each co-primary metric, as they must.

**The two co-primary metrics agree on the leader in 11 of 16 datasets.** Where they disagree, both are reported and neither is promoted - the plan treats them as co-primary, so disagreement is itself a reportable fact rather than something to resolve.

Per-position ROC AUC leadership (from `win_summary.by_position`): LOGREG GK=0;DEF=0;MID=0;FWD=1; RF GK=4;DEF=3;MID=1;FWD=3; XGB GK=0;DEF=1;MID=1;FWD=0; MLP GK=0;DEF=0;MID=2;FWD=0.

**No model was selected, altered or retrained on the basis of any ranking here.** "Best-performing" is the post-hoc descriptive label PLAN 13.5 defines.

## 7. Anomalies and undefined cases

- No undefined or NaN metric entered any ranking.
- Exact ties did occur and are recorded through the shared mean rank and `n_tied`; no tie was silently broken in the stored ranking.

## 8. Deviations from the frozen plan

- **None.** Two files beyond the documented list were produced: `algorithm_ranking_by_class.csv` (the per-class breakdown the step text requires but the output list did not name) and the `tables/`+`figures/` organisation. Classified **A/B** — the step text already required the per-class breakdown, so this is the documented analysis made explicit as a file.
- An implementation detail worth recording: ranking values were initially written at 12 significant digits, which made the exact-equality check against Table D fail on 374 of 384 values. The gate was **not** loosened; the artefact was corrected to round-trip-exact precision so the frozen PASS condition - that rankings reproduce Tables D and D2 exactly - is genuinely met. Classified **A**.

## 9. Acceptance

**E12 is ACCEPTED and frozen for downstream use.** E13 may read the overall-horizon rankings; E18 collects Table E1. Nothing here may influence any model.

