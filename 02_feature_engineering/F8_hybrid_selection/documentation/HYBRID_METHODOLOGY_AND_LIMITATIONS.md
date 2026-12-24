# Hybrid arm - methodology, validation and limitations

The complete research record for the hybrid feature-selection stage: classification A, classification B and market value, 24 experimental units. Executed and closed 2026-12-24. Destination performance is **not** covered here - its classical statistical selection methodology has not been approved, and no selection has been run for it.

This document is generated from the artefacts it describes. The result tables live in `HYBRID_SELECTION_RESULTS.md`; the per-feature treatment decisions in `CATEGORICAL_DATETIME_TREATMENT.md`; the Development/Test position in `DEV_TEST_AND_VALIDATION.md`; the original plan, as approved, in `HYBRID_SELECTION_PLAN.md`.

---

## 1. Design

The hybrid arm asks one question: **what does the approved classical statistical selection methodology choose, when the candidate pool is the one MALMAS produced instead of the hand-engineered classical pool?** Everything else is held fixed. No stage, test, threshold, criterion, decision rule or optimisation was added, removed, reordered or recalibrated. The selectors are not reimplementations: the frozen classical modules are imported from the classical tree and called.

| | classification A and B | market value |
| --- | --- | --- |
| selector | `clsfs.fit` | `gsel.select` |
| approved | 2026-12-22 | 2026-12-23 |
| units | 16 | 8 |
| target | `final_class` (Regular / Elite / Superstar) | log market value at horizons 1, 2, 3 |
| permutation analysis | 50 restricted player-block permutations | **none** - that arm performs no permutation |
| sensitivity | the four relaxation rungs | the threshold ladder |

## 2. Candidate pools

The pools are **exactly** the candidate vectors that entered LLM SELECT: the agreed original predictors (Configuration B - latest-season and static features) combined with the materialised MALMAS-generated features, after the verified duplicate-removal procedure. LLM SELECT's scores, rankings and selections were not read and play no part.

| | count |
| --- | ---: |
| candidates across 24 units | **2,890** |
| original (Configuration B) | 1,764 |
| MALMAS-generated | 1,126 |

Duplicate removal, verified before selection: every removal was at |r| = 1.000000 with affine residual below 5.4e-07, so nothing was dropped for merely high correlation. Originals were never removed in favour of generated features except in one case where the generated column was an exact affine function of the original, and there the **original** was kept.

**Development only.** Selection used the Development population exclusively. The row sets were verified identical to the classical arm's in 24 of 24 units, on each unit's own identity keys (`obs_id`, or `pid`+`depth` for classification B, or `pid` for classification A / DEF / single).

## 3. Representations

23 non-numeric candidates were given the approved representations: 15 ordinal, 5 unordered, 1 binary, 2 datetime. 85 recodings were applied across the 24 units.

| treatment | occurrences |
| --- | ---: |
| unordered categorical | 44 |
| datetime -> elapsed days before cutoff | 24 |
| ordinal -> integer code | 14 |
| ordinal -> integer code (per-unit vocabulary) | 2 |
| signed ordinal -> -1/0/+1 | 1 |

**Ordinal** features are mapped to integer codes in their stated order, which lets them enter the numeric path (Spearman, Cliff's delta, the correlation ratio) rather than being one-hot expanded. **Unordered** features are screened as one variable each, pooled below the approved support floor, and one-hot encoded only after they survive. **Datetime** features are converted to elapsed days before the cutoff.

**Cutoff reference.** Market value carries an exact per-row `season_end` and it is used verbatim; its month-day is *not* always 30 June, since calendar-year leagues end 31 December. Classification A carries only `cutoff_season` and classification B only `window_last`, so both use 30 June of the following year. That convention is an approximation of at most six months, against elapsed spans running to twenty-five years; an exact league-calendar join would have been a new stage, which the approval excludes. Negative elapsed values - a transfer date after the cutoff - are set to missing rather than carried as negative time.

**A guard, and what it caught.** Every ordinal mapping is checked for producing an all-NaN column, the signature of a level-vocabulary mismatch. It fired on classification B / DEF / single and caught a real error: `height_band` is two unrelated features sharing one name, and the two vocabularies had been documented against the wrong units. Corrected, they are `cB/DEF_s` = short / average / tall / very_tall and `mv/GK_m` = under_185 / 185_to_191 / over_191, the latter with `unknown` restored to MISSING rather than encoded as a level. A silent miscode would have been invisible.

## 4. The approved procedures, as executed

### 4.1 Classification - `clsfs.fit`, configuration APPROVED

| parameter | value |
| --- | ---: |
| `eta2` | 0.0085 |
| `rho` | 0.085 |
| `delta` | 0.12495 |
| `npass` | 2 |
| `omega2` | 0.01 |
| `r_max` | 0.9 |
| `eta2_material` | 0.005 |
| `min_coverage` | 0.5 |
| `min_rows` | 20 |
| `min_class_players` | 10 |
| `min_pair_rows` | 100 |
| `min_pair_players` | 50 |
| `min_level_players` | 10 |

**Stage 0, validity.** Coverage below 50%, a constant feature, or fewer than 20 complete cases parks the candidate with a recorded reason. Parking is not silent dropping: every parked feature is listed in the unit's `parked.csv`.

**Stage 1, pooling.** Unordered levels held by fewer than 10 distinct players are pooled into `__other__`.

**Stage 2, relevance.** Numeric and ordinal candidates must satisfy **2 of 3**: eta-squared at least 0.0085, |Spearman rho| at least 0.085, or max |Cliff's delta| at least 0.12495 over the three class contrasts. Unordered candidates are screened on omega-squared at least 0.010, a single criterion. The thresholds are a uniform 15% relaxation of the literature benchmarks (0.010 / 0.100 / 0.147).

**Stage 3, encoding.** Surviving unordered variables are one-hot expanded with no hand-dropped reference level.

**Stage 4, redundancy.** Pairs at |r| >= 0.90, computed on pairwise-complete rows with a floor of 100 rows and 50 distinct players, walked in order of decreasing |r|. Retention is decided on the pair's **common rows** by five steps: more criteria passed; higher eta-squared where the margin is at least 0.005; higher coverage over the whole frame; higher eta-squared at any margin; then lexicographic. Step four is an ordering device and is explicitly not a significance claim.

**Stage 5.** The survivors are the selection. There is no count, quota, budget or position-specific rule.

### 4.2 Market value - `gsel.select`

| parameter | value |
| --- | ---: |
| `threshold` | 0.05 |
| `redundancy` | 0.9 |
| `material` | 0.005 |
| `min_players` | 10 |
| `min_n` | 200 |

**Relevance.** A candidate is relevant if |Spearman rho| >= 0.050 **or** the bias-corrected correlation ratio eta >= 0.050 at **any** of the three horizons. The target is never discretised; eta is taken over **feature** deciles with the Kelley (1935) bias correction. A (variable, horizon) cell with fewer than 200 usable rows is not measured.

**Redundancy** applies the same |r| >= 0.90 criterion and the same five retention steps as the classification arm. Categorical variables are pooled below 10 distinct players, screened as one variable each, kept out of the numeric redundancy graph, and one-hot encoded after survival with a reference level dropped.

**The measurements frame** was built with the classical arm's own `g00_stats` primitives (`eta_corrected`, `feature_groups`). The partial correlation and distance correlation that `g01_measures` also recorded are not computed: the adopted rule screens on `abs_rho` and `eta` only, so they would be measured and discarded. This is why the 24 units complete in 2.4 minutes rather than the 25-40 minutes estimated beforehand.

## 5. Validation and sensitivity

Only the analyses the respective classical arm had already performed were repeated. Thresholds were preserved; empirical results were recalculated on the hybrid pools.

### 5.1 Is the measurement itself unchanged?

Wherever the hybrid and classical market-value pools share a feature, the measured association must be the same number. Across the 8 market-value units, **1,668 shared (variable, horizon) rows** have identical support. The bias-corrected eta reproduces **bit-identically** (maximum absolute difference 0.00e+00 over 1,668 comparisons) and |Spearman rho| to 1.11e-16 over 1,626. The single excluded variable is `height`, whose coverage is 0.961 in the classical panel and 1.000 in the hybrid pool - a pool provenance difference, not a measurement difference.

### 5.2 Classification permutation null

50 restricted player-block permutations per dataset, seed 20261224. Each player's whole label block is permuted among players with the same number of rows, preserving the class multiset, the within-player label pattern and every cluster size. `contrast_ok` is fixed from the real labels and not recomputed inside permutations, as the frozen implementation requires.

| stage | observed | null | ratio |
| --- | ---: | ---: | ---: |
| relevance, adopted rung | 0.638 | 0.151 | **4.23** |
| complete, after redundancy | 0.497 | 0.121 | **4.12** |

The relevance stage was evaluated at all four relaxation rungs at no extra cost, because the per-permutation statistics are threshold-independent. The ratio falls monotonically as the thresholds relax (5.35, 4.23, 3.33, 2.23), which is the shape the classical arm measured and the evidence the 15% rung was adopted on.

**The complete-stage null carries no approximation here.** The classical arm had to resolve retention ties on full-row statistics inside its permutations, because recomputing common-row statistics inside 50 x 16 x 4 runs was not affordable. In the hybrid arm the whole approved procedure - `clsfs.fit` itself - was re-run under each permuted label vector in 3.4 minutes, so that compromise was not needed. Its observed column reproduces the production counts exactly, which doubles as a determinism check.

### 5.3 Market value threshold sensitivity

| threshold | selected variables |
| ---: | ---: |
| 0.050 (approved) | 441 |
| 0.070 | 327 |
| 0.100 | 199 |

At the approved threshold the ladder reproduces the production selection exactly, confirming that the sensitivity pass and the production run agree.

### 5.4 Materialisation and consistency

All 24 units pass every integrity check: row counts match their targets, identity keys align positionally and are unique, no column is all-NaN or constant, targets are byte-identical to the pool's own target file, and only Development rows are present. Every figure in `HYBRID_SUMMARY.csv` was independently re-derived from the artefacts it describes - 216 comparisons across the 24 units, all in agreement. The preservation record is `HYBRID_FREEZE_MANIFEST.json`: 24 units, 15 checks each, **360 of 360 passed**, with 239 SHA-256 checksums.

## 6. Category taxonomy

`gtax.pro_category` matches metric **names** with regular expressions. It reads the classical pool correctly and cannot read a MALMAS-generated feature at all. Applied to the hybrid pool it placed 1,165 candidate rows into a single `unmatched` bucket that held two unrelated things. The taxonomy was therefore rebuilt from **definitions**, in a stated order of evidence: the dictionary's own `Category:`; the feature definition naming a dictionary metric, including its `Computed as:` clause; hand assignment for the 34 authored-context originals; MALMAS provenance `source_columns`; concepts matched against definition text; and `unmatched` where none of these settles it.

Definition text deliberately outranks provenance, because provenance is not always right: `log1p_short_pass_failure` records `source_columns: age` while its own definition computes it from "Accurate short / medium passes, %".

A feature is **professional** if any of its evidence is professional football performance and **contextual** only if all of it is; a professional feature that also uses a contextual normaliser carries a `contextual_component` flag rather than being demoted. Validation: on the 1,725 rows `gtax` did match, the rebuilt taxonomy agrees on all 1,725. The former `unmatched` bucket decomposes into 576 professional generated features, 211 contextual generated, and the 378 contextual originals. No candidate in the 24 units remains unmatched; the class is retained in the schema for destination performance.

**Finding.** Contextual features are retained far more often than professional ones (62.0% against 43.5%), and within each nature the original and generated retention rates are near-identical. The headline parity is therefore not a composition artefact.

## 7. Final feature vectors and computed datasets

Per unit, under `hybrid/out/<objective>/<POS>_<s|m>/`:

| file | content |
| --- | --- |
| `selected.parquet` | the final feature matrix - identity columns plus the model-ready encoded features |
| `targets.parquet` | aligned ground truth, byte-identical to the pool source |
| `selected_features.csv` | each selected variable with its origin and kind |
| `relevance.csv` | the relevance statistics for every candidate |
| `redundancy.csv` | every redundancy removal and the reason |
| `recoding.csv` | the representation applied to each non-numeric candidate |
| `measures.csv` | market value only - the measurements frame |
| `pooling.json` | market value only - categorical level pooling |
| `spec.json, parked.csv, categorical.json` | classification only - the full selection spec and parked candidates |

Pooled across units, under `hybrid/out/`: `HYBRID_SUMMARY.csv`, `HYBRID_SELECTED_FEATURES.csv`, `HYBRID_RELEVANCE.csv`, `HYBRID_REDUNDANCY.csv`, `RECODING_LOG.csv`, the `CATEGORY_*_v2` family, the `VALIDATION_*` family, `AUDIT_summary_vs_artefacts.csv` and `HYBRID_FREEZE_MANIFEST.json`.

Totals: **2,890 candidates -> 1,367 selected variables (848 original, 519 generated) -> 1,452 model-ready columns.**

Implementation, under `hybrid/impl/`: `hprep.py` (pools and representations), `hrun.py` (dispatch to the frozen selectors), `hmain.py` (run and materialise), `hvalidate.py` (verification, retention, both sensitivity analyses), `hnull_complete.py` (post-redundancy null), `hmv_repro.py` (measure reproduction), `htaxon.py` and `hcat2.py` (definition-based taxonomy), `haudit.py` (consistency audit), `hfreeze.py` (preservation), `hreport.py` and `hmethod.py` (documents).

## 8. Limitations

1. **Test feature values are not materialised.** 55,625 specified test rows carry no generated value. Selection used Development only, which is correct, but the arm is not usable downstream until Test is materialised by running the frozen feature definitions with development-fitted transformations. The 5 confirmed population-dependent constructions in classification B / MID / multi must take their pooled statistics from the Development frame, never from Test. Procedure in `DEV_TEST_AND_VALIDATION.md` section 1.

2. **The classical and hybrid pools are not nested.** 612 classical candidates - the hand-engineered `A*`, `BA_*`, `C*`, `D1`, `E*` and `F0xx` layer - are absent from the hybrid pools, and 96 hybrid originals (`inj_*`, `tm_prior_*`) are absent from the classical pools. A hybrid-versus-classical comparison is between two designs, not between a superset and a subset, and no result here should be read as one method dominating the other on a common pool.

3. **Goalkeeper false discovery is materially higher.** Under permuted labels 40.5% of goalkeeper candidates still pass the relevance screen, against 6.6% for outfield; the observed-to-null ratio is 1.87 for goalkeepers and 17.41 for outfield. The goalkeeper datasets are the small ones (110-330 rows). This reproduces the classical arm's finding and is a property of the design, not of the hybrid pool, but goalkeeper selections should be read with it in mind.

4. **Club Tier retrospection** is carried unchanged from the shared enriched layer: the tier window can contain the predicted season. It is not repaired here, and any feature derived from `club_tier` inherits it.

5. **The 30 June convention** for the two classification objectives, described in section 3.

6. **`height` differs between the pools.** The hybrid pool carries a complete height column where the classical panel is 96.1% complete. The source of the completion was not traced, as it lies upstream in the shared enriched layer.

7. **The taxonomy is a reading of definitions, not a registry.** The classical per-feature block registry has no entry for a generated feature, so category assignment for the generated layer rests on definition text and provenance. It was validated against `gtax` where `gtax` applies (1,725 of 1,725 agree), but it is an interpretation and the evidence basis for every feature is recorded in `CATEGORY_DETAIL_v2.csv` so it can be re-judged.

8. **No downstream model has been trained**, so nothing here speaks to predictive performance. Retention is not accuracy.

