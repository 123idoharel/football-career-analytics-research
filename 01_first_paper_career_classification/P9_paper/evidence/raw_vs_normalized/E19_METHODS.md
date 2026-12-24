# E19 METHODS

**Stage:** E19 — RAW versus NORMALIZED representation comparison (H3)
**Date:** 2026-10-20 · **Mode:** read-only comparison of two frozen result sets

---

## 1. What E19 is, and what it is not

E19 compares two **already completed, already frozen** experimental arms. It is not an
experiment in its own right: no model is fitted, no hyperparameter is chosen, no feature is
selected, no sealed TEST set is reopened through a model, no SHAP value is recomputed and no
metric definition is changed. Every number in this directory is either (a) copied from a frozen
artefact, or (b) a **paired delta or agreement count computed from two frozen artefacts**.

The following were explicitly *not* done, each because the governing plan forbids it:

- no representation-level inferential test, p-value, confidence interval or effect size;
- no post-hoc model tuning, retraining, refitting, re-selection or re-evaluation;
- no change to any representation-specific H1, H2 or H2B verdict;
- no new combined or composite score across the two co-primary metrics;
- no counting threshold, minimum-delta threshold or "majority of cells" rule;
- no selection of favourable cells — **every** paired delta computed is published;
- no causal claim anywhere.

## 2. Direction convention

```
DELTA = NORMALIZED - RAW
```

positive -> NORMALIZED higher · negative -> RAW higher · zero -> identical.

This direction is fixed once and is used in every table, every figure, every summary and every
sentence of every E19 document. The validator re-derives `normalized - raw` numerically for
every published delta and re-reads every `direction_definition` label; a reversed direction
anywhere is a hard FAIL.

## 3. The paired design

The two arms are paired, not independent. The following are identical in both arms and were
verified identical before any comparison was computed (pre-gates G09-G18):

| what | value | how verified |
|:---|:---|:---|
| players | 2,101 | identical cohort membership (G15) |
| labels | Regular 1,653 · Elite 374 · Superstar 74 | identical class counts and one label per player (G13-G14) |
| TEST assignment | TRAIN 1,680 / TEST 421; 1,684 player-horizon TEST rows | identical TEST membership (G16) |
| split manifest | 8,404 rows | byte-identical; `H_SPLIT f4bde017...` |
| outer folds | 66,336 rows | identical (G17) |
| inner CV splits | 59,616 rows; final inner split 6,720 | identical on every scientific field (G18) |
| K plan / SMOTE k plan | — | identical scientific fields; `H_PLAN 476eeb46...` |
| feature package | — | `FP_PACKAGE 610441e2...` identical |
| E03 fingerprints | 16/16 | identical |
| algorithms | LOGREG, RF, XGB, MLP | same four families, same grids |
| positions x horizons | GK/DEF/MID/FWD x RS1/RS1_2/RS1_3/RS1_5 | 16 datasets, 64 cells |
| feature-family map | 65 features, 6 families, taxonomy v2 | byte-identical |

Because the design is paired, every comparison in E19 is a **within-cell paired delta**. The two
arms are never treated as independent samples, and no between-sample estimator is used.

## 4. What differs between the arms

Exactly one thing: the **representation** of the input features. The NORMALIZED arm adjusts each
raw Wyscout statistic against a league-season reference before the pipeline sees it; the RAW arm
does not. Everything downstream — selection, tuning, imbalance handling, fitting, evaluation,
explanation — then runs independently inside each arm under identical rules. PLAN 7.4 states
that selected feature sets, hyperparameters, imbalance arms, best algorithms, CV and TEST
metrics, predictions, SHAP values, misclassification patterns and H1/H2 outcomes
"**are never forced to match**" and that "differing results are the object of study, never a
compatibility failure".

## 5. Metric harmonization

E09 and E10 quantities carry **identical metric names and identical definitions** in both arms
and need no crosswalk. The E11 overall-horizon quantities do not: the two arms serialize them
under different column names. The E19_PREPARATION package resolves this with a 33-mapping
crosswalk, re-validated read-only immediately before execution (**40 PASS / 0 FAIL**).

Crosswalk shape: 33 mappings — E11 7, E12 12, E13 8, E17 6; 25 exact semantic equivalences and
8 equivalent-after-explicit-transformation (all 8 in E13, all coordinate transformations);
0 ambiguous; 0 unmatched.

Only **four** mappings feed a pre-registered E19 comparison. E12, E13 and E17 are
within-representation descriptives and are not in the PLAN 19.3 comparison table.

| Mapping | RAW name | NORMALIZED name | Canonical id | Route | Equivalence |
|:---|:---|:---|:---|:---|:---|
| E11-03 | f1 | pooled_f1 | pooled_f1 | 13.2.1 | EXACT_SEMANTIC_EQUIVALENCE |
| E11-05 | roc_auc_macro_stratified | macro_roc_auc_strat | roc_auc_strat | 13.2.2 | EXACT_SEMANTIC_EQUIVALENCE |
| E11-06 | average_precision_macro_stratified | macro_average_precision_strat | average_precision_strat | 13.2.3 | EXACT_SEMANTIC_EQUIVALENCE |
| E11-07 | average_precision_macro_baseline | macro_average_precision_baseline_strat | average_precision_baseline_strat | 13.2.3 | EXACT_SEMANTIC_EQUIVALENCE |

Two further **coordinate-label** harmonizations were needed and are recorded rather than applied
silently:

1. the cross-position pooled scope is labelled `POOLED` in the RAW SHAP artefacts and `ALL` in
   the NORMALIZED ones. A rename-only map `{ALL -> POOLED}` was applied before joining the
   family-level rank artefacts. No value was altered. Without it the join produced 36 spurious
   rows instead of the correct 30.
2. in the supplementary H2B tables only: RAW writes `vs ADVANCED_PERFORMANCE` where NORMALIZED
   writes `vs_ADVANCED_PERFORMANCE`, and the RAW artefact still carries the stale version-1
   column *name* `family_rank_of_7` while the NORMALIZED artefact carries `family_rank_of_6`.
   Both are ranks inside the same six-family taxonomy-v2 landscape; only the column name is
   stale. Both are read as `family_rank`.

### Route identity

Route labels are preserved on every row. Route `13.1` is the per-cell position-specific route
(E10); route `13.2.1` is the pooled hard-label route, `13.2.2` the position-stratified Macro ROC
AUC route and `13.2.3` the position-stratified Macro AP route with its prevalence baseline
(all E11). A comparison is never made across routes.

## 6. What was computed, level by level

Each level of PLAN 19.3 was computed in full:

| PLAN 19.3 level | tier | units | table |
|:---|:---|---:|:---|
| overall horizon, position-stratified Macro ROC AUC and Macro AP (with baseline) | CO-PRIMARY | 16 + 16 | `TABLE_J2`, `TABLE_J2b` |
| matched cells, Macro ROC AUC and Macro AP | CO-PRIMARY | 64 + 64 | `TABLE_J1` |
| overall horizon, pooled Macro F1 | SECONDARY | 16 | `TABLE_J2` |
| matched cells, precision / recall / F1 per class and macro | SECONDARY | 832 | `TABLE_J8` |
| per class, both co-primary metrics | per class | 384 | `TABLE_J9` |
| per position, per horizon, per algorithm | CO-PRIMARY breakdowns | 85 summaries | `TABLE_J3` |
| CV mean and SD per cell with delta and sign | robustness | 192 | `TABLE_J6`, `TABLE_J6b`, `TABLE_J7` |
| selected features: Jaccard, unique features, stability, family composition | descriptive | 16 + 16 + 559 | `TABLE_J11`-`TABLE_J13` |
| configurations: hyperparameters, imbalance arm, agreement | descriptive | 64 | `TABLE_J14` |
| SHAP: Top-3/Top-5 overlap, Spearman of rank percentiles, family contrasts | descriptive | 48 cells | `TABLE_J15`-`TABLE_J28` |
| extreme errors | descriptive | 6,736 player-cells | `TABLE_J29`-`TABLE_J32b` |
| E17 side by side | context | 32 + 32 | `TABLE_J33` |

## 7. The eight PLAN 19.4 descriptive summaries

For each co-primary metric separately, and for the secondary metric separately:

1. the paired delta for every matched cell — all published, none dropped;
2. the paired delta for every overall-horizon cell;
3. the mean and the median delta;
4. the number and the proportion of positive deltas;
5. the delta at each horizon for each algorithm;
6. direction consistency across algorithms;
7. items 1-6 repeated per co-primary metric and for the secondary metric;
8. an explicit statement wherever the two co-primary metrics disagree on direction.

The two co-primary metrics are **never collapsed into a single score**. Where they disagree,
the disagreement is itself reported as the finding.

## 8. SHAP comparison rule

Raw SHAP magnitudes (`importance_sum`) are **never** subtracted or compared across
representations. The two arms attribute importance over differently scaled inputs, so a
difference in magnitude would not be semantically interpretable. Only scale-free quantities are
compared: within-cell rank percentiles, Top-k incidence, Spearman rank correlation, family rank
within a cell, and family-vs-family contrasts expressed on the percentile scale. This rule is
enforced in the script header and re-stated on every SHAP table.

Two further SHAP-specific decisions are recorded on the tables themselves:

- features eligible in only one arm are flagged (`eligible_in_raw`, `eligible_in_normalized`,
  `comparable_both_arms`) and excluded from "largest gain / largest loss" statements, while
  still being published.
- RAW has no frozen `component_d_*` artefact (its Component D evidence lives in
  `H2_FINDINGS.md`). Component D **membership** is representation-independent and was therefore
  taken from the NORMALIZED `component_d_members.csv`; each arm's percentiles were then computed
  from its own frozen rank artefacts. The asymmetry is recorded in the table's
  `membership_source` column.

## 9. Misclassification comparison

The frozen E16 artefacts are limited to `tables/TABLE_H_misclassification.csv` and
`figures/H2_error_counts.png` on both sides; `extreme_errors.csv` and `error_case_files/` are
stage artefacts outside the freeze. The player-level comparison was therefore derived from the
**frozen sealed-TEST predictions** (64 prediction files per arm), which is strictly stronger
than comparing the two extreme-error case lists. `y_true` was asserted identical player-by-player
in every cell before any transition was counted.

## 10. H3 decision procedure

PLAN 19.4 fixes three interpretation labels and forbids any counting threshold or inferential
test. The rule is applied using only signs and the pre-registered agreement counts:

- `consistent evidence supporting H3` — a broadly consistent **positive** change in **both**
  position-stratified Macro ROC AUC and position-stratified Macro AP;
- `mixed / partial evidence` — the two co-primary metrics, the algorithms, the horizons or the
  positions disagree materially;
- `no evidence supporting H3` — the expected positive representation effect is not observed.

The operationalisation actually used, its full criteria evaluation and the resulting label are
recorded machine-readably in `audit/E19_H3_VERDICT.json`.

## 11. H2B boundary

The frozen spec states: *"H2B is NOT an E19 input under the current protocol. The paired
RAW-vs-NORMALIZED H2B comparison is made separately, after E19, from the two
h2b_market_valuation/ directories."* That boundary is honoured. The paired H2B comparison was
computed **after** the E19 comparison, written to `supplementary/`, excluded from Table J and
from the long comparison table, and labelled on every row:

> SUPPLEMENTARY cross-representation interpretation; NOT part of the pre-registered H3 decision
> rule. H2B is not an E19 input (frozen spec `h2b.e19_relation`).

Neither arm's H2B verdict was recomputed or changed.

## 12. Environment

Python 3.11 with pandas, numpy, scipy and matplotlib; every script run with `python -I`.
PLAN 19.1 explicitly excludes the environment from the list of things that must be identical
across the two arms.
