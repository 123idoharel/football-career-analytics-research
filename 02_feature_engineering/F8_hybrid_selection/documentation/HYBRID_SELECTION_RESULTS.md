# Hybrid arm - feature selection RESULTS

Executed 2026-12-24 under the approval of the same date. The approved classical statistical selection methodology was applied to each objective **unchanged**: no stage, test, threshold, criterion or optimisation was added, removed or recalibrated. The only substantive difference from the classical arm is the candidate pool.

* **classification A and B** - `clsfs.fit(..., config=clsfs.APPROVED)`, the frozen selector approved 2026-12-22, imported from the classical tree and not copied.
* **market value** - `gsel.select(...)` at `THRESHOLD = 0.050`, the frozen selector approved 2026-12-23, over a measurements frame built with the classical arm's own `g00_stats` primitives (`eta_corrected`, `feature_groups`).
* **destination performance** remains excluded; its classical methodology is not yet approved.

Everything written by this work lives under `hybrid/`. No MALMAS, classical or LLM SELECT artefact was modified. No model was trained.

---

## 1. Headline

| quantity | value |
| --- | ---: |
| candidate features entering selection | **2,890** |
| &nbsp;&nbsp;of which original (Configuration B) | 1,764 |
| &nbsp;&nbsp;of which MALMAS-generated | 1,126 |
| **selected variables** | **1,367** |
| &nbsp;&nbsp;original | 848 |
| &nbsp;&nbsp;MALMAS-generated | 519 |
| model-ready feature columns after one-hot encoding | **1,452** |
| overall retention | 47.3% |
| selection runtime, 24 units | 2.4 min |

**The central finding.** Original and generated candidates survive the approved screen at essentially the same rate - **48.1% of originals and 46.1% of generated features**. The MALMAS layer is not being carried by the screen, and it is not being filtered out by it either: on this evidence the two sources are of comparable statistical quality against these targets.

---

## 2. Counts per experimental unit

| unit | rows | pool orig | pool gen | candidates | selected vars | sel orig | sel gen | columns | removed redundant | parked | retention | gen share |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| classification_A/DEF/multi | 1981 | 90 | 34 | 124 | 54 | 41 | 13 | 54 | 9 | 0 | 0.435 | 0.241 |
| classification_A/DEF/single | 653 | 84 | 32 | 116 | 30 | 25 | 5 | 30 | 14 | 0 | 0.259 | 0.167 |
| classification_A/FWD/multi | 1227 | 87 | 53 | 140 | 88 | 57 | 31 | 97 | 15 | 1 | 0.629 | 0.352 |
| classification_A/FWD/single | 398 | 81 | 67 | 148 | 78 | 51 | 27 | 83 | 36 | 2 | 0.527 | 0.346 |
| classification_A/GK/multi | 330 | 39 | 53 | 92 | 47 | 21 | 26 | 47 | 11 | 1 | 0.511 | 0.553 |
| classification_A/GK/single | 110 | 33 | 5 | 38 | 22 | 19 | 3 | 22 | 5 | 0 | 0.579 | 0.136 |
| classification_A/MID/multi | 1604 | 90 | 68 | 158 | 80 | 49 | 31 | 80 | 16 | 0 | 0.506 | 0.388 |
| classification_A/MID/single | 553 | 84 | 48 | 132 | 45 | 30 | 15 | 45 | 14 | 0 | 0.341 | 0.333 |
| classification_B/DEF/multi | 1880 | 90 | 49 | 139 | 69 | 46 | 23 | 69 | 9 | 0 | 0.496 | 0.333 |
| classification_B/DEF/single | 1154 | 84 | 60 | 144 | 52 | 35 | 17 | 52 | 14 | 2 | 0.361 | 0.327 |
| classification_B/FWD/multi | 1172 | 87 | 46 | 133 | 82 | 59 | 23 | 91 | 16 | 1 | 0.617 | 0.28 |
| classification_B/FWD/single | 733 | 81 | 43 | 124 | 70 | 50 | 20 | 99 | 17 | 3 | 0.565 | 0.286 |
| classification_B/GK/multi | 319 | 39 | 55 | 94 | 62 | 26 | 36 | 62 | 12 | 1 | 0.66 | 0.581 |
| classification_B/GK/single | 211 | 33 | 38 | 71 | 35 | 21 | 14 | 35 | 22 | 1 | 0.493 | 0.4 |
| classification_B/MID/multi | 1480 | 90 | 31 | 121 | 65 | 49 | 16 | 80 | 16 | 0 | 0.537 | 0.246 |
| classification_B/MID/single | 938 | 84 | 23 | 107 | 47 | 39 | 8 | 47 | 14 | 1 | 0.439 | 0.17 |
| market_value/DEF/multi | 61241 | 90 | 73 | 163 | 70 | 30 | 40 | 70 | 16 | 0 | 0.429 | 0.571 |
| market_value/DEF/single | 16420 | 84 | 46 | 130 | 45 | 28 | 17 | 54 | 23 | 0 | 0.346 | 0.378 |
| market_value/FWD/multi | 40442 | 87 | 51 | 138 | 72 | 37 | 35 | 75 | 12 | 0 | 0.522 | 0.486 |
| market_value/FWD/single | 12249 | 81 | 67 | 148 | 51 | 31 | 20 | 53 | 19 | 0 | 0.345 | 0.392 |
| market_value/GK/multi | 12264 | 39 | 33 | 72 | 46 | 25 | 21 | 46 | 16 | 0 | 0.639 | 0.457 |
| market_value/GK/single | 3993 | 33 | 26 | 59 | 30 | 19 | 11 | 32 | 11 | 0 | 0.508 | 0.367 |
| market_value/MID/multi | 49067 | 90 | 77 | 167 | 82 | 30 | 52 | 82 | 16 | 0 | 0.491 | 0.634 |
| market_value/MID/single | 13815 | 84 | 48 | 132 | 45 | 30 | 15 | 47 | 15 | 0 | 0.341 | 0.333 |

### 2.1 Per objective

| obj | units | candidates | selected | orig | gen | columns | removed | parked | retention | gen share |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| classification_A | 8 | 948 | 444 | 293 | 151 | 458 | 120 | 4 | 0.4684 | 0.3401 |
| classification_B | 8 | 933 | 482 | 325 | 157 | 535 | 120 | 9 | 0.5166 | 0.3257 |
| market_value | 8 | 1009 | 441 | 230 | 211 | 459 | 128 | 0 | 0.4371 | 0.4785 |

### 2.2 Retention by origin, per objective

| obj | orig retention | gen retention |
| --- | ---: | ---: |
| classification_A | 0.498 | 0.419 |
| classification_B | 0.553 | 0.455 |
| market_value | 0.391 | 0.501 |

Market value is the one objective where generated features are retained *more* often than originals, and it is also the only objective whose selected set is near-evenly split (230 original / 211 generated). The classification objectives retain originals slightly more often. No objective shows the generated layer being rejected.

---

## 3. Approved representations, as applied

85 recodings across the 24 units, from the treatment approved per feature. No feature was given a representation other than its approved one.

| treatment | occurrences | distinct_features |
| --- | ---: | ---: |
| datetime -> elapsed days before cutoff | 24 | 2 |
| ordinal -> integer code | 14 | 14 |
| ordinal -> integer code (per-unit vocabulary) | 2 | 1 |
| signed ordinal -> -1/0/+1 | 1 | 1 |
| unordered categorical | 44 | 5 |

A guard in `hprep.load_unit` raises if any ordinal mapping produces an all-NaN column, which is what a level-vocabulary mismatch looks like. **It fired once, and caught a real error:** the two unrelated features both named `height_band` had been documented against the wrong units. The corrected vocabularies are `cB/DEF_s` = short / average / tall / very_tall (4 levels) and `mv/GK_m` = under_185 / 185_to_191 / over_191 (3 levels, with `unknown` restored to MISSING rather than encoded as a level). `CATEGORICAL_DATETIME_TREATMENT.md` and `CATDATE_TREATMENT.csv` were corrected to match.

**Datetime reference.** Market value uses its own exact per-row `season_end`. Classification A uses 30 June of `cutoff_season` + 1 and classification B 30 June of `window_last` + 1, because neither table carries a season-end date. That convention is an approximation of at most six months for calendar-year leagues, against elapsed spans that run to twenty-five years; an exact league-calendar join would have been a new stage, which the approval excludes. Negative elapsed values (a recorded transfer date after the cutoff) are set to missing rather than retained as negative time.

---

## 4. Statistical validation

Only the analyses the respective classical arm already performed are repeated, with the approved thresholds preserved and the empirical results recalculated on the hybrid pools.

### 4.1 Classification - restricted player-block permutation null

50 permutations per dataset (the approved count), seed 20261224. Each player's whole label block is permuted among players with the same number of rows, via `clsfs.restricted_permutation`, preserving the class multiset, the within-player label pattern and all cluster sizes. `contrast_ok` is fixed from the real labels and deliberately not recomputed inside permutations, as the frozen implementation requires. Rates are shares of the **1838 screened** numeric candidates (13 of 1851 were parked by the coverage gate and are therefore never screened).

**Relevance stage, at all four relaxation rungs.** The rungs cost nothing extra here: the per-permutation statistics are threshold-independent, so one set of 50 permutations is evaluated at each rung.

| rung | observed | null | gap | ratio |
| --- | ---: | ---: | ---: | ---: |
| 0% (literature) | 0.5775 | 0.108 | 0.4695 | 5.35 |
| **15% (ADOPTED)** | 0.6377 | 0.1506 | 0.4871 | 4.23 |
| 30% | 0.6989 | 0.2099 | 0.489 | 3.33 |
| 50% | 0.7853 | 0.3517 | 0.4336 | 2.23 |

The adopted configuration separates signal from the null by a factor of **4.23**. Relaxing further raises the observed rate but raises the null faster, so the ratio falls monotonically - the same shape the classical arm measured, which is the evidence the 15% rung was adopted on.

**The goalkeeper weakness reproduces.**

| grp | observed | null | ratio |
| --- | ---: | ---: | ---: |
| GK | 0.746 | 0.405 | 1.87 |
| outfield | 0.602 | 0.066 | 17.412 |

Goalkeeper datasets are the small ones (110-330 rows), and under permuted labels 40.5% of their candidates still pass the relevance screen against 6.6% for outfield. This is a property of the design, not of the hybrid pool: the classical arm recorded the same effect at the same adopted thresholds. GK selections carry a materially higher false discovery share than outfield selections and should be read with that in mind.

**Complete stage, after redundancy, at the adopted configuration.** The whole approved procedure - `clsfs.fit` itself - is re-run under each permuted label vector, so this column carries **no approximation**. The classical arm had to resolve retention ties on full-row statistics inside its permutations for affordability; that compromise was not needed here.

| unit | candidates | observed_complete | null_complete | null_sd | gap | ratio_obs_over_null |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| classification_A/DEF/multi | 124 | 0.4355 | 0.0237 | 0.0312 | 0.4118 | 18.367 |
| classification_A/DEF/single | 116 | 0.2586 | 0.0534 | 0.0392 | 0.2052 | 4.839 |
| classification_A/FWD/multi | 140 | 0.6286 | 0.0666 | 0.0604 | 0.562 | 9.442 |
| classification_A/FWD/single | 148 | 0.527 | 0.1334 | 0.0625 | 0.3936 | 3.951 |
| classification_A/GK/multi | 92 | 0.5109 | 0.2511 | 0.0686 | 0.2598 | 2.035 |
| classification_A/GK/single | 38 | 0.5789 | 0.3516 | 0.077 | 0.2274 | 1.647 |
| classification_A/MID/multi | 158 | 0.5063 | 0.0348 | 0.0304 | 0.4715 | 14.545 |
| classification_A/MID/single | 132 | 0.3409 | 0.0891 | 0.0532 | 0.2518 | 3.827 |
| classification_B/DEF/multi | 139 | 0.4964 | 0.0281 | 0.0266 | 0.4683 | 17.692 |
| classification_B/DEF/single | 144 | 0.3611 | 0.009 | 0.0111 | 0.3521 | 40.0 |
| classification_B/FWD/multi | 133 | 0.6165 | 0.0899 | 0.0551 | 0.5266 | 6.856 |
| classification_B/FWD/single | 124 | 0.5645 | 0.04 | 0.0335 | 0.5245 | 14.113 |
| classification_B/GK/multi | 94 | 0.6596 | 0.4185 | 0.0868 | 0.2411 | 1.576 |
| classification_B/GK/single | 71 | 0.493 | 0.2668 | 0.0802 | 0.2262 | 1.848 |
| classification_B/MID/multi | 121 | 0.5372 | 0.0547 | 0.0459 | 0.4825 | 9.819 |
| classification_B/MID/single | 107 | 0.4393 | 0.0185 | 0.0215 | 0.4207 | 23.737 |

Pooled over the 16 datasets: observed **0.497**, null **0.121**, ratio **4.12**.

### 4.2 Market value - threshold sensitivity

The market-value arm performed **no permutation analysis** - its own sensitivity document states that nothing is recomputed, "no association, no permutation, no alternative measure, no model". The analysis it did perform is the threshold ladder, repeated here.

| threshold | relevant | removed | selected |
| ---: | ---: | ---: | ---: |
| 0.05 | 569.0 | 128.0 | 441.0 |
| 0.07 | 428.0 | 101.0 | 327.0 |
| 0.1 | 265.0 | 66.0 | 199.0 |

| unit | selected @ 0.050 | selected @ 0.070 | selected @ 0.100 |
| --- | ---: | ---: | ---: |
| market_value/DEF/multi | 70.0 | 56.0 | 37.0 |
| market_value/DEF/single | 45.0 | 32.0 | 16.0 |
| market_value/FWD/multi | 72.0 | 54.0 | 37.0 |
| market_value/FWD/single | 51.0 | 30.0 | 17.0 |
| market_value/GK/multi | 46.0 | 39.0 | 22.0 |
| market_value/GK/single | 30.0 | 19.0 | 12.0 |
| market_value/MID/multi | 82.0 | 65.0 | 40.0 |
| market_value/MID/single | 45.0 | 32.0 | 18.0 |

At the approved threshold of 0.050 the ladder reproduces the production selection exactly (441 variables in both), which confirms the sensitivity pass and the production run agree. Moving to 0.070 would drop 114 variables (26%) and to 0.100 would drop 242 (55%). The approved threshold is retained unchanged.

### 4.3 Is the measurement itself unchanged?

The claim that only the pool differs is testable: wherever the hybrid and classical market-value pools share a feature, the measured association must be the same number. Classical names carry no slot suffix and hybrid latest-season names end `_s1`, so names are reconciled before comparison. Across the 8 market-value units, **1,668 shared (variable, horizon) rows** have identical support.

| measure | rows compared | exact | max absolute difference |
| --- | ---: | ---: | ---: |
| bias-corrected eta | 1,668 | **1,668** | **0.00e+00** |
| absolute Spearman rho | 1,626 | **1,626** | 1.11e-16 |

The correlation ratio reproduces **bit-identically** and Spearman to one unit in the last place of a double. One variable, `height`, is excluded from the comparison because its support differs: the classical panel has 96.1%% coverage and the hybrid pool 100%%, so the hybrid pool carries a completed height column. That is a pool provenance difference, not a measurement difference, and it is the only one. (`VALIDATION_mv_measure_reproduction.csv`, with per-row detail alongside.)

### 4.4 Materialisation verification

Every one of the 24 materialised units was checked on eight conditions: row count matches its targets, identity keys align positionally, keys are unique, no all-NaN column, no constant column, targets byte-identical to the pool's own target file, and Development rows only. **All 24 units pass all checks** (`VALIDATION_outputs.csv`).

---

## 5. Category retention

### 5.1 Why the first pass was not good enough

The first analysis assigned categories with `gtax.pro_category`, the classical arm's taxonomy. That rule matches **metric names** with regular expressions. It reads the classical pool correctly, because those candidates are named after dictionary metrics. It cannot read a MALMAS-generated feature at all, whose name is a construction name such as `interception_share_of_defensive_actions_s1`. The consequence was that **1,165 candidate rows fell into one `unmatched` bucket holding two unrelated things**: features that are genuinely not professional football performance, and professional features the regex merely could not recognise.

The taxonomy was rebuilt from **definitions** instead of names, in a stated order of evidence. The `unmatched` class is retained in the schema for cases a definition does not settle.

| evidence | rows | what it is |
| --- | ---: | --- |
| dictionary_category | 1386 | the original's dictionary entry states its own `Category:` |
| definition_metric_name | 763 | the definition, including its `Computed as:` clause, names a dictionary metric |
| authored_definition | 378 | one of the 34 authored-context originals, read and assigned by hand |
| source_inheritance | 206 | the MALMAS provenance `source_columns` |
| definition_concept | 157 | concepts matched against definition text, mapped onto the dictionary's own vocabulary |
| none | 0 | unmatched - the definition does not settle it |

**Definition text outranks provenance deliberately.** `log1p_short_pass_failure` records `source_columns: age`, while its own definition computes it from "Accurate short / medium passes, %". Where the two disagree, the definition is believed. Under the earlier ordering that single feature was misfiled as an age feature.

**Nature is separated from category.** A feature is *professional* if any of its evidence is professional football performance, and *contextual* only if all of it is. A professional feature that also draws on a contextual input - an expected-assist z-score taken within league tier, a passing rate weighted by minutes - is professional in subject matter, with the contextual part acting as a normaliser. 247 such features carry a `contextual_component` flag rather than being demoted.

**Validation.** On the 1,725 candidate rows that `gtax` *did* match, the rebuilt taxonomy agrees that all 1,725 are professional - **no conflicts**. The old `unmatched` bucket decomposes cleanly:

| former `unmatched` rows | nature under the rebuilt taxonomy |
| ---: | --- |
| 576 | professional, generated - the regex could not read the construction name |
| 211 | contextual, generated |
| 378 | contextual, original (the authored-context block) |

Across the 24 units **no candidate remains unmatched**. The class is kept in the schema because destination performance has not yet been classified.

### 5.2 The finding the first pass had hidden

| nature | origin | candidates | selected | retention |
| --- | --- | ---: | ---: | ---: |
| contextual | gen | 211 | 130 | 0.6161 |
| contextual | orig | 378 | 235 | 0.6217 |
| professional | gen | 915 | 389 | 0.4251 |
| professional | orig | 1386 | 613 | 0.4423 |

**Contextual features are retained far more often than professional ones - 62.0% against 43.5%.** Age, market valuation, transfer history, competition context and playing time survive the approved screen at a much higher rate than on-ball performance metrics. The first analysis could not state this, because its `unmatched` bucket mixed the two.

**And it strengthens the headline.** Original and generated features retain at near-identical rates *within each nature* - contextual 61.6% generated against 62.2% original, professional 42.5% against 44.2%. The overall parity reported in section 1 is therefore not a composition artefact: it holds after conditioning on what the features actually are.

### 5.3 By category and origin

| category | orig candidates | orig selected | orig retention | gen candidates | gen selected | gen retention |
| --- | --- | --- | --- | --- | --- | --- |
| Aerial play | 48.0 | 16.0 | 0.3333 | 1.0 | 0.0 | 0.0 |
| Chance creation | 234.0 | 114.0 | 0.4872 | 40.0 | 24.0 | 0.6 |
| Crossing | 144.0 | 15.0 | 0.1042 | 78.0 | 37.0 | 0.4744 |
| Defensive actions | 90.0 | 33.0 | 0.3667 | 55.0 | 17.0 | 0.3091 |
| Discipline and fouls | 48.0 | 19.0 | 0.3958 | 25.0 | 8.0 | 0.32 |
| Dribbling | 36.0 | 7.0 | 0.1944 | 24.0 | 7.0 | 0.2917 |
| Duels | 108.0 | 53.0 | 0.4907 | 86.0 | 29.0 | 0.3372 |
| Finishing and shot volume | 150.0 | 81.0 | 0.54 | 129.0 | 57.0 | 0.4419 |
| Goalkeeping | 48.0 | 31.0 | 0.6458 | 54.0 | 27.0 | 0.5 |
| Passing volume, accuracy and range | 348.0 | 160.0 | 0.4598 | 111.0 | 45.0 | 0.4054 |
| Progression | 108.0 | 70.0 | 0.6481 | 43.0 | 25.0 | 0.5814 |
| Provider composites | 24.0 | 14.0 | 0.5833 | 10.0 | 5.0 | 0.5 |
| age and career stage | 24.0 | 22.0 | 0.9167 | 9.0 | 3.0 | 0.3333 |
| competition and club context | 48.0 | 38.0 | 0.7917 | 35.0 | 16.0 | 0.4571 |
| contextual (composite) | - | - | - | 90.0 | 50.0 | 0.5556 |
| injury and availability | 72.0 | 38.0 | 0.5278 | 14.0 | 8.0 | 0.5714 |
| market valuation | 48.0 | 44.0 | 0.9167 | 26.0 | 24.0 | 0.9231 |
| physical and anthropometric | 48.0 | 16.0 | 0.3333 | - | - | - |
| playing time and availability | 48.0 | 25.0 | 0.5208 | 29.0 | 22.0 | 0.7586 |
| position and identity | 18.0 | 7.0 | 0.3889 | - | - | - |
| professional (composite) | - | - | - | 259.0 | 108.0 | 0.417 |
| transfer history | 72.0 | 45.0 | 0.625 | 8.0 | 7.0 | 0.875 |

No professional category is eliminated. Two divergences are worth recording: **crossing** retains 10.4% of original candidates but 47.4% of generated ones, the largest gap in the table - the generated crossing constructions carry signal the raw crossing metrics do not; and **market valuation** retains above 90% in both origins, across all three objectives rather than market value alone.

### 5.4 By nature, per experimental unit

| unit | contextual candidates | professional candidates | contextual retention | professional retention |
| --- | ---: | ---: | ---: | ---: |
| classification_A/DEF/multi | 29.0 | 95.0 | 0.5172 | 0.4105 |
| classification_A/DEF/single | 14.0 | 102.0 | 0.5 | 0.2255 |
| classification_A/FWD/multi | 32.0 | 108.0 | 0.6562 | 0.6204 |
| classification_A/FWD/single | 21.0 | 127.0 | 0.7143 | 0.4961 |
| classification_A/GK/multi | 28.0 | 64.0 | 0.4643 | 0.5312 |
| classification_A/GK/single | 13.0 | 25.0 | 0.6923 | 0.52 |
| classification_A/MID/multi | 24.0 | 134.0 | 0.5417 | 0.5 |
| classification_A/MID/single | 22.0 | 110.0 | 0.4545 | 0.3182 |
| classification_B/DEF/multi | 31.0 | 108.0 | 0.6129 | 0.463 |
| classification_B/DEF/single | 23.0 | 121.0 | 0.5217 | 0.3306 |
| classification_B/FWD/multi | 31.0 | 102.0 | 0.7742 | 0.5686 |
| classification_B/FWD/single | 24.0 | 100.0 | 0.625 | 0.55 |
| classification_B/GK/multi | 27.0 | 67.0 | 0.8148 | 0.597 |
| classification_B/GK/single | 19.0 | 52.0 | 0.7368 | 0.4038 |
| classification_B/MID/multi | 19.0 | 102.0 | 0.5789 | 0.5294 |
| classification_B/MID/single | 15.0 | 92.0 | 0.5333 | 0.4239 |
| market_value/DEF/multi | 35.0 | 128.0 | 0.6857 | 0.3594 |
| market_value/DEF/single | 23.0 | 107.0 | 0.6522 | 0.2804 |
| market_value/FWD/multi | 27.0 | 111.0 | 0.5926 | 0.5045 |
| market_value/FWD/single | 22.0 | 126.0 | 0.5909 | 0.3016 |
| market_value/GK/multi | 29.0 | 43.0 | 0.6207 | 0.6512 |
| market_value/GK/single | 17.0 | 42.0 | 0.4706 | 0.5238 |
| market_value/MID/multi | 42.0 | 125.0 | 0.6429 | 0.44 |
| market_value/MID/single | 22.0 | 110.0 | 0.7273 | 0.2636 |

Per-category retention for every unit is in `CATEGORY_RETENTION_v2_by_unit_category.csv`; the per-feature assignment with its evidence is in `CATEGORY_DETAIL_v2.csv`.

---

## 5A. Consistency audit

Every figure in `HYBRID_SUMMARY.csv` was re-derived from the artefacts it describes: selected-variable counts against `selected_features.csv` and the pooled feature list, column counts against the materialised parquet, origin splits against the per-unit files, redundancy removals against `redundancy.csv`, parked counts against `parked.csv`, candidate counts against the pool, and row counts against the matrix. **All 216 comparisons across the 24 units agree.** No market-value candidate was dropped for insufficient support: every one reached MIN_N at some horizon. (`AUDIT_summary_vs_artefacts.csv`.)

---

## 6. What is preserved, and where

```
hybrid/
  impl/   hprep.py          pool loading + approved representations
          hrun.py           dispatch to the two frozen selectors
          hmain.py          run all 24 units, materialise
          hvalidate.py      verification, category retention, both sensitivity analyses
          hnull_complete.py post-redundancy permutation null
          hreport.py        this document
  out/    <obj>/<POS>_<s|m>/selected.parquet          the final feature matrix
                           targets.parquet           aligned ground truth
                           selected_features.csv     feature, origin, kind
                           relevance.csv             per-candidate relevance statistics
                           redundancy.csv            every removal and why
                           recoding.csv              representations applied
                           measures.csv  (mv)        the measurements frame
                           pooling.json  (mv)        categorical level pooling
                           spec.json / parked.csv (cls)
          HYBRID_SUMMARY.csv, HYBRID_SELECTED_FEATURES.csv,
          HYBRID_RELEVANCE.csv, HYBRID_REDUNDANCY.csv, RECODING_LOG.csv,
          CATEGORY_DETAIL.csv, CATEGORY_RETENTION.csv, VALIDATION_*.csv
  docs/   HYBRID_SELECTION_PLAN.md, CATEGORICAL_DATETIME_TREATMENT.md,
          DEV_TEST_AND_VALIDATION.md, HYBRID_SELECTION_RESULTS.md
```

## 7. Standing limitations

1. **Test feature values are not materialised.** 55,625 specified test rows have no generated value. Selection used Development only, as required. Test materialisation runs the frozen definitions with development-fitted transformations; the 5 confirmed population-dependent constructions in cB/MID/multi must take their pooled statistics from the Development frame, never from Test. Procedure in `DEV_TEST_AND_VALIDATION.md` section 1.
2. **The classical and hybrid pools are not nested.** 612 classical candidates (the hand-engineered `A*`/`BA_*`/`C*`/`D1`/`E*`/`F0xx` layer) are absent from the hybrid pools, and 96 hybrid originals (`inj_*`, `tm_prior_*`) are absent from the classical pools. A hybrid-versus-classical comparison is therefore between two designs, not between a superset and a subset. Documented in `HYBRID_SELECTION_PLAN.md` section 1.3.
3. **Goalkeeper false discovery.** See section 4.1.
4. **Club Tier retrospection** is carried unchanged from the shared enriched layer and is not repaired here.
