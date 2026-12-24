# Cross-representation metric harmonization — RAW ↔ NORMALIZED

**Purpose.** RAW and NORMALIZED are two independent experimental
representations being compared in one academic paper. They were executed
independently by two researchers, by design, and they named several derived
metrics differently. This package establishes, with evidence, which metric
names on the two sides denote **the same measured quantity**, so the joint
manuscript can speak one vocabulary without ever implying the two runs produced
the same numbers.

**What this is not.** This is a *nomenclature* reconciliation. It does not
merge the two result sets, does not execute E19, does not introduce any
comparison or statistical test, and does not alter any measurement. The two
representations remain scientifically independent.

| | |
|---|---|
| Mappings | **33** — E11 7, E12 12, E13 8, E17 6 |
| RAW spine rows governed | **1,000** (all matched, 0 ambiguous, 0 unmatched) |
| Additional NORMALIZED rows | **1,812** (finer granularity, retained and identified) |
| Exact semantic equivalence | **25** |
| Equivalent after explicit transformation | **8** (all E13) |
| Genuine methodological differences | **0** |
| Unproven / ambiguous | **0** |
| Required by the pre-registered E19 | **4** |
| RAW freeze root validated against | `01075d51…60b4a5` |
| NORMALIZED freeze root validated against | `5b236cb6…071e10f` |

Machine-readable table: **`METRIC_HARMONIZATION_CROSSWALK.csv`** (33 rows, 25
columns). Validator: **`validate_harmonization.py`** (read-only).
Results: **`VALIDATION_RESULTS.txt`**, **`STAGE_COVERAGE.csv`**.

---

## 1. The canonical comparison schema

Both representations can be expressed in one schema **without changing any
measurement**. Five things are kept strictly separate:

| concept | field | example |
|---|---|---|
| **Scientific metric identity** — what is measured | `canonical_metric_id` | `roc_auc_strat` |
| **Display name** — how the manuscript renders it | `display_name` | Position-stratified Macro ROC AUC |
| **Original source-field name** — preserved on both sides, never overwritten | `raw_metric_name`, `normalized_metric_name` | `roc_auc_macro_stratified` / `macro_roc_auc_strat` |
| **Structural coordinates** — where the measurement sits | `representation, stage, dataset_id, position, horizon, algorithm, scope, class, metric_route` | `RAW, E11, –, –, RS1, LOGREG, OVERALL, macro, 13.2.2` |
| **Scientific result value** — never harmonized | `value`, plus `n_support` and provenance | a result |

The canonical identity is the *measurement*. `representation` is a coordinate,
never part of the identity.

> **The unified nomenclature does not imply equal results.** RAW and
> NORMALIZED values differ, and are *supposed* to differ — that difference is
> the H3 finding. A shared canonical name means "these two numbers answer the
> same question", never "these two numbers are the same".

### The join key

A metric name **alone is not a sufficient key**. The full key is:

```
stage · dataset_id · position · horizon · algorithm · scope · class · metric_route
```

`metric_route` is load-bearing, not decorative — see §4.

---

## 2. Equivalence classification

Each mapping carries exactly one verdict from a frozen vocabulary:

| class | meaning | count |
|---|---|---|
| `EXACT_SEMANTIC_EQUIVALENCE` | same formula, same inputs, same estimand, same coordinates; the names differ and nothing else | 25 |
| `EQUIVALENT_AFTER_EXPLICIT_TRANSFORMATION` | same estimand, but one side stores a coordinate in a different column; the transformation is deterministic and information-preserving | 8 |
| `DIFFERENT_GRANULARITY` | one side aggregates the other | 0 |
| `GENUINE_METHODOLOGICAL_DIFFERENCE` | the computations differ | 0 |
| `UNPROVEN_OR_AMBIGUOUS` | not established | 0 |

A mapping was **never** classified as equivalent because a row could be joined
or because values happened to agree. Each required the formula, the
implementation, and the input lineage to match, and was confirmed by
independent recomputation.

---

## 3. The 33 mappings

### E11 — overall horizon (7) · all `EXACT_SEMANTIC_EQUIVALENCE`

Implementations: RAW `04_raw_E11_E18/scripts/e11_overall.py`;
NORMALIZED `SAGI_NORMALIZED_E10_E18/code/p2_e11.py`.

| id | RAW | NORMALIZED | route | E19 |
|---|---|---|---|---|
| E11-01 | `precision` | `pooled_precision` | 13.2.1 | — |
| E11-02 | `recall` | `pooled_recall` | 13.2.1 | — |
| E11-03 | `f1` | `pooled_f1` | 13.2.1 | **secondary** |
| E11-04 | `accuracy` | `pooled_accuracy` | 13.2.1 | — |
| E11-05 | `roc_auc_macro_stratified` | `macro_roc_auc_strat` | 13.2.2 | **CO-PRIMARY** |
| E11-06 | `average_precision_macro_stratified` | `macro_average_precision_strat` | 13.2.3 | **CO-PRIMARY** |
| E11-07 | `average_precision_macro_baseline` | `macro_average_precision_baseline_strat` | 13.2.3 | **CO-PRIMARY baseline** |

**Route 13.2.1 (E11-01…04)** — hard labels pooled over the four position
models within a horizon, 421 sealed-TEST players:

```
precision_recall_fscore_support(y_true, y_pred, labels=[0,1,2],
                                average=None | 'macro', zero_division=0)
accuracy_score(y_true, y_pred)
```

**Route 13.2.2 (E11-05)** — AUC is computed *within* each position and then
combined; probabilities are never pooled across positions:

```
AUC_strat(c) = Σ_p w_p · AUC_p(c) / Σ_p w_p      w_p = n_pos_p · n_neg_p
macro        = unweighted mean over the 3 classes
```

A position contributes iff `w_p > 0`. RAW's predicate `usable and w>0` and
NORMALIZED's `w>0 and isfinite(auc)` are the same condition, since
`usable ⟺ n_pos≥1 ∧ n_neg≥1 ⟺ w≥1`. Both sides enforce the cross-position
guard before any probability reaches `roc_auc_score`.

**Route 13.2.3 (E11-06, E11-07)**:

```
AP_strat(c)       = Σ_p n_pos_p · AP_p(c) / Σ_p n_pos_p
baseline_strat(c) = Σ_p n_pos_p · prev_p(c) / Σ_p n_pos_p,  prev_p = n_pos_p/n_p
macro             = unweighted mean over the 3 classes
```

The baseline is **mandatory** alongside stratified AP under PLAN §14.3 route 3,
which is why it is a first-class mapping and not an annotation.

Note on `accuracy` (E11-04): accuracy has no class dimension. Both sides record
it at `class=macro`, and NORMALIZED deliberately does **not** prefix it with
`macro_`. That asymmetry is correct on both sides.

**The macro is an aggregate of the per-class values** — verified on both sides
as the *unweighted* mean. The reverse does not hold.

### E12 — algorithm comparison (12) · all `EXACT_SEMANTIC_EQUIVALENCE`

Implementations: RAW `e12_algocomp.py` (`rank`);
NORMALIZED `p2_e12.py` with `p2_common.mean_rank_desc`.

Shared rule: rank the four algorithms **descending** on the referenced value,
rank 1 = largest, exact ties share the arithmetic mean rank. RAW's
`sum(range(i+1, j+2))/(j-i+1)` and NORMALIZED's `(pos + pos + (j-k))/2` are the
same mean.

| id | RAW | NORMALIZED | scope / route | source |
|---|---|---|---|---|
| E12-01 | `accuracy_rank` | `rank__accuracy` | FINAL / 13.1 | E10 `test_metrics_macro.csv` |
| E12-02 | `precision_rank` | `rank__macro_precision` | FINAL / 13.1 | E10 |
| E12-03 | `recall_rank` | `rank__macro_recall` | FINAL / 13.1 | E10 |
| E12-04 | `f1_rank` | `rank__macro_f1` | FINAL / 13.1 | E10 |
| E12-05 | `roc_auc_rank` | `rank__macro_roc_auc` | FINAL / 13.1 | E10 |
| E12-06 | `average_precision_rank` | `rank__macro_average_precision` | FINAL / 13.1 | E10 |
| E12-07 | `roc_auc_rank` | `rank__macro_roc_auc_strat` | **OVERALL / 13.2.2** | E11 stratified macro |
| E12-08 | `average_precision_rank` | `rank__macro_average_precision_strat` | **OVERALL / 13.2.3** | E11 stratified macro |
| E12-09 | `pooled_accuracy_rank` | `rank__pooled_accuracy` | OVERALL / 13.2.1 | E11 pooled |
| E12-10 | `pooled_precision_rank` | `rank__pooled_precision` | OVERALL / 13.2.1 | E11 pooled |
| E12-11 | `pooled_recall_rank` | `rank__pooled_recall` | OVERALL / 13.2.1 | E11 pooled |
| E12-12 | `pooled_f1_rank` | `rank__pooled_f1` | OVERALL / 13.2.1 | E11 pooled |

### E13 — H1 horizon deltas (8) · all `EQUIVALENT_AFTER_EXPLICIT_TRANSFORMATION`

Implementations: RAW `e13_h1.py` lines 143–177; NORMALIZED `p2_e13.py`
lines 85–104. Both compute

```
Δ = v(contrast horizon) − v(RS1)        reference RS1, contrasts RS1_2/RS1_3/RS1_5
direction = + / − / 0
```

with the **same subtraction order** and the same reference. RAW's `direction()`
and NORMALIZED's `sign_of()` are identical.

| id | RAW base | NORMALIZED | scope / route |
|---|---|---|---|
| E13-01 | `roc_auc_delta_RS1_to_<H>` | `delta_vs_RS1__macro_roc_auc` | PER_POSITION / 13.1 |
| E13-02 | `roc_auc_delta_RS1_to_<H>` | `delta_vs_RS1__macro_roc_auc_strat` | OVERALL / 13.2.2 |
| E13-03 | `average_precision_delta_RS1_to_<H>` | `delta_vs_RS1__macro_average_precision` | PER_POSITION / 13.1 |
| E13-04 | `average_precision_delta_RS1_to_<H>` | `delta_vs_RS1__macro_average_precision_strat` | OVERALL / 13.2.3 |
| E13-05 | `pooled_accuracy_delta_RS1_to_<H>` | `delta_vs_RS1__pooled_accuracy` | OVERALL / 13.2.1 |
| E13-06 | `pooled_precision_delta_RS1_to_<H>` | `delta_vs_RS1__pooled_precision` | OVERALL / 13.2.1 |
| E13-07 | `pooled_recall_delta_RS1_to_<H>` | `delta_vs_RS1__pooled_recall` | OVERALL / 13.2.1 |
| E13-08 | `pooled_f1_delta_RS1_to_<H>` | `delta_vs_RS1__pooled_f1` | OVERALL / 13.2.1 |

#### The E13 transformation, precisely

**RAW encodes the horizon contrast inside the metric name** and clears the
coordinate columns:

```
metric     = "roc_auc_delta_RS1_to_RS1_2"
dataset_id = ""          (empty)
horizon    = ""          (empty)
position   = "MID"       (per-position rows only)
```

**NORMALIZED carries the contrast in the coordinate columns**:

```
metric     = "delta_vs_RS1__macro_roc_auc"
dataset_id = "MID_RS1_2"
horizon    = "RS1_2"
position   = "MID"
```

The transformation is therefore: **parse `<H>` out of the RAW metric name,
write it to `horizon`, and reconstruct `dataset_id = "<position>_<H>"`.**

It is deterministic, invertible and information-preserving — RAW loses nothing,
it stores the same coordinate in a different place. This is why these eight
mappings are classified as *equivalent after transformation* rather than
*exact*: the estimand is identical, the serialization is not.

Consequence for cardinality: RAW's 18 E13 metric names are 6 bases × 3
contrasts. Each base+route maps to **one** canonical identity evaluated at
**three** horizon coordinates.

### E17 — Friedman / Holm / Nemenyi (6) · all `EXACT_SEMANTIC_EQUIVALENCE`

Implementations: RAW `e17_stats.py`; NORMALIZED `p2_e17.py`. Identical on
every axis:

- input is E08 `outer_fold_metrics.csv` filtered to `class=='macro'` and
  `metric ∈ {f1, roc_auc}` — **so RAW's `f1` family *is* Macro F1**;
- blocks are the persisted outer folds in ascending `fold_index`, with the four
  algorithms in frozen column order;
- a fold row is dropped if **any** algorithm is NaN;
- `scipy.stats.friedmanchisquare`;
- Holm step-down **within each metric family separately**, ordered by
  `(p, frozen dataset index)`, `p_holm_i = min((m−i+1)·p_i, 1.0)` with a
  monotone running maximum, `m` = computable datasets in that family;
- α 0.05 for the omnibus; Nemenyi at α 0.10 only where `p_holm < 0.05`.

| id | RAW | NORMALIZED |
|---|---|---|
| E17-01 | `f1_friedman_statistic` | `friedman_statistic__macro_f1` |
| E17-02 | `f1_friedman_p_raw` | `friedman_p_raw__macro_f1` |
| E17-03 | `f1_friedman_p_holm` | `friedman_p_holm_adjusted__macro_f1` |
| E17-04 | `roc_auc_friedman_statistic` | `friedman_statistic__macro_roc_auc` |
| E17-05 | `roc_auc_friedman_p_raw` | `friedman_p_raw__macro_roc_auc` |
| E17-06 | `roc_auc_friedman_p_holm` | `friedman_p_holm_adjusted__macro_roc_auc` |

---

## 4. Route-dependent naming ambiguity — a name is not a key

**RAW reuses two metric names for two different estimands each.** This is the
single most important reason the crosswalk must be route-aware.

| RAW name | mapping | scope / route | what it actually measures |
|---|---|---|---|
| `roc_auc_rank` | E12-05 | FINAL / 13.1 | rank on **E10 per-dataset** Macro ROC AUC |
| `roc_auc_rank` | E12-07 | OVERALL / 13.2.2 | rank on **E11 position-stratified** macro |
| `average_precision_rank` | E12-06 | FINAL / 13.1 | rank on **E10 per-dataset** Macro AP |
| `average_precision_rank` | E12-08 | OVERALL / 13.2.3 | rank on **E11 position-stratified** macro |

The same applies to the E13 bases `roc_auc` and `average_precision`, each of
which appears at route 13.1 and at its stratified route.

**A join on metric name alone would silently conflate these pairs** and would
compare a per-dataset rank against an overall-horizon rank. Every such case
carries an explicit `disambiguation_rule`, and the validator enforces that
reused names are separated by `(scope, metric_route)`.

NORMALIZED's names are self-disambiguating, so the ambiguity is RAW-side only.

---

## 5. Coverage, and the additional NORMALIZED granularity

| stage | RAW names | NORM names | maps | RAW rows | NORM rows | matched | unmatched | ambiguous | NORM-only |
|---|---|---|---|---|---|---|---|---|---|
| E11 | 7 | 11 | 7 | 256 | 448 | **256** | 0 | 0 | 192 |
| E12 | 10 | 17 | 12 | 480 | 1,440 | **480** | 0 | 0 | 960 |
| E13 | 18 | 16 | 8 | 168 | 828 | **168** | 0 | 0 | 660 |
| E17 | 6 | 6 | 6 | 96 | 96 | **96** | 0 | 0 | 0 |
| **total** | | | **33** | **1,000** | **2,812** | **1,000** | **0** | **0** | **1,812** |

RAW's E11 count is **256**, not 320, because the authorized E18 serialization
amendment removed 64 redundant duplicate rows. See
`DUPLICATE_CORRECTION_PROVENANCE.md`.

### Are the 1,812 extra NORMALIZED rows new measurements?

The honest answer differs by stage, and the distinction matters:

| stage | extra rows | status |
|---|---|---|
| E11 | 192 | **Genuinely finer measurements — and RAW computed them too**, in `e11_overall_horizon/position_stratified_{auc,ap}.csv` (192 rows). RAW simply did not publish them into its frozen spine. Correspondence confirmed 192/192. |
| E12 | 960 | RAW computes per-class ranks for the two co-primary metrics only (`e12_algorithm_comparison/algorithm_ranking_by_class.csv`, 384 rows). For per-class `f1`/`precision`/`recall` RAW has **no ranking** — but all 144 underlying value sets are in its frozen spine, and ranking is a deterministic function of them. |
| E13 | 660 | RAW publishes the per-class E10 values (`e13_h1/horizon_performance_by_position.csv`, 768 rows) but **never differences them**. These are genuinely **new derived quantities** on the NORMALIZED side. |

**Direction of derivability.** The macro is the unweighted mean of the three
per-class values — verified on both sides. A per-class value is **not**
recoverable from the macro. So the NORMALIZED per-class rows are finer
*measurements*, not an alternative *presentation* of the same aggregate.

**Nothing is discarded.** No NORMALIZED result is dropped because RAW lacks the
same granularity. The extra rows are retained and explicitly identified. No
artificial RAW counterpart was invented for any of them.

**Two situations are kept distinct**, as required:

- *present in the frozen spine on one side only* — e.g. NORMALIZED per-class
  E11 stratified rows, where RAW has the same quantity in a **non-frozen**
  delivery artefact;
- *derivable but never computed* — e.g. per-class E13 deltas, where RAW has the
  inputs in its spine but never formed the difference.

Neither is treated as a missing measurement, and neither is fabricated.

---

## 6. What was verified, and how

| check | result |
|---|---|
| Each side reproduces its own accepted outputs | E11 pooled 208+208 values, stratified 192+192, E12 864+1,440 ranks, E13 168+828 deltas, E17 32+32 blocks — **0 mismatches**, rtol 1e-9 (1e-7 Friedman) |
| Cross-implementation agreement | both ranking implementations run over **both** sides' values agree on all **2,304** assignments |
| Join cardinality under the full key | **1,000 governed, 1,000 matched, 0 ambiguous, 0 unmatched** |
| Join-key sufficiency | within every mapping the full key is unique per RAW row; no match arises from an under-specified key |
| Duplicate coordinates | RAW 17,800 rows / 17,800 coordinates; NORMALIZED 19,612 / 19,612 — **zero duplicates on either side** |
| E09 / E10 paired alignment | identical key sets, 15,456 and 1,344 keys, zero asymmetry |
| Divergent code branches | three found (NORMALIZED's non-finite-`p` guard, NaN rank placement, the undefined-delta register) — **none ever fired** on the realised data |

Values are **allowed to differ** between representations and do. Equivalence
here is about the estimand and the computation, never about numeric agreement.

---

## 7. Boundaries

- This package **does not execute E19** and contains no E19 comparison,
  delta, or test.
- It **introduces no new inferential comparison**. PLAN §19.4 and §19.5 permit
  none, and none is added.
- It **does not narrow or expand the approved E19 scope**. Of the 33 mappings,
  **4** feed a pre-registered comparison; the other 29 are documented for the
  joint manuscript and for traceability only. See `E19_READINESS.md`.
- **H2B remains outside the current E19 scope**, per the frozen spec's
  `h2b.e19_relation`. Nothing here changes that.
- No file in either frozen `results/` tree was modified by this package.
- Any harmonized table produced later must live **here**, as a derived file
  reproducible from the accepted artefacts, and must never replace an
  experimental output.
