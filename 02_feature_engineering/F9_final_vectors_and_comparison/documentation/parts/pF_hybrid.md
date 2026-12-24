---

## F — The hybrid approach

### F.1 What the hybrid arm is, and the question it isolates

The hybrid arm combines the **innovative candidate pool** with the **classical selection procedure**. It
asks exactly one question:

> **What does the approved classical statistical selection methodology choose, when the candidate
> pool is the one MALMAS produced instead of the hand-engineered classical pool?**

Everything else is held fixed. **No stage, test, threshold, criterion, decision rule or optimisation
was added, removed, reordered or recalibrated.** The selectors are not reimplementations: the frozen
classical modules are **imported from the classical tree and called**.

This is what makes the three-arm design interpretable. Reading across the arms:

| comparison | what varies | what is held fixed |
|---|---|---|
| classical vs hybrid | **the candidate pool** | the selection procedure |
| hybrid vs LLM SELECT | **the selection procedure** | the candidate pool |
| classical vs LLM SELECT | both | nothing |

The hybrid arm is therefore the pivot of the whole comparison: without it, a difference between the
classical and innovative arms could not be attributed to generation or to selection.

| | classification A and B | market value | destination performance |
|---|---|---|---|
| selector | `clsfs.fit` | `gsel.select` | `gsel.select` (reused) |
| selection approved | 2026-12-22 | 2026-12-23 | 2026-12-24 |
| units | 16 | 8 | 8 |
| target | `final_class` (Regular / Elite / Superstar) | log market value at horizons 1, 2, 3 | destination-season outcomes, 6–10 per unit |
| permutation analysis | 50 restricted player-block permutations | **none** — that arm performs none | **none** — inherited |
| sensitivity | the four relaxation rungs | the threshold ladder | the threshold ladder |

### F.2 Demonstration that the hybrid and LLM SELECT pools are identical

The brief asks for this to be *demonstrated*, not asserted, because the entire hybrid-versus-LLM
SELECT comparison depends on it. It was verified directly: for each of the 32 units, the set of
candidate names in the hybrid arm's own relevance record was compared against the set of candidate
names in the LLM SELECT candidate table, **as sets of literal strings**.

| | result |
|---|---|
| units compared | **32 of 32** |
| pools **set-identical**, name for name | **32 of 32** |
| mismatched units | **0** |
| features in LLM SELECT pools but not hybrid pools | **0** |
| features in hybrid pools but not LLM SELECT pools | **0** |
| pool totals | **3,857 = 3,857** |

Per-unit sizes agree exactly throughout: `cA/GK_s` 38 = 38, `mv/MID_m` 167 = 167, `dp/DEF_m` 178 = 178,
and so on for every unit. Verification script:
[`scripts/a03_compare.py`](scripts/a03_compare.py); the per-unit partition is in
[`tables/T06_selector_overlap.csv`](tables/T06_selector_overlap.csv), where for every objective
`both + llm_only + hybrid_only + neither` reproduces the pool size exactly — an independent
arithmetic confirmation that both selectors acted on the same object.

**LLM SELECT's scores, rankings and selections were not read and play no part in the hybrid arm.** The
two selections are independent decisions over a shared pool, which is precisely what licenses the
disagreement analysis in section G.6.

### F.3 Reuse of the classical implementation, and the representation adaptations

#### F.3.1 What was reused unchanged

| module | role | arm reusing it |
|---|---|---|
| `clsfs.py` | the full classification selector — validity, pooling, 2-of-3 relevance, encoding, redundancy | classification A and B |
| `gsel.py` | the market-value selector — relevance at `any` target, redundancy, five-step retention | market value, destination performance |
| `g00_stats.py` | `eta_corrected` (Kelley 1935), `feature_groups`, `BINS=10`, `MIN_GROUP=10` | all |
| `gtax.py` | the name-based professional taxonomy (see F.5) | all, as a validation reference |
| `_dp.py` | the destination-performance loader — `POS`, `CATEGORICAL`, `spearman`, `targets`, `prohibited` | destination performance |

The approved parameters were executed verbatim:

| classification (`clsfs.fit`) | | market value / destination performance (`gsel.select`) | |
|---|---:|---|---:|
| `eta2` | 0.0085 | `threshold` | 0.050 / **0.100** |
| `rho` | 0.085 | `redundancy` | 0.90 |
| `delta` | 0.12495 | `material` | 0.005 |
| `npass` | **2 of 3** | `min_players` | 10 |
| `omega2` | 0.010 | `min_n` | 200 |
| `r_max` | 0.90 | | |
| `min_coverage` / `min_rows` | 0.50 / 20 | | |

**One implementation note that is a finding rather than a detail.** The market-value measurements
frame was built from the classical arm's own `g00_stats` primitives, and **the partial correlation and
distance correlation that the classical `g01_measures` also recorded were not computed** — the adopted
rule screens on `abs_rho` and `eta` only, so those two would have been measured and then discarded.
This is why the 24 units complete in **2.4 minutes** rather than the 25–40 minutes estimated
beforehand. Nothing the rule consults was omitted.

A standing hazard was recorded explicitly: **`s04_select.py` must never be imported.** It executes its
whole pipeline at import time and would overwrite the classical destination-performance arm's own
evidence and data. Its `select_pool` is a thin wrapper over `gsel.select`, so the hybrid arm
reproduces the call directly.

#### F.3.2 Representation adaptations

The generated pool contains **more non-numeric candidates than the classical pool does**, because
MALMAS's agents favour band-style discretisations (D.5.2). The approved categorical procedure
therefore does more work here than it ever did classically, and the adaptation is in *how much* of the
approved procedure is exercised, not in the procedure itself.

For the 24 classification and market-value units: **23 non-numeric candidates** were given the
approved representations — 15 ordinal, 5 unordered, 1 binary, 2 datetime — and **85 recodings** were
applied across the units:

| treatment | occurrences |
|---|---:|
| unordered categorical | 44 |
| datetime → elapsed days before cutoff | 24 |
| ordinal → integer code | 14 |
| ordinal → integer code (per-unit vocabulary) | 2 |
| signed ordinal → −1 / 0 / +1 | 1 |

For destination performance the contrast is sharper still: **27 non-numeric candidates**, against the
classical pool's **two** (`foot`, `pos_primary`).

**Ordinal** features are mapped to integer codes in their stated order, which lets them enter the
numeric path (Spearman, Cliff's δ, the correlation ratio) rather than being one-hot expanded.
**Unordered** features are screened as one variable each, pooled below the approved support floor, and
one-hot encoded **only after they survive**. **Datetime** features become elapsed days before the
cutoff.

**The cutoff-reference convention, stated as the approximation it is.** Market value carries an exact
per-row `season_end` and it is used verbatim — and its month-day is *not* always 30 June, because
calendar-year leagues end 31 December. Classification A carries only `cutoff_season` and
classification B only `window_last`, so both use **30 June of the following year**. That is an
approximation of at most six months against elapsed spans running to twenty-five years; an exact
league-calendar join would have been a new stage, which the approval excludes. Negative elapsed
values — a transfer date after the cutoff — are **set to missing rather than carried as negative
time**.

**A guard, and what it caught.** Every ordinal mapping is checked for producing an all-NaN column, the
signature of a level-vocabulary mismatch. It fired on `cB/DEF_s` and caught a **real error**:
`height_band` is **two unrelated features sharing one name**, and the two vocabularies had been
documented against the wrong units. Corrected, they are `cB/DEF_s` = short / average / tall /
very_tall, and `mv/GK_m` = under_185 / 185_to_191 / over_191 — the latter with `unknown` restored to
MISSING rather than encoded as a level. *A silent miscode would have been invisible.*

### F.4 Why the classical and hybrid candidate pools are not nested, and what that means

**This is the single most important interpretive caveat in the whole comparison**, and the brief asks
for it explicitly.

#### F.4.1 The measurement

Measured directly over all 32 units by [`scripts/a04_nesting.py`](scripts/a04_nesting.py), with the
result in [`tables/T07_pool_nesting.csv`](tables/T07_pool_nesting.csv):

| objective | classical | hybrid | shared | classical-only | hybrid-only | Jaccard |
|---|---:|---:|---:|---:|---:|---:|
| classification_A | 846 | 948 | 540 | 306 | 408 | **0.431** |
| classification_B | 846 | 933 | 540 | 306 | 393 | **0.436** |
| market_value | 878 | 1,009 | 564 | 314 | 445 | **0.426** |
| destination_performance | 998 | 967 | 580 | 418 | 387 | **0.419** |
| **total** | **3,568** | **3,857** | **2,224** | **1,344** | **1,633** | **0.428** |

(Counts are per-unit occurrences summed over the 32 units. The hybrid arm's own record states the
equivalent figure in distinct feature names for its 24 units: **612 classical candidates absent from
the hybrid pools** and **96 hybrid originals absent from the classical pools**.)

**In all 32 of 32 units, each pool contains features the other does not.** Neither is a subset of the
other anywhere.

**A measurement caveat that had to be resolved first.** A raw intersection of literal names
*understates* the overlap in the multi-season units, because the two arms do not share one naming
convention for the cutoff season:

| arm | the cutoff season is named |
|---|---|
| classical — classification, market value | the metric's **bare name** (`Accurate passes, %`), plus named historical constructions (`A1_mv_vs_peak`, `BA_conceded_vs_peak`) |
| classical — destination performance | **`_s1` suffix** — the same convention as the hybrid arm |
| hybrid / LLM SELECT, every objective | **`_s1` suffix** throughout |

On raw names the shared count is **1,426**; after normalising the slot-1 marker it is **2,224**. The
difference is **a label, not content**, and the normalised figure is the one reported. Both are kept
in T07 so the correction is auditable. *Had this not been checked, the multi-season units would have
appeared to share almost nothing — Jaccard 0.001 for classification — and the comparison would have
been built on an artefact.*

#### F.4.2 Where the difference comes from

The non-nesting is **structural and was predictable from the two designs**:

- **Present in the classical pool, absent from the hybrid pool:** the entire hand-engineered
  historical layer — the `A*` market-value trajectory constructions, `BA_*`/`BC_*` performance
  change and slope constructions, `C*`, `D1`, `E*` and `F0xx` — together with the raw `_s2`–`_s5`
  slots. These are absent for the Configuration B reason given in D.2.4: they were never part of the
  baseline against which any generated feature's gain was measured.
- **Present in the hybrid pool, absent from the classical pool:** every MALMAS-generated feature, plus
  a set of original columns the classical arm did not admit (`inj_*` injury columns, `tm_prior_*`
  prior-transfer columns).

#### F.4.3 What this permits and forbids

**Permitted.** Comparing *what each design yields under one selection procedure* — retention rates,
professional composition, which categories survive. The selection procedure is identical, so a
difference in outcome is a difference between the two candidate designs.

**Forbidden.** Reading any difference as one method dominating the other **on a common pool**. There is
no common pool. In the hybrid record's own words: *"A hybrid-versus-classical comparison is between
two designs, not between a superset and a subset, and no result here should be read as one method
dominating the other."*

**Also forbidden, and worth stating separately:** the comparison says nothing about predictive
performance in either direction. No downstream model has been trained in this stage.

By contrast, **the hybrid-versus-LLM SELECT comparison does rest on a common pool** — verified
identical in F.2 — which is why section G.6 treats that disagreement as the methodologically cleanest
result in the study.

### F.5 The category taxonomy had to be rebuilt

`gtax.pro_category` matches metric **names** with regular expressions. It reads the classical pool
correctly and **cannot read a MALMAS-generated feature at all**. Applied to the hybrid pool it placed
**1,165 candidate rows into a single `unmatched` bucket** that held two unrelated things — generated
professional features and authored contextual originals.

The taxonomy was therefore rebuilt from **definitions**, in a stated order of evidence:

1. the metric dictionary's own `Category:`;
2. the feature definition naming a dictionary metric, including its `Computed as:` clause;
3. hand assignment for the 34 authored-context originals;
4. MALMAS provenance `source_columns`;
5. concepts matched against definition text;
6. `unmatched` where none of these settles it.

**Definition text deliberately outranks provenance**, because provenance is not always right:
`log1p_short_pass_failure` records `source_columns: age` while its own definition computes it from
"Accurate short / medium passes, %" (D.5.2).

A feature is **professional** if *any* of its evidence is professional football performance, and
**contextual** only if *all* of it is; a professional feature that also uses a contextual normaliser
carries a `contextual_component` flag rather than being demoted.

**Validation.** On the 1,725 rows `gtax` did match, the rebuilt taxonomy **agrees on all 1,725**. The
former `unmatched` bucket decomposes into 576 professional generated features, 211 contextual
generated, and the 378 contextual originals. No candidate in the 24 units remains unmatched; the class
is retained in the schema for destination performance, where it holds a single row.

This is what the brief means by the refined taxonomy: *meaningful generated constructions must not be
misclassified simply because their names do not match the original metric dictionary.* The
name-matching taxonomy would have mislabelled 1,165 rows.

### F.6 Validation and sensitivity

Only the analyses the respective classical arm had already performed were repeated. **Thresholds were
preserved; empirical results were recalculated on the hybrid pools.**

#### F.6.1 Is the measurement itself unchanged?

The strongest available check: wherever the hybrid and classical pools share a feature, the measured
association **must be the same number**.

| arm | shared rows compared | result |
|---|---:|---|
| market value | **1,668** (variable, horizon) rows with identical support | bias-corrected η reproduces **bit-identically**, max abs diff **0.00e+00**; \|Spearman ρ\| to **1.11e-16** over 1,626 |
| destination performance | **5,520** (variable, target) rows | `abs_rho` exact on **5,388 of 5,388**; η exact on **5,520 of 5,520**; max abs diff **0.00e+00 in every unit** |

The single excluded market-value variable is `height`, whose coverage is 0.961 in the classical panel
and 1.000 in the hybrid pool — **a pool provenance difference, not a measurement difference** (and a
recorded limitation; see H.2).

#### F.6.2 The classification permutation null

50 restricted player-block permutations per dataset, seed 20261224. Each player's whole label block is
permuted among players with the same number of rows, preserving the class multiset, the within-player
label pattern and every cluster size.

| stage | observed | null | ratio |
|---|---:|---:|---:|
| relevance, adopted rung | 0.638 | 0.151 | **4.23** |
| complete, after redundancy | 0.497 | 0.121 | **4.12** |

The ratio falls monotonically as the thresholds relax — **5.35, 4.23, 3.33, 2.23** across the four
rungs — which is the shape the classical arm measured and the evidence the 15% rung was adopted on.

**One place where the hybrid arm is *better* evidenced than the classical arm.** The classical arm had
to resolve retention ties on full-row statistics inside its permutations, because recomputing
common-row statistics inside 50 × 16 × 4 runs was not affordable — a disclosed approximation. In the
hybrid arm **the whole approved procedure, `clsfs.fit` itself, was re-run under each permuted label
vector in 3.4 minutes**, so that compromise was not needed. Its observed column reproduces the
production counts exactly, which doubles as a determinism check.

#### F.6.3 Threshold sensitivity

| market value | selected | | destination performance | selected |
|---:|---:|---|---:|---:|
| **0.050 (approved)** | **441** | | **0.100 (approved)** | **726** |
| 0.070 | 327 | | 0.085 | 761 |
| 0.100 | 199 | | 0.070 | 782 |
| | | | 0.050 | 803 |

Both ladders **reproduce the production selection exactly at the approved threshold**, confirming that
the sensitivity pass and the production run agree. Both are monotone.

#### F.6.4 Integrity and preservation

| check group | result |
|---|---|
| classification + market value, 24 units × 15 checks | **360 of 360 passed**, 239 SHA-256 checksums |
| destination performance, groups A–G | **141 checks, 141 passed, 0 failed** |
| summary figures re-derived from the artefacts | **216 comparisons** across the 24 units, all in agreement |
| redundancy rule binding | max \|r\| among dp numeric survivors **0.8918–0.8999 in every unit, all < 0.90** |
| all five retention steps exercised (dp) | step 1 **2**, step 2 **60**, step 3 **29**, step 4 **41**, step 5 **3** = 135 |
| Development-only (dp, differential) | development rows only in all 8; test rows exist (266–5,574 per unit) and **none appears** |
| target leakage | targets byte-identical to the pool's own target file; no target column among the candidates |

Row sets were verified **identical to the classical arm's in 24 of 24 units**, on each unit's own
identity keys (`obs_id`, or `pid`+`depth` for classification B, or `pid` for `cA/DEF/single`).

### F.7 Final vectors and results

| | 24 units (cA, cB, mv) | 8 units (dp) | **total** |
|---|---:|---:|---:|
| candidates | 2,890 | 967 | **3,857** |
| relevant | — | 861 | — |
| **selected variables** | **1,367** | **726** | **2,093** |
| → original | 848 | 478 | **1,326** |
| → generated | 519 | 248 | **767** |
| model-ready columns | 1,452 | 842 | **2,294** |
| removed as redundant | 368 | 135 | 503 |
| parked (validity) | 13 | 0 | 13 |
| runtime | 136 s | 3.0 min | — |

Per unit, under `hybrid/out/<objective>/<POS>_<s|m>/`: `selected.parquet` (the final feature matrix),
`targets.parquet` (aligned ground truth, byte-identical to the pool source), `selected_features.csv`,
`relevance.csv`, `redundancy.csv`, `recoding.csv`, and per-arm extras (`measures.csv` and
`pooling.json` for market value and destination performance; `spec.json`, `parked.csv` and
`categorical.json` for classification).

#### F.7.1 A result that reverses between objectives

The classification and market-value units produce a clear pattern: **contextual features are retained
far more often than professional ones — 62.0% against 43.5%** — and within each nature the original and
generated retention rates are near-identical, so the headline parity is *not* a composition artefact.

**Destination performance reverses it.** There, professional features are retained at **79.1%** and
contextual at **58.8%**:

| | professional | contextual |
|---|---:|---:|
| cA + cB + mv (24 units) | 43.5% | **62.0%** |
| destination performance (8 units) | **79.1%** | 58.8% |

with the dp split by provenance being professional originals 84.4% / generated 71.3%, and contextual
originals 62.0% / generated 50.0%. Within dp the extremes are discipline **95.5%**, market valuation
93.8% and chance creation 91.0% at the top, against playing time **22.2%** and injury **18.5%** at the
bottom.

The reversal is interpretable and is the kind of finding worth putting in the paper: destination
performance predicts *next-season football performance*, for which a player's own professional metrics
are directly on-target, whereas the classification and valuation targets are partly determined by
career stage, league and club context, where contextual variables carry the signal. **It is a
statement about which variables associate with which target, not about predictive accuracy.**

### F.8 Limitations specific to the hybrid arm

1. **Test feature values are not materialised.** 55,625 specified test rows in the 24 units carry no
   generated value, and the destination-performance units add their own. Selection used Development
   only, which is correct, but **the arm is not usable downstream until Test is materialised** by
   running the frozen feature definitions with development-fitted transformations. The 5 confirmed
   population-dependent constructions in `cB/MID/multi` must take their pooled statistics from the
   Development frame, **never from Test**.
2. **The pools are not nested** (F.4) — the central interpretive constraint.
3. **Goalkeeper false discovery is materially higher.** Under permuted labels **40.5% of goalkeeper
   candidates still pass the relevance screen, against 6.6% for outfield**; the observed-to-null ratio
   is **1.87 for goalkeepers and 17.41 for outfield**. The goalkeeper datasets are the small ones
   (110–330 rows). This **reproduces the classical arm's finding** and is a property of the design
   rather than of the hybrid pool, but goalkeeper selections must be read with it in mind.
4. **Club Tier retrospection** is carried unchanged from the shared enriched layer: the tier window can
   contain the predicted season. It is not repaired here, and any feature derived from `club_tier`
   inherits it.
5. **The 30 June cutoff convention** for the two classification objectives (F.3.2).
6. **`height` differs between the pools** — complete in the hybrid pool, 96.1% complete in the
   classical panel. The source of the completion was not traced; it lies upstream in the shared
   enriched layer.
7. **The taxonomy is a reading of definitions, not a registry.** It was validated against `gtax` where
   `gtax` applies (1,725 of 1,725 agree), but category assignment for the generated layer rests on
   definition text and provenance. The evidence basis for every feature is recorded in
   `CATEGORY_DETAIL_v2.csv` so it can be re-judged.
8. **No downstream model has been trained.** Retention is not accuracy.
