# E19 FINDINGS — RAW versus NORMALIZED (H3)

**Date:** 2026-10-20 · **Direction:** `DELTA = NORMALIZED - RAW` (positive = NORMALIZED higher)
**H3 label (PLAN 19.4, pre-specified):** `mixed / partial evidence`

---

## 1. Headline

The context-adjusted representation does **not** deliver a broadly consistent improvement over
the unadjusted one. It delivers a near-zero average change whose *sign depends on which
co-primary metric you read, which position you look at and which algorithm you use*.

| level | metric | mean Δ | median Δ | positive / negative |
|:---|:---|---:|---:|:---:|
| overall horizon (16 cells) | position-stratified Macro ROC AUC | **-0.0020** | +0.0015 | 9 / 7 |
| overall horizon (16 cells) | position-stratified Macro AP | **+0.0023** | -0.0006 | 8 / 8 |
| matched cells (64) | Macro ROC AUC | **-0.0026** | +0.0018 | 33 / 31 |
| matched cells (64) | Macro Average Precision | **+0.0034** | +0.0003 | 32 / 32 |

On the pre-registered co-primary evidence the two metrics point in **opposite directions**:
ROC AUC is slightly negative on average, AP is slightly positive. Neither is far from zero, and
both split the cells almost exactly in half.

## 2. The co-primary metrics disagree, and that disagreement is the finding

PLAN 19.4 requires that wherever the two co-primary metrics disagree on direction, the
disagreement is reported as the finding rather than resolved.

| scope | both favour NORMALIZED | both favour RAW | **the two metrics disagree** |
|:---|---:|---:|---:|
| the 64 matched cells | 24 | 23 | **17** |
| the 16 overall-horizon cells | 5 | 4 | **7** |

In more than a quarter of the matched cells, and in nearly half of the overall-horizon cells,
ROC AUC and AP rank the two representations differently for the same model on the same data.

## 3. Direction consistency across algorithms

For neither co-primary metric, at **any** of the four horizons, do all four algorithms agree on
the sign of the representation effect: **0 of 8** horizon × metric combinations show
four-way agreement.

| Metric | Horizon | signs by algorithm (LOGREG/RF/XGB/MLP) | all four agree | mean Δ | # positive |
|:---|:---|:---|---:|---:|---:|
| roc_auc_strat | RS1 | LOGREG:- RF:- XGB:- MLP:+ | False | -0.0105 | 1 |
| roc_auc_strat | RS1_2 | LOGREG:+ RF:+ XGB:+ MLP:- | False | +0.0038 | 3 |
| roc_auc_strat | RS1_3 | LOGREG:- RF:+ XGB:+ MLP:- | False | -0.0030 | 2 |
| roc_auc_strat | RS1_5 | LOGREG:+ RF:- XGB:+ MLP:+ | False | +0.0016 | 3 |
| average_precision_strat | RS1 | LOGREG:- RF:- XGB:+ MLP:+ | False | +0.0016 | 2 |
| average_precision_strat | RS1_2 | LOGREG:- RF:- XGB:+ MLP:- | False | -0.0047 | 1 |
| average_precision_strat | RS1_3 | LOGREG:- RF:- XGB:+ MLP:+ | False | +0.0076 | 2 |
| average_precision_strat | RS1_5 | LOGREG:- RF:+ XGB:+ MLP:+ | False | +0.0048 | 3 |
| roc_auc (16 cells per horizon) | RS1 | n/a - 4 positions x 4 algorithms | False | -0.0040 | 8 |
| roc_auc (16 cells per horizon) | RS1_2 | n/a - 4 positions x 4 algorithms | False | -0.0047 | 7 |
| roc_auc (16 cells per horizon) | RS1_3 | n/a - 4 positions x 4 algorithms | False | +0.0016 | 10 |
| roc_auc (16 cells per horizon) | RS1_5 | n/a - 4 positions x 4 algorithms | False | -0.0034 | 8 |
| average_precision (16 cells per horizon) | RS1 | n/a - 4 positions x 4 algorithms | False | +0.0072 | 8 |
| average_precision (16 cells per horizon) | RS1_2 | n/a - 4 positions x 4 algorithms | False | -0.0069 | 6 |
| average_precision (16 cells per horizon) | RS1_3 | n/a - 4 positions x 4 algorithms | False | +0.0096 | 9 |
| average_precision (16 cells per horizon) | RS1_5 | n/a - 4 positions x 4 algorithms | False | +0.0037 | 9 |

## 4. Heterogeneity

### By position (64 matched cells)

| position | mean Δ AUC | +/− | mean Δ AP | +/− |
|:---|---:|:---:|---:|:---:|
| GK | -0.0021 | 9 / 7 | +0.0159 | 10 / 6 |
| DEF | **+0.0064** | 13 / 3 | **+0.0128** | 11 / 5 |
| MID | -0.0075 | 6 / 10 | +0.0056 | 8 / 8 |
| FWD | -0.0073 | 5 / 11 | **-0.0208** | 3 / 13 |

Defenders are the one position where both co-primary metrics move positively, and on ROC AUC the
DEF cells are 13 positive to 3 negative — the most consistent subgroup in the study. Forwards
are its mirror image on AP: 3 positive to 13 negative.

### By algorithm (64 matched cells)

| algorithm | mean Δ AUC | +/− | mean Δ AP | +/− |
|:---|---:|:---:|---:|:---:|
| LOGREG | +0.0007 | 8 / 8 | -0.0077 | 6 / 10 |
| RF | -0.0041 | 8 / 8 | -0.0040 | 6 / 10 |
| XGB | **+0.0051** | 10 / 6 | **+0.0156** | 11 / 5 |
| MLP | -0.0122 | 7 / 9 | +0.0097 | 9 / 7 |

Gradient boosting is the one algorithm that benefits on both co-primary metrics; at the
overall-horizon level XGBoost's AP delta is positive at **all four** horizons while logistic
regression's is negative at all four.

### By horizon

Both metrics' horizon profiles are non-monotone and they do not agree with each other. On ROC
AUC the shortest horizon RS1 is the weakest for the normalized representation; on AP it is
RS1_2. Full per-horizon summaries are in `TABLE_J3_delta_summaries.csv`.

### By class

| class | mean Δ ROC AUC | mean Δ AP |
|:---|---:|---:|
| Regular | -0.0063 | -0.0036 |
| Elite | +0.0035 | -0.0023 |
| Superstar | -0.0051 | **+0.0161** |

The Superstar AP delta is the largest per-class movement in either direction, but it rests on
2-5 positive cases per cell and must always be quoted with that caveat.

## 5. Secondary metric

Pooled Macro F1 at the overall-horizon level is the one place where the evidence is not
balanced: mean Δ -0.0057, median -0.0037, and only **4 of 16** cells positive.
On hard-label agreement the unadjusted representation is ahead more often than not. F1 is a
secondary metric under PLAN 19.3 and carries no weight in the H3 decision, but it is reported
because the protocol requires every pre-registered level to be reported.

## 6. Cross-validation versus sealed TEST

| estimator | metric | mean Δ | positive / negative |
|:---|:---|---:|:---:|
| CV (shared outer folds) | Macro ROC AUC | +0.0036 | 37 / 27 |
| CV (shared outer folds) | Macro Average Precision | +0.0034 | 36 / 28 |
| sealed TEST | Macro ROC AUC | -0.0026 | 33 / 31 |
| sealed TEST | Macro Average Precision | +0.0034 | 32 / 32 |

Cross-validation is mildly **more** favourable to the normalized representation than the sealed
TEST set is, on both co-primary metrics. The two estimators agree on the sign of the
representation effect in only **22 of 64** cells for ROC AUC and **26 of 64** for AP — barely
better than a coin flip, and itself an argument against reading any individual cell's delta as a
stable property. CV and TEST are reported separately throughout and are never combined.

## 7. Which algorithm wins changes

The leading algorithm changes between the two representations in **14 of 40** leadership
comparisons (32 per-dataset, 8 overall-horizon). The direction of the change is systematic in
one respect: XGBoost gains the lead in nine of the fourteen. This is recorded as a descriptive
observation; the leadership comparison carries no H3 weight.

## 8. The two representations largely agree about *what matters*

This is the clearest signal in E19, and it runs in the opposite direction to the performance
evidence.

| evidence | result |
|:---|:---|
| mean Jaccard of the final selected feature sets | **0.9627** (min 0.8421, 8 of 16 datasets identical) |
| features selected by exactly one arm | 3 RAW-only, 13 NORMALIZED-only, out of 65 |
| SHAP rank-1 feature identical | **42 of 48 cells** |
| mean Top-3 SHAP overlap | 2.29 of 3 |
| mean Top-5 SHAP overlap | 3.65 of 5 |
| mean Spearman ρ of within-cell rank percentiles | 0.774 |
| six-family prominence ordering | **unchanged — 0 of 6 families change rank** |
| MARKET_VALUATION pooled standing | rank 1 in both arms (0.6241 → 0.6263) |

Where the explanation does move, it moves in interpretable places: the largest comparable
percentile loss is `Accurate progressive passes, %` (-0.2772) and the largest gain is
`clean_sheet_rate` (+0.1214). The ADVANCED-minus-TRADITIONAL contrast keeps its sign in 50 of
60 comparable levels and reverses in 10, all of them individual cells plus one horizon-level
row; at the overall level the contrast is stable and negative in both arms.

## 9. Errors move in both directions and roughly cancel

Across 6,736 paired player × cell predictions on the sealed TEST set:

| transition | count |
|:---|---:|
| correct under both representations | 4688 |
| RAW wrong → NORMALIZED correct | **266** |
| RAW correct → NORMALIZED wrong | **301** |
| wrong under both, same predicted class | 1366 |
| wrong under both, different predicted class | 115 |
| **net change in correct predictions** | **-35** |

Context adjustment fixes 266 player-cells and breaks 301 — a net movement of −35 out of 6,736,
which is consistent with the near-zero mean deltas. **239 players** are misclassified under both
representations in at least one cell and **7 players are misclassified in all sixteen cells they
appear in** (4 Elite, 2 Superstar, 1 Regular): these are representation-invariant hard cases,
and the representation question simply does not reach them. Extreme-error shape totals move from
A 38 → 49, B 174 → 184, C 168 → 168.

## 10. E17 context

Each arm's Friedman test asks whether the four algorithms differ **within** that representation.
Of 32 tests per arm, **31 are significant in neither arm** and **1 is significant in the RAW arm
only** (RAW: 1/32 significant after Holm correction, 1 Nemenyi post-hoc run; NORMALIZED: 0/32,
no Nemenyi run). The two arms' tests were deliberately **not** combined into a
representation-level test — PLAN 19.4 registers no such test, and PLAN 19.5 records that the
source study's Friedman/Nemenyi procedure tests algorithms rather than representations. This is
reported as context, not as H3 inference.

## 11. H3 verdict

> **`mixed / partial evidence`**

The numerical basis, in the protocol's own terms: the expected positive representation effect is
present in places — AP is positive on average at both levels, defenders and XGBoost are
consistently positive, and cross-validation leans positive on both co-primary metrics — but
**the two co-primary metrics, the algorithms, the horizons and the positions disagree
materially**, which is precisely the pre-specified condition for `mixed / partial evidence`.
ROC AUC and AP disagree in 17 of 64 matched cells and in 7 of 16 overall-horizon cells; no
horizon shows four-way algorithm agreement on either metric; DEF and FWD have opposite signs on
AP; and the mean deltas of the two co-primary metrics themselves have opposite signs at both
levels.

No counting threshold, no minimum delta, no significance test and no combined score was used or
invented. Every underlying paired delta is published in `tables/` and
`data/E19_COMPARISON_LONG.csv`.
