# E11 — Overall horizon results

**Status:** ACCEPTED AND FROZEN for downstream use · **Audit:** PASS (13 assertions, 0 failed) · **Outputs:** 40 files

Analysis-only stage: **no model is fitted, refitted, tuned, reselected or re-evaluated**, and TEST predictions are read from the frozen E10 artefacts.

## 1. Purpose

Build the complete-player-level result at each of the four horizons - the primary H1 evidence - using the frozen three-route metric split so that no probability is ever ranked across position-specific models.

## 2. Exact inputs

- `03_raw_E10/e10_final_models/predictions/<DATASET>_<ALGO>_test_pred.csv` — all 64 frozen test prediction files
- `01_execution_checkpoint_E00_E07/e04_split/SPLIT_MANIFEST.csv` — for the TEST id set and class totals
- Fields used: `wyscout_id`, `position`, `y_true`, `y_pred`, `p_Regular`, `p_Elite`, `p_Superstar`

## 3. Procedure actually executed

**Step 0 — the cross-position guard, run first.** A synthetic refusal test confirms that a probability vector spanning two position models is rejected before any research output is computed. The log records the refusal message. Every route-13.2.2 and route-13.2.3 computation in this stage passes through `single_position_scores`, which raises `CrossPositionViolation` on multi-position input — so the prohibition is mechanical, not advisory.

**Why this matters methodologically.** Each position has its own model with its own calibration and its own class prevalence. Concatenating their probabilities would rank players against a scale that differs by subgroup, so the resulting AUC or AP would partly measure between-position prevalence differences rather than discrimination. Hard labels carry no such scale, which is why route 13.2.1 may pool them.

**Step 1 — pool and assert.** For each of the 16 (horizon x algorithm) combinations the four position parts were concatenated and sorted ascending by signed-integer `wyscout_id`, then `ASSERT 10-A` (ids unique), `10-B` (id set equals the manifest TEST set), `10-C` (row count equals the unique TEST player count) and `10-D` (class totals equal the manifest TEST totals) were evaluated. **64 assertions, 0 failures.** Each horizon pooled to exactly 421 players with class totals 332 Regular / 74 Elite / 15 Superstar.

**Step 2 — route 13.2.1, pooled hard labels.** `precision_recall_fscore_support` with `labels=[0,1,2]`, `zero_division=0`, per class and macro; accuracy descriptive only; a 3x3 confusion matrix per cell.

**Step 3 — routes 13.2.2 and 13.2.3, within position only.** For every (horizon, algorithm, class, position): `n_pos`, `n_neg`, pair weight `w = n_pos*n_neg`, `AUC`, `AP` and prevalence. Then `AUC_strat(c)` as the pair-count-weighted mean over positions with `w > 0`, and `AP_strat(c)` as the positives-weighted mean with `baseline_strat(c)` computed over **the same** positions, plus the optional descriptive `lift_strat`. Macro values are the **unweighted** mean over the three classes — independently verified to equal the mean of the three class values to within 1e-12 in all 16 cells.

## 4. Audit and gate results

| # | Assertion | Verdict | Detail |
|---:|---|---|---|
| 1 | cross-position probability guard refuses a pooled vector (synthetic test) | **PASS** | cross_position_guard_test.log |
| 2 | ASSERT 10-A..10-D pass for all 16 (horizon x algorithm) combinations | **PASS** | 64 assertions, 0 failed |
| 3 | 16 pooled prediction files written, one per (horizon, algorithm) | **PASS** | 16 |
| 4 | pooled hard-label metrics: 16 cells x (3 metrics x 3 classes + 3 macro + accuracy) = 208 rows | **PASS** | 208 |
| 5 | every pooled confusion matrix totals 421 players | **PASS** | 16 matrices |
| 6 | position-stratified AUC: 16 cells x 3 classes x 4 positions = 192 rows | **PASS** | 192 |
| 7 | position-stratified AP: 16 cells x 3 classes x 4 positions = 192 rows | **PASS** | 192 |
| 8 | every AP row carries its mandatory baseline_strat | **PASS** | all 192 rows |
| 9 | every metric column carries its route label | **PASS** | routes 13.2.1 / 13.2.2 / 13.2.3 only |
| 10 | per-position components published: n_pos, n_neg, w, AUC, prevalence, AP | **PASS** | complete |
| 11 | undefined-metric accounting present (empty is written, never omitted) | **PASS** | 0 undefined position-class components |
| 12 | no route-13.2.2/13.2.3 value was computed from a pooled vector | **PASS** | every call passed through single_position_scores, which refuses multi-position input |
| 13 | Table D2 holds 16 rows, one per (horizon, algorithm), every column route-labelled | **PASS** | 16 |

## 5. Output inventory

40 files, each with its SHA-256 recorded in `audit/E11_OUTPUT_INVENTORY.csv`.

| Path | Bytes |
|---|---:|
| `assert_10A_10D.csv` | 6310 |
| `cross_position_guard_test.log` | 443 |
| `overall_confusion_matrices/RS1_2_LOGREG.csv` | 104 |
| `overall_confusion_matrices/RS1_2_MLP.csv` | 103 |
| `overall_confusion_matrices/RS1_2_RF.csv` | 103 |
| `overall_confusion_matrices/RS1_2_XGB.csv` | 102 |
| `overall_confusion_matrices/RS1_3_LOGREG.csv` | 104 |
| `overall_confusion_matrices/RS1_3_MLP.csv` | 103 |
| `overall_confusion_matrices/RS1_3_RF.csv` | 103 |
| `overall_confusion_matrices/RS1_3_XGB.csv` | 103 |
| `overall_confusion_matrices/RS1_5_LOGREG.csv` | 105 |
| `overall_confusion_matrices/RS1_5_MLP.csv` | 103 |
| `overall_confusion_matrices/RS1_5_RF.csv` | 102 |
| `overall_confusion_matrices/RS1_5_XGB.csv` | 103 |
| `overall_confusion_matrices/RS1_LOGREG.csv` | 104 |
| `overall_confusion_matrices/RS1_MLP.csv` | 103 |
| `overall_confusion_matrices/RS1_RF.csv` | 102 |
| `overall_confusion_matrices/RS1_XGB.csv` | 102 |
| `overall_horizon_metrics_macro.csv` | 5564 |
| `pooled_hardlabel_metrics.csv` | 10154 |
| `pooled_predictions/RS1_2_LOGREG.csv` | 25576 |
| `pooled_predictions/RS1_2_MLP.csv` | 26589 |
| `pooled_predictions/RS1_2_RF.csv` | 25129 |
| `pooled_predictions/RS1_2_XGB.csv` | 26235 |
| `pooled_predictions/RS1_3_LOGREG.csv` | 25450 |
| `pooled_predictions/RS1_3_MLP.csv` | 26556 |
| `pooled_predictions/RS1_3_RF.csv` | 24918 |
| `pooled_predictions/RS1_3_XGB.csv` | 26357 |
| `pooled_predictions/RS1_5_LOGREG.csv` | 25864 |
| `pooled_predictions/RS1_5_MLP.csv` | 26078 |
| `pooled_predictions/RS1_5_RF.csv` | 24761 |
| `pooled_predictions/RS1_5_XGB.csv` | 26437 |
| `pooled_predictions/RS1_LOGREG.csv` | 25470 |
| `pooled_predictions/RS1_MLP.csv` | 25984 |
| `pooled_predictions/RS1_RF.csv` | 24972 |
| `pooled_predictions/RS1_XGB.csv` | 26222 |
| `position_stratified_ap.csv` | 21716 |
| `position_stratified_auc.csv` | 14047 |
| `tables/TABLE_D2_overall_horizon_performance.csv` | 2355 |
| `undefined_metric_overall_e11.csv` | 47 |

## 6. Numerical findings

**Position-stratified macro ROC AUC and macro AP rise across the horizon sequence.** Best algorithm per horizon:

| Horizon | best macro ROC AUC | best macro AP | AP no-skill baseline |
|---|---|---|---|
| RS1 | MLP 0.7362 | MLP 0.4727 | 0.3373 |
| RS1_2 | RF 0.7507 | RF 0.4981 | 0.3374 |
| RS1_3 | RF 0.8161 | XGB 0.5536 | 0.3391 |
| RS1_5 | RF 0.8869 | RF 0.6760 | 0.3394 |

Mean position-stratified macro ROC AUC over the four algorithms: RS1 0.7285, RS1_2 0.7413, RS1_3 0.8053, RS1_5 0.8535.

Every macro AP is reported beside its mandatory positives-weighted no-skill baseline (~0.337-0.339), so an AP of 0.48 at RS1 and 0.68 at RS1_5 are both read against the prevalence floor rather than against zero.

**These are observations only. The H1 verdict is produced at E13 under the frozen PLAN 16.3 rule, not here.**

## 7. Anomalies and undefined cases

- **No undefined metric anywhere.** Every (position, class) component had `n_pos >= 1` and `n_neg >= 1`, so no AUC or AP was NaN. `undefined_metric_overall_e11.csv` is written as an empty register rather than omitted.
- The AP no-skill baseline is non-trivial (~0.337) because it is the positives-weighted mean prevalence, not 1/3.

## 8. Deviations from the frozen plan

- **None.** One output file beyond the documented list was produced: `undefined_metric_overall_e11.csv`, the step's own undefined-metric register, written even when empty so the accounting is explicit. Classified **A/B** — additional provenance, no methodological effect. The `tables/` and `audit/` subdirectories organise the documented outputs; filenames are exactly as frozen.

## 9. Acceptance

**E11 is ACCEPTED and frozen for downstream use.** E12 may read `overall_horizon_metrics_macro.csv`, `position_stratified_auc.csv` and `position_stratified_ap.csv`; E13 may read the overall-horizon outputs. No model may be refitted on anything seen here (PLAN 13.5).

