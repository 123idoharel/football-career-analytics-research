# E19 ARTICLE MASTER — RAW versus NORMALIZED representation comparison (H3)

> **Self-contained master document for the H3 stage.**
> Together with `research/academic_research/RAW_EXPERIMENT_ARTICLE_MASTER.md` and
> `SAGI_NORMALIZED_EXPERIMENT_ARTICLE_MASTER.md`, this document contains everything required to
> write the final joint paper — Methods, Results, numerical evidence, limitations and
> interpretation — **without reopening the analysis**.

**Stage:** E19 · **Date:** 2026-10-20 · **Status:** executed, validated, sealed
**Direction convention, fixed once and used everywhere:** `DELTA = NORMALIZED - RAW`
**H3 label (PLAN 19.4, pre-specified):** `mixed / partial evidence`

---

## Contents

1. [The role of E19 in the study](#1-the-role-of-e19-in-the-study)
2. [Inputs](#2-inputs)
3. [The paired design](#3-the-paired-design)
4. [Harmonization methodology](#4-harmonization-methodology)
5. [E19 methods](#5-e19-methods)
6. [Primary results](#6-primary-results)
7. [H3 evidence in full](#7-h3-evidence-in-full)
8. [Robustness — cross-validation versus sealed TEST](#8-robustness--cross-validation-versus-sealed-test)
9. [Secondary and per-class results](#9-secondary-and-per-class-results)
10. [Feature-selection differences](#10-feature-selection-differences)
11. [Explainability differences](#11-explainability-differences)
12. [Misclassification differences](#12-misclassification-differences)
13. [E17 context](#13-e17-context)
14. [H3 verdict](#14-h3-verdict)
15. [Limitations](#15-limitations)
16. [What can and cannot be claimed](#16-what-can-and-cannot-be-claimed)
17. [Main text versus supplementary](#17-main-text-versus-supplementary)
18. [Candidate manuscript tables](#18-candidate-manuscript-tables)
19. [Candidate manuscript figures](#19-candidate-manuscript-figures)
20. [Provenance map](#20-provenance-map)
21. [Numerical appendices](#21-numerical-appendices)

---

## 1. The role of E19 in the study

The study asks three hypotheses. H1 and H2 are answered **inside** each representation and are
already frozen in the two representation-specific article masters. H3 is the only hypothesis
that cannot be answered inside either arm, because it is a question *about* the arms:

> **H3** — the context-adjusted representation **improves** predictive performance relative to
> the unadjusted representation. (PLAN §19, directional.)

E19 is the stage that answers it. Its evidence is the two co-primary metrics of PLAN §14.1:
**overall position-stratified Macro ROC AUC** and **overall position-stratified Macro Average
Precision with its prevalence baseline**.

E19 is **read-only**. It fits nothing, tunes nothing, selects nothing, reopens no sealed TEST
set through a model and recomputes no SHAP value. Every number in it is either copied from a
frozen artefact or is a paired delta or agreement count computed from two frozen artefacts. It
does not re-adjudicate either arm's H1, H2 or H2B verdict, and it introduces no inferential test.

## 2. Inputs

### 2.1 The two frozen result sets

| | RAW arm | NORMALIZED arm |
|:---|:---|:---|
| representation | unadjusted per-90 / percentage Wyscout statistics | the same statistics context-adjusted against a same-position, same-season reference population pooled across the eight competitions |
| frozen result set | `research/academic_research/04_raw_E11_E18/e18_freeze/results/` | `sagi_pool/SAGI_NORMALIZED_E10_E18/e18_freeze/results/` |
| freeze root (SHA-256) | `01075d5141587b274587cbe5fc5ebe3c87b9e6cb1a545c69fea7f6307960b4a5` | `5b236cb66fb2f9d13eada19f9e6028d5bb938279d042494176e5fd65e071e10f` |
| artefacts in manifest | 249 | 168 |
| canonical long-format rows | 17,800 | 19,612 |
| article master | `research/academic_research/RAW_EXPERIMENT_ARTICLE_MASTER.md` | `sagi_pool/SAGI_NORMALIZED_EXPERIMENT_ARTICLE_MASTER.md` |
| article master SHA-256 | `4f35d636d0340ca8156e9aafb5f4cd839742abfde2f3b47bb79127e98e362320` | `9bc7b7843f769f44764cc73290ccd55e1657039ab04f1a55ed7c16516362991a` |

Both roots were recomputed from the artefact manifests **before** execution (pre-gates G01-G04)
and again **after** execution (validator V01-V03), each time with every artefact digest
re-verified and **0 mismatches**.

### 2.2 Schema

Both arms publish the same 16-column canonical long-format schema. The row counts differ
(17,800 vs 19,612) because the NORMALIZED arm persists a larger per-stage breakdown; this is a
coverage difference, not a schema difference, and the overlapping scientific keys are identical
(G05, G24, G25).

### 2.3 The harmonization package

`research/academic_research/E19_PREPARATION/` — `METRIC_HARMONIZATION_CROSSWALK.csv`,
`METRIC_HARMONIZATION.md`, `VALIDATION_RESULTS.txt`, `STAGE_COVERAGE.csv`, `E19_READINESS.md`,
`CHECKSUM_INVENTORY.csv`. The read-only validator was re-run immediately before execution and
returned **40 PASS / 0 FAIL / 7 notes — HARMONIZATION VALIDATED**. It rewrites
`VALIDATION_RESULTS.txt` and `STAGE_COVERAGE.csv` in place; both were backed up to
`provenance/*.preE19.*` first, and the regenerated files are **byte-identical** to the backups.

## 3. The paired design

The two arms are paired, not independent, and no between-sample estimator is used anywhere.
PLAN §19.1 lists what must be identical across the two arms; every item was verified identical
before any comparison was computed:

| what must be identical | verified value | gate |
|:---|:---|:---|
| cohort | 2,101 players, identical membership | G15 |
| labels | one per player; Regular 1,653 · Elite 374 · Superstar 74 | G13, G14 |
| split | TRAIN 1,680 / TEST 421; 8,404-row manifest; `H_SPLIT f4bde017…` | G12 |
| TEST membership | identical; 1,684 player-horizon TEST rows | G16 |
| outer folds | 66,336 rows identical; `H_OUTER 3e201d01…` | G17 |
| inner CV splits | 59,616 rows; `H_INNERCV 64284fda…` | G18 |
| final inner split | 6,720 rows; `H_INNERFINAL 7ae98adc…` | G18 |
| K plan / SMOTE k plan | identical scientific fields; `H_PLAN 476eeb46…` | G18 |
| feature package | `FP_PACKAGE 610441e2d01b0558e177efc989f63721e788318cd27f90fbfe3d8c2b52009940` | G10 |
| E03 fingerprints | 16 of 16 identical | G09 |
| positions × horizons | GK/DEF/MID/FWD × RS1/RS1_2/RS1_3/RS1_5 → 16 datasets, 64 cells | G19 |
| algorithms | LOGREG, RF, XGB, MLP — same grids, same tuning criterion, same tie-breaks | design |
| metric definitions and routes | identical; routes 13.1, 13.2.1, 13.2.2, 13.2.3 preserved | G20-G23 |
| feature-family map | 65 features, 6 families, taxonomy v2, byte-identical | design |

PLAN §19.1 explicitly excludes **the environment** from this list.

PLAN §7.3 exempts free-text, audit and provenance columns from byte-equality, and PLAN §7.4
states that selected feature sets, hyperparameters, imbalance arms, best algorithms, every CV
and TEST metric, predictions, SHAP values, misclassification patterns and H1/H2 outcomes
"are never forced to match … Differing results are the object of study, never a compatibility
failure." **Every difference reported in this document is therefore a result, not a defect.**

## 4. Harmonization methodology

### 4.1 Canonical metric identity

E09 and E10 quantities carry **identical metric names and identical definitions** in both arms
and require no crosswalk. The E11 overall-horizon quantities do: the two arms serialize them
under different column names. Each mapping assigns a `canonical_metric_id` that both arms'
columns resolve to, together with the route, the scope, the dimensional structure, the
mathematical formula, both implementations, the input-artefact lineage, the required
transformation, the semantic-equivalence class and the cardinality.

Crosswalk shape: **33 mappings** — E11 7, E12 12, E13 8, E17 6. **25** are exact semantic
equivalences; **8** are equivalent-after-explicit-transformation, and all 8 are in E13 and all 8
are coordinate transformations. **0 ambiguous**, **0 unmatched**.

### 4.2 Which mappings feed a pre-registered E19 comparison

Only four. E12, E13 and E17 are within-representation descriptives and are **not** in the
PLAN §19.3 comparison table.

| Mapping | RAW name | NORMALIZED name | Canonical id | Route | Tier |
|:---|:---|:---|:---|:---|:---|
| E11-05 | `roc_auc_macro_stratified` | `macro_roc_auc_strat` | `roc_auc_strat` | 13.2.2 | **CO-PRIMARY** |
| E11-06 | `average_precision_macro_stratified` | `macro_average_precision_strat` | `average_precision_strat` | 13.2.3 | **CO-PRIMARY** |
| E11-07 | `average_precision_macro_baseline` | `macro_average_precision_baseline_strat` | `average_precision_baseline_strat` | 13.2.3 | **CO-PRIMARY baseline (mandatory)** |
| E11-03 | `f1` | `pooled_f1` | `pooled_f1` | 13.2.1 | SECONDARY |

### 4.3 Coordinate transformations and route ambiguity

All 8 coordinate transformations are in E13 and none of them feeds a pre-registered comparison.
**Route ambiguity was resolved before execution, not during it:** route labels (13.1, 13.2.1,
13.2.2, 13.2.3) are carried on every row of every E19 table, a comparison is never made across
routes, and the crosswalk's `disambiguation_rule` column records how each potentially ambiguous
quantity was assigned. Zero mappings remained ambiguous.

Two further **coordinate-label** harmonizations were required at join time and are recorded
rather than applied silently:

1. **pooled scope label.** The cross-position pooled scope is `POOLED` in the RAW SHAP artefacts
   and `ALL` in the NORMALIZED ones. A rename-only map `{ALL → POOLED}` was applied to
   `family_rank_percentile_summary`, `family_topk_frequency` and `family_selection_frequency`
   before joining. No value was altered. Without it the join produced 36 spurious rows instead
   of the correct 30.
2. **H2B labels (supplementary only).** RAW writes `vs ADVANCED_PERFORMANCE` where NORMALIZED
   writes `vs_ADVANCED_PERFORMANCE`; and the RAW artefact still carries the stale version-1
   column *name* `family_rank_of_7` while the NORMALIZED artefact carries `family_rank_of_6`.
   Both are ranks inside the same six-family taxonomy-v2 landscape — only the RAW column name is
   stale, which the RAW master's Appendix C.2 no-stale-results audit already records. Both are
   read as `family_rank`.

### 4.4 The complete 33-mapping crosswalk

| Mapping | Stage | RAW name | NORMALIZED name | Canonical id | Route | Transformation | Equivalence class | Pre-registered E19 use |
|:---|:---|:---|:---|:---|:---|:---|:---|:---|
| E11-01 | E11 | precision | pooled_precision | pooled_precision | 13.2.1 | none - rename only | EXACT_SEMANTIC_EQUIVALENCE | no - descriptive companion of the secondary |
| E11-02 | E11 | recall | pooled_recall | pooled_recall | 13.2.1 | none - rename only | EXACT_SEMANTIC_EQUIVALENCE | no - descriptive companion of the secondary |
| E11-03 | E11 | f1 | pooled_f1 | pooled_f1 | 13.2.1 | none - rename only | EXACT_SEMANTIC_EQUIVALENCE | YES at class=macro - SECONDARY, PLAN 19.3 row 3 (pooled Macro F1) |
| E11-04 | E11 | accuracy | pooled_accuracy | pooled_accuracy | 13.2.1 | none - rename only | EXACT_SEMANTIC_EQUIVALENCE | no - descriptive companion of the secondary |
| E11-05 | E11 | roc_auc_macro_stratified | macro_roc_auc_strat | roc_auc_strat | 13.2.2 | none - rename only | EXACT_SEMANTIC_EQUIVALENCE | YES - CO-PRIMARY, PLAN 19.3 overall-horizon row |
| E11-06 | E11 | average_precision_macro_stratified | macro_average_precision_strat | average_precision_strat | 13.2.3 | none - rename only | EXACT_SEMANTIC_EQUIVALENCE | YES - CO-PRIMARY, PLAN 19.3 overall-horizon row |
| E11-07 | E11 | average_precision_macro_baseline | macro_average_precision_baseline_strat | average_precision_baseline_strat | 13.2.3 | none - rename only | EXACT_SEMANTIC_EQUIVALENCE | YES - CO-PRIMARY baseline, mandatory under PLAN 14.3 route 3 |
| E12-01 | E12 | accuracy_rank | rank__accuracy | rank__accuracy | 13.1 | none - rename only | EXACT_SEMANTIC_EQUIVALENCE | no - within-representation descriptive (PLAN 15), outside the E19 comparison table |
| E12-02 | E12 | precision_rank | rank__macro_precision | rank__macro_precision | 13.1 | none - rename only | EXACT_SEMANTIC_EQUIVALENCE | no - within-representation descriptive (PLAN 15), outside the E19 comparison table |
| E12-03 | E12 | recall_rank | rank__macro_recall | rank__macro_recall | 13.1 | none - rename only | EXACT_SEMANTIC_EQUIVALENCE | no - within-representation descriptive (PLAN 15), outside the E19 comparison table |
| E12-04 | E12 | f1_rank | rank__macro_f1 | rank__macro_f1 | 13.1 | none - rename only | EXACT_SEMANTIC_EQUIVALENCE | no - within-representation descriptive (PLAN 15), outside the E19 comparison table |
| E12-05 | E12 | roc_auc_rank | rank__macro_roc_auc | rank__macro_roc_auc | 13.1 | none - rename only | EXACT_SEMANTIC_EQUIVALENCE | no - within-representation descriptive (PLAN 15), outside the E19 comparison table |
| E12-06 | E12 | average_precision_rank | rank__macro_average_precision | rank__macro_average_precision | 13.1 | none - rename only | EXACT_SEMANTIC_EQUIVALENCE | no - within-representation descriptive (PLAN 15), outside the E19 comparison table |
| E12-07 | E12 | roc_auc_rank | rank__macro_roc_auc_strat | rank__roc_auc_strat | 13.2.2 | none - rename only | EXACT_SEMANTIC_EQUIVALENCE | no - within-representation descriptive (PLAN 15), outside the E19 comparison table |
| E12-08 | E12 | average_precision_rank | rank__macro_average_precision_strat | rank__average_precision_strat | 13.2.3 | none - rename only | EXACT_SEMANTIC_EQUIVALENCE | no - within-representation descriptive (PLAN 15), outside the E19 comparison table |
| E12-09 | E12 | pooled_accuracy_rank | rank__pooled_accuracy | rank__pooled_accuracy | 13.2.1 | none - rename only | EXACT_SEMANTIC_EQUIVALENCE | no - within-representation descriptive (PLAN 15), outside the E19 comparison table |
| E12-10 | E12 | pooled_precision_rank | rank__pooled_precision | rank__pooled_precision | 13.2.1 | none - rename only | EXACT_SEMANTIC_EQUIVALENCE | no - within-representation descriptive (PLAN 15), outside the E19 comparison table |
| E12-11 | E12 | pooled_recall_rank | rank__pooled_recall | rank__pooled_recall | 13.2.1 | none - rename only | EXACT_SEMANTIC_EQUIVALENCE | no - within-representation descriptive (PLAN 15), outside the E19 comparison table |
| E12-12 | E12 | pooled_f1_rank | rank__pooled_f1 | rank__pooled_f1 | 13.2.1 | none - rename only | EXACT_SEMANTIC_EQUIVALENCE | no - within-representation descriptive (PLAN 15), outside the E19 comparison table |
| E13-01 | E13 | <base>_delta_RS1_to_<H> where base=roc_auc | delta_vs_RS1__macro_roc_auc | delta_vs_RS1__macro_roc_auc | 13.1 | parse the contrast <H> out of the RAW metric name "<base>_delta_RS1_to_<H>", write it to the horizon column, and reconstruct dataset_id = "<position>_<H>" for per-position rows. Deterministic and information-preserving in both directions. | EQUIVALENT_AFTER_EXPLICIT_TRANSFORMATION | no - H1 within-representation evidence (PLAN 16.3), outside the E19 table |
| E13-02 | E13 | <base>_delta_RS1_to_<H> where base=roc_auc | delta_vs_RS1__macro_roc_auc_strat | delta_vs_RS1__roc_auc_strat | 13.2.2 | parse the contrast <H> out of the RAW metric name "<base>_delta_RS1_to_<H>", write it to the horizon column, and reconstruct dataset_id = "<position>_<H>" for per-position rows. Deterministic and information-preserving in both directions. | EQUIVALENT_AFTER_EXPLICIT_TRANSFORMATION | no - H1 within-representation evidence (PLAN 16.3), outside the E19 table |
| E13-03 | E13 | <base>_delta_RS1_to_<H> where base=average_precision | delta_vs_RS1__macro_average_precision | delta_vs_RS1__macro_average_precision | 13.1 | parse the contrast <H> out of the RAW metric name "<base>_delta_RS1_to_<H>", write it to the horizon column, and reconstruct dataset_id = "<position>_<H>" for per-position rows. Deterministic and information-preserving in both directions. | EQUIVALENT_AFTER_EXPLICIT_TRANSFORMATION | no - H1 within-representation evidence (PLAN 16.3), outside the E19 table |
| E13-04 | E13 | <base>_delta_RS1_to_<H> where base=average_precision | delta_vs_RS1__macro_average_precision_strat | delta_vs_RS1__average_precision_strat | 13.2.3 | parse the contrast <H> out of the RAW metric name "<base>_delta_RS1_to_<H>", write it to the horizon column, and reconstruct dataset_id = "<position>_<H>" for per-position rows. Deterministic and information-preserving in both directions. | EQUIVALENT_AFTER_EXPLICIT_TRANSFORMATION | no - H1 within-representation evidence (PLAN 16.3), outside the E19 table |
| E13-05 | E13 | <base>_delta_RS1_to_<H> where base=pooled_accuracy | delta_vs_RS1__pooled_accuracy | delta_vs_RS1__pooled_accuracy | 13.2.1 | parse the contrast <H> out of the RAW metric name "<base>_delta_RS1_to_<H>", write it to the horizon column, and reconstruct dataset_id = "<position>_<H>" for per-position rows. Deterministic and information-preserving in both directions. | EQUIVALENT_AFTER_EXPLICIT_TRANSFORMATION | no - H1 within-representation evidence (PLAN 16.3), outside the E19 table |
| E13-06 | E13 | <base>_delta_RS1_to_<H> where base=pooled_precision | delta_vs_RS1__pooled_precision | delta_vs_RS1__pooled_precision | 13.2.1 | parse the contrast <H> out of the RAW metric name "<base>_delta_RS1_to_<H>", write it to the horizon column, and reconstruct dataset_id = "<position>_<H>" for per-position rows. Deterministic and information-preserving in both directions. | EQUIVALENT_AFTER_EXPLICIT_TRANSFORMATION | no - H1 within-representation evidence (PLAN 16.3), outside the E19 table |
| E13-07 | E13 | <base>_delta_RS1_to_<H> where base=pooled_recall | delta_vs_RS1__pooled_recall | delta_vs_RS1__pooled_recall | 13.2.1 | parse the contrast <H> out of the RAW metric name "<base>_delta_RS1_to_<H>", write it to the horizon column, and reconstruct dataset_id = "<position>_<H>" for per-position rows. Deterministic and information-preserving in both directions. | EQUIVALENT_AFTER_EXPLICIT_TRANSFORMATION | no - H1 within-representation evidence (PLAN 16.3), outside the E19 table |
| E13-08 | E13 | <base>_delta_RS1_to_<H> where base=pooled_f1 | delta_vs_RS1__pooled_f1 | delta_vs_RS1__pooled_f1 | 13.2.1 | parse the contrast <H> out of the RAW metric name "<base>_delta_RS1_to_<H>", write it to the horizon column, and reconstruct dataset_id = "<position>_<H>" for per-position rows. Deterministic and information-preserving in both directions. | EQUIVALENT_AFTER_EXPLICIT_TRANSFORMATION | no - H1 within-representation evidence (PLAN 16.3), outside the E19 table |
| E17-01 | E17 | f1_friedman_statistic | friedman_statistic__macro_f1 | friedman_statistic__macro_f1 | 13.1 | none - rename only | EXACT_SEMANTIC_EQUIVALENCE | no - the ALGORITHM-comparison question; PLAN 19.4/19.5 forbid an inferential representation-level test |
| E17-02 | E17 | f1_friedman_p_raw | friedman_p_raw__macro_f1 | friedman_p_raw__macro_f1 | 13.1 | none - rename only | EXACT_SEMANTIC_EQUIVALENCE | no - the ALGORITHM-comparison question; PLAN 19.4/19.5 forbid an inferential representation-level test |
| E17-03 | E17 | f1_friedman_p_holm | friedman_p_holm_adjusted__macro_f1 | friedman_p_holm__macro_f1 | 13.1 | none - rename only | EXACT_SEMANTIC_EQUIVALENCE | no - the ALGORITHM-comparison question; PLAN 19.4/19.5 forbid an inferential representation-level test |
| E17-04 | E17 | roc_auc_friedman_statistic | friedman_statistic__macro_roc_auc | friedman_statistic__macro_roc_auc | 13.1 | none - rename only | EXACT_SEMANTIC_EQUIVALENCE | no - the ALGORITHM-comparison question; PLAN 19.4/19.5 forbid an inferential representation-level test |
| E17-05 | E17 | roc_auc_friedman_p_raw | friedman_p_raw__macro_roc_auc | friedman_p_raw__macro_roc_auc | 13.1 | none - rename only | EXACT_SEMANTIC_EQUIVALENCE | no - the ALGORITHM-comparison question; PLAN 19.4/19.5 forbid an inferential representation-level test |
| E17-06 | E17 | roc_auc_friedman_p_holm | friedman_p_holm_adjusted__macro_roc_auc | friedman_p_holm__macro_roc_auc | 13.1 | none - rename only | EXACT_SEMANTIC_EQUIVALENCE | no - the ALGORITHM-comparison question; PLAN 19.4/19.5 forbid an inferential representation-level test |

## 5. E19 methods

### 5.1 Direction

```
DELTA = NORMALIZED - RAW
```

positive → NORMALIZED higher · negative → RAW higher · zero → identical. Fixed once, used in
every table, figure, summary and sentence. Validator gate V09 re-derives `normalized - raw`
numerically for every published delta to a tolerance of 1e-12 and re-reads every
`direction_definition` label; a reversed direction anywhere is a hard FAIL.

### 5.2 Pre-execution gates

40 mandatory gates were evaluated before any comparison was computed:
**38 PASS / 0 FAIL / 2 NOTE**. The rule applied was that a failing
mandatory gate stops H3 rather than producing a partial execution. Full report:
`PRE_E19_GATE_REPORT.md`.

The two NOTE rows are `cv_plan.csv` and `smote_neighborhood.csv`, which differ **only** in the
free-text `reason` column while every scientific field and the structural hash `H_PLAN` match.
PLAN §7.3 exempts free-text columns from byte-equality.

### 5.3 What was computed

Every level of PLAN §19.3, in full: the co-primary comparison at the overall-horizon level (16
cells per metric, with the mandatory AP prevalence baseline) and at the matched-cell level (all
64 cells per metric); the secondary pooled Macro F1 and the matched-cell precision/recall/F1 per
class and macro; per-class comparisons on both co-primary metrics; per-position, per-horizon and
per-algorithm breakdowns; the CV comparison (mean and SD per cell, with delta and sign); the
selected-feature comparison (Jaccard, unique features, stability, family composition); the
configuration comparison; the SHAP comparison; and the extreme-error comparison. E17 is reported
side by side as context.

### 5.4 The eight PLAN §19.4 descriptive summaries

For each co-primary metric separately and for the secondary metric separately: (1) the paired
delta for every matched cell; (2) the paired delta for every overall-horizon cell; (3) the mean
and median delta; (4) the number and proportion of positive deltas; (5) the delta at each
horizon for each algorithm; (6) direction consistency across algorithms; (7) items 1-6 per
metric; (8) an explicit statement wherever the two co-primary metrics disagree.

**The two co-primary metrics are never collapsed into one score.** Where they disagree, the
disagreement is reported as the finding.

### 5.5 Explicit exclusions

No representation-level inferential test, p-value, confidence interval or effect size. No
post-hoc tuning, retraining, refitting, re-selection or re-evaluation. No change to any
representation-specific verdict. No combined or composite score. No counting threshold, minimum
delta or majority-of-cells rule. No cell dropped for being unfavourable. No causal claim.

### 5.6 SHAP comparison rule

Raw SHAP magnitudes (`importance_sum`) are **never** subtracted or compared across
representations: the two arms attribute importance over differently scaled inputs, so a
magnitude difference would not be semantically interpretable. Only scale-free quantities are
compared — within-cell rank percentiles, Top-k incidence, Spearman rank correlation, family rank
within a cell, and family-versus-family contrasts on the percentile scale. Features eligible in
only one arm are flagged (`comparable_both_arms`) and excluded from gain/loss statements while
still being published. Component D **membership** is representation-independent and was taken
from the NORMALIZED `component_d_members.csv` because RAW publishes no frozen `component_d_*`
artefact; each arm's percentiles come from its own frozen rank artefacts, and the asymmetry is
recorded in the table's `membership_source` column.

### 5.7 Misclassification comparison basis

The frozen E16 artefacts are limited to `tables/TABLE_H_misclassification.csv` and
`figures/H2_error_counts.png`; `extreme_errors.csv` and `error_case_files/` are stage artefacts
outside the freeze. The player-level comparison was therefore derived from the **frozen
sealed-TEST predictions** (64 prediction files per arm) — strictly stronger than comparing the
two extreme-error case lists. `y_true` was asserted identical player-by-player in every cell
before any transition was counted.

## 6. Primary results

### 6.1 The co-primary comparison at the overall-horizon level (route 13.2.2 / 13.2.3)

| metric | mean Δ | median Δ | min | max | positive | negative | prop. positive |
|:---|---:|---:|---:|---:|---:|---:|---:|
| position-stratified Macro ROC AUC | **-0.0020** | +0.0015 | -0.0349 | +0.0191 | 9 | 7 | 0.5625 |
| position-stratified Macro AP | **+0.0023** | -0.0006 | -0.0130 | +0.0276 | 8 | 8 | 0.5000 |

**The mandatory AP baseline.** The prevalence baseline for position-stratified Macro AP is a
property of the shared population and labels, and is therefore identical in both arms to within
3.6 × 10⁻¹³ (floating-point serialization) in all 16 cells: 0.3373 at RS1, 0.3374 at RS1_2,
0.3391 at RS1_3, 0.3394 at RS1_5. Because the baseline is common, the delta in AP and the delta
in AP-above-baseline are numerically identical; both are published in
`TABLE_J2b_ap_baseline_and_lift.csv`.

Full 16-cell table with both arms' values and the baseline: [Appendix A1](#a1-overall-horizon-co-primary-and-secondary-16-cells).

### 6.2 The co-primary comparison at the matched-cell level (route 13.1)

| metric | mean Δ | median Δ | min | max | positive | negative | prop. positive |
|:---|---:|---:|---:|---:|---:|---:|---:|
| Macro ROC AUC | **-0.0026** | +0.0018 | -0.0622 | +0.0905 | 33 | 31 | 0.5156 |
| Macro Average Precision | **+0.0034** | +0.0003 | -0.0700 | +0.1011 | 32 | 32 | 0.5000 |

All 64 paired deltas per metric are published individually in
[Appendix A2](#a2-all-64-matched-cells) and in `TABLE_J1_coprimary_matched_cells.csv`. None was
dropped, smoothed or aggregated away.

### 6.3 Where the two co-primary metrics disagree (PLAN §19.4 item 8)

| scope | both favour NORMALIZED | both favour RAW | **the two metrics disagree** |
|:---|---:|---:|---:|
| the 64 matched cells | 24 | 23 | **17** |
| the 16 overall-horizon cells | 5 | 4 | **7** |

Per-cell agreement labels are in `TABLE_J4_coprimary_agreement_cells.csv` and
`TABLE_J4b_coprimary_agreement_overall.csv`.

### 6.4 Direction consistency across algorithms (PLAN §19.4 item 6)

**0 of 8** horizon × co-primary-metric combinations show all four algorithms agreeing
on the sign of the representation effect.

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

## 7. H3 evidence in full

### 7.1 By position (64 matched cells)

| position | mean Δ AUC | + / − | mean Δ AP | + / − |
|:---|---:|:---:|---:|:---:|
| GK | -0.0021 | 9 / 7 | +0.0159 | 10 / 6 |
| DEF | **+0.0064** | 13 / 3 | **+0.0128** | 11 / 5 |
| MID | -0.0075 | 6 / 10 | +0.0056 | 8 / 8 |
| FWD | -0.0073 | 5 / 11 | **-0.0208** | 3 / 13 |

### 7.2 By algorithm (64 matched cells)

| algorithm | mean Δ AUC | + / − | mean Δ AP | + / − |
|:---|---:|:---:|---:|:---:|
| LOGREG | +0.0007 | 8 / 8 | -0.0077 | 6 / 10 |
| RF | -0.0041 | 8 / 8 | -0.0040 | 6 / 10 |
| XGB | **+0.0051** | 10 / 6 | **+0.0156** | 11 / 5 |
| MLP | -0.0122 | 7 / 9 | +0.0097 | 9 / 7 |

### 7.3 By horizon, by position × horizon, and every other breakdown

The complete set of 85 pre-registered descriptive summaries — by position, by horizon, by
algorithm, and by position × horizon, for each co-primary metric separately — is in
[Appendix A3](#a3-all-delta-summaries) and `TABLE_J3_delta_summaries.csv`.

### 7.4 Algorithm leadership

The leading algorithm changes between the two representations in **14 of 40** leadership
comparisons (32 per-dataset, 8 overall-horizon); XGBoost gains the lead in nine of them. This is
recorded descriptively and carries no H3 weight: [Appendix A11](#a11-algorithm-leadership).

## 8. Robustness — cross-validation versus sealed TEST

CV and sealed TEST are **never mixed in the same estimator**. They are reported side by side.

| estimator | metric | mean Δ | median Δ | + / − |
|:---|:---|---:|---:|:---:|
| CV (shared outer folds) | Macro ROC AUC | +0.0036 | — | 37 / 27 |
| CV (shared outer folds) | Macro Average Precision | +0.0034 | — | 36 / 28 |
| sealed TEST | Macro ROC AUC | -0.0026 | +0.0018 | 33 / 31 |
| sealed TEST | Macro Average Precision | +0.0034 | +0.0003 | 32 / 32 |

Cross-validation is mildly **more** favourable to the normalized representation than the sealed
TEST set is, on both co-primary metrics. The two estimators agree on the **sign** of the
representation effect in only **22 of 64** cells for ROC AUC and **26 of 64** for AP. That
disagreement is itself a robustness finding: it argues against reading any individual cell's
delta as a stable property of the representation. Full CV summaries:
[Appendix A4](#a4-cross-validation-summaries); per-cell CV/TEST agreement:
`TABLE_J7_cv_vs_test_agreement.csv`.

## 9. Secondary and per-class results

### 9.1 Secondary — pooled Macro F1 (route 13.2.1, mapping E11-03)

mean Δ **-0.0057**, median -0.0037, **4 of 16** cells positive. On hard-label
agreement the unadjusted representation is ahead more often than not. F1 is secondary under
PLAN §19.3 and carries **no weight in the H3 decision**; it is reported because the protocol
requires every pre-registered level to be reported.

### 9.2 Per class, both co-primary metrics

| class | mean Δ ROC AUC | mean Δ AP | TEST support per cell |
|:---|---:|---:|:---|
| Regular | -0.0063 | -0.0036 | large |
| Elite | +0.0035 | -0.0023 | moderate |
| Superstar | -0.0051 | **+0.0161** | **2-5 positive cases** |

> **Support caveat, mandatory wherever a Superstar number is quoted.** The Superstar class has
> 74 players in total and 2-5 positive cases per sealed-TEST cell. The Superstar AP delta is the
> largest per-class movement in either direction, and the per-cell ranges on Superstar
> precision, recall and F1 reach ±0.5 and ±0.67 — these are single-case movements, not a stable
> representation effect.

Complete per-class and secondary summaries: [Appendix A5](#a5-per-class-and-secondary-summaries).

## 10. Feature-selection differences

Reported as a **mechanism-level description**, never as a causal explanation of the performance
differences.

| evidence | value |
|:---|:---|
| mean Jaccard of the final selected sets | **0.9627** |
| minimum Jaccard | 0.8421 (GK_RS1) |
| datasets selecting an identical final set | **8 of 16** |
| total selections | RAW 484, NORMALIZED 494 |
| features selected by exactly one arm | 3 RAW-only, 13 NORMALIZED-only |
| family-composition totals | ADVANCED_PERFORMANCE +7, TRADITIONAL_OUTPUT +3, all other families 0 |
| selection stability | 559 feature-dataset rows; identical retention in 484; mean \|Δ frac_retained\| 0.0288 |
| correlation pruning | 14 correlated pairs considered; RAW 13 decisions, NORMALIZED 12; **3 differ** |
| configuration agreement | same `config_id` 13/64, same imbalance arm 51/64, same hyperparameters 14/64, identical `feature_set_sha` 32/64 |

The three pruning differences are: `DEF_RS1_5 Crosses per 90 ~ xA per 90` (NORMALIZED prunes at
\|r\|=0.9021, keeping xA); `FWD_RS1_5 Non-penalty goals per 90 ~ xG per 90` (RAW prunes at 0.9028,
keeping non-penalty goals); `GK_RS1_2 Conceded goals per 90 ~ xG against per 90` (RAW prunes at
0.9012, keeping conceded goals). All three sit just above the shared pruning threshold, and in
each case the two arms' correlation estimates straddle it.

Full per-dataset overlap: [Appendix A6](#a6-feature-set-overlap). The exact 16 one-arm-only
selections: [Appendix A6b](#a6b-features-selected-by-exactly-one-representation).

## 11. Explainability differences

All comparisons are on the **scale-free rank-percentile** scale. Raw SHAP magnitudes are never
compared.

### 11.1 Per-cell agreement

| quantity | value |
|:---|:---|
| SHAP cells compared | 48 |
| mean Top-3 overlap | 2.29 of 3 |
| mean Top-5 overlap | 3.65 of 5 |
| mean Spearman ρ of within-cell rank percentiles | 0.774 (median 0.826, range 0.296-0.958) |
| cells with an identical rank-1 feature | **42 of 48** |

### 11.2 The six-family landscape

**The family prominence ordering does not change: 0 of 6 families change rank.**

| Family | RAW mean pct | NORM mean pct | Δ | RAW rank | NORM rank | rank changed |
|:---|---:|---:|---:|---:|---:|:---:|
| ADVANCED_PERFORMANCE | 0.4442 | 0.4351 | -0.0091 | 6 | 6 | False |
| CONTEXT_EXPOSURE | 0.5326 | 0.5363 | +0.0037 | 3 | 3 | False |
| DEVELOPMENT_TREND | 0.4527 | 0.4623 | +0.0097 | 5 | 5 | False |
| MARKET_VALUATION | 0.6241 | 0.6263 | +0.0021 | 1 | 1 | False |
| PHYSICAL_DEMOGRAPHIC | 0.5902 | 0.5962 | +0.0061 | 2 | 2 | False |
| TRADITIONAL_OUTPUT | 0.4785 | 0.4816 | +0.0031 | 4 | 4 | False |

MARKET_VALUATION leads the pooled landscape in both arms and PHYSICAL_DEMOGRAPHIC is second in
both; ADVANCED_PERFORMANCE is last in both.

### 11.3 By position

30 family × position rows. The midpoint side is stable in **29 of 30**, but the family **rank**
changes in **9**. The largest single move is `ADVANCED_PERFORMANCE` in DEF (rank 2 → 4,
Δ -0.0415) and in FWD (rank 5 → 6, Δ -0.0296); `PHYSICAL_DEMOGRAPHIC` loses the top spot
in MID to `MARKET_VALUATION`. Full table: [Appendix A8b](#a8b-family-standing-by-position).

### 11.4 ADVANCED versus TRADITIONAL

88 contrast levels, 60 comparable in both arms: the sign is **stable in 50** and **reverses in
10**. The reversals are nine individual cells plus one horizon-level row (RS1_5,
+0.0004 → −0.0039, a sign change on a near-zero quantity). At the **overall** level the contrast
is stable and negative in both arms (RAW -0.0301, NORMALIZED -0.0287), and at
the position level all four positions keep their sign. Full table:
[Appendix A14](#a14-advanced-versus-traditional-contrast).

### 11.5 Individual features and Component D

Of 65 features, 64 are comparable in both arms; `Accurate short / medium passes, %` is eligible
in the NORMALIZED arm only and is published but excluded from gain/loss statements. The midpoint
side is stable for **55 of 64**. Largest comparable movements: `clean_sheet_rate` +0.1214 (gain)
and `Accurate progressive passes, %` -0.2772 (loss).

**Component D** (16 members): the midpoint side is stable for **13 of 16** and the mean delta is
+0.0080 — the component's standing is essentially preserved under context adjustment. See
`TABLE_J21_component_d_members.csv`; membership provenance is recorded in §5.6.

**The five MARKET_VALUATION members** are in `TABLE_J24_market_members.csv`, and their paired
H2B-scope comparison is in `supplementary/` — see §17.

### 11.6 H2 and H2B verdicts are untouched

E19 does **not** retroactively change either arm's H2 or H2B label. Each representation's
explanation verdict stands exactly as frozen in its own article master. What E19 adds is the
**cross-representation stability** of those explanation patterns, which is a new result and not
a revision of an old one.

## 12. Misclassification differences

Derived from the frozen sealed-TEST predictions; `y_true` verified identical in every cell.

### 12.1 Extreme-error shapes (frozen E16 `TABLE_H`)

| shape | RAW | NORMALIZED | Δ |
|:---|---:|---:|---:|
| A | 38 | 49 | +11 |
| B | 174 | 184 | +10 |
| C | 168 | 168 | 0 |
| **total cases** | **380** | **401** | **+21** |

`n_test` is identical in all 192 rows, so the shape movement is a movement in error behaviour,
not in coverage.

### 12.2 Player-level transitions (6,736 paired player × cell predictions)

| transition | count |
|:---|---:|
| correct under both representations | 4688 |
| **RAW wrong → NORMALIZED correct** | **266** |
| **RAW correct → NORMALIZED wrong** | **301** |
| wrong under both, same predicted class | 1366 |
| wrong under both, different predicted class | 115 |
| **net change in correct predictions** | **-35** |

Context adjustment fixes 266 player-cells and breaks 301. The net movement of −35 out of 6,736
is consistent with the near-zero mean co-primary deltas, and it is the same story told at the
level of individual predictions.

### 12.3 Recurring hard cases

**239 players** are misclassified under **both** representations in at least one cell; **7 are
misclassified in all sixteen cells they appear in** — 4 Elite, 2 Superstar, 1 Regular. Four of
the seven are Elite players predicted Regular by both arms in every cell. These are
representation-invariant hard cases: the representation question does not reach them.

**232 distinct players** change error status in at least one cell (net positive for 83, net
negative for 105, net zero for 44). Per-group breakdown:
[Appendix A9](#a9-error-transitions-by-group); per-player detail in
`TABLE_J31_player_level_error_transitions.csv`,
`TABLE_J32_recurring_hard_cases.csv` and `TABLE_J32b_players_whose_error_status_changes.csv`.

> **No causal reading.** Changes in which players are misclassified are **not** attributed to
> the SHAP differences of §11 or to the feature-selection differences of §10. The three are
> reported side by side because the protocol requires each of them; no mechanism linking them
> was tested and none is claimed.

## 13. E17 context

Each arm's Friedman test asks whether the four **algorithms** differ within that representation.
The two arms' tests were deliberately **not combined into a representation-level test.**

| | RAW | NORMALIZED |
|:---|---:|---:|
| Friedman tests | 32 | 32 |
| significant after Holm | **1** | **0** |
| Nemenyi post-hoc runs | 1 | 0 |
| smallest Holm-adjusted p | 0.0105 | 0.2281 |

The single RAW exception is `FWD_RS1_3`, ROC AUC (Friedman statistic 17.16, raw p 0.00066, Holm
p 0.0105); it is not reproduced in the NORMALIZED arm. Side-by-side status across the 32 paired
tests: **31 "significant in neither"**, **1 "significant in RAW only"**.

**Why this is context and not inference.** PLAN §19.4 registers no inferential test for the
representation comparison. PLAN §19.5 records a documented ambiguity in the source NBA study:
its Friedman/Nemenyi procedure tests *algorithms*, not *representations*, and it "does not
attribute inferential significance to RAW-versus-adjusted differences". That ambiguity is
recorded here as a property of the source design — **not as an error we silently corrected**.

## 14. H3 verdict

### 14.1 The verdict, in the protocol's exact wording

> ## `mixed / partial evidence`

PLAN §19.4 defines this label as the case where *"the two co-primary metrics, the algorithms,
the horizons or the positions disagree materially"*.

### 14.2 The numerical basis

| criterion | value |
|:---|:---|
| mean Δ, overall-horizon position-stratified Macro ROC AUC | **-0.0020** |
| mean Δ, overall-horizon position-stratified Macro AP | **+0.0023** |
| mean Δ, matched-cell Macro ROC AUC | **-0.0026** |
| mean Δ, matched-cell Macro AP | **+0.0034** |
| co-primary direction disagreements, overall horizon | **7 of 16** |
| co-primary direction disagreements, matched cells | **17 of 64** |
| horizons with all four algorithms agreeing in sign | **0 of 8** |
| sign of the position mean Δ, ROC AUC | GK −, DEF **+**, MID −, FWD − |
| sign of the position mean Δ, AP | GK **+**, DEF **+**, MID **+**, FWD − |
| sign of the algorithm mean Δ, ROC AUC | LOGREG **+**, RF −, XGB **+**, MLP − |
| sign of the algorithm mean Δ, AP | LOGREG −, RF −, XGB **+**, MLP **+** |

A positive representation effect **is** present in identifiable places: AP is positive on
average at both levels; defenders are positive on both co-primary metrics and 13-of-16 positive
on ROC AUC; XGBoost is positive on both metrics and positive at all four horizons on
overall-horizon AP; and cross-validation leans positive on both metrics. But the two co-primary
metrics have **opposite mean signs at both levels**, they disagree cell-by-cell in 17 of 64 and
7 of 16 comparisons, no horizon shows four-way algorithm agreement on either metric, and DEF and
FWD have opposite signs on AP. That is exactly the pre-specified condition for
`mixed / partial evidence`, and neither `consistent evidence supporting H3` nor
`no evidence supporting H3` applies.

### 14.3 What was not used to reach it

No significance threshold. No arbitrary minimum Δ. No "majority of cells" rule. No combined
score across the two co-primary metrics. No inferential test of any kind. The decision used only
signs and the PLAN §19.4 agreement counts, which are themselves pre-registered descriptive
summaries. The full criteria evaluation is machine-readable in `audit/E19_H3_VERDICT.json`.

**Every underlying paired delta remains published** — 1,152 paired rows in
`data/E19_COMPARISON_LONG.csv`, plus the per-level tables.

## 15. Limitations

### L1 — same target, different representation

Both arms predict the **same** label for the **same** 2,101 players under the **same** split.
What differs is only how the input statistics are expressed. Any difference reported here is a
difference between two *representations of the same information*, not between two datasets, two
cohorts or two outcome definitions.

### L2 — forecast origin

The horizons RS1, RS1-2, RS1-3 and RS1-5 are **not forecasts made at the same career time**.
The forecast origin moves later as the horizon widens, so a longer horizon sees more of each
player's career before the prediction is made. Horizon-to-horizon differences inside either arm
must be read with that in mind. The property is identical in both arms, so it does not bias the
RAW-versus-NORMALIZED contrast — but it does mean that the per-horizon deltas reported here are
differences *between representations at a given origin*, never differences between forecasts
made at a common origin.

### L3 — outcome-window confounding

The realized outcome-window length `t` differs across the sample, and the class rates rise
steeply with it (Superstar 0.34% at `t=1` to 11.90% at `t=5`, a 35.0-fold difference; Elite
5.30% to 38.36%, a 7.24-fold difference). This is a genuine confounder for the absolute level of
any reported performance figure. **It applies identically to both arms, over the identical
population with the identical labels and the identical split, so it cannot explain any
RAW-versus-NORMALIZED difference reported in E19.** It constrains how the absolute numbers are
read, not how the paired deltas are read.

### L4 — how the NORMALIZED reference was constructed

The NORMALIZED representation's reference population is, for a given coarse position and
calendar season, the qualifying same-position player-season rows of that season pooled across
the eight universe competitions; there are no league-specific normalization parameters. That
same-position, same-season pooled reference was **not** built fold-specifically. Season rows
belonging to players who are in the sealed TEST set contribute to the reference distributions,
an estimated ≈5-6% of the season-row mass. This is described here
exactly as it was implemented. It is **not** called supervised leakage: no label, no outcome and
no TEST prediction entered the reference; what entered was unlabelled season-level statistics
from players who later appear in TEST. A fold-specific reference would have been the stricter
construction, and is the right design for any replication. Readers should treat the NORMALIZED
arm's absolute figures with this in mind, and should note that this limitation can only act in
the direction of *flattering* the NORMALIZED arm — which makes the observed absence of a
consistent NORMALIZED advantage more, not less, notable.

### L5 — no causal claim

E19 is a descriptive paired comparison of two frozen result sets. Nothing here establishes that
context adjustment *causes* any change in predictive performance, in which features get
selected, or in which features get attributed importance. Feature-selection differences and
SHAP differences are reported side by side with performance differences; they are **not**
offered as an explanation of them.

### L6 — no independent market-value claim

MARKET_VALUATION is partially overlapping with the target construct: `MV_STANDING`, `MV_ELITE`
and the Elite route-2 market-value rank conditions are measured inside the outcome window, and
market value is itself a market forecast of the same outcome. The prominence of the market
family — in either arm, and in the stability of that prominence across the two arms — therefore
cannot be read as evidence that market information adds independent predictive value. This
caveat must stay beside every market statement, including the supplementary H2B comparison.

### L7 — low Superstar support

The Superstar class carries only 74 players in total and 2-5 positive cases per sealed-TEST
cell. Every Superstar-specific number in this document — including the comparatively large
per-class AP delta — rests on that support and must carry the caveat wherever it is quoted. The
wide per-cell ranges on Superstar precision, recall and F1 (deltas reaching ±0.5 and ±0.67) are
a direct consequence of single-case movements, not of a stable representation effect.

### L8 — no inferential representation test

PLAN 19.4 registers **no** inferential test for the representation comparison, and states that
none will be added after the results are seen. None was added. There is no p-value, no
confidence interval and no effect-size test for any RAW-versus-NORMALIZED contrast in this
directory. The E17 Friedman/Nemenyi machinery tests **algorithms within a representation**, not
representations against each other, and its two arms are reported side by side as context only
— they were deliberately not combined into a representation-level test.

## 16. What can and cannot be claimed

### Can be claimed

1. That the two representations were compared **paired**, on an identical population, label
   set, split, fold structure, algorithm set and metric definition, with every difference
   confined to how the input statistics are expressed.
2. That across the pre-registered co-primary evidence the context-adjusted representation did
   **not** produce a broadly consistent improvement, and that the pre-specified interpretation
   label is therefore `mixed / partial evidence`.
3. That the direction of the representation effect **depends on the subgroup**, and the
   specific subgroups can be named: defenders and XGBoost lean positive, forwards and the
   multilayer perceptron lean negative, and the two co-primary metrics themselves disagree in
   17 of 64 matched cells.
4. That the two representations agree far more about **which features matter** than about
   **how well the model scores**: mean Jaccard 0.9627 on the selected sets, the same rank-1
   SHAP feature in 42 of 48 cells, and an unchanged six-family prominence ordering.
5. That the six-family explanatory landscape, the leading family, the ADV-versus-TRAD overall
   contrast and the positional explanation patterns are **stable under context adjustment**.
6. That a substantial set of players is misclassified under **both** representations — 239
   players in at least one cell, 7 in all sixteen — and that these are therefore
   representation-invariant hard cases.
7. That every one of these statements rests on published, individually recoverable paired
   deltas, with both source freeze roots re-verified before and after the comparison.

### Cannot be claimed

1. **No causal claim.** Not that context adjustment causes any performance change, nor that
   feature-selection or SHAP differences explain the performance differences.
2. **No significance claim.** No representation-level p-value, confidence interval or effect
   size exists; no E19 difference may be described as "significant", "non-significant" or
   "within noise".
3. **No incremental-value claim for any feature family.** No ablation was run in either arm, so
   neither H2 nor H2B supports a statement of the form "family X adds Y% performance".
4. **No independent market-value claim** (see L6).
5. **No claim that either representation is superior overall.** The pre-specified label is
   `mixed / partial evidence`, and the mean deltas on the two co-primary metrics point in
   opposite directions.
6. **No retroactive change to either arm's H1, H2 or H2B verdict.** E19 compares; it does not
   re-adjudicate. Each representation's own verdicts stand exactly as frozen.
7. **No claim that a differing value between the arms is an error.** PLAN 7.4: differing
   results are the object of study, never a compatibility failure.

## 17. Main text versus supplementary

### 17.1 Main text

| result | why it belongs in the main text |
|:---|:---|
| the H3 verdict `mixed / partial evidence` and its numerical basis (§14) | the answer to the third hypothesis |
| the overall-horizon co-primary comparison with the AP baseline (§6.1) | the pre-registered primary evidence |
| the 64-cell co-primary comparison (§6.2) | the pre-registered primary evidence |
| the co-primary metric disagreement (§6.3) | PLAN §19.4 requires it reported as a finding |
| heterogeneity by position and algorithm (§7.1-7.2) | the substantive shape of the H3 answer |
| the stability of the explanation landscape (§11.1-11.2) | the study's clearest positive cross-representation result |
| limitations L1-L8 (§15) | required beside the verdict |

### 17.2 Supplementary

| result | why it is supplementary |
|:---|:---|
| the secondary pooled Macro F1 comparison (§9.1) | secondary tier; no H3 weight |
| per-class comparisons (§9.2) | support-limited, especially Superstar |
| CV-versus-TEST agreement (§8) | robustness context |
| feature-selection and configuration differences (§10) | mechanism-level description, explicitly non-causal |
| per-cell SHAP detail and ADV-vs-TRAD reversals (§11.3-11.5) | detail behind the main-text landscape result |
| misclassification transitions (§12) | descriptive; no causal reading permitted |
| E17 side by side (§13) | context about algorithms, not representations |
| **the paired H2B comparison** | **outside the pre-registered E19 scope — see below** |
| algorithm-leadership changes (§7.4) | descriptive only |

### 17.3 The H2B boundary

The frozen spec states: *"H2B is NOT an E19 input under the current protocol. The paired
RAW-vs-NORMALIZED H2B comparison is made separately, after E19, from the two
h2b_market_valuation/ directories."*

That boundary is honoured exactly. The paired H2B comparison was computed **after** the E19
comparison, written to `supplementary/`, excluded from Table J and from
`data/E19_COMPARISON_LONG.csv` (validator gate V20), and labelled on every row:

> **SUPPLEMENTARY cross-representation interpretation; NOT part of the pre-registered H3
> decision rule. H2B is not an E19 input (frozen spec `h2b.e19_relation`).**

Its content, for completeness: the MARKET_VALUATION family holds **rank 1 in the pooled
landscape in both arms** (mean percentile 0.6241 → 0.6263); across the 24 paired contrast
levels — MKT−TRAD and MKT−ADV at the overall, position, horizon and algorithm levels — the sign
is **stable in 24 of 24**; and all five market members are compared in
`supplementary/H2B_S3_member_driver_comparison.csv`. Neither arm's H2B verdict was recomputed or
changed, and none of this affects the H3 verdict. **Limitation L6 applies to every sentence of
this paragraph.**

### 17.4 Findings stable across both representations

1. The six-family explanatory prominence **ordering** is unchanged (0 of 6 families change rank).
2. MARKET_VALUATION is the most prominent family in both arms — with limitation L6 attached.
3. The same feature is rank-1 in 42 of 48 SHAP cells; mean Spearman ρ 0.774.
4. The final selected feature sets are nearly the same (mean Jaccard 0.9627; 8 of 16 identical).
5. The ADVANCED-minus-TRADITIONAL contrast keeps its sign at the overall level and at all four
   positions.
6. Component D's standing is preserved (13 of 16 members keep their midpoint side).
7. A substantial core of hard cases is misclassified by both arms (239 players; 7 in all 16 cells).
8. Algorithm differences are almost entirely non-significant within **both** arms (31 of 32
   paired E17 tests significant in neither).
9. The prevalence baseline for AP is identical in both arms.

### 17.5 Representation-sensitive findings

1. The **sign** of the representation effect depends on which co-primary metric is read: ROC AUC
   mean negative, AP mean positive, at both levels.
2. It depends on **position**: DEF positive on both metrics; FWD negative on AP (3 of 16 cells
   positive).
3. It depends on **algorithm**: XGBoost positive on both metrics and at all four horizons on
   overall-horizon AP; LOGREG negative at all four horizons on overall-horizon AP; MLP the most
   negative on ROC AUC.
4. Which algorithm **leads** changes in 14 of 40 comparisons.
5. The selected hyperparameter configuration differs in 51 of 64 cells, and the imbalance arm
   agrees in only 51 of 64.
6. The ADVANCED-minus-TRADITIONAL contrast reverses sign in 10 of 60 comparable cell-level
   levels, and 9 of 30 family × position ranks change.
7. Which individual players are misclassified moves in both directions (266 fixed, 301 broken).
8. On the secondary pooled Macro F1 the unadjusted representation is ahead in 12 of 16 cells.

> **Neither category is overstated.** The stable findings are stable *in these data, under this
> design*; the representation-sensitive findings are differences *in point estimates with no
> inferential test attached*, and none of them may be described as significant or
> non-significant.

### 17.6 Implications for the Discussion

1. **Context adjustment is not a free improvement.** In this study it did not deliver a broadly
   consistent gain, and the two co-primary metrics disagreed about its direction. A paper that
   adopts a context-adjusted representation should justify it on grounds other than measured
   predictive gain — unless it can show a consistent gain in its own setting.
2. **Which metric you report changes the story.** Reporting a single headline metric would have
   produced a different-sounding H3 answer in either direction. The co-primary design is what
   exposed that, and it is a methodological result worth stating.
3. **Representation choice interacts with model family.** Gradient boosting benefited where
   logistic regression did not. A representation study that fixes one algorithm risks reporting
   an interaction as a main effect.
4. **Explanations are more portable than scores.** The two representations disagreed about
   performance far more than about which features matter. For applied use — scouting, recruitment
   screening — that stability is arguably the more useful property.
5. **A hard core resists both representations.** The 239 recurring hard cases, and the 7 wrong in
   every cell, point at a limit that is not a representation problem and will not be fixed by
   rescaling inputs.

## 18. Candidate manuscript tables

| # | candidate table | source | tier |
|:---|:---|:---|:---|
| T1 | H3 headline: both co-primary metrics at both levels, with mean / median / counts | `TABLE_J_representation_comparison.csv` (filter CO-PRIMARY) | main |
| T2 | the 16 overall-horizon cells, both arms, with the AP prevalence baseline | `TABLE_J2`, `TABLE_J2b` | main |
| T3 | co-primary agreement and disagreement counts | `TABLE_J4`, `TABLE_J4b` | main |
| T4 | heterogeneity by position and by algorithm | `TABLE_J3_delta_summaries.csv` | main |
| T5 | explanation stability: Jaccard, Top-k overlap, Spearman, family ranks | `TABLE_J11`, `TABLE_J15`, `TABLE_J17b` | main |
| S1 | all 64 matched-cell paired deltas | `TABLE_J1` | supplementary |
| S2 | secondary and per-class comparisons | `TABLE_J8`, `TABLE_J9` | supplementary |
| S3 | CV comparison and CV-vs-TEST sign agreement | `TABLE_J6`, `TABLE_J6b`, `TABLE_J7` | supplementary |
| S4 | feature-set overlap, unique selections, pruning, configurations | `TABLE_J11`-`TABLE_J14` | supplementary |
| S5 | SHAP per-cell and per-family detail | `TABLE_J15`-`TABLE_J28` | supplementary |
| S6 | misclassification transitions and recurring hard cases | `TABLE_J29`-`TABLE_J32b` | supplementary |
| S7 | E17 side by side | `TABLE_J33` | supplementary |
| S8 | the 33-mapping harmonization crosswalk | `METRIC_HARMONIZATION_CROSSWALK.csv` | supplementary |
| S9 | the paired H2B comparison | `supplementary/H2B_S1`-`S3` | supplementary, labelled outside H3 |

**Table J itself** — the authoritative representation-comparison table required by PLAN §20,
covering every level of §19.3 with the §19.4 descriptive summaries for both co-primary metrics —
is `tables/TABLE_J_representation_comparison.csv` and is reproduced in
[Appendix A16](#a16-table-j-in-full).

## 19. Candidate manuscript figures

Every figure traces to a named E19 table (validator gate V12); none is decorative.

| Figure | Source table(s) | What it shows |
|:---|:---|:---|
| J1_paired_test_performance.png | TABLE_J1_coprimary_matched_cells.csv | paired RAW vs NORMALIZED sealed-TEST macro ROC AUC and macro AP for all 64 matched cells, with the identity line; points above the line are cells where NORMALIZED is higher |
| J2_delta_by_horizon.png | TABLE_J1_coprimary_matched_cells.csv, TABLE_J2_coprimary_overall_horizon.csv | the representation delta on both co-primary metrics across the four horizons, one line per algorithm, at the matched-cell level (mean over the four positions) and at the overall-horizon level |
| J3_delta_by_position.png | TABLE_J1_coprimary_matched_cells.csv | mean representation delta by position and algorithm on both co-primary metrics |
| J4_delta_distribution_64_cells.png | TABLE_J1_coprimary_matched_cells.csv | every one of the 64 paired deltas, sorted, for each co-primary metric, with mean and median |
| J5_h3_heatmap.png | TABLE_J1_coprimary_matched_cells.csv | the full 64-cell H3 landscape: representation delta for every position x horizon x algorithm cell, one panel per co-primary metric |
| J6_overall_horizon_paired.png | TABLE_J2_coprimary_overall_horizon.csv, TABLE_J2b_ap_baseline_and_lift.csv | the 16 overall-horizon co-primary values for both representations across the four horizons, with the mandatory AP prevalence baseline |
| J7_cv_vs_test_delta.png | TABLE_J1_coprimary_matched_cells.csv, TABLE_J6_cv_comparison.csv | per-cell CV delta against sealed-TEST delta for both co-primary metrics; the two estimators are shown side by side and never combined |
| J8_feature_set_overlap.png | TABLE_J11_feature_set_overlap.csv | Jaccard similarity of the RAW and NORMALIZED final feature sets for each of the 16 datasets |
| J9_family_prominence.png | TABLE_J17b_family_standing_overall.csv, TABLE_J17_family_standing_by_position.csv | six-family explanatory prominence in both representations on the scale-free rank-percentile metric, pooled and by position |
| J10_shap_rank_agreement.png | TABLE_J15_shap_cell_agreement.csv | distribution of Spearman rank agreement and Top-3 / Top-5 overlap across the 48 SHAP cells |

Suggested main-text selection: **J1** (paired performance), **J5** (the H3 heatmap) and **J9**
(family prominence) — the primary result, its heterogeneity, and the stability result. The rest
are supplementary.

## 20. Provenance map

### 20.1 Source integrity

| item | value |
|:---|:---|
| RAW freeze root (before and after E19) | `01075d5141587b274587cbe5fc5ebe3c87b9e6cb1a545c69fea7f6307960b4a5` |
| NORMALIZED freeze root (before and after E19) | `5b236cb66fb2f9d13eada19f9e6028d5bb938279d042494176e5fd65e071e10f` |
| RAW artefacts verified | 249 / 249, 0 mismatches |
| NORMALIZED artefacts verified | 168 / 168, 0 mismatches |
| RAW article master SHA-256 | `4f35d636d0340ca8156e9aafb5f4cd839742abfde2f3b47bb79127e98e362320` |
| NORMALIZED article master SHA-256 | `9bc7b7843f769f44764cc73290ccd55e1657039ab04f1a55ed7c16516362991a` |
| harmonization validator | 40 PASS / 0 FAIL |
| pre-E19 gates | 38 PASS / 0 FAIL / 2 NOTE |
| E19 validation gates | 20 PASS / 0 FAIL |

### 20.2 Which E19 result comes from which frozen stage

| E19 result | RAW source | NORMALIZED source |
|:---|:---|:---|
| matched-cell co-primary, secondary, per-class | `04_raw_E11_E18/e18_freeze/results/` E10 tables | `SAGI_NORMALIZED_E10_E18/e18_freeze/results/` E10 tables |
| overall-horizon co-primary and AP baseline | E11 stratified metrics | E11 stratified metrics |
| CV comparison | E09 fold metrics | E09 fold metrics |
| feature selection, stability, pruning | E06-E07 artefacts | E06-E07 artefacts |
| configurations | E10 configuration artefacts | E10 configuration artefacts |
| SHAP rank percentiles and family standing | E14-E15 rank artefacts | E14-E15 rank artefacts |
| extreme-error shapes | E16 `TABLE_H_misclassification.csv` | E16 `TABLE_H_misclassification.csv` |
| player-level transitions | E10 `predictions/*_test_pred.csv` | E10 `predictions/*_test_pred.csv` |
| E17 context | E17 Friedman/Nemenyi artefacts | E17 Friedman/Nemenyi artefacts |
| H2B (supplementary) | `05_raw_H2B_market_valuation/tables/` | `h2b_market_valuation/tables/` |

### 20.3 Scripts

`e19_00_gates.py` → `e19_01_metrics.py` → `e19_02_features.py` → `e19_03_shap.py` →
`e19_04_errors_stats.py` → `e19_05_tablej_verdict.py` → `e19_06_figures.py` →
`e19_07_h2b_supplementary.py` → `e19_08_docs_a.py` → `e19_09_master.py` → `validate_e19.py` →
`e19_10_seal.py`. All in `scripts/`, all read-only with respect to both freezes and both article
masters. Hashes of every script and every E19 output are in
`provenance/E19_ARTEFACT_MANIFEST.csv`, and the E19 root hash is in `provenance/E19_FROZEN.txt`.

### 20.4 Environment

Python 3.11; pandas, numpy, scipy, matplotlib; every script run with `python -I`. PLAN §19.1
excludes the environment from the list of things that must be identical across the two arms.

---

## 21. Numerical appendices

### A1 — overall-horizon co-primary and secondary (16 cells)

Route 13.2.2 (ROC AUC), 13.2.3 (AP with baseline), 13.2.1 (pooled F1). Source: E11, both arms.

| Horizon | Algorithm | AUC RAW | AUC NORM | Δ AUC | AP RAW | AP NORM | Δ AP | AP baseline | F1 RAW | F1 NORM | Δ F1 |
|:---|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| RS1 | LOGREG | 0.7307 | 0.7256 | -0.0051 | 0.4668 | 0.4538 | -0.0130 | 0.3373 | 0.4077 | 0.4194 | +0.0117 |
| RS1 | RF | 0.7210 | 0.6862 | -0.0349 | 0.4722 | 0.4597 | -0.0125 | 0.3373 | 0.4665 | 0.4411 | -0.0254 |
| RS1 | XGB | 0.7262 | 0.7197 | -0.0064 | 0.4575 | 0.4679 | +0.0104 | 0.3373 | 0.4509 | 0.4361 | -0.0148 |
| RS1 | MLP | 0.7362 | 0.7405 | +0.0043 | 0.4727 | 0.4943 | +0.0216 | 0.3373 | 0.4370 | 0.4348 | -0.0022 |
| RS1_2 | LOGREG | 0.7236 | 0.7267 | +0.0031 | 0.4866 | 0.4785 | -0.0080 | 0.3374 | 0.4176 | 0.4325 | +0.0150 |
| RS1_2 | RF | 0.7507 | 0.7598 | +0.0090 | 0.4981 | 0.4962 | -0.0020 | 0.3374 | 0.4238 | 0.4746 | +0.0508 |
| RS1_2 | XGB | 0.7461 | 0.7530 | +0.0070 | 0.4966 | 0.4993 | +0.0027 | 0.3374 | 0.4505 | 0.4476 | -0.0028 |
| RS1_2 | MLP | 0.7449 | 0.7408 | -0.0041 | 0.4699 | 0.4585 | -0.0114 | 0.3374 | 0.4275 | 0.4230 | -0.0045 |
| RS1_3 | LOGREG | 0.7829 | 0.7737 | -0.0092 | 0.5385 | 0.5343 | -0.0042 | 0.3391 | 0.4868 | 0.4691 | -0.0177 |
| RS1_3 | RF | 0.8161 | 0.8201 | +0.0039 | 0.5415 | 0.5341 | -0.0074 | 0.3391 | 0.5041 | 0.4775 | -0.0266 |
| RS1_3 | XGB | 0.8138 | 0.8329 | +0.0191 | 0.5536 | 0.5812 | +0.0276 | 0.3391 | 0.5302 | 0.5292 | -0.0010 |
| RS1_3 | MLP | 0.8085 | 0.7826 | -0.0259 | 0.5202 | 0.5346 | +0.0143 | 0.3391 | 0.4901 | 0.4752 | -0.0149 |
| RS1_5 | LOGREG | 0.8340 | 0.8404 | +0.0064 | 0.5479 | 0.5446 | -0.0033 | 0.3394 | 0.5538 | 0.5436 | -0.0102 |
| RS1_5 | RF | 0.8869 | 0.8841 | -0.0028 | 0.6760 | 0.6769 | +0.0009 | 0.3394 | 0.6693 | 0.5660 | -0.1033 |
| RS1_5 | XGB | 0.8715 | 0.8734 | +0.0018 | 0.6485 | 0.6568 | +0.0083 | 0.3394 | 0.5463 | 0.6020 | +0.0556 |
| RS1_5 | MLP | 0.8214 | 0.8224 | +0.0011 | 0.5334 | 0.5469 | +0.0135 | 0.3394 | 0.5173 | 0.5165 | -0.0008 |

### A2 — all 64 matched cells

Route 13.1. Source: E10, both arms. Every paired delta, none omitted.

| Pos | Horizon | Algorithm | AUC RAW | AUC NORM | Δ AUC | AP RAW | AP NORM | Δ AP | co-primary agreement |
|:---|:---|:---|---:|---:|---:|---:|---:|---:|:---|
| GK | RS1 | LOGREG | 0.5291 | 0.6197 | +0.0905 | 0.4108 | 0.4240 | +0.0132 | both favour NORMALIZED |
| GK | RS1 | RF | 0.7438 | 0.7519 | +0.0081 | 0.5944 | 0.6400 | +0.0456 | both favour NORMALIZED |
| GK | RS1 | XGB | 0.7127 | 0.7193 | +0.0066 | 0.5010 | 0.6021 | +0.1011 | both favour NORMALIZED |
| GK | RS1 | MLP | 0.6770 | 0.6382 | -0.0388 | 0.4538 | 0.5463 | +0.0925 | co-primary metrics disagree |
| GK | RS1_2 | LOGREG | 0.5984 | 0.5530 | -0.0454 | 0.4442 | 0.4082 | -0.0360 | both favour RAW |
| GK | RS1_2 | RF | 0.7318 | 0.7088 | -0.0230 | 0.5487 | 0.5281 | -0.0206 | both favour RAW |
| GK | RS1_2 | XGB | 0.7291 | 0.7115 | -0.0176 | 0.5349 | 0.5357 | +0.0008 | co-primary metrics disagree |
| GK | RS1_2 | MLP | 0.6195 | 0.5748 | -0.0447 | 0.4240 | 0.4049 | -0.0190 | both favour RAW |
| GK | RS1_3 | LOGREG | 0.6527 | 0.6963 | +0.0437 | 0.4755 | 0.5230 | +0.0475 | both favour NORMALIZED |
| GK | RS1_3 | RF | 0.7950 | 0.8170 | +0.0220 | 0.6146 | 0.5920 | -0.0226 | co-primary metrics disagree |
| GK | RS1_3 | XGB | 0.7910 | 0.8070 | +0.0160 | 0.6061 | 0.6413 | +0.0352 | both favour NORMALIZED |
| GK | RS1_3 | MLP | 0.7347 | 0.7488 | +0.0142 | 0.5177 | 0.5320 | +0.0142 | both favour NORMALIZED |
| GK | RS1_5 | LOGREG | 0.8162 | 0.7570 | -0.0592 | 0.5741 | 0.5309 | -0.0432 | both favour RAW |
| GK | RS1_5 | RF | 0.9257 | 0.9445 | +0.0187 | 0.7568 | 0.8203 | +0.0635 | both favour NORMALIZED |
| GK | RS1_5 | XGB | 0.8659 | 0.8758 | +0.0099 | 0.6257 | 0.6349 | +0.0092 | both favour NORMALIZED |
| GK | RS1_5 | MLP | 0.7839 | 0.7491 | -0.0347 | 0.5425 | 0.5163 | -0.0262 | both favour RAW |
| DEF | RS1 | LOGREG | 0.7569 | 0.7601 | +0.0032 | 0.4432 | 0.4330 | -0.0102 | co-primary metrics disagree |
| DEF | RS1 | RF | 0.7542 | 0.7023 | -0.0519 | 0.4301 | 0.4217 | -0.0085 | both favour RAW |
| DEF | RS1 | XGB | 0.7571 | 0.7479 | -0.0093 | 0.4444 | 0.4508 | +0.0064 | co-primary metrics disagree |
| DEF | RS1 | MLP | 0.7499 | 0.7542 | +0.0043 | 0.4436 | 0.4370 | -0.0066 | co-primary metrics disagree |
| DEF | RS1_2 | LOGREG | 0.6907 | 0.7041 | +0.0134 | 0.4244 | 0.4335 | +0.0091 | both favour NORMALIZED |
| DEF | RS1_2 | RF | 0.7404 | 0.7649 | +0.0246 | 0.4178 | 0.4278 | +0.0100 | both favour NORMALIZED |
| DEF | RS1_2 | XGB | 0.7031 | 0.7302 | +0.0270 | 0.4049 | 0.4271 | +0.0222 | both favour NORMALIZED |
| DEF | RS1_2 | MLP | 0.7332 | 0.7606 | +0.0274 | 0.4617 | 0.4378 | -0.0238 | co-primary metrics disagree |
| DEF | RS1_3 | LOGREG | 0.7838 | 0.7905 | +0.0068 | 0.4648 | 0.4885 | +0.0236 | both favour NORMALIZED |
| DEF | RS1_3 | RF | 0.8218 | 0.8224 | +0.0006 | 0.4943 | 0.4884 | -0.0059 | co-primary metrics disagree |
| DEF | RS1_3 | XGB | 0.8025 | 0.8485 | +0.0459 | 0.4673 | 0.5279 | +0.0606 | both favour NORMALIZED |
| DEF | RS1_3 | MLP | 0.8159 | 0.8192 | +0.0033 | 0.5133 | 0.5564 | +0.0431 | both favour NORMALIZED |
| DEF | RS1_5 | LOGREG | 0.8064 | 0.8225 | +0.0162 | 0.4526 | 0.4900 | +0.0374 | both favour NORMALIZED |
| DEF | RS1_5 | RF | 0.8575 | 0.8674 | +0.0099 | 0.5456 | 0.5596 | +0.0141 | both favour NORMALIZED |
| DEF | RS1_5 | XGB | 0.8411 | 0.8466 | +0.0055 | 0.5096 | 0.5198 | +0.0102 | both favour NORMALIZED |
| DEF | RS1_5 | MLP | 0.8088 | 0.7840 | -0.0248 | 0.4477 | 0.4709 | +0.0232 | co-primary metrics disagree |
| MID | RS1 | LOGREG | 0.6848 | 0.6612 | -0.0236 | 0.4007 | 0.4059 | +0.0052 | co-primary metrics disagree |
| MID | RS1 | RF | 0.6772 | 0.6474 | -0.0298 | 0.4063 | 0.4062 | -0.0001 | both favour RAW |
| MID | RS1 | XGB | 0.6937 | 0.6971 | +0.0033 | 0.4297 | 0.4164 | -0.0133 | co-primary metrics disagree |
| MID | RS1 | MLP | 0.7209 | 0.7274 | +0.0065 | 0.4401 | 0.4521 | +0.0120 | both favour NORMALIZED |
| MID | RS1_2 | LOGREG | 0.7431 | 0.7382 | -0.0050 | 0.4513 | 0.4425 | -0.0088 | both favour RAW |
| MID | RS1_2 | RF | 0.7337 | 0.7565 | +0.0227 | 0.5006 | 0.4900 | -0.0106 | co-primary metrics disagree |
| MID | RS1_2 | XGB | 0.8011 | 0.7388 | -0.0622 | 0.5624 | 0.5376 | -0.0248 | both favour RAW |
| MID | RS1_2 | MLP | 0.7619 | 0.7479 | -0.0141 | 0.4861 | 0.4895 | +0.0034 | co-primary metrics disagree |
| MID | RS1_3 | LOGREG | 0.7675 | 0.7309 | -0.0366 | 0.4995 | 0.4875 | -0.0120 | both favour RAW |
| MID | RS1_3 | RF | 0.7734 | 0.7949 | +0.0216 | 0.4486 | 0.4603 | +0.0117 | both favour NORMALIZED |
| MID | RS1_3 | XGB | 0.8069 | 0.8005 | -0.0064 | 0.4888 | 0.4754 | -0.0134 | both favour RAW |
| MID | RS1_3 | MLP | 0.8199 | 0.7804 | -0.0396 | 0.5411 | 0.5619 | +0.0208 | co-primary metrics disagree |
| MID | RS1_5 | LOGREG | 0.8864 | 0.8815 | -0.0048 | 0.5841 | 0.5757 | -0.0084 | both favour RAW |
| MID | RS1_5 | RF | 0.9012 | 0.8973 | -0.0039 | 0.6001 | 0.6071 | +0.0070 | co-primary metrics disagree |
| MID | RS1_5 | XGB | 0.8817 | 0.8925 | +0.0108 | 0.5752 | 0.6261 | +0.0509 | both favour NORMALIZED |
| MID | RS1_5 | MLP | 0.8345 | 0.8758 | +0.0412 | 0.5079 | 0.5775 | +0.0695 | both favour NORMALIZED |
| FWD | RS1 | LOGREG | 0.7931 | 0.7904 | -0.0027 | 0.6274 | 0.5574 | -0.0700 | both favour RAW |
| FWD | RS1 | RF | 0.7424 | 0.7329 | -0.0095 | 0.5549 | 0.4854 | -0.0695 | both favour RAW |
| FWD | RS1 | XGB | 0.7330 | 0.7069 | -0.0261 | 0.4884 | 0.4856 | -0.0028 | both favour RAW |
| FWD | RS1 | MLP | 0.7534 | 0.7592 | +0.0057 | 0.5812 | 0.6019 | +0.0207 | both favour NORMALIZED |
| FWD | RS1_2 | LOGREG | 0.7609 | 0.7638 | +0.0029 | 0.6090 | 0.5928 | -0.0162 | co-primary metrics disagree |
| FWD | RS1_2 | RF | 0.7988 | 0.7655 | -0.0333 | 0.5582 | 0.5555 | -0.0027 | both favour RAW |
| FWD | RS1_2 | XGB | 0.7438 | 0.8286 | +0.0848 | 0.5047 | 0.5187 | +0.0140 | both favour NORMALIZED |
| FWD | RS1_2 | MLP | 0.7394 | 0.7062 | -0.0332 | 0.4584 | 0.4503 | -0.0081 | both favour RAW |
| FWD | RS1_3 | LOGREG | 0.8093 | 0.8091 | -0.0002 | 0.6523 | 0.6170 | -0.0353 | both favour RAW |
| FWD | RS1_3 | RF | 0.8628 | 0.8468 | -0.0159 | 0.6279 | 0.6026 | -0.0253 | both favour RAW |
| FWD | RS1_3 | XGB | 0.8451 | 0.8527 | +0.0075 | 0.6554 | 0.6850 | +0.0296 | both favour NORMALIZED |
| FWD | RS1_3 | MLP | 0.7932 | 0.7365 | -0.0568 | 0.4963 | 0.4772 | -0.0191 | both favour RAW |
| FWD | RS1_5 | LOGREG | 0.8073 | 0.8192 | +0.0119 | 0.5712 | 0.5518 | -0.0195 | co-primary metrics disagree |
| FWD | RS1_5 | RF | 0.9071 | 0.8811 | -0.0260 | 0.8160 | 0.7658 | -0.0502 | both favour RAW |
| FWD | RS1_5 | XGB | 0.9009 | 0.8865 | -0.0144 | 0.8374 | 0.8009 | -0.0364 | both favour RAW |
| FWD | RS1_5 | MLP | 0.8182 | 0.8068 | -0.0113 | 0.6092 | 0.5677 | -0.0416 | both favour RAW |

### A3 — all delta summaries

The complete PLAN §19.4 descriptive summaries at every grouping.

| Metric | Grouping | Group | n | mean Δ | median Δ | min Δ | max Δ | + | − | prop + |
|:---|:---|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| Macro ROC AUC | ALL | ALL | 64 | -0.0026 | +0.0018 | -0.0622 | +0.0905 | 33 | 31 | 0.516 |
| Macro ROC AUC | position | GK | 16 | -0.0021 | +0.0073 | -0.0592 | +0.0905 | 9 | 7 | 0.562 |
| Macro ROC AUC | position | DEF | 16 | +0.0064 | +0.0062 | -0.0519 | +0.0459 | 13 | 3 | 0.812 |
| Macro ROC AUC | position | MID | 16 | -0.0075 | -0.0049 | -0.0622 | +0.0412 | 6 | 10 | 0.375 |
| Macro ROC AUC | position | FWD | 16 | -0.0073 | -0.0104 | -0.0568 | +0.0848 | 5 | 11 | 0.312 |
| Macro ROC AUC | horizon | RS1 | 16 | -0.0040 | +0.0002 | -0.0519 | +0.0905 | 8 | 8 | 0.500 |
| Macro ROC AUC | horizon | RS1_2 | 16 | -0.0047 | -0.0095 | -0.0622 | +0.0848 | 7 | 9 | 0.438 |
| Macro ROC AUC | horizon | RS1_3 | 16 | +0.0016 | +0.0050 | -0.0568 | +0.0459 | 10 | 6 | 0.625 |
| Macro ROC AUC | horizon | RS1_5 | 16 | -0.0034 | +0.0008 | -0.0592 | +0.0412 | 8 | 8 | 0.500 |
| Macro ROC AUC | algorithm | LOGREG | 16 | +0.0007 | +0.0014 | -0.0592 | +0.0905 | 8 | 8 | 0.500 |
| Macro ROC AUC | algorithm | RF | 16 | -0.0041 | -0.0016 | -0.0519 | +0.0246 | 8 | 8 | 0.500 |
| Macro ROC AUC | algorithm | XGB | 16 | +0.0051 | +0.0061 | -0.0622 | +0.0848 | 10 | 6 | 0.625 |
| Macro ROC AUC | algorithm | MLP | 16 | -0.0122 | -0.0127 | -0.0568 | +0.0412 | 7 | 9 | 0.438 |
| Macro ROC AUC | position x horizon | GK_RS1 | 4 | +0.0166 | +0.0073 | -0.0388 | +0.0905 | 3 | 1 | 0.750 |
| Macro ROC AUC | position x horizon | GK_RS1_2 | 4 | -0.0327 | -0.0339 | -0.0454 | -0.0176 | 0 | 4 | 0.000 |
| Macro ROC AUC | position x horizon | GK_RS1_3 | 4 | +0.0240 | +0.0190 | +0.0142 | +0.0437 | 4 | 0 | 1.000 |
| Macro ROC AUC | position x horizon | GK_RS1_5 | 4 | -0.0163 | -0.0124 | -0.0592 | +0.0187 | 2 | 2 | 0.500 |
| Macro ROC AUC | position x horizon | DEF_RS1 | 4 | -0.0134 | -0.0030 | -0.0519 | +0.0043 | 2 | 2 | 0.500 |
| Macro ROC AUC | position x horizon | DEF_RS1_2 | 4 | +0.0231 | +0.0258 | +0.0134 | +0.0274 | 4 | 0 | 1.000 |
| Macro ROC AUC | position x horizon | DEF_RS1_3 | 4 | +0.0142 | +0.0050 | +0.0006 | +0.0459 | 4 | 0 | 1.000 |
| Macro ROC AUC | position x horizon | DEF_RS1_5 | 4 | +0.0017 | +0.0077 | -0.0248 | +0.0162 | 3 | 1 | 0.750 |
| Macro ROC AUC | position x horizon | MID_RS1 | 4 | -0.0109 | -0.0101 | -0.0298 | +0.0065 | 2 | 2 | 0.500 |
| Macro ROC AUC | position x horizon | MID_RS1_2 | 4 | -0.0146 | -0.0095 | -0.0622 | +0.0227 | 1 | 3 | 0.250 |
| Macro ROC AUC | position x horizon | MID_RS1_3 | 4 | -0.0153 | -0.0215 | -0.0396 | +0.0216 | 1 | 3 | 0.250 |
| Macro ROC AUC | position x horizon | MID_RS1_5 | 4 | +0.0108 | +0.0034 | -0.0048 | +0.0412 | 2 | 2 | 0.500 |
| Macro ROC AUC | position x horizon | FWD_RS1 | 4 | -0.0081 | -0.0061 | -0.0261 | +0.0057 | 1 | 3 | 0.250 |
| Macro ROC AUC | position x horizon | FWD_RS1_2 | 4 | +0.0053 | -0.0152 | -0.0333 | +0.0848 | 2 | 2 | 0.500 |
| Macro ROC AUC | position x horizon | FWD_RS1_3 | 4 | -0.0163 | -0.0081 | -0.0568 | +0.0075 | 1 | 3 | 0.250 |
| Macro ROC AUC | position x horizon | FWD_RS1_5 | 4 | -0.0100 | -0.0129 | -0.0260 | +0.0119 | 1 | 3 | 0.250 |
| Macro Average Precision | ALL | ALL | 64 | +0.0034 | +0.0003 | -0.0700 | +0.1011 | 32 | 32 | 0.500 |
| Macro Average Precision | position | GK | 16 | +0.0159 | +0.0112 | -0.0432 | +0.1011 | 10 | 6 | 0.625 |
| Macro Average Precision | position | DEF | 16 | +0.0128 | +0.0101 | -0.0238 | +0.0606 | 11 | 5 | 0.688 |
| Macro Average Precision | position | MID | 16 | +0.0056 | +0.0017 | -0.0248 | +0.0695 | 8 | 8 | 0.500 |
| Macro Average Precision | position | FWD | 16 | -0.0208 | -0.0193 | -0.0700 | +0.0296 | 3 | 13 | 0.188 |
| Macro Average Precision | horizon | RS1 | 16 | +0.0072 | +0.0026 | -0.0700 | +0.1011 | 8 | 8 | 0.500 |
| Macro Average Precision | horizon | RS1_2 | 16 | -0.0069 | -0.0084 | -0.0360 | +0.0222 | 6 | 10 | 0.375 |
| Macro Average Precision | horizon | RS1_3 | 16 | +0.0096 | +0.0130 | -0.0353 | +0.0606 | 9 | 7 | 0.562 |
| Macro Average Precision | horizon | RS1_5 | 16 | +0.0037 | +0.0081 | -0.0502 | +0.0695 | 9 | 7 | 0.562 |
| Macro Average Precision | algorithm | LOGREG | 16 | -0.0077 | -0.0095 | -0.0700 | +0.0475 | 6 | 10 | 0.375 |
| Macro Average Precision | algorithm | RF | 16 | -0.0040 | -0.0043 | -0.0695 | +0.0635 | 6 | 10 | 0.375 |
| Macro Average Precision | algorithm | XGB | 16 | +0.0156 | +0.0097 | -0.0364 | +0.1011 | 11 | 5 | 0.688 |
| Macro Average Precision | algorithm | MLP | 16 | +0.0097 | +0.0077 | -0.0416 | +0.0925 | 9 | 7 | 0.562 |
| Macro Average Precision | position x horizon | GK_RS1 | 4 | +0.0631 | +0.0691 | +0.0132 | +0.1011 | 4 | 0 | 1.000 |
| Macro Average Precision | position x horizon | GK_RS1_2 | 4 | -0.0187 | -0.0198 | -0.0360 | +0.0008 | 1 | 3 | 0.250 |
| Macro Average Precision | position x horizon | GK_RS1_3 | 4 | +0.0186 | +0.0247 | -0.0226 | +0.0475 | 3 | 1 | 0.750 |
| Macro Average Precision | position x horizon | GK_RS1_5 | 4 | +0.0008 | -0.0085 | -0.0432 | +0.0635 | 2 | 2 | 0.500 |
| Macro Average Precision | position x horizon | DEF_RS1 | 4 | -0.0047 | -0.0075 | -0.0102 | +0.0064 | 1 | 3 | 0.250 |
| Macro Average Precision | position x horizon | DEF_RS1_2 | 4 | +0.0044 | +0.0095 | -0.0238 | +0.0222 | 3 | 1 | 0.750 |
| Macro Average Precision | position x horizon | DEF_RS1_3 | 4 | +0.0304 | +0.0334 | -0.0059 | +0.0606 | 3 | 1 | 0.750 |
| Macro Average Precision | position x horizon | DEF_RS1_5 | 4 | +0.0212 | +0.0186 | +0.0102 | +0.0374 | 4 | 0 | 1.000 |
| Macro Average Precision | position x horizon | MID_RS1 | 4 | +0.0010 | +0.0026 | -0.0133 | +0.0120 | 2 | 2 | 0.500 |
| Macro Average Precision | position x horizon | MID_RS1_2 | 4 | -0.0102 | -0.0097 | -0.0248 | +0.0034 | 1 | 3 | 0.250 |
| Macro Average Precision | position x horizon | MID_RS1_3 | 4 | +0.0018 | -0.0002 | -0.0134 | +0.0208 | 2 | 2 | 0.500 |
| Macro Average Precision | position x horizon | MID_RS1_5 | 4 | +0.0298 | +0.0290 | -0.0084 | +0.0695 | 3 | 1 | 0.750 |
| Macro Average Precision | position x horizon | FWD_RS1 | 4 | -0.0304 | -0.0362 | -0.0700 | +0.0207 | 1 | 3 | 0.250 |
| Macro Average Precision | position x horizon | FWD_RS1_2 | 4 | -0.0032 | -0.0054 | -0.0162 | +0.0140 | 1 | 3 | 0.250 |
| Macro Average Precision | position x horizon | FWD_RS1_3 | 4 | -0.0125 | -0.0222 | -0.0353 | +0.0296 | 1 | 3 | 0.250 |
| Macro Average Precision | position x horizon | FWD_RS1_5 | 4 | -0.0369 | -0.0390 | -0.0502 | -0.0195 | 0 | 4 | 0.000 |
| Position-stratified Macro ROC AUC | ALL | ALL | 16 | -0.0020 | +0.0015 | -0.0349 | +0.0191 | 9 | 7 | 0.562 |
| Position-stratified Macro ROC AUC | horizon | RS1 | 4 | -0.0105 | -0.0058 | -0.0349 | +0.0043 | 1 | 3 | 0.250 |
| Position-stratified Macro ROC AUC | horizon | RS1_2 | 4 | +0.0038 | +0.0050 | -0.0041 | +0.0090 | 3 | 1 | 0.750 |
| Position-stratified Macro ROC AUC | horizon | RS1_3 | 4 | -0.0030 | -0.0027 | -0.0259 | +0.0191 | 2 | 2 | 0.500 |
| Position-stratified Macro ROC AUC | horizon | RS1_5 | 4 | +0.0016 | +0.0015 | -0.0028 | +0.0064 | 3 | 1 | 0.750 |
| Position-stratified Macro ROC AUC | algorithm | LOGREG | 4 | -0.0012 | -0.0010 | -0.0092 | +0.0064 | 2 | 2 | 0.500 |
| Position-stratified Macro ROC AUC | algorithm | RF | 4 | -0.0062 | +0.0006 | -0.0349 | +0.0090 | 2 | 2 | 0.500 |
| Position-stratified Macro ROC AUC | algorithm | XGB | 4 | +0.0054 | +0.0044 | -0.0064 | +0.0191 | 3 | 1 | 0.750 |
| Position-stratified Macro ROC AUC | algorithm | MLP | 4 | -0.0062 | -0.0015 | -0.0259 | +0.0043 | 2 | 2 | 0.500 |
| Position-stratified Macro AP | ALL | ALL | 16 | +0.0023 | -0.0006 | -0.0130 | +0.0276 | 8 | 8 | 0.500 |
| Position-stratified Macro AP | horizon | RS1 | 4 | +0.0016 | -0.0010 | -0.0130 | +0.0216 | 2 | 2 | 0.500 |
| Position-stratified Macro AP | horizon | RS1_2 | 4 | -0.0047 | -0.0050 | -0.0114 | +0.0027 | 1 | 3 | 0.250 |
| Position-stratified Macro AP | horizon | RS1_3 | 4 | +0.0076 | +0.0051 | -0.0074 | +0.0276 | 2 | 2 | 0.500 |
| Position-stratified Macro AP | horizon | RS1_5 | 4 | +0.0048 | +0.0046 | -0.0033 | +0.0135 | 3 | 1 | 0.750 |
| Position-stratified Macro AP | algorithm | LOGREG | 4 | -0.0071 | -0.0061 | -0.0130 | -0.0033 | 0 | 4 | 0.000 |
| Position-stratified Macro AP | algorithm | RF | 4 | -0.0052 | -0.0047 | -0.0125 | +0.0009 | 1 | 3 | 0.250 |
| Position-stratified Macro AP | algorithm | XGB | 4 | +0.0122 | +0.0093 | +0.0027 | +0.0276 | 4 | 0 | 1.000 |
| Position-stratified Macro AP | algorithm | MLP | 4 | +0.0095 | +0.0139 | -0.0114 | +0.0216 | 3 | 1 | 0.750 |
| Pooled Macro F1 (secondary) | ALL | ALL | 16 | -0.0057 | -0.0037 | -0.1033 | +0.0556 | 4 | 12 | 0.250 |
| Pooled Macro F1 (secondary) | horizon | RS1 | 4 | -0.0077 | -0.0085 | -0.0254 | +0.0117 | 1 | 3 | 0.250 |
| Pooled Macro F1 (secondary) | horizon | RS1_2 | 4 | +0.0146 | +0.0061 | -0.0045 | +0.0508 | 2 | 2 | 0.500 |
| Pooled Macro F1 (secondary) | horizon | RS1_3 | 4 | -0.0151 | -0.0163 | -0.0266 | -0.0010 | 0 | 4 | 0.000 |
| Pooled Macro F1 (secondary) | horizon | RS1_5 | 4 | -0.0147 | -0.0055 | -0.1033 | +0.0556 | 1 | 3 | 0.250 |
| Pooled Macro F1 (secondary) | algorithm | LOGREG | 4 | -0.0003 | +0.0007 | -0.0177 | +0.0150 | 2 | 2 | 0.500 |
| Pooled Macro F1 (secondary) | algorithm | RF | 4 | -0.0261 | -0.0260 | -0.1033 | +0.0508 | 1 | 3 | 0.250 |
| Pooled Macro F1 (secondary) | algorithm | XGB | 4 | +0.0092 | -0.0019 | -0.0148 | +0.0556 | 1 | 3 | 0.250 |
| Pooled Macro F1 (secondary) | algorithm | MLP | 4 | -0.0056 | -0.0034 | -0.0149 | -0.0008 | 0 | 4 | 0.000 |

### A4 — cross-validation summaries

Source: E09, shared outer folds. Reported separately from sealed TEST and never combined with it.

| CV metric | Grouping | Group | n | mean Δ | median Δ | + | − |
|:---|:---|:---|---:|---:|---:|---:|---:|
| CV Macro ROC AUC | ALL | ALL | 64 | +0.0036 | +0.0025 | 37 | 27 |
| CV Macro ROC AUC | position | GK | 16 | +0.0101 | +0.0022 | 9 | 7 |
| CV Macro ROC AUC | position | DEF | 16 | -0.0035 | -0.0009 | 7 | 9 |
| CV Macro ROC AUC | position | MID | 16 | +0.0060 | +0.0055 | 11 | 5 |
| CV Macro ROC AUC | position | FWD | 16 | +0.0018 | +0.0045 | 10 | 6 |
| CV Macro ROC AUC | horizon | RS1 | 16 | +0.0030 | +0.0020 | 9 | 7 |
| CV Macro ROC AUC | horizon | RS1_2 | 16 | +0.0073 | +0.0120 | 10 | 6 |
| CV Macro ROC AUC | horizon | RS1_3 | 16 | +0.0057 | +0.0033 | 9 | 7 |
| CV Macro ROC AUC | horizon | RS1_5 | 16 | -0.0017 | +0.0011 | 9 | 7 |
| CV Macro ROC AUC | algorithm | LOGREG | 16 | +0.0059 | +0.0058 | 12 | 4 |
| CV Macro ROC AUC | algorithm | RF | 16 | +0.0003 | -0.0038 | 7 | 9 |
| CV Macro ROC AUC | algorithm | XGB | 16 | +0.0007 | +0.0020 | 9 | 7 |
| CV Macro ROC AUC | algorithm | MLP | 16 | +0.0075 | +0.0027 | 9 | 7 |
| CV Macro Average Precision | ALL | ALL | 64 | +0.0034 | +0.0012 | 36 | 28 |
| CV Macro Average Precision | position | GK | 16 | +0.0101 | +0.0027 | 10 | 6 |
| CV Macro Average Precision | position | DEF | 16 | -0.0007 | -0.0003 | 7 | 9 |
| CV Macro Average Precision | position | MID | 16 | +0.0071 | +0.0073 | 10 | 6 |
| CV Macro Average Precision | position | FWD | 16 | -0.0029 | +0.0018 | 9 | 7 |
| CV Macro Average Precision | horizon | RS1 | 16 | -0.0050 | -0.0013 | 6 | 10 |
| CV Macro Average Precision | horizon | RS1_2 | 16 | +0.0088 | +0.0091 | 11 | 5 |
| CV Macro Average Precision | horizon | RS1_3 | 16 | +0.0084 | +0.0052 | 9 | 7 |
| CV Macro Average Precision | horizon | RS1_5 | 16 | +0.0013 | +0.0050 | 10 | 6 |
| CV Macro Average Precision | algorithm | LOGREG | 16 | +0.0012 | +0.0018 | 9 | 7 |
| CV Macro Average Precision | algorithm | RF | 16 | +0.0030 | -0.0001 | 8 | 8 |
| CV Macro Average Precision | algorithm | XGB | 16 | +0.0032 | +0.0022 | 10 | 6 |
| CV Macro Average Precision | algorithm | MLP | 16 | +0.0061 | +0.0035 | 9 | 7 |

### A5 — per-class and secondary summaries

Superstar rows carry the 2-5 positive cases per cell support caveat (L7).

| Metric (class) | n | mean Δ | median Δ | min Δ | max Δ | + | − |
|:---|---:|---:|---:|---:|---:|---:|---:|
| roc_auc (Regular) | 64 | -0.0063 | -0.0048 | -0.0741 | +0.0565 | 26 | 37 |
| roc_auc (Elite) | 64 | +0.0035 | +0.0034 | -0.0920 | +0.0774 | 35 | 29 |
| roc_auc (Superstar) | 64 | -0.0051 | -0.0064 | -0.1794 | +0.3600 | 24 | 38 |
| average_precision (Regular) | 64 | -0.0036 | -0.0013 | -0.0619 | +0.0384 | 28 | 36 |
| average_precision (Elite) | 64 | -0.0023 | -0.0096 | -0.0893 | +0.1591 | 27 | 37 |
| average_precision (Superstar) | 64 | +0.0161 | +0.0060 | -0.2028 | +0.3519 | 35 | 28 |
| f1 (Regular) | 64 | -0.0054 | +0.0000 | -0.1048 | +0.0751 | 30 | 31 |
| f1 (Elite) | 64 | -0.0090 | -0.0044 | -0.1933 | +0.2747 | 31 | 32 |
| f1 (Superstar) | 64 | +0.0123 | +0.0000 | -0.4000 | +0.5000 | 23 | 17 |
| precision (Regular) | 64 | -0.0113 | -0.0042 | -0.1190 | +0.0556 | 28 | 33 |
| precision (Elite) | 64 | -0.0066 | +0.0050 | -0.2286 | +0.2619 | 33 | 30 |
| precision (Superstar) | 64 | +0.0362 | +0.0000 | -0.3714 | +0.6667 | 24 | 15 |
| recall (Regular) | 64 | -0.0006 | +0.0000 | -0.1765 | +0.1765 | 26 | 25 |
| recall (Elite) | 64 | -0.0116 | +0.0000 | -0.1852 | +0.2857 | 23 | 24 |
| recall (Superstar) | 64 | -0.0013 | +0.0000 | -0.5000 | +0.5000 | 12 | 13 |

### A6 — feature-set overlap

| Dataset | RAW k | NORM k | ∩ | ∪ | RAW-only | NORM-only | Jaccard | identical |
|:---|---:|---:|---:|---:|---:|---:|---:|:---:|
| GK_RS1 | 17 | 18 | 16 | 19 | 1 | 2 | 0.8421 | False |
| GK_RS1_2 | 22 | 25 | 22 | 25 | 0 | 3 | 0.8800 | False |
| GK_RS1_3 | 23 | 25 | 23 | 25 | 0 | 2 | 0.9200 | False |
| GK_RS1_5 | 25 | 26 | 25 | 26 | 0 | 1 | 0.9615 | False |
| DEF_RS1 | 26 | 26 | 26 | 26 | 0 | 0 | 1.0000 | True |
| DEF_RS1_2 | 30 | 32 | 29 | 33 | 1 | 3 | 0.8788 | False |
| DEF_RS1_3 | 36 | 36 | 36 | 36 | 0 | 0 | 1.0000 | True |
| DEF_RS1_5 | 39 | 38 | 38 | 39 | 1 | 0 | 0.9744 | False |
| MID_RS1 | 23 | 23 | 23 | 23 | 0 | 0 | 1.0000 | True |
| MID_RS1_2 | 35 | 35 | 35 | 35 | 0 | 0 | 1.0000 | True |
| MID_RS1_3 | 38 | 38 | 38 | 38 | 0 | 0 | 1.0000 | True |
| MID_RS1_5 | 38 | 39 | 38 | 39 | 0 | 1 | 0.9744 | False |
| FWD_RS1 | 29 | 29 | 29 | 29 | 0 | 0 | 1.0000 | True |
| FWD_RS1_2 | 33 | 33 | 33 | 33 | 0 | 0 | 1.0000 | True |
| FWD_RS1_3 | 35 | 35 | 35 | 35 | 0 | 0 | 1.0000 | True |
| FWD_RS1_5 | 35 | 36 | 35 | 36 | 0 | 1 | 0.9722 | False |

### A6b — features selected by exactly one representation

| Dataset | Feature | Family | Selected only by |
|:---|:---|:---|:---|
| GK_RS1 | Save rate, % | ADVANCED_PERFORMANCE | RAW |
| GK_RS1 | Accurate short / medium passes, % | ADVANCED_PERFORMANCE | NORMALIZED |
| GK_RS1 | Prevented goals per 90 | ADVANCED_PERFORMANCE | NORMALIZED |
| GK_RS1_2 | Accurate short / medium passes, % | ADVANCED_PERFORMANCE | NORMALIZED |
| GK_RS1_2 | Passes per 90 | TRADITIONAL_OUTPUT | NORMALIZED |
| GK_RS1_2 | xG against per 90 | ADVANCED_PERFORMANCE | NORMALIZED |
| GK_RS1_3 | Accurate short / medium passes, % | ADVANCED_PERFORMANCE | NORMALIZED |
| GK_RS1_3 | Passes per 90 | TRADITIONAL_OUTPUT | NORMALIZED |
| GK_RS1_5 | Aerial duels won, % | ADVANCED_PERFORMANCE | NORMALIZED |
| DEF_RS1_2 | xA per 90 | ADVANCED_PERFORMANCE | RAW |
| DEF_RS1_2 | Accurate crosses, % | ADVANCED_PERFORMANCE | NORMALIZED |
| DEF_RS1_2 | Progressive runs per 90 | TRADITIONAL_OUTPUT | NORMALIZED |
| DEF_RS1_2 | Touches in box per 90 | TRADITIONAL_OUTPUT | NORMALIZED |
| DEF_RS1_5 | Crosses per 90 | TRADITIONAL_OUTPUT | RAW |
| MID_RS1_5 | Defensive duels won, % | ADVANCED_PERFORMANCE | NORMALIZED |
| FWD_RS1_5 | xG per 90 | ADVANCED_PERFORMANCE | NORMALIZED |

### A7 — SHAP per-cell agreement (48 cells)

Rank-based only; raw SHAP magnitudes are never compared.

| Pos | Horizon | Algorithm | features | Top-3 ∩ | Top-5 ∩ | Spearman ρ | rank-1 same |
|:---|:---|:---|---:|---:|---:|---:|:---:|
| GK | RS1 | RF | 16 | 2 | 4 | 0.753 | True |
| GK | RS1 | XGB | 16 | 3 | 4 | 0.782 | True |
| GK | RS1 | MLP | 16 | 3 | 4 | 0.791 | False |
| GK | RS1_2 | RF | 22 | 1 | 3 | 0.920 | True |
| GK | RS1_2 | XGB | 22 | 1 | 3 | 0.870 | False |
| GK | RS1_2 | MLP | 22 | 2 | 4 | 0.919 | True |
| GK | RS1_3 | RF | 23 | 3 | 4 | 0.916 | True |
| GK | RS1_3 | XGB | 23 | 3 | 4 | 0.895 | True |
| GK | RS1_3 | MLP | 23 | 2 | 5 | 0.958 | True |
| GK | RS1_5 | RF | 25 | 3 | 5 | 0.931 | True |
| GK | RS1_5 | XGB | 25 | 2 | 4 | 0.677 | True |
| GK | RS1_5 | MLP | 25 | 3 | 5 | 0.920 | False |
| DEF | RS1 | RF | 26 | 2 | 3 | 0.616 | False |
| DEF | RS1 | XGB | 26 | 2 | 4 | 0.708 | True |
| DEF | RS1 | MLP | 26 | 2 | 3 | 0.850 | True |
| DEF | RS1_2 | RF | 29 | 2 | 4 | 0.938 | True |
| DEF | RS1_2 | XGB | 29 | 3 | 3 | 0.804 | True |
| DEF | RS1_2 | MLP | 29 | 2 | 3 | 0.640 | True |
| DEF | RS1_3 | RF | 36 | 3 | 4 | 0.909 | True |
| DEF | RS1_3 | XGB | 36 | 2 | 3 | 0.561 | True |
| DEF | RS1_3 | MLP | 36 | 3 | 3 | 0.493 | False |
| DEF | RS1_5 | RF | 38 | 3 | 4 | 0.914 | True |
| DEF | RS1_5 | XGB | 38 | 2 | 4 | 0.906 | True |
| DEF | RS1_5 | MLP | 38 | 2 | 3 | 0.680 | True |
| MID | RS1 | RF | 23 | 3 | 4 | 0.859 | True |
| MID | RS1 | XGB | 23 | 3 | 4 | 0.912 | True |
| MID | RS1 | MLP | 23 | 3 | 4 | 0.921 | True |
| MID | RS1_2 | RF | 35 | 2 | 4 | 0.739 | True |
| MID | RS1_2 | XGB | 35 | 2 | 4 | 0.296 | True |
| MID | RS1_2 | MLP | 35 | 2 | 3 | 0.519 | True |
| MID | RS1_3 | RF | 38 | 3 | 5 | 0.852 | True |
| MID | RS1_3 | XGB | 38 | 2 | 4 | 0.811 | True |
| MID | RS1_3 | MLP | 38 | 2 | 4 | 0.840 | True |
| MID | RS1_5 | RF | 38 | 3 | 4 | 0.955 | True |
| MID | RS1_5 | XGB | 38 | 2 | 3 | 0.747 | True |
| MID | RS1_5 | MLP | 38 | 2 | 3 | 0.527 | True |
| FWD | RS1 | RF | 29 | 2 | 4 | 0.868 | True |
| FWD | RS1 | XGB | 29 | 3 | 3 | 0.758 | True |
| FWD | RS1 | MLP | 29 | 3 | 4 | 0.728 | True |
| FWD | RS1_2 | RF | 33 | 2 | 3 | 0.857 | True |
| FWD | RS1_2 | XGB | 33 | 2 | 3 | 0.456 | True |
| FWD | RS1_2 | MLP | 33 | 1 | 3 | 0.558 | False |
| FWD | RS1_3 | RF | 35 | 1 | 3 | 0.951 | True |
| FWD | RS1_3 | XGB | 35 | 3 | 3 | 0.881 | True |
| FWD | RS1_3 | MLP | 35 | 2 | 3 | 0.394 | True |
| FWD | RS1_5 | RF | 35 | 2 | 4 | 0.903 | True |
| FWD | RS1_5 | XGB | 35 | 3 | 3 | 0.670 | True |
| FWD | RS1_5 | MLP | 35 | 1 | 3 | 0.778 | True |

### A8 — six-family standing, pooled

| Family | RAW mean pct | NORM mean pct | Δ | RAW rank | NORM rank | rank changed |
|:---|---:|---:|---:|---:|---:|:---:|
| ADVANCED_PERFORMANCE | 0.4442 | 0.4351 | -0.0091 | 6 | 6 | False |
| CONTEXT_EXPOSURE | 0.5326 | 0.5363 | +0.0037 | 3 | 3 | False |
| DEVELOPMENT_TREND | 0.4527 | 0.4623 | +0.0097 | 5 | 5 | False |
| MARKET_VALUATION | 0.6241 | 0.6263 | +0.0021 | 1 | 1 | False |
| PHYSICAL_DEMOGRAPHIC | 0.5902 | 0.5962 | +0.0061 | 2 | 2 | False |
| TRADITIONAL_OUTPUT | 0.4785 | 0.4816 | +0.0031 | 4 | 4 | False |

### A8b — family standing by position

| Pos | Family | RAW mean pct | NORM mean pct | Δ | RAW rank | NORM rank | rank changed | side stable |
|:---|:---|---:|---:|---:|---:|---:|:---:|:---:|
| DEF | ADVANCED_PERFORMANCE | 0.5444 | 0.5029 | -0.0415 | 2 | 4 | True | True |
| DEF | CONTEXT_EXPOSURE | 0.5371 | 0.5450 | +0.0079 | 3 | 2 | True | True |
| DEF | DEVELOPMENT_TREND | 0.3937 | 0.4173 | +0.0236 | 6 | 6 | False | True |
| DEF | MARKET_VALUATION | 0.5869 | 0.6002 | +0.0133 | 1 | 1 | False | True |
| DEF | PHYSICAL_DEMOGRAPHIC | 0.5269 | 0.5410 | +0.0141 | 4 | 3 | True | True |
| DEF | TRADITIONAL_OUTPUT | 0.4313 | 0.4540 | +0.0226 | 5 | 5 | False | True |
| FWD | ADVANCED_PERFORMANCE | 0.3986 | 0.3690 | -0.0296 | 5 | 6 | True | True |
| FWD | CONTEXT_EXPOSURE | 0.5194 | 0.5225 | +0.0031 | 3 | 4 | True | True |
| FWD | DEVELOPMENT_TREND | 0.3905 | 0.3811 | -0.0094 | 6 | 5 | True | True |
| FWD | MARKET_VALUATION | 0.6419 | 0.6402 | -0.0016 | 2 | 2 | False | True |
| FWD | PHYSICAL_DEMOGRAPHIC | 0.6506 | 0.6728 | +0.0223 | 1 | 1 | False | True |
| FWD | TRADITIONAL_OUTPUT | 0.5171 | 0.5352 | +0.0181 | 4 | 3 | True | True |
| GK | ADVANCED_PERFORMANCE | 0.4551 | 0.4908 | +0.0357 | 5 | 5 | False | True |
| GK | CONTEXT_EXPOSURE | 0.4785 | 0.5031 | +0.0246 | 4 | 4 | False | False |
| GK | DEVELOPMENT_TREND | 0.5319 | 0.5303 | -0.0016 | 3 | 3 | False | True |
| GK | MARKET_VALUATION | 0.6084 | 0.5997 | -0.0087 | 1 | 1 | False | True |
| GK | PHYSICAL_DEMOGRAPHIC | 0.5323 | 0.5565 | +0.0242 | 2 | 2 | False | True |
| GK | TRADITIONAL_OUTPUT | 0.4467 | 0.3777 | -0.0690 | 6 | 6 | False | True |
| MID | ADVANCED_PERFORMANCE | 0.3558 | 0.3726 | +0.0167 | 6 | 6 | False | True |
| MID | CONTEXT_EXPOSURE | 0.6184 | 0.5883 | -0.0301 | 3 | 3 | False | True |
| MID | DEVELOPMENT_TREND | 0.5056 | 0.5278 | +0.0221 | 4 | 4 | False | True |
| MID | MARKET_VALUATION | 0.6611 | 0.6648 | +0.0038 | 2 | 1 | True | True |
| MID | PHYSICAL_DEMOGRAPHIC | 0.6735 | 0.6433 | -0.0302 | 1 | 2 | True | True |
| MID | TRADITIONAL_OUTPUT | 0.4802 | 0.4790 | -0.0012 | 5 | 5 | False | True |
| POOLED | ADVANCED_PERFORMANCE | 0.4442 | 0.4351 | -0.0091 | 6 | 6 | False | True |
| POOLED | CONTEXT_EXPOSURE | 0.5326 | 0.5363 | +0.0037 | 3 | 3 | False | True |
| POOLED | DEVELOPMENT_TREND | 0.4527 | 0.4623 | +0.0097 | 5 | 5 | False | True |
| POOLED | MARKET_VALUATION | 0.6241 | 0.6263 | +0.0021 | 1 | 1 | False | True |
| POOLED | PHYSICAL_DEMOGRAPHIC | 0.5902 | 0.5962 | +0.0061 | 2 | 2 | False | True |
| POOLED | TRADITIONAL_OUTPUT | 0.4785 | 0.4816 | +0.0031 | 4 | 4 | False | True |

### A9 — error transitions by group

| Grouping | Group | player-cells | correct in both | RAW✗→NORM✓ | RAW✓→NORM✗ | wrong both, same class | wrong both, diff class | net Δ correct |
|:---|:---|---:|---:|---:|---:|---:|---:|---:|
| position | GK | 432 | 256 | 24 | 26 | 112 | 14 | -2 |
| position | DEF | 2584 | 1854 | 101 | 96 | 490 | 43 | 5 |
| position | MID | 2112 | 1450 | 81 | 107 | 436 | 38 | -26 |
| position | FWD | 1608 | 1128 | 60 | 72 | 328 | 20 | -12 |
| horizon | RS1 | 1684 | 1119 | 62 | 78 | 396 | 29 | -16 |
| horizon | RS1_2 | 1684 | 1102 | 89 | 79 | 374 | 40 | 10 |
| horizon | RS1_3 | 1684 | 1194 | 60 | 83 | 316 | 31 | -23 |
| horizon | RS1_5 | 1684 | 1273 | 55 | 61 | 280 | 15 | -6 |
| algorithm | LOGREG | 1684 | 1089 | 41 | 44 | 473 | 37 | -3 |
| algorithm | RF | 1684 | 1222 | 59 | 68 | 310 | 25 | -9 |
| algorithm | XGB | 1684 | 1218 | 72 | 84 | 288 | 22 | -12 |
| algorithm | MLP | 1684 | 1159 | 94 | 105 | 295 | 31 | -11 |
| true_class | Regular | 5312 | 4279 | 164 | 195 | 616 | 58 | -31 |
| true_class | Elite | 1184 | 352 | 87 | 91 | 622 | 32 | -4 |
| true_class | Superstar | 240 | 57 | 15 | 15 | 128 | 25 | 0 |

### A10 — E17 side by side

Contextual only. The two arms' tests were never combined into a representation-level test.

| Metric | Dataset | RAW Friedman | RAW Holm p | RAW sig. | NORM Friedman | NORM Holm p | NORM sig. | Side-by-side status |
|:---|:---|---:|---:|:---:|---:|---:|:---:|:---|
| Macro F1 | DEF_RS1 | 5.280 | 1.0000 | False | 0.840 | 1.0000 | False | significant in neither |
| Macro F1 | DEF_RS1_2 | 4.320 | 1.0000 | False | 1.200 | 1.0000 | False | significant in neither |
| Macro F1 | DEF_RS1_3 | 3.720 | 1.0000 | False | 5.545 | 1.0000 | False | significant in neither |
| Macro F1 | DEF_RS1_5 | 0.960 | 1.0000 | False | 3.240 | 1.0000 | False | significant in neither |
| Macro F1 | FWD_RS1 | 8.400 | 0.6149 | False | 1.440 | 1.0000 | False | significant in neither |
| Macro F1 | FWD_RS1_2 | 8.160 | 0.6423 | False | 6.600 | 1.0000 | False | significant in neither |
| Macro F1 | FWD_RS1_3 | 1.010 | 1.0000 | False | 10.576 | 0.2281 | False | significant in neither |
| Macro F1 | FWD_RS1_5 | 4.920 | 1.0000 | False | 2.400 | 1.0000 | False | significant in neither |
| Macro F1 | GK_RS1 | 5.810 | 1.0000 | False | 1.654 | 1.0000 | False | significant in neither |
| Macro F1 | GK_RS1_2 | 1.885 | 1.0000 | False | 3.316 | 1.0000 | False | significant in neither |
| Macro F1 | GK_RS1_3 | 5.092 | 1.0000 | False | 2.221 | 1.0000 | False | significant in neither |
| Macro F1 | GK_RS1_5 | 2.108 | 1.0000 | False | 2.680 | 1.0000 | False | significant in neither |
| Macro F1 | MID_RS1 | 7.560 | 0.7845 | False | 3.840 | 1.0000 | False | significant in neither |
| Macro F1 | MID_RS1_2 | 2.280 | 1.0000 | False | 0.600 | 1.0000 | False | significant in neither |
| Macro F1 | MID_RS1_3 | 2.112 | 1.0000 | False | 1.000 | 1.0000 | False | significant in neither |
| Macro F1 | MID_RS1_5 | 1.560 | 1.0000 | False | 1.440 | 1.0000 | False | significant in neither |
| Macro ROC AUC | DEF_RS1 | 0.360 | 1.0000 | False | 1.560 | 1.0000 | False | significant in neither |
| Macro ROC AUC | DEF_RS1_2 | 3.000 | 1.0000 | False | 5.640 | 1.0000 | False | significant in neither |
| Macro ROC AUC | DEF_RS1_3 | 7.320 | 0.8108 | False | 2.400 | 1.0000 | False | significant in neither |
| Macro ROC AUC | DEF_RS1_5 | 5.400 | 1.0000 | False | 4.560 | 1.0000 | False | significant in neither |
| Macro ROC AUC | FWD_RS1 | 3.240 | 1.0000 | False | 1.920 | 1.0000 | False | significant in neither |
| Macro ROC AUC | FWD_RS1_2 | 1.800 | 1.0000 | False | 7.200 | 0.9210 | False | significant in neither |
| Macro ROC AUC | FWD_RS1_3 | 17.160 | 0.0105 | True | 10.200 | 0.2710 | False | significant in RAW only |
| Macro ROC AUC | FWD_RS1_5 | 3.360 | 1.0000 | False | 4.440 | 1.0000 | False | significant in neither |
| Macro ROC AUC | GK_RS1 | 5.506 | 1.0000 | False | 9.450 | 0.3580 | False | significant in neither |
| Macro ROC AUC | GK_RS1_2 | 1.500 | 1.0000 | False | 1.050 | 1.0000 | False | significant in neither |
| Macro ROC AUC | GK_RS1_3 | 4.139 | 1.0000 | False | 3.150 | 1.0000 | False | significant in neither |
| Macro ROC AUC | GK_RS1_5 | 0.450 | 1.0000 | False | 3.076 | 1.0000 | False | significant in neither |
| Macro ROC AUC | MID_RS1 | 5.880 | 1.0000 | False | 5.160 | 1.0000 | False | significant in neither |
| Macro ROC AUC | MID_RS1_2 | 5.280 | 1.0000 | False | 1.200 | 1.0000 | False | significant in neither |
| Macro ROC AUC | MID_RS1_3 | 12.360 | 0.0937 | False | 2.520 | 1.0000 | False | significant in neither |
| Macro ROC AUC | MID_RS1_5 | 8.880 | 0.4330 | False | 2.160 | 1.0000 | False | significant in neither |

### A11 — algorithm leadership

| Level | Key | Metric | RAW leader | NORM leader | changed |
|:---|:---|:---|:---|:---|---:|
| dataset | DEF_RS1 | roc_auc | XGB | LOGREG | True |
| dataset | DEF_RS1_2 | roc_auc | RF | RF | False |
| dataset | DEF_RS1_3 | roc_auc | RF | XGB | True |
| dataset | DEF_RS1_5 | roc_auc | RF | RF | False |
| dataset | FWD_RS1 | roc_auc | LOGREG | LOGREG | False |
| dataset | FWD_RS1_2 | roc_auc | RF | XGB | True |
| dataset | FWD_RS1_3 | roc_auc | RF | XGB | True |
| dataset | FWD_RS1_5 | roc_auc | RF | XGB | True |
| dataset | GK_RS1 | roc_auc | RF | RF | False |
| dataset | GK_RS1_2 | roc_auc | RF | XGB | True |
| dataset | GK_RS1_3 | roc_auc | RF | RF | False |
| dataset | GK_RS1_5 | roc_auc | RF | RF | False |
| dataset | MID_RS1 | roc_auc | MLP | MLP | False |
| dataset | MID_RS1_2 | roc_auc | XGB | RF | True |
| dataset | MID_RS1_3 | roc_auc | MLP | XGB | True |
| dataset | MID_RS1_5 | roc_auc | RF | RF | False |
| dataset | DEF_RS1 | average_precision | XGB | XGB | False |
| dataset | DEF_RS1_2 | average_precision | MLP | MLP | False |
| dataset | DEF_RS1_3 | average_precision | MLP | MLP | False |
| dataset | DEF_RS1_5 | average_precision | RF | RF | False |
| dataset | FWD_RS1 | average_precision | LOGREG | MLP | True |
| dataset | FWD_RS1_2 | average_precision | LOGREG | LOGREG | False |
| dataset | FWD_RS1_3 | average_precision | XGB | XGB | False |
| dataset | FWD_RS1_5 | average_precision | XGB | XGB | False |
| dataset | GK_RS1 | average_precision | RF | RF | False |
| dataset | GK_RS1_2 | average_precision | RF | XGB | True |
| dataset | GK_RS1_3 | average_precision | RF | XGB | True |
| dataset | GK_RS1_5 | average_precision | RF | RF | False |
| dataset | MID_RS1 | average_precision | MLP | MLP | False |
| dataset | MID_RS1_2 | average_precision | XGB | XGB | False |
| dataset | MID_RS1_3 | average_precision | MLP | MLP | False |
| dataset | MID_RS1_5 | average_precision | RF | XGB | True |
| overall horizon | RS1 | roc_auc_strat | MLP | MLP | False |
| overall horizon | RS1_2 | roc_auc_strat | RF | RF | False |
| overall horizon | RS1_3 | roc_auc_strat | RF | XGB | True |
| overall horizon | RS1_5 | roc_auc_strat | RF | RF | False |
| overall horizon | RS1 | average_precision_strat | MLP | MLP | False |
| overall horizon | RS1_2 | average_precision_strat | RF | XGB | True |
| overall horizon | RS1_3 | average_precision_strat | XGB | XGB | False |
| overall horizon | RS1_5 | average_precision_strat | RF | RF | False |

### A12 — direction consistency across algorithms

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

### A13 — correlation-pruning differences

Descriptive only; no causal reading.

| Dataset | Correlated pair | RAW decision | RAW |r| | RAW removed | NORM decision | NORM |r| | NORM removed | differs |
|:---|:---|:---|---:|:---|:---|---:|:---|---:|
| DEF_RS1_2 | minutes_share_horizon ~ weakest_season_minutes_share_horizon | prune |r|=0.9193: retained minutes_share_horizon, removed weakest_season_minutes_share_horizon | 0.9193 | weakest_season_minutes_share_horizon | prune |r|=0.9193: retained minutes_share_horizon, removed weakest_season_minutes_share_horizon | 0.9193 | weakest_season_minutes_share_horizon | False |
| DEF_RS1_3 | mv_recent_change_horizon ~ mv_vs_prior_peak_horizon | prune |r|=0.9720: retained mv_vs_prior_peak_horizon, removed mv_recent_change_horizon | 0.9720 | mv_recent_change_horizon | prune |r|=0.9720: retained mv_vs_prior_peak_horizon, removed mv_recent_change_horizon | 0.9720 | mv_recent_change_horizon | False |
| DEF_RS1_5 | Crosses per 90 ~ xA per 90 | no pruning decision (|r| <= 0.90) |  |  | prune |r|=0.9021: retained xA per 90, removed Crosses per 90 | 0.9021 | Crosses per 90 | True |
| FWD_RS1_2 | minutes_share_horizon ~ weakest_season_minutes_share_horizon | prune |r|=0.9151: retained minutes_share_horizon, removed weakest_season_minutes_share_horizon | 0.9151 | weakest_season_minutes_share_horizon | prune |r|=0.9151: retained minutes_share_horizon, removed weakest_season_minutes_share_horizon | 0.9151 | weakest_season_minutes_share_horizon | False |
| FWD_RS1_3 | mv_recent_change_horizon ~ mv_vs_prior_peak_horizon | prune |r|=0.9735: retained mv_recent_change_horizon, removed mv_vs_prior_peak_horizon | 0.9735 | mv_vs_prior_peak_horizon | prune |r|=0.9735: retained mv_recent_change_horizon, removed mv_vs_prior_peak_horizon | 0.9735 | mv_vs_prior_peak_horizon | False |
| FWD_RS1_5 | Non-penalty goals per 90 ~ xG per 90 | prune |r|=0.9028: retained Non-penalty goals per 90, removed xG per 90 | 0.9028 | xG per 90 | no pruning decision (|r| <= 0.90) |  |  | True |
| GK_RS1_2 | Conceded goals per 90 ~ xG against per 90 | prune |r|=0.9012: retained Conceded goals per 90, removed xG against per 90 | 0.9012 | xG against per 90 | no pruning decision (|r| <= 0.90) |  |  | True |
| GK_RS1_2 | minutes_share_horizon ~ weakest_season_minutes_share_horizon | prune |r|=0.9305: retained weakest_season_minutes_share_horizon, removed minutes_share_horizon | 0.9305 | minutes_share_horizon | prune |r|=0.9305: retained weakest_season_minutes_share_horizon, removed minutes_share_horizon | 0.9305 | minutes_share_horizon | False |
| GK_RS1_3 | Conceded goals per 90 ~ xG against per 90 | prune |r|=0.9061: retained Conceded goals per 90, removed xG against per 90 | 0.9061 | xG against per 90 | prune |r|=0.9009: retained Conceded goals per 90, removed xG against per 90 | 0.9009 | xG against per 90 | False |
| GK_RS1_3 | mv_recent_change_horizon ~ mv_vs_prior_peak_horizon | prune |r|=0.9791: retained mv_recent_change_horizon, removed mv_vs_prior_peak_horizon | 0.9791 | mv_vs_prior_peak_horizon | prune |r|=0.9791: retained mv_recent_change_horizon, removed mv_vs_prior_peak_horizon | 0.9791 | mv_vs_prior_peak_horizon | False |
| GK_RS1_5 | Conceded goals per 90 ~ xG against per 90 | prune |r|=0.9158: retained Conceded goals per 90, removed xG against per 90 | 0.9158 | xG against per 90 | prune |r|=0.9143: retained Conceded goals per 90, removed xG against per 90 | 0.9143 | xG against per 90 | False |
| MID_RS1_2 | minutes_share_horizon ~ weakest_season_minutes_share_horizon | prune |r|=0.9094: retained minutes_share_horizon, removed weakest_season_minutes_share_horizon | 0.9094 | weakest_season_minutes_share_horizon | prune |r|=0.9094: retained minutes_share_horizon, removed weakest_season_minutes_share_horizon | 0.9094 | weakest_season_minutes_share_horizon | False |
| MID_RS1_3 | mv_recent_change_horizon ~ mv_vs_prior_peak_horizon | prune |r|=0.9733: retained mv_vs_prior_peak_horizon, removed mv_recent_change_horizon | 0.9733 | mv_recent_change_horizon | prune |r|=0.9733: retained mv_vs_prior_peak_horizon, removed mv_recent_change_horizon | 0.9733 | mv_recent_change_horizon | False |
| MID_RS1_5 | Non-penalty goals per 90 ~ xG per 90 | prune |r|=0.9228: retained Non-penalty goals per 90, removed xG per 90 | 0.9228 | xG per 90 | prune |r|=0.9031: retained Non-penalty goals per 90, removed xG per 90 | 0.9031 | xG per 90 | False |

### A14 — ADVANCED versus TRADITIONAL contrast

| Level | Pos | Horizon | Algorithm | RAW ADV−TRAD | NORM ADV−TRAD | Δ | sign stable |
|:---|:---|:---|:---|---:|---:|---:|:---:|
| algorithm | ALL | ALL | MLP | -0.0494 | -0.0301 | +0.0194 | True |
| algorithm | ALL | ALL | RF | -0.0344 | -0.0328 | +0.0016 | True |
| algorithm | ALL | ALL | XGB | -0.0066 | -0.0231 | -0.0165 | True |
| horizon | ALL | RS1 | ALL | -0.0699 | -0.0354 | +0.0345 | True |
| horizon | ALL | RS1_2 | ALL | -0.0127 | -0.0442 | -0.0316 | True |
| horizon | ALL | RS1_3 | ALL | -0.0384 | -0.0311 | +0.0073 | True |
| horizon | ALL | RS1_5 | ALL | +0.0004 | -0.0039 | -0.0043 | False |
| overall | ALL | ALL | ALL | -0.0301 | -0.0287 | +0.0015 | True |
| position | DEF | ALL | ALL | +0.1192 | +0.0512 | -0.0680 | True |
| position | FWD | ALL | ALL | -0.1175 | -0.1666 | -0.0491 | True |
| position | GK | ALL | ALL | +0.0067 | +0.1158 | +0.1091 | True |
| position | MID | ALL | ALL | -0.1289 | -0.1150 | +0.0139 | True |

### A15 — extreme-error shapes

| Pos | Horizon | Algorithm | Shape | RAW cases | NORM cases | Δ | n_test | n_test identical |
|:---|:---|:---|:---:|---:|---:|---:|---:|:---:|
| DEF | RS1 | LOGREG | A | 0 | 0 | 0 | 160 | True |
| DEF | RS1 | LOGREG | B | 15 | 19 | 4 | 160 | True |
| DEF | RS1 | LOGREG | C | 3 | 2 | -1 | 160 | True |
| DEF | RS1 | MLP | A | 3 | 2 | -1 | 160 | True |
| DEF | RS1 | MLP | B | 8 | 5 | -3 | 160 | True |
| DEF | RS1 | MLP | C | 4 | 4 | 0 | 160 | True |
| DEF | RS1 | RF | A | 2 | 2 | 0 | 160 | True |
| DEF | RS1 | RF | B | 0 | 9 | 9 | 160 | True |
| DEF | RS1 | RF | C | 5 | 5 | 0 | 160 | True |
| DEF | RS1 | XGB | A | 1 | 2 | 1 | 160 | True |
| DEF | RS1 | XGB | B | 4 | 4 | 0 | 160 | True |
| DEF | RS1 | XGB | C | 4 | 5 | 1 | 160 | True |
| DEF | RS1_2 | LOGREG | A | 0 | 0 | 0 | 162 | True |
| DEF | RS1_2 | LOGREG | B | 13 | 12 | -1 | 162 | True |
| DEF | RS1_2 | LOGREG | C | 4 | 4 | 0 | 162 | True |
| DEF | RS1_2 | MLP | A | 2 | 0 | -2 | 162 | True |
| DEF | RS1_2 | MLP | B | 4 | 2 | -2 | 162 | True |
| DEF | RS1_2 | MLP | C | 4 | 4 | 0 | 162 | True |
| DEF | RS1_2 | RF | A | 0 | 0 | 0 | 162 | True |
| DEF | RS1_2 | RF | B | 1 | 0 | -1 | 162 | True |
| DEF | RS1_2 | RF | C | 4 | 4 | 0 | 162 | True |
| DEF | RS1_2 | XGB | A | 1 | 2 | 1 | 162 | True |
| DEF | RS1_2 | XGB | B | 2 | 1 | -1 | 162 | True |
| DEF | RS1_2 | XGB | C | 4 | 4 | 0 | 162 | True |
| DEF | RS1_3 | LOGREG | A | 0 | 0 | 0 | 161 | True |
| DEF | RS1_3 | LOGREG | B | 14 | 14 | 0 | 161 | True |
| DEF | RS1_3 | LOGREG | C | 1 | 1 | 0 | 161 | True |
| DEF | RS1_3 | MLP | A | 1 | 0 | -1 | 161 | True |
| DEF | RS1_3 | MLP | B | 6 | 5 | -1 | 161 | True |
| DEF | RS1_3 | MLP | C | 3 | 2 | -1 | 161 | True |
| DEF | RS1_3 | RF | A | 0 | 0 | 0 | 161 | True |
| DEF | RS1_3 | RF | B | 0 | 3 | 3 | 161 | True |
| DEF | RS1_3 | RF | C | 4 | 4 | 0 | 161 | True |
| DEF | RS1_3 | XGB | A | 0 | 0 | 0 | 161 | True |
| DEF | RS1_3 | XGB | B | 2 | 5 | 3 | 161 | True |
| DEF | RS1_3 | XGB | C | 4 | 2 | -2 | 161 | True |
| DEF | RS1_5 | LOGREG | A | 0 | 0 | 0 | 163 | True |
| DEF | RS1_5 | LOGREG | B | 6 | 5 | -1 | 163 | True |
| DEF | RS1_5 | LOGREG | C | 2 | 1 | -1 | 163 | True |
| DEF | RS1_5 | MLP | A | 1 | 1 | 0 | 163 | True |
| DEF | RS1_5 | MLP | B | 3 | 3 | 0 | 163 | True |
| DEF | RS1_5 | MLP | C | 3 | 3 | 0 | 163 | True |
| DEF | RS1_5 | RF | A | 1 | 0 | -1 | 163 | True |
| DEF | RS1_5 | RF | B | 0 | 0 | 0 | 163 | True |
| DEF | RS1_5 | RF | C | 4 | 4 | 0 | 163 | True |
| DEF | RS1_5 | XGB | A | 0 | 1 | 1 | 163 | True |
| DEF | RS1_5 | XGB | B | 1 | 1 | 0 | 163 | True |
| DEF | RS1_5 | XGB | C | 4 | 4 | 0 | 163 | True |
| FWD | RS1 | LOGREG | A | 0 | 0 | 0 | 98 | True |
| FWD | RS1 | LOGREG | B | 6 | 6 | 0 | 98 | True |
| FWD | RS1 | LOGREG | C | 0 | 0 | 0 | 98 | True |
| FWD | RS1 | MLP | A | 0 | 1 | 1 | 98 | True |
| FWD | RS1 | MLP | B | 3 | 3 | 0 | 98 | True |
| FWD | RS1 | MLP | C | 1 | 2 | 1 | 98 | True |
| FWD | RS1 | RF | A | 0 | 0 | 0 | 98 | True |
| FWD | RS1 | RF | B | 1 | 2 | 1 | 98 | True |
| FWD | RS1 | RF | C | 1 | 1 | 0 | 98 | True |
| FWD | RS1 | XGB | A | 0 | 0 | 0 | 98 | True |
| FWD | RS1 | XGB | B | 1 | 2 | 1 | 98 | True |
| FWD | RS1 | XGB | C | 1 | 1 | 0 | 98 | True |
| FWD | RS1_2 | LOGREG | A | 0 | 0 | 0 | 100 | True |
| FWD | RS1_2 | LOGREG | B | 4 | 3 | -1 | 100 | True |
| FWD | RS1_2 | LOGREG | C | 1 | 1 | 0 | 100 | True |
| FWD | RS1_2 | MLP | A | 1 | 2 | 1 | 100 | True |
| FWD | RS1_2 | MLP | B | 3 | 1 | -2 | 100 | True |
| FWD | RS1_2 | MLP | C | 3 | 4 | 1 | 100 | True |
| FWD | RS1_2 | RF | A | 1 | 1 | 0 | 100 | True |
| FWD | RS1_2 | RF | B | 0 | 1 | 1 | 100 | True |
| FWD | RS1_2 | RF | C | 4 | 2 | -2 | 100 | True |
| FWD | RS1_2 | XGB | A | 1 | 2 | 1 | 100 | True |
| FWD | RS1_2 | XGB | B | 1 | 0 | -1 | 100 | True |
| FWD | RS1_2 | XGB | C | 4 | 4 | 0 | 100 | True |
| FWD | RS1_3 | LOGREG | A | 0 | 0 | 0 | 103 | True |
| FWD | RS1_3 | LOGREG | B | 2 | 2 | 0 | 103 | True |
| FWD | RS1_3 | LOGREG | C | 1 | 2 | 1 | 103 | True |
| FWD | RS1_3 | MLP | A | 0 | 3 | 3 | 103 | True |
| FWD | RS1_3 | MLP | B | 0 | 0 | 0 | 103 | True |
| FWD | RS1_3 | MLP | C | 5 | 5 | 0 | 103 | True |
| FWD | RS1_3 | RF | A | 0 | 1 | 1 | 103 | True |
| FWD | RS1_3 | RF | B | 0 | 1 | 1 | 103 | True |
| FWD | RS1_3 | RF | C | 2 | 3 | 1 | 103 | True |
| FWD | RS1_3 | XGB | A | 1 | 1 | 0 | 103 | True |
| FWD | RS1_3 | XGB | B | 0 | 0 | 0 | 103 | True |
| FWD | RS1_3 | XGB | C | 2 | 3 | 1 | 103 | True |
| FWD | RS1_5 | LOGREG | A | 1 | 1 | 0 | 101 | True |
| FWD | RS1_5 | LOGREG | B | 2 | 1 | -1 | 101 | True |
| FWD | RS1_5 | LOGREG | C | 1 | 2 | 1 | 101 | True |
| FWD | RS1_5 | MLP | A | 1 | 1 | 0 | 101 | True |
| FWD | RS1_5 | MLP | B | 0 | 1 | 1 | 101 | True |
| FWD | RS1_5 | MLP | C | 1 | 2 | 1 | 101 | True |
| FWD | RS1_5 | RF | A | 0 | 0 | 0 | 101 | True |
| FWD | RS1_5 | RF | B | 1 | 0 | -1 | 101 | True |
| FWD | RS1_5 | RF | C | 1 | 3 | 2 | 101 | True |
| FWD | RS1_5 | XGB | A | 0 | 0 | 0 | 101 | True |
| FWD | RS1_5 | XGB | B | 0 | 0 | 0 | 101 | True |
| FWD | RS1_5 | XGB | C | 2 | 1 | -1 | 101 | True |
| GK | RS1 | LOGREG | A | 0 | 0 | 0 | 27 | True |
| GK | RS1 | LOGREG | B | 0 | 0 | 0 | 27 | True |
| GK | RS1 | LOGREG | C | 2 | 2 | 0 | 27 | True |
| GK | RS1 | MLP | A | 2 | 1 | -1 | 27 | True |
| GK | RS1 | MLP | B | 0 | 0 | 0 | 27 | True |
| GK | RS1 | MLP | C | 2 | 1 | -1 | 27 | True |
| GK | RS1 | RF | A | 1 | 1 | 0 | 27 | True |
| GK | RS1 | RF | B | 0 | 0 | 0 | 27 | True |
| GK | RS1 | RF | C | 1 | 1 | 0 | 27 | True |
| GK | RS1 | XGB | A | 0 | 0 | 0 | 27 | True |
| GK | RS1 | XGB | B | 0 | 0 | 0 | 27 | True |
| GK | RS1 | XGB | C | 1 | 1 | 0 | 27 | True |
| GK | RS1_2 | LOGREG | A | 0 | 1 | 1 | 27 | True |
| GK | RS1_2 | LOGREG | B | 0 | 0 | 0 | 27 | True |
| GK | RS1_2 | LOGREG | C | 2 | 2 | 0 | 27 | True |
| GK | RS1_2 | MLP | A | 1 | 0 | -1 | 27 | True |
| GK | RS1_2 | MLP | B | 1 | 0 | -1 | 27 | True |
| GK | RS1_2 | MLP | C | 2 | 2 | 0 | 27 | True |
| GK | RS1_2 | RF | A | 1 | 1 | 0 | 27 | True |
| GK | RS1_2 | RF | B | 0 | 0 | 0 | 27 | True |
| GK | RS1_2 | RF | C | 2 | 2 | 0 | 27 | True |
| GK | RS1_2 | XGB | A | 0 | 0 | 0 | 27 | True |
| GK | RS1_2 | XGB | B | 1 | 1 | 0 | 27 | True |
| GK | RS1_2 | XGB | C | 1 | 1 | 0 | 27 | True |
| GK | RS1_3 | LOGREG | A | 0 | 0 | 0 | 27 | True |
| GK | RS1_3 | LOGREG | B | 0 | 0 | 0 | 27 | True |
| GK | RS1_3 | LOGREG | C | 1 | 1 | 0 | 27 | True |
| GK | RS1_3 | MLP | A | 0 | 0 | 0 | 27 | True |
| GK | RS1_3 | MLP | B | 1 | 0 | -1 | 27 | True |
| GK | RS1_3 | MLP | C | 1 | 1 | 0 | 27 | True |
| GK | RS1_3 | RF | A | 0 | 0 | 0 | 27 | True |
| GK | RS1_3 | RF | B | 0 | 0 | 0 | 27 | True |
| GK | RS1_3 | RF | C | 2 | 2 | 0 | 27 | True |
| GK | RS1_3 | XGB | A | 0 | 1 | 1 | 27 | True |
| GK | RS1_3 | XGB | B | 0 | 0 | 0 | 27 | True |
| GK | RS1_3 | XGB | C | 1 | 1 | 0 | 27 | True |
| GK | RS1_5 | LOGREG | A | 0 | 0 | 0 | 27 | True |
| GK | RS1_5 | LOGREG | B | 0 | 1 | 1 | 27 | True |
| GK | RS1_5 | LOGREG | C | 1 | 2 | 1 | 27 | True |
| GK | RS1_5 | MLP | A | 0 | 0 | 0 | 27 | True |
| GK | RS1_5 | MLP | B | 1 | 1 | 0 | 27 | True |
| GK | RS1_5 | MLP | C | 1 | 2 | 1 | 27 | True |
| GK | RS1_5 | RF | A | 0 | 0 | 0 | 27 | True |
| GK | RS1_5 | RF | B | 0 | 0 | 0 | 27 | True |
| GK | RS1_5 | RF | C | 0 | 1 | 1 | 27 | True |
| GK | RS1_5 | XGB | A | 0 | 0 | 0 | 27 | True |
| GK | RS1_5 | XGB | B | 0 | 0 | 0 | 27 | True |
| GK | RS1_5 | XGB | C | 2 | 1 | -1 | 27 | True |
| MID | RS1 | LOGREG | A | 0 | 0 | 0 | 136 | True |
| MID | RS1 | LOGREG | B | 16 | 18 | 2 | 136 | True |
| MID | RS1 | LOGREG | C | 4 | 4 | 0 | 136 | True |
| MID | RS1 | MLP | A | 2 | 2 | 0 | 136 | True |
| MID | RS1 | MLP | B | 2 | 1 | -1 | 136 | True |
| MID | RS1 | MLP | C | 5 | 5 | 0 | 136 | True |
| MID | RS1 | RF | A | 4 | 4 | 0 | 136 | True |
| MID | RS1 | RF | B | 0 | 0 | 0 | 136 | True |
| MID | RS1 | RF | C | 5 | 5 | 0 | 136 | True |
| MID | RS1 | XGB | A | 3 | 3 | 0 | 136 | True |
| MID | RS1 | XGB | B | 3 | 4 | 1 | 136 | True |
| MID | RS1 | XGB | C | 5 | 5 | 0 | 136 | True |
| MID | RS1_2 | LOGREG | A | 0 | 0 | 0 | 132 | True |
| MID | RS1_2 | LOGREG | B | 7 | 8 | 1 | 132 | True |
| MID | RS1_2 | LOGREG | C | 2 | 2 | 0 | 132 | True |
| MID | RS1_2 | MLP | A | 1 | 0 | -1 | 132 | True |
| MID | RS1_2 | MLP | B | 3 | 3 | 0 | 132 | True |
| MID | RS1_2 | MLP | C | 4 | 3 | -1 | 132 | True |
| MID | RS1_2 | RF | A | 0 | 3 | 3 | 132 | True |
| MID | RS1_2 | RF | B | 7 | 0 | -7 | 132 | True |
| MID | RS1_2 | RF | C | 3 | 4 | 1 | 132 | True |
| MID | RS1_2 | XGB | A | 2 | 2 | 0 | 132 | True |
| MID | RS1_2 | XGB | B | 1 | 7 | 6 | 132 | True |
| MID | RS1_2 | XGB | C | 4 | 3 | -1 | 132 | True |
| MID | RS1_3 | LOGREG | A | 0 | 0 | 0 | 130 | True |
| MID | RS1_3 | LOGREG | B | 16 | 14 | -2 | 130 | True |
| MID | RS1_3 | LOGREG | C | 3 | 3 | 0 | 130 | True |
| MID | RS1_3 | MLP | A | 0 | 0 | 0 | 130 | True |
| MID | RS1_3 | MLP | B | 1 | 5 | 4 | 130 | True |
| MID | RS1_3 | MLP | C | 3 | 3 | 0 | 130 | True |
| MID | RS1_3 | RF | A | 1 | 1 | 0 | 130 | True |
| MID | RS1_3 | RF | B | 0 | 0 | 0 | 130 | True |
| MID | RS1_3 | RF | C | 4 | 4 | 0 | 130 | True |
| MID | RS1_3 | XGB | A | 0 | 1 | 1 | 130 | True |
| MID | RS1_3 | XGB | B | 1 | 1 | 0 | 130 | True |
| MID | RS1_3 | XGB | C | 4 | 4 | 0 | 130 | True |
| MID | RS1_5 | LOGREG | A | 0 | 0 | 0 | 130 | True |
| MID | RS1_5 | LOGREG | B | 6 | 6 | 0 | 130 | True |
| MID | RS1_5 | LOGREG | C | 1 | 1 | 0 | 130 | True |
| MID | RS1_5 | MLP | A | 1 | 2 | 1 | 130 | True |
| MID | RS1_5 | MLP | B | 4 | 3 | -1 | 130 | True |
| MID | RS1_5 | MLP | C | 4 | 3 | -1 | 130 | True |
| MID | RS1_5 | RF | A | 0 | 1 | 1 | 130 | True |
| MID | RS1_5 | RF | B | 0 | 0 | 0 | 130 | True |
| MID | RS1_5 | RF | C | 4 | 4 | 0 | 130 | True |
| MID | RS1_5 | XGB | A | 1 | 2 | 1 | 130 | True |
| MID | RS1_5 | XGB | B | 0 | 0 | 0 | 130 | True |
| MID | RS1_5 | XGB | C | 4 | 3 | -1 | 130 | True |

### A16 — Table J in full

The authoritative PLAN §20 representation-comparison table: every PLAN §19.3 level with the
§19.4 descriptive summaries for both co-primary metrics.

| PLAN 19.3 level | Tier | Metric identity | Route | Source | n | mean Δ | median Δ | + | − | prop + | Detail table |
|:---|:---|:---|:---|:---|---:|---:|---:|---:|---:|---:|:---|
| CO-PRIMARY - overall horizon (16 horizon x algorithm cells) | CO-PRIMARY | Position-stratified Macro ROC AUC | 13.2.2 | E11 | 16 | -0.0020 | +0.0015 | 9 | 7 | 0.562 | TABLE_J2_coprimary_overall_horizon.csv |
| CO-PRIMARY - overall horizon (16 horizon x algorithm cells) | CO-PRIMARY | Position-stratified Macro AP | 13.2.3 | E11 | 16 | +0.0023 | -0.0006 | 8 | 8 | 0.500 | TABLE_J2_coprimary_overall_horizon.csv |
| CO-PRIMARY baseline - overall horizon | CO-PRIMARY baseline | Position-stratified Macro AP prevalence baseline | 13.2.3 | E11 | 16 | +0.0000 | +0.0000 | 8 | 8 | 0.500 | TABLE_J2b_ap_baseline_and_lift.csv |
| CO-PRIMARY - overall horizon, AP lift above baseline (descriptive) | CO-PRIMARY (descriptive lift) | Position-stratified Macro AP minus its prevalence baseline | 13.2.3 | E11 | 16 | +0.0023 | -0.0006 | 8 | 8 | 0.500 | TABLE_J2b_ap_baseline_and_lift.csv |
| CO-PRIMARY - matched cells (64 position x horizon x algorithm) | CO-PRIMARY | Macro ROC AUC | 13.1 | E10 | 64 | -0.0026 | +0.0018 | 33 | 31 | 0.516 | TABLE_J1_coprimary_matched_cells.csv |
| Per position - GK (16 cells) | CO-PRIMARY by position | Macro ROC AUC | 13.1 | E10 | 16 | -0.0021 | +0.0073 | 9 | 7 | 0.562 | TABLE_J3_delta_summaries.csv |
| Per position - DEF (16 cells) | CO-PRIMARY by position | Macro ROC AUC | 13.1 | E10 | 16 | +0.0064 | +0.0062 | 13 | 3 | 0.812 | TABLE_J3_delta_summaries.csv |
| Per position - MID (16 cells) | CO-PRIMARY by position | Macro ROC AUC | 13.1 | E10 | 16 | -0.0075 | -0.0049 | 6 | 10 | 0.375 | TABLE_J3_delta_summaries.csv |
| Per position - FWD (16 cells) | CO-PRIMARY by position | Macro ROC AUC | 13.1 | E10 | 16 | -0.0073 | -0.0104 | 5 | 11 | 0.312 | TABLE_J3_delta_summaries.csv |
| Per horizon - RS1 (16 cells) | CO-PRIMARY by horizon | Macro ROC AUC | 13.1 | E10 | 16 | -0.0040 | +0.0002 | 8 | 8 | 0.500 | TABLE_J3_delta_summaries.csv |
| Per horizon - RS1_2 (16 cells) | CO-PRIMARY by horizon | Macro ROC AUC | 13.1 | E10 | 16 | -0.0047 | -0.0095 | 7 | 9 | 0.438 | TABLE_J3_delta_summaries.csv |
| Per horizon - RS1_3 (16 cells) | CO-PRIMARY by horizon | Macro ROC AUC | 13.1 | E10 | 16 | +0.0016 | +0.0050 | 10 | 6 | 0.625 | TABLE_J3_delta_summaries.csv |
| Per horizon - RS1_5 (16 cells) | CO-PRIMARY by horizon | Macro ROC AUC | 13.1 | E10 | 16 | -0.0034 | +0.0008 | 8 | 8 | 0.500 | TABLE_J3_delta_summaries.csv |
| Per algorithm - LOGREG (16 cells) | CO-PRIMARY by algorithm | Macro ROC AUC | 13.1 | E10 | 16 | +0.0007 | +0.0014 | 8 | 8 | 0.500 | TABLE_J3_delta_summaries.csv |
| Per algorithm - RF (16 cells) | CO-PRIMARY by algorithm | Macro ROC AUC | 13.1 | E10 | 16 | -0.0041 | -0.0016 | 8 | 8 | 0.500 | TABLE_J3_delta_summaries.csv |
| Per algorithm - XGB (16 cells) | CO-PRIMARY by algorithm | Macro ROC AUC | 13.1 | E10 | 16 | +0.0051 | +0.0061 | 10 | 6 | 0.625 | TABLE_J3_delta_summaries.csv |
| Per algorithm - MLP (16 cells) | CO-PRIMARY by algorithm | Macro ROC AUC | 13.1 | E10 | 16 | -0.0122 | -0.0127 | 7 | 9 | 0.438 | TABLE_J3_delta_summaries.csv |
| CO-PRIMARY - matched cells (64 position x horizon x algorithm) | CO-PRIMARY | Macro Average Precision | 13.1 | E10 | 64 | +0.0034 | +0.0003 | 32 | 32 | 0.500 | TABLE_J1_coprimary_matched_cells.csv |
| Per position - GK (16 cells) | CO-PRIMARY by position | Macro Average Precision | 13.1 | E10 | 16 | +0.0159 | +0.0112 | 10 | 6 | 0.625 | TABLE_J3_delta_summaries.csv |
| Per position - DEF (16 cells) | CO-PRIMARY by position | Macro Average Precision | 13.1 | E10 | 16 | +0.0128 | +0.0101 | 11 | 5 | 0.688 | TABLE_J3_delta_summaries.csv |
| Per position - MID (16 cells) | CO-PRIMARY by position | Macro Average Precision | 13.1 | E10 | 16 | +0.0056 | +0.0017 | 8 | 8 | 0.500 | TABLE_J3_delta_summaries.csv |
| Per position - FWD (16 cells) | CO-PRIMARY by position | Macro Average Precision | 13.1 | E10 | 16 | -0.0208 | -0.0193 | 3 | 13 | 0.188 | TABLE_J3_delta_summaries.csv |
| Per horizon - RS1 (16 cells) | CO-PRIMARY by horizon | Macro Average Precision | 13.1 | E10 | 16 | +0.0072 | +0.0026 | 8 | 8 | 0.500 | TABLE_J3_delta_summaries.csv |
| Per horizon - RS1_2 (16 cells) | CO-PRIMARY by horizon | Macro Average Precision | 13.1 | E10 | 16 | -0.0069 | -0.0084 | 6 | 10 | 0.375 | TABLE_J3_delta_summaries.csv |
| Per horizon - RS1_3 (16 cells) | CO-PRIMARY by horizon | Macro Average Precision | 13.1 | E10 | 16 | +0.0096 | +0.0130 | 9 | 7 | 0.562 | TABLE_J3_delta_summaries.csv |
| Per horizon - RS1_5 (16 cells) | CO-PRIMARY by horizon | Macro Average Precision | 13.1 | E10 | 16 | +0.0037 | +0.0081 | 9 | 7 | 0.562 | TABLE_J3_delta_summaries.csv |
| Per algorithm - LOGREG (16 cells) | CO-PRIMARY by algorithm | Macro Average Precision | 13.1 | E10 | 16 | -0.0077 | -0.0095 | 6 | 10 | 0.375 | TABLE_J3_delta_summaries.csv |
| Per algorithm - RF (16 cells) | CO-PRIMARY by algorithm | Macro Average Precision | 13.1 | E10 | 16 | -0.0040 | -0.0043 | 6 | 10 | 0.375 | TABLE_J3_delta_summaries.csv |
| Per algorithm - XGB (16 cells) | CO-PRIMARY by algorithm | Macro Average Precision | 13.1 | E10 | 16 | +0.0156 | +0.0097 | 11 | 5 | 0.688 | TABLE_J3_delta_summaries.csv |
| Per algorithm - MLP (16 cells) | CO-PRIMARY by algorithm | Macro Average Precision | 13.1 | E10 | 16 | +0.0097 | +0.0077 | 9 | 7 | 0.562 | TABLE_J3_delta_summaries.csv |
| Secondary - overall horizon, pooled Macro F1 (16 cells) | SECONDARY | Pooled Macro F1 | 13.2.1 | E11 | 16 | -0.0057 | -0.0037 | 4 | 12 | 0.250 | TABLE_J2_coprimary_overall_horizon.csv |
| Secondary - matched cells, macro precision (64 cells) | SECONDARY | Macro Precision | 13.1 | E10 | 64 | +0.0061 | +0.0038 | 33 | 31 | 0.516 | TABLE_J8_secondary_matched_cells.csv |
| Secondary - matched cells, Regular precision (64 cells) | SECONDARY (per class) | Regular precision | 13.1 | E10 | 64 | -0.0113 | -0.0042 | 28 | 33 | 0.438 | TABLE_J8_secondary_matched_cells.csv |
| Secondary - matched cells, Elite precision (64 cells) | SECONDARY (per class) | Elite precision | 13.1 | E10 | 64 | -0.0066 | +0.0050 | 33 | 30 | 0.516 | TABLE_J8_secondary_matched_cells.csv |
| Secondary - matched cells, Superstar precision (64 cells) | SECONDARY (per class) | Superstar precision | 13.1 | E10 | 64 | +0.0362 | +0.0000 | 24 | 15 | 0.375 | TABLE_J8_secondary_matched_cells.csv |
| Secondary - matched cells, macro recall (64 cells) | SECONDARY | Macro Recall | 13.1 | E10 | 64 | -0.0045 | -0.0042 | 29 | 32 | 0.453 | TABLE_J8_secondary_matched_cells.csv |
| Secondary - matched cells, Regular recall (64 cells) | SECONDARY (per class) | Regular recall | 13.1 | E10 | 64 | -0.0006 | +0.0000 | 26 | 25 | 0.406 | TABLE_J8_secondary_matched_cells.csv |
| Secondary - matched cells, Elite recall (64 cells) | SECONDARY (per class) | Elite recall | 13.1 | E10 | 64 | -0.0116 | +0.0000 | 23 | 24 | 0.359 | TABLE_J8_secondary_matched_cells.csv |
| Secondary - matched cells, Superstar recall (64 cells) | SECONDARY (per class) | Superstar recall | 13.1 | E10 | 64 | -0.0013 | +0.0000 | 12 | 13 | 0.188 | TABLE_J8_secondary_matched_cells.csv |
| Secondary - matched cells, macro f1 (64 cells) | SECONDARY | Macro F1 | 13.1 | E10 | 64 | -0.0007 | +0.0002 | 33 | 31 | 0.516 | TABLE_J8_secondary_matched_cells.csv |
| Secondary - matched cells, Regular f1 (64 cells) | SECONDARY (per class) | Regular f1 | 13.1 | E10 | 64 | -0.0054 | +0.0000 | 30 | 31 | 0.469 | TABLE_J8_secondary_matched_cells.csv |
| Secondary - matched cells, Elite f1 (64 cells) | SECONDARY (per class) | Elite f1 | 13.1 | E10 | 64 | -0.0090 | -0.0044 | 31 | 32 | 0.484 | TABLE_J8_secondary_matched_cells.csv |
| Secondary - matched cells, Superstar f1 (64 cells) | SECONDARY (per class) | Superstar f1 | 13.1 | E10 | 64 | +0.0123 | +0.0000 | 23 | 17 | 0.359 | TABLE_J8_secondary_matched_cells.csv |
| Secondary - matched cells, accuracy (64 cells) | SECONDARY (descriptive) | Accuracy | 13.1 | E10 | 64 | -0.0057 | +0.0000 | 27 | 27 | 0.422 | TABLE_J8_secondary_matched_cells.csv |
| Per class - Regular ROC AUC (64 cells) | Per class | Regular ROC AUC | 13.1 | E10 | 64 | -0.0063 | -0.0048 | 26 | 37 | 0.406 | TABLE_J9_perclass_comparison.csv |
| Per class - Elite ROC AUC (64 cells) | Per class | Elite ROC AUC | 13.1 | E10 | 64 | +0.0035 | +0.0034 | 35 | 29 | 0.547 | TABLE_J9_perclass_comparison.csv |
| Per class - Superstar ROC AUC (64 cells) | Per class | Superstar ROC AUC | 13.1 | E10 | 64 | -0.0051 | -0.0064 | 24 | 38 | 0.375 | TABLE_J9_perclass_comparison.csv |
| Per class - Regular Average Precision (64 cells) | Per class | Regular Average Precision | 13.1 | E10 | 64 | -0.0036 | -0.0013 | 28 | 36 | 0.438 | TABLE_J9_perclass_comparison.csv |
| Per class - Elite Average Precision (64 cells) | Per class | Elite Average Precision | 13.1 | E10 | 64 | -0.0023 | -0.0096 | 27 | 37 | 0.422 | TABLE_J9_perclass_comparison.csv |
| Per class - Superstar Average Precision (64 cells) | Per class | Superstar Average Precision | 13.1 | E10 | 64 | +0.0161 | +0.0060 | 35 | 28 | 0.547 | TABLE_J9_perclass_comparison.csv |
| CV - matched cells, mean (64 cells) | CV (robustness) | CV Macro ROC AUC | 13.1 | E09 | 64 | +0.0036 | +0.0025 | 37 | 27 | 0.578 | TABLE_J6_cv_comparison.csv |
| CV - matched cells, SD (64 cells) | CV (robustness) | CV Macro ROC AUC SD | 13.1 | E09 | 64 | +0.0006 | +0.0023 | 34 | 30 | 0.531 | TABLE_J6_cv_comparison.csv |
| CV - matched cells, mean (64 cells) | CV (robustness) | CV Macro Average Precision | 13.1 | E09 | 64 | +0.0034 | +0.0012 | 36 | 28 | 0.562 | TABLE_J6_cv_comparison.csv |
| CV - matched cells, SD (64 cells) | CV (robustness) | CV Macro Average Precision SD | 13.1 | E09 | 64 | +0.0030 | +0.0038 | 38 | 26 | 0.594 | TABLE_J6_cv_comparison.csv |
| CV - matched cells, mean (64 cells) | CV (robustness) | CV Macro F1 | 13.1 | E09 | 64 | +0.0037 | +0.0056 | 38 | 26 | 0.594 | TABLE_J6_cv_comparison.csv |
| CV - matched cells, SD (64 cells) | CV (robustness) | CV Macro F1 SD | 13.1 | E09 | 64 | +0.0083 | +0.0033 | 38 | 26 | 0.594 | TABLE_J6_cv_comparison.csv |
| Selected features - Jaccard overlap per cell | Descriptive | Jaccard similarity of the two final feature sets | - | E07 (frozen feature sets) | 16 | +0.9627 | +0.9872 | 8 | 0 | 0.500 | TABLE_J11_feature_set_overlap.csv, TABLE_J11b_feature_unique_lists.csv |
| Configurations - hyperparameters and imbalance arm | Descriptive | agreement rate of the selected final configuration | - | E10 (frozen configurations) | 64 | +0.0067 | +0.0012 | 51 | 13 | 0.797 | TABLE_J14_configuration_comparison.csv |
| SHAP - Top-3 / Top-5 overlap and Spearman of rank percentiles | Descriptive | within-cell rank-percentile agreement (scale-free) | - | E14 (frozen SHAP rank artefacts) | 48 | +0.7736 | +0.8256 | 42 | 175 | 0.875 | TABLE_J15_shap_cell_agreement.csv, TABLE_J16_shap_feature_percentiles.csv, TABLE_J17_family_standing_by_position.csv, TABLE_J20_adv_vs_trad_contrast.csv |
| Extreme errors - the two extreme-error sets | Descriptive | extreme-error case counts by shape A / B / C | - | E16 (frozen TABLE_H) | 192 | +0.1094 | +0.0000 | 43 | 37 | 0.224 | TABLE_J29_extreme_error_shapes.csv, TABLE_J31_player_level_error_transitions.csv, TABLE_J32_recurring_hard_cases.csv |
| Extreme errors - players misclassified under one representation only | Descriptive | player-level error-status transitions on the sealed TEST set | - | E10 predictions (frozen) | 64 | -0.5469 | +0.0000 | 266 | 301 | 0.422 | TABLE_J30_error_transitions_by_cell.csv, TABLE_J31b_error_transitions_by_group.csv |

---

*End of E19_ARTICLE_MASTER.md. The joint paper can be written from this document together with
`research/academic_research/RAW_EXPERIMENT_ARTICLE_MASTER.md` and
`sagi_pool/SAGI_NORMALIZED_EXPERIMENT_ARTICLE_MASTER.md`, without reopening the analysis.*
