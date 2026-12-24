# Market value — the remaining stages

The architecture follows the one established for career classification, because that architecture
was reviewed, corrected and closed. What it does **not** carry over is any conclusion: the features
and relationships that separate career classes are not the features and relationships that explain
future market-value development, and the single-season EDA has already shown several places where
the two objectives give opposite answers.

Current position: **stage 2 complete** (objective, single-season EDA, feature-engineering proposal).
Stage 3 is a review gate and nothing proceeds past it without approval.

---

## The stages

| # | stage | deliverable | status |
|---|---|---|---|
| 1 | Objective definition | [`OBJECTIVE.md`](OBJECTIVE.md) | **done** |
| 2 | Single-season EDA and feature-engineering proposal | [`eda/REPORT.md`](eda/REPORT.md), [`eda/PROPOSAL.md`](eda/PROPOSAL.md) | **done** |
| 3 | **Review and approval of the single-season constructions** | [`eda/INVENTORY_SINGLE_SEASON.md`](eda/INVENTORY_SINGLE_SEASON.md) — 17 definitions, GK 7 / DEF 17 / MID 17 / FWD 17 | **done — CLOSED at round four** |
| 4 | Single-season candidate representation | `SPEC_SINGLE_SEASON.md` + the four single-season datasets with registries and input lists | not started |
| 5 | Historical EDA and proposal | [`eda/HISTORICAL_PROPOSAL.md`](eda/HISTORICAL_PROPOSAL.md) | **done — awaiting review** |
| 6 | **Review and approval of the historical constructions** | an approved historical feature list | **next — yours** |
| 7 | Multi-season candidate representation | `SPEC_HISTORICAL.md` + the four multi-season datasets | not started |
| 8 | Implementation and validation of both representations | a validation suite in the style of the classification build | not started |
| 9 | Statistical feature selection, adapted to continuous targets | [`SELECTION_METHODOLOGY.md`](SELECTION_METHODOLOGY.md) — preliminary, §13 answers the ANOVA-slot question; calibration deferred until stage 6 closes | **proposed — awaiting review** |

### 3 — Review and approval

The proposal is written to be reviewed **per feature and per family**, in the same form the
classification proposals used: each entry carries its professional meaning, the empirical
observation that motivated it, its exact definition, its measured evidence, and a recommendation
with its limitations. A family can be approved, rejected or returned for redefinition without
touching the others.

Nothing is implemented before this gate. That is deliberate: in the classification study the
construction stage produced 105 candidates, the review narrowed them to 44, and the second review
narrowed those to 15 — and the narrowing was driven by evidence the implementation would have
baked in.

### 4 — The single-season candidate representation

Once approved: build the four single-season datasets, each carrying the approved raw inputs
**unchanged** beside the approved constructions, with

- a **registry** naming every column's role (`candidate` / `supporting` / `metadata`), block, group,
  formula, source fields, professional interpretation and metric direction;
- an **input list** per cell, one name per line (names contain spaces — split on newlines, never on
  whitespace);
- a **validation suite** asserting the rules the classification build asserted: `x / 0` is
  undefined and never zero; genuine absence is distinguishable from structural absence; row counts,
  target, split and player sets unchanged; no estimator, resampling, selection, imputation or
  scaling appears anywhere in the directory;
- plus three rules this objective adds — **no feature may read any valuation after the cutoff
  season**; **every population-referenced feature stores its reference table and the table is
  computed from development rows only**; and **the three target columns and their metadata are
  carried unchanged, not merged**.

### 5–7 — The historical extension

The multi-season representation **preserves the approved current-season foundation and extends it**.
The single-season representation stays free of historical information — verified by asserting that
no `_s2..s5` or `tm_prior_*` column is read by any single-season feature.

The historical investigation covers four families, each to be proposed with its own evidence:

| family | the question it asks |
|---|---|
| **economic development** | how the valuation moved across the observed seasons — slope, peak, distance from peak, time since peak, and whether the current value is a recovery or a decline |
| **professional development** | whether performance is improving, and against what: the player's own earlier seasons, and the population of the same age |
| **playing exposure development** | whether minutes are growing, and whether a rising share of available minutes means more than a high absolute count |
| **competitive-level progression** | movement between league tiers and club tiers — the direction a career is travelling, not where it currently is |

> **Round four delivered stage 5.** `eda/HISTORICAL_PROPOSAL.md` proposes the representation by
> block, with exact definitions, applicable positions and expected dimensionality. Two findings
> there change what stages 6 to 9 have to settle:
>
> 1. **The window carries depths 2, 3, 4 and 5** — classification had no depth-4 window — and
>    **target availability at the long horizons falls with depth while median age rises with it**.
>    Any depth-specific treatment is therefore also an age- and horizon-specific treatment.
> 2. **The restricted player-block permutation cannot break an association that runs through
>    window depth**, because it matches donor players on block size. The chance floor in the
>    multi-season setting is a property of the FEATURE, not of the cell, and spans an elevenfold
>    range inside a single cell. A single scalar threshold over a historical vector is not
>    obviously defensible, and settling that is the central task of stage 9.

Two things are known in advance and will shape that stage. First, the multi-season setting has
**repeated players** (≈ 3.3 rows per player), unlike the single-season depth-1 stratum, so any
permutation reference there must be a **restricted player-block permutation**, not a row shuffle.
Second, history features must be written **adaptively** — NaN-aware reduction over the slots that
exist — because the fixed five-slot form is computable for only a third of the 2–5 stratum while
the adaptive form reaches 99.9% of it.

### 8 — Implementation and validation

Both representations are built by one script, validated by one suite, and documented by one
generated specification, so that a figure in a document cannot disagree with the data.

### 9 — Statistical feature selection for continuous targets

The approved classification methodology does not transfer unchanged, and the EDA has already
identified exactly where it breaks. This stage is a **separate proposal**, to be reviewed on its own
evidence, and it must settle at least these points:

| point | why the classification answer cannot simply be reused |
|---|---|
| **the relevance statistics** | η² and Cliff's δ are defined against a *class grouping*. With a continuous target there are no classes. **Round four settled what can take the ANOVA slot**: not a regression F-test, which is \|Pearson r\| rescaled and ranks features identically to it at fixed n, but the correlation ratio η over quantile bins of the *feature* — measured, and offered as an optional third criterion rather than a recommendation. See `SELECTION_METHODOLOGY.md` §13 |
| **the thresholds** | the literature benchmarks used in classification (0.010 / 0.10 / 0.147) are effect-size conventions for grouped comparisons. The measured association here is far smaller — the median \|ρ\| with the target is 0.022–0.038 — so a benchmark imported unchanged would retain almost nothing |
| **the null** | in the single-season setting a plain row permutation is correct, because each row is a distinct player. In the multi-season setting it is **not**, and the restricted player-block permutation must be used instead. The null is also **per horizon**, since the three row sets differ |
| **three targets, one feature list** | the approved rule is that screening statistics are computed per target and the selected list is one per cell. The combination rule across three horizons has to be stated and justified: a union, an intersection, a 2-of-3 rule, or a combined statistic |
| **the point mass at zero** | 20–28% of +1y targets are exactly zero. Any statistic that assumes a continuous target, and any bootstrap over it, has to be checked against that |
| **the non-stationary target** | the mean +1y target moves from −0.02 at anchor season 2015 to +0.30 at 2024. Whether screening should be computed within season, pooled, or pooled with the spread reported as a limitation, is a decision to take explicitly |
| **redundancy** | \|Pearson r\| ≥ 0.90 on common rows carries over directly; the pool here is larger and the correlation stage is O(n²), so `pair_matrix` should be computed once |

`career_classification/feature_selection/final/select/clsfs.py` is reusable **as machinery** —
the validity gate, the pooling of unordered categoricals, the iterative redundancy pruning with its
five-step retention rule, the fold-refitting contract, and `restricted_permutation` — but its
`feature_stats` and `passes` are written for a class grouping and will need a continuous-target
counterpart. The reuse is of the procedure's skeleton, not of its thresholds or its statistics.

---

## Standing rules for every remaining stage

1. **Development rows only** for every decision. The test split is read once, at the very end, by
   the model stage — never here.
2. **One shared representation per position and history setting, across all three horizons.**
   Screening statistics are per target; the representation and the selected list are not.
3. **The approved raw inputs are preserved** beside every construction. No raw metric is dropped
   during feature engineering — removal belongs to the selection stage.
4. **Applicability is computed from each cell's vocabulary, never asserted.** A construction exists
   for a position exactly when that position's approved input list contains all its components.
5. **Every candidate's arithmetic is defined once**, in one module, and imported by every script
   that touches it.
6. **Never seed from `hash()`** — Python salts string hashing per process. Use `zlib.crc32`.
7. **Every document figure is generated from the evidence files**, never transcribed.
8. **Short names.** This tree sits deep under a Hebrew path against the Windows 260-character
   limit; the classification build lost a day to it.
