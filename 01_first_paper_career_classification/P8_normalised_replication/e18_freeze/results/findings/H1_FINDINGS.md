# H1 FINDINGS - NORMALIZED

**H1** (PLAN 16): predictive performance improves as the observed window lengthens (RS1 -> RS1_2 -> RS1_3 -> RS1_5).

## Verdict: **consistent evidence supporting H1**

Read from BOTH co-primary metrics together (position-stratified Macro ROC AUC, route 13.2.2, and position-stratified Macro AP with its baseline, route 13.2.3), across the four algorithms. No counting threshold and no significance test was used (PLAN 16.3).

### Reasoning

At the overall level both co-primary metrics improve at the later horizons for all four algorithms: position-stratified Macro ROC AUC rises from RS1 to RS1_2, RS1_3 and RS1_5 for every algorithm (12 of 12 contrasts positive; RS1->RS1_5 deltas +0.082 to +0.198), and position-stratified Macro AP rises for 11 of 12 contrasts (RS1->RS1_5 +0.053 to +0.217). The single exception is MLP Macro AP at RS1_2 (-0.036), the only overall co-primary disagreement (1 of 12 algorithm x contrast pairs); MLP AP still rises at RS1_3 and RS1_5. Seven of eight co-primary series are monotonic non-decreasing (descriptive only). The two metrics therefore do not materially disagree and the algorithms do not materially disagree, so the pre-specified 'broadly consistent improvement at later horizons across the algorithms' applies. Stated rather than hidden: the RS1->RS1_2 step is small and less uniform (for LOGREG and MLP the ROC AUC gain is about +0.001 or less); at the position level GK declines on both metrics for all four algorithms at RS1_2 and has isolated declines later, FWD shows some declines at RS1_3/RS1_5, and 7 of 48 position-level algorithm x contrast pairs show ROC AUC/AP disagreement. These are reported findings that qualify, but do not overturn, the overall direction; the strata and cohort caveats apply.

> **Strata caveat (overall level):** the held-out player population is identical across all four horizons, but a player who changes position cohort may be evaluated by a different position-specific model at a later horizon - the same individuals are compared, while the position/model strata are not necessarily fixed. Per-horizon cohort-change count from E04: RS1 0, RS1_2 158, RS1_3 175, RS1_5 224.

## Overall co-primary values

| algorithm | metric | RS1 | RS1_2 | RS1_3 | RS1_5 | AP baseline (RS1..RS1_5) |
|---|---|---|---|---|---|---|
| LOGREG | macro_roc_auc_strat | 0.7256 | 0.7267 | 0.7737 | 0.8404 |  |
| LOGREG | macro_average_precision_strat | 0.4538 | 0.4785 | 0.5343 | 0.5446 | 0.3373 / 0.3374 / 0.3391 / 0.3394 |
| RF | macro_roc_auc_strat | 0.6862 | 0.7598 | 0.8201 | 0.8841 |  |
| RF | macro_average_precision_strat | 0.4597 | 0.4962 | 0.5341 | 0.6769 | 0.3373 / 0.3374 / 0.3391 / 0.3394 |
| XGB | macro_roc_auc_strat | 0.7197 | 0.7530 | 0.8329 | 0.8734 |  |
| XGB | macro_average_precision_strat | 0.4679 | 0.4993 | 0.5812 | 0.6568 | 0.3373 / 0.3374 / 0.3391 / 0.3394 |
| MLP | macro_roc_auc_strat | 0.7405 | 0.7408 | 0.7826 | 0.8224 |  |
| MLP | macro_average_precision_strat | 0.4943 | 0.4585 | 0.5346 | 0.5469 | 0.3373 / 0.3374 / 0.3391 / 0.3394 |

## Deltas versus RS1 (overall, co-primary)

| algorithm | metric | contrast | delta | direction |
|---|---|---|---|---|
| LOGREG | macro_roc_auc_strat | RS1_to_RS1_2 | +0.0010 | + |
| LOGREG | macro_roc_auc_strat | RS1_to_RS1_3 | +0.0480 | + |
| LOGREG | macro_roc_auc_strat | RS1_to_RS1_5 | +0.1148 | + |
| LOGREG | macro_average_precision_strat | RS1_to_RS1_2 | +0.0247 | + |
| LOGREG | macro_average_precision_strat | RS1_to_RS1_3 | +0.0805 | + |
| LOGREG | macro_average_precision_strat | RS1_to_RS1_5 | +0.0907 | + |
| RF | macro_roc_auc_strat | RS1_to_RS1_2 | +0.0736 | + |
| RF | macro_roc_auc_strat | RS1_to_RS1_3 | +0.1339 | + |
| RF | macro_roc_auc_strat | RS1_to_RS1_5 | +0.1980 | + |
| RF | macro_average_precision_strat | RS1_to_RS1_2 | +0.0364 | + |
| RF | macro_average_precision_strat | RS1_to_RS1_3 | +0.0744 | + |
| RF | macro_average_precision_strat | RS1_to_RS1_5 | +0.2172 | + |
| XGB | macro_roc_auc_strat | RS1_to_RS1_2 | +0.0333 | + |
| XGB | macro_roc_auc_strat | RS1_to_RS1_3 | +0.1132 | + |
| XGB | macro_roc_auc_strat | RS1_to_RS1_5 | +0.1536 | + |
| XGB | macro_average_precision_strat | RS1_to_RS1_2 | +0.0314 | + |
| XGB | macro_average_precision_strat | RS1_to_RS1_3 | +0.1133 | + |
| XGB | macro_average_precision_strat | RS1_to_RS1_5 | +0.1889 | + |
| MLP | macro_roc_auc_strat | RS1_to_RS1_2 | +0.0002 | + |
| MLP | macro_roc_auc_strat | RS1_to_RS1_3 | +0.0421 | + |
| MLP | macro_roc_auc_strat | RS1_to_RS1_5 | +0.0819 | + |
| MLP | macro_average_precision_strat | RS1_to_RS1_2 | -0.0358 | - |
| MLP | macro_average_precision_strat | RS1_to_RS1_3 | +0.0403 | + |
| MLP | macro_average_precision_strat | RS1_to_RS1_5 | +0.0526 | + |

## Direction consistency across the four algorithms (overall)

| metric | contrast | n+ | n- | n0 | all agree |
|---|---|---|---|---|---|
| macro_roc_auc_strat | RS1_to_RS1_2 | 4 | 0 | 0 | True |
| macro_roc_auc_strat | RS1_to_RS1_3 | 4 | 0 | 0 | True |
| macro_roc_auc_strat | RS1_to_RS1_5 | 4 | 0 | 0 | True |
| macro_average_precision_strat | RS1_to_RS1_2 | 3 | 1 | 0 | False |
| macro_average_precision_strat | RS1_to_RS1_3 | 4 | 0 | 0 | True |
| macro_average_precision_strat | RS1_to_RS1_5 | 4 | 0 | 0 | True |

Co-primary disagreement (ROC AUC direction != AP direction): overall 1 of 12 (algorithm x contrast); per position 7 of 48.

Monotonic non-decreasing progressions (descriptive only, never required): LOGREG macro_roc_auc_strat, LOGREG macro_average_precision_strat, RF macro_roc_auc_strat, RF macro_average_precision_strat, XGB macro_roc_auc_strat, XGB macro_average_precision_strat, MLP macro_roc_auc_strat (of 8 co-primary series).

## Per position (route 13.1)

> **Cohort caveat:** players whose position cohort changes between horizons mean this comparison involves changing cohort composition.

- **GK**: LOGREG ROC AUC -/+/+, AP -/+/+; RF ROC AUC -/+/+, AP -/-/+; XGB ROC AUC -/+/+, AP -/+/+; MLP ROC AUC -/+/+, AP -/-/-  (directions for RS1_2 / RS1_3 / RS1_5 vs RS1)
- **DEF**: LOGREG ROC AUC -/+/+, AP +/+/+; RF ROC AUC +/+/+, AP +/+/+; XGB ROC AUC -/+/+, AP -/+/+; MLP ROC AUC +/+/+, AP +/+/+  (directions for RS1_2 / RS1_3 / RS1_5 vs RS1)
- **MID**: LOGREG ROC AUC +/+/+, AP +/+/+; RF ROC AUC +/+/+, AP +/+/+; XGB ROC AUC +/+/+, AP +/+/+; MLP ROC AUC +/+/+, AP +/+/+  (directions for RS1_2 / RS1_3 / RS1_5 vs RS1)
- **FWD**: LOGREG ROC AUC -/+/+, AP +/+/-; RF ROC AUC +/+/+, AP +/+/+; XGB ROC AUC +/+/+, AP +/+/+; MLP ROC AUC -/-/+, AP -/-/-  (directions for RS1_2 / RS1_3 / RS1_5 vs RS1)

Secondary metrics (pooled Macro F1, precision, recall, accuracy; route 13.2.1) and per-class values are in horizon_performance_overall.csv and horizon_deltas.csv.

A non-supported H1, a non-monotonic progression or co-primary disagreement is a FINDING, not a stop (PLAN 22.2).
