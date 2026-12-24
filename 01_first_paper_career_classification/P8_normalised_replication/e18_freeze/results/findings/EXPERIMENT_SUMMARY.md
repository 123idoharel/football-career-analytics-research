# EXPERIMENT SUMMARY - NORMALIZED E10-E18

- H1: **consistent evidence supporting H1** (findings/H1_FINDINGS.md)
- H2: Component A **mixed evidence**, Component D **mixed evidence** -> integrated **mixed evidence** (findings/H2_FINDINGS.md)

## Overall horizon, position-stratified co-primary metrics (E11)

| algorithm | metric | RS1 | RS1_2 | RS1_3 | RS1_5 |
|---|---|---|---|---|---|
| LOGREG | macro_roc_auc_strat | 0.7256 | 0.7267 | 0.7737 | 0.8404 |
| LOGREG | macro_average_precision_strat | 0.4538 | 0.4785 | 0.5343 | 0.5446 |
| RF | macro_roc_auc_strat | 0.6862 | 0.7598 | 0.8201 | 0.8841 |
| RF | macro_average_precision_strat | 0.4597 | 0.4962 | 0.5341 | 0.6769 |
| XGB | macro_roc_auc_strat | 0.7197 | 0.7530 | 0.8329 | 0.8734 |
| XGB | macro_average_precision_strat | 0.4679 | 0.4993 | 0.5812 | 0.6568 |
| MLP | macro_roc_auc_strat | 0.7405 | 0.7408 | 0.7826 | 0.8224 |
| MLP | macro_average_precision_strat | 0.4943 | 0.4585 | 0.5346 | 0.5469 |

## Datasets led per algorithm (E12, per-dataset route 13.1; a shared first place counts for each)

| algorithm | led ROC AUC | led AP | led both |
|---|---|---|---|
| LOGREG | 2 | 1 | 0 |
| RF | 7 | 3 | 3 |
| XGB | 6 | 7 | 3 |
| MLP | 1 | 5 | 1 |

## Statistics (E17): significant after Holm at 0.05 - Macro F1 0/16, Macro ROC AUC 0/16

## Extreme errors (E16, descriptive only): A 49, B 184, C 168 case-rows over 64 cells

E19 is not run. No RAW-vs-NORMALIZED comparison exists anywhere in this set.
