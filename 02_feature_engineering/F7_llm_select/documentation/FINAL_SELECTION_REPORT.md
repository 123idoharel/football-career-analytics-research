# LLM SELECT — final feature selection: rule, justification and materialised datasets

**Approved 2026-12-23. Implemented and materialised.**

> **Rule.** Retain a feature in its unit if its mean LLM-Score is **at least 0.35**,
> **or** if it appears in the **top 15 of at least 4 of the 5** independent
> LLM-Rank repetitions.

**1,619 of 2,890 candidates (56.0%) retained across all 24 units — 914 original
(Configuration B) and 705 MALMAS-generated.** Seven features were retained
exclusively by Rank promotion.

This report is the consolidated record. It sits on top of three documents that are
preserved unchanged and are the evidence for everything asserted here:

| document | what it holds |
|---|---|
| `LLM_SELECT_METHODOLOGY.md` | protocol, prompts, escalation design |
| `LLM_SELECT_RESULTS_ANALYSIS.md` | execution record, Score distribution, Score-vs-Rank comparison, candidate rules A–E |
| `LLM_SELECT_SENSITIVITY_ANALYSIS.md` | the 25-configuration sensitivity grid, retention counts, stability measures, and the professional / economic / contextual / historical consequences of each threshold |

No API calls were made to produce this selection, and no downstream model has been
trained.

---

## 1. Provenance of the rule

The selection rule was not chosen in one step. The record is:

1. **Execution** (2026-12-22): 24 units, 2 methods, 5 repetitions, Claude Haiku.
   14,623 calls, $2.1487, 62.2 minutes, **0 API errors**. All 120 score files
   complete; all 120 rankings complete permutations.
2. **Comparison**: LLM-Score reproduces itself across repetitions at mean Spearman
   **0.946**; LLM-Rank at **0.637**, barely above its agreement with Score (0.676).
   Rank also degrades with candidate count (corr = **-0.608**). Conclusion recorded
   then and carried forward: **Rank may promote, never remove.**
3. **First recommendation**: score >= 0.50 OR top-10 in >=4/5 (Rule C, 784
   features). Judged too restrictive.
4. **Sensitivity analysis** (2026-12-23): 5 Score thresholds x 4 Rank promotion
   settings, plus the 5 Score-only baselines. Recommended 0.40 + top-15 >=4/5.
5. **Approved**: **0.35 + top-15 >=4/5**, one threshold step more permissive than
   the recommendation.

Section 2 documents the justification for what was approved, including where it
differs from the analysis recommendation and what that costs.

---

## 2. Methodological justification

### 2.1 Why a Score threshold at all, and why not a feature count

The LLM-Score distribution over 2,890 candidates is **unimodal and smooth** —
mean 0.389, median 0.374, SD 0.180, range 0.020 to 0.924 over 308 distinct values,
with no gap, elbow or natural break. No threshold is suggested by the shape of the
distribution, so a threshold must be justified by what it retains rather than by
where it falls.

The alternative — fixing a feature count per unit — was ruled out at the start of
this workstream: it would require importing a dimensionality target from outside
the method, and the only available source for such a target is the classical arm,
which the innovative arm must not depend on. A threshold on the model's own scale
keeps the selection internal to the method.

### 2.2 Why 0.35

**It preserves meaningful feature diversity where a stricter threshold destroys it.**
The sensitivity analysis measured retention by professional category. The relevant
figures for 0.35 against the stricter settings:

| category | pool | >=0.35 | >=0.40 | >=0.45 | >=0.50 |
|---|---|---|---|---|---|
| Passing volume, accuracy and range | 348 | **174 (50%)** | 117 (34%) | 60 (17%) | 29 (8%) |
| Chance creation | 234 | **141 (60%)** | 113 (48%) | 89 (38%) | 70 (30%) |
| Progression | 108 | **94 (87%)** | 66 (61%) | 50 (46%) | 35 (32%) |
| Duels | 108 | **56 (52%)** | 39 (36%) | 19 (18%) | 11 (10%) |
| Defensive actions | 90 | **41 (46%)** | 28 (31%) | 12 (13%) | 11 (12%) |
| Goalkeeping | 48 | **29 (60%)** | 23 (48%) | 17 (35%) | 13 (27%) |
| Aerial play | 48 | **8 (17%)** | 5 (10%) | 1 (2%) | 0 (0%) |

Read by position, 0.35 keeps each position's defining metric family at or above
half strength — defender defensive actions 75%, defender duels 61%, defender aerial
play 67%, midfield passing 65%, midfield progression 97%, forward finishing 78%,
goalkeeping 60%. At 0.45 and 0.50 several of these collapse into single digits.

**It keeps the vectors recognisably about football.** The professional share of the
retained vector by objective:

| threshold | classification A | classification B | market value |
|---|---|---|---|
| 0.30 | 72% | 72% | 63% |
| **0.35** | **71%** | **71%** | **55%** |
| 0.40 | 68% | 70% | 43% |
| 0.45 | 64% | 65% | 33% |
| 0.50 | 59% | 61% | 28% |

This is the decisive comparison for the market-value objective. At 0.50 a
market-value vector is 72% valuation, age and club context — the model would be
predicting value change largely from value level. At 0.35 the majority of the
vector (55%) is still football performance. **The threshold is not domain-neutral:**
economic features retain 85% at 0.35 and still 64% at 0.50, while professional
metrics fall from 49% to 18% over the same range. Tightening the threshold does not
shrink the vector evenly; it progressively converts it from a performance
description into a valuation description. 0.35 is the setting at which that
conversion has not yet taken hold.

**It is still a genuine reduction.** 0.35 removes **44% of the candidate pool**
(1,271 of 2,890 features). The dimensionality reduction is real: units fall from a
median of 132 candidates to a median of 72 selected features. The next step down,
0.30, retains 67% and admits raw volume counts (`Passes per 90`) and
possession-confounded tackle counts, which is closer to passing the pool through
than selecting from it.

**Where it differs from the analysis recommendation.** The sensitivity analysis
recommended 0.40, on the grounds that it sits at the pool mean (0.389) and is the
last setting before a steep drop in position-relevant content between 0.40 and
0.45. The approved 0.35 is one step more permissive. It retains 342 more features
(1,619 against 1,277), of which **200 are original metrics and 135 generated**, and
raises professional-category retention materially — notably passing from 34% to
50%, progression from 61% to 87%, and defensive actions from 31% to 46%. The cost
is recorded in section 5: the minimum observations-per-feature across units falls
from 4.8 to **3.9**, and 8 units rather than 6 carry fewer than 10 observations per
feature. This is a deliberate trade of statistical headroom for feature diversity,
and it makes regularisation in the downstream estimators a requirement rather than
a preference.

### 2.3 Why top 15 in at least 4 of 5, over the alternatives

Four Rank promotion settings were tested at every threshold. At 0.35 they add:

| promotion | features added beyond Score alone |
|---|---|
| top-10 in >=4/5 | 3 |
| top-15 in >=4/5 | **7** |
| top-10 in >=3/5 | 11 |
| top-15 in >=3/5 | 18 |

**Why `>= 4 of 5` and not `>= 3 of 5`.** This is a reproducibility gate, not a
tuning preference. LLM-Rank exhibits a documented failure mode: on
`classification_A/DEF/single` the five repetitions split 3-2 into two incompatible
frames — repetitions 1 and 3 ranked valuation and playing-time features at the top,
repetitions 2, 4 and 5 ranked attacking output at the top, **for defenders**.
A `>= 3/5` criterion admits the minority frame wholesale; at threshold 0.40 it
promotes eight attacking metrics into the defender vector at scores between 0.194
and 0.310 (`xG per 90` 0.194, `Goals per 90` 0.204, `xA per 90` 0.212), each at
exactly 3 of 5. **`>= 4` is the smallest majority a 3-2 split cannot pass**, and it
excludes all eight. LLM-Score shows no such instability on that unit (repetition
agreement 0.930).

**Why top 15 and not top 10.** Both exclude the bimodal artefact, so the choice is
about yield, not safety. Top 15 recovers more of the genuine Score blind spot at
the same reproducibility standard — at 0.35 it promotes 7 features against 3.

**Why the clause is promotion-only.** Used as a veto, Rank would remove features
whose rank position is wildly unstable across repetitions — the highest-scoring
casualties of a consensus rule had rank-position standard deviations of 40 to 58
places. Tested as a veto, Rank reproducibly rejects only 9 of 765 features. Its
measured reliability supports one direction of inference and not the other.

### 2.4 What the Rank clause actually contributes

All 7 features retained exclusively by Rank:

| unit | feature | src | score | top-15 in |
|---|---|---|---|---|
| classification_A/GK/multi | `xG against per 90_s1` | orig | 0.320 | 4/5 |
| classification_A/GK/single | `Shots against per 90` | orig | 0.340 | **5/5** |
| classification_B/GK/multi | `save_rate_recent_vs_career_gap` | gen | 0.280 | **5/5** |
| classification_B/MID/multi | `goals_over_xg_observed` | gen | 0.258 | 4/5 |
| classification_B/MID/single | `prime_age_flag` | gen | 0.290 | **5/5** |
| classification_B/FWD/single | `log_mv_end_z_within_tier_club_tier` | gen | 0.250 | 4/5 |
| market_value/MID/single | `age_distance_from_peak` | gen | 0.254 | **5/5** |

These are the mechanism working as the LLM-Select authors describe it. LLM-Score
reads each feature alone and systematically under-rates two kinds: metrics that
read as team outcomes but are position attributes (expected goals conceded, shots
faced — for a goalkeeper), and metrics whose value depends on the unit's target
(age relative to peak matters for a development classification, far less for a
one-season valuation change). LLM-Rank sees all candidates at once and corrects
both. Four of the seven are unanimous across all five repetitions.

The clause contributes 0.4% of the selection. It is included because of *which*
features these are, not how many.

---

## 3. Consolidated results by objective, position and history setting

| objective | pos | hist | cand | selected | % | orig | gen | rank-only | rows | X cols | target | obs/feat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| classification A | DEF | multi | 124 | **65** | 52% | 43 | 22 | 0 | 1,981 | 67 | final_class | 30.5 |
| classification A | DEF | single | 116 | **59** | 51% | 38 | 21 | 0 | 653 | 60 | final_class | 11.1 |
| classification A | FWD | multi | 140 | **76** | 54% | 43 | 33 | 0 | 1,227 | 78 | final_class | 16.1 |
| classification A | FWD | single | 148 | **77** | 52% | 37 | 40 | 0 | 398 | 79 | final_class | 5.2 |
| classification A | GK | multi | 92 | **66** | 72% | 29 | 37 | 1 | 330 | 68 | final_class | 5.0 |
| classification A | GK | single | 38 | **28** | 74% | 25 | 3 | 1 | 110 | 30 | final_class | 3.9 |
| classification A | MID | multi | 158 | **87** | 55% | 54 | 33 | 0 | 1,604 | 89 | final_class | 18.4 |
| classification A | MID | single | 132 | **82** | 62% | 53 | 29 | 0 | 553 | 84 | final_class | 6.7 |
| classification B | DEF | multi | 139 | **78** | 56% | 43 | 35 | 0 | 1,880 | 80 | final_class | 24.1 |
| classification B | DEF | single | 144 | **81** | 56% | 45 | 36 | 0 | 1,154 | 83 | final_class | 14.2 |
| classification B | FWD | multi | 133 | **83** | 62% | 43 | 40 | 0 | 1,172 | 85 | final_class | 14.1 |
| classification B | FWD | single | 124 | **75** | 60% | 41 | 34 | 1 | 733 | 77 | final_class | 9.8 |
| classification B | GK | multi | 94 | **75** | 80% | 30 | 45 | 1 | 319 | 77 | final_class | 4.3 |
| classification B | GK | single | 71 | **42** | 59% | 23 | 19 | 0 | 211 | 44 | final_class | 5.0 |
| classification B | MID | multi | 121 | **86** | 71% | 58 | 28 | 1 | 1,480 | 88 | final_class | 17.2 |
| classification B | MID | single | 107 | **68** | 64% | 55 | 13 | 1 | 938 | 70 | final_class | 13.8 |
| market_value | DEF | multi | 163 | **69** | 42% | 27 | 42 | 0 | 61,241 | 71 | y_1/y_2/y_3 | 887.6 |
| market_value | DEF | single | 130 | **47** | 36% | 26 | 21 | 0 | 16,420 | 49 | y_1/y_2/y_3 | 349.4 |
| market_value | FWD | multi | 138 | **74** | 54% | 39 | 35 | 0 | 40,442 | 76 | y_1/y_2/y_3 | 546.5 |
| market_value | FWD | single | 148 | **69** | 47% | 35 | 34 | 0 | 12,249 | 71 | y_1/y_2/y_3 | 177.5 |
| market_value | GK | multi | 72 | **38** | 53% | 19 | 19 | 0 | 12,264 | 40 | y_1/y_2/y_3 | 322.7 |
| market_value | GK | single | 59 | **29** | 49% | 17 | 12 | 0 | 3,993 | 31 | y_1/y_2/y_3 | 137.7 |
| market_value | MID | multi | 167 | **94** | 56% | 46 | 48 | 0 | 49,067 | 96 | y_1/y_2/y_3 | 522.0 |
| market_value | MID | single | 132 | **71** | 54% | 45 | 26 | 1 | 13,815 | 73 | y_1/y_2/y_3 | 194.6 |
| **TOTAL** | | | **2,890** | **1,619** | **56.0%** | **914** | **705** | **7** | **224,234** | | | |

`X cols` includes the identity columns carried alongside the features. Retention
ranges from **36%** (`market_value/DEF/single`) to **80%** (`classification_B/GK/multi`);
the spread is the cross-unit calibration property documented in the sensitivity
analysis and is a declared limitation, not a defect of the implementation.

**Complete feature lists with definitions** are in
`outputs/selection/llm_select/final/FINAL_SELECTED_FEATURES_APPENDIX.md` (all
1,619, grouped by unit, with score, repetition SD, top-15 count, retaining clause
and missingness) and machine-readably in `FINAL_SELECTED_FEATURES.csv`.

Breakdown by retaining clause: **1,354 by Score alone, 258 by both criteria,
7 by Rank alone.**

---

## 4. Materialised datasets

Written under `outputs/selection/llm_select/final/`:

```
final/
  LLM_SELECT_SELECTION.csv              2,890 rows - every candidate with its
                                        score, borda, top15_reps, sel_score,
                                        sel_rank, selected, selected_by
  FINAL_DATASET_SUMMARY.csv             24 rows - per-unit counts, dimensions,
                                        validation results
  FINAL_SELECTED_FEATURES.csv           1,619 rows - selected features with
                                        definitions, source and missingness
  FINAL_SELECTED_FEATURES_APPENDIX.md   the same, formatted per unit
  SELECTION_MANIFEST.json               rule parameters, totals, validation
  <code>/<POS>_<set>/
     selected.parquet                   identity columns + the selected
                                        feature values, full population
     targets.parquet                    aligned ground truth
     selected_features.csv              this unit's features and definitions
```

`<code>` is `cA`, `cB` or `mv`; `<set>` is `m` (multi / history) or `s` (single).
Total 55 MB across 24 units and **224,234 rows**.

### Preservation

The candidate datasets and every MALMAS artefact are untouched. Verified by
modification time after the selection ran at 04:05 on 2026-12-23:

| tree | newest file | status |
|---|---|---|
| `outputs/selection/llm_select/data/` | 2026-12-22 20:28 | unmodified |
| `outputs/selection/llm_select/results/` | 2026-12-23 01:05 | unmodified |
| `outputs/malmas/` | 2026-12-23 01:15 | unmodified |

`runs/` carries a later timestamp because an unrelated live MALMAS run
(`destination_performance/GK/single`) was writing its own artefacts; that objective
is excluded from LLM SELECT and none of its files were read or written here.

`targets.parquet` in each final unit is **byte-identical** to its source
(`DataFrame.equals` verified for all 24).

---

## 5. Validation

| check | result |
|---|---|
| Reproduces the sensitivity-analysis prediction for this configuration | **exact** — 1,619 total / 914 orig / 705 gen / 7 rank-only, all asserted in code |
| Every scored candidate exists in the candidate matrix, and vice versa | 24/24 units |
| Every selected feature exists as a column in `selected.parquet` | 24/24 units |
| Feature rows align with target rows on every identity column | 24/24 units |
| All-NaN feature columns in the output | **0** |
| Constant numeric feature columns in the output | **0** |
| Every selected feature has a definition | **1,619 / 1,619** |
| Classification units with a complete target | **16 / 16** |
| Rank files complete and error-free | 120 / 120 |
| `targets.parquet` byte-identical to source | 24 / 24 |

### Two properties that must be carried into model training

**1. The market-value targets are right-censored by design.** `y_1`, `y_2` and
`y_3` are forward horizons; a row whose horizon has not elapsed carries NaN. This
is a property of the candidate datasets, not of the selection. Observed counts:

| unit | rows | y_1 | y_2 | y_3 |
|---|---|---|---|---|
| market_value/DEF/multi | 61,241 | 57,351 | 44,593 | 33,818 |
| market_value/DEF/single | 16,420 | 14,460 | 12,013 | 10,211 |
| market_value/FWD/multi | 40,442 | 37,955 | 29,806 | 22,904 |
| market_value/FWD/single | 12,249 | 10,689 | 9,067 | 7,675 |
| market_value/GK/multi | 12,264 | 11,084 | 8,611 | 6,606 |
| market_value/GK/single | 3,993 | 3,311 | 2,761 | 2,343 |
| market_value/MID/multi | 49,067 | 46,083 | 36,072 | 27,682 |
| market_value/MID/single | 13,815 | 12,258 | 10,165 | 8,700 |

Rows must be dropped **per horizon**, not once for the unit. All 16 classification
units have a complete `final_class`.

**2. Feature missingness.** 27 selected features exceed 20% missing and 9 exceed
50%, with a maximum of 86.9%. The worst are the career-peak transfer-fee family
(`valuation_to_career_peak_ratio_s1` and relatives, around 75% missing), which
score well because they are professionally meaningful but are observed only for
players with a recorded transfer fee. Missingness was deliberately **not** a
selection criterion — the rule selects on the model's judgement of professional
usefulness alone — so it must be handled at modelling time.

### The sample-size cost of 0.35

| unit | rows | selected | observations per feature |
|---|---|---|---|
| classification_A/GK/single | 110 | 28 | **3.9** |
| classification_B/GK/multi | 319 | 75 | 4.3 |
| classification_A/GK/multi | 330 | 66 | 5.0 |
| classification_B/GK/single | 211 | 42 | 5.0 |
| classification_A/FWD/single | 398 | 77 | 5.2 |

Eight units carry fewer than 10 observations per selected feature. Market-value
units are unconstrained throughout (195 to 863). **Downstream estimators on the
classification units must be regularised**; an unregularised fit on
`classification_A/GK/single` — 28 features over 110 rows — is not supportable.
This is the accepted cost of choosing 0.35 over 0.40, recorded here so it is
visible at training time.

---

## 6. Limitations to carry into the write-up

1. **One global threshold across heterogeneous units.** Retention runs from 36% to
   80%. The per-unit scores come from independent calls and nothing in the protocol
   forces their scales to be comparable. A per-unit threshold would equalise
   retention by construction but make the criterion depend on each pool's
   composition. The global threshold is the more defensible choice and its unequal
   effect is declared rather than hidden.
2. **The threshold inherits the prompt's anchoring.** The scoring prompt instructs
   *"Use 0.0 for a feature of no use and 1.0 for a feature of the highest possible
   use. Use the full range; do not cluster your answers."* The observed
   distribution, and therefore any threshold on it, depends partly on that wording.
3. **Crossing, forward aerial play and discipline are unrecoverable.** No crossing
   feature among all 2,890 candidates scores above **0.320**, and none is ever
   ranked in a top 15 — uniform across positions (DEF median 0.195, FWD 0.184,
   MID 0.196). At 0.35, **zero of 144** crossing features are retained, and zero of
   12 forward aerial-play features. The final vectors contain no crossing
   information. This is a systematic blind spot of the method and should be
   reported as such; overriding it would substitute our judgement for the model's
   and compromise the independence of the innovative arm.
4. **Thin classification units** (section 5).
5. **The rank clause rests on 5 repetitions.** `>= 4 of 5` is justified by the
   3-2 failure mode, but the distinction between 4 and 3 is one observation. The
   Score component's stability was resampled (Jaccard 0.918 between the 5-rep
   selection and all ten 3-rep subsets); the rank clause was not.
6. **`foot` and `pos_primary` are never retained anywhere** (median scores 0.037
   and 0.041). For `pos_primary` this is correct — it is constant within a position
   unit. For `foot` it is a judgement of the model that is worth noting.

---

## 7. Reproduction

```
python -X utf8 -I -W ignore implementation/apply_selection.py
python -X utf8 -I -W ignore implementation/build_selection_report.py
```

`apply_selection.py` asserts the reproduction check against the sensitivity
analysis (`EXPECT` in the source) and fails loudly rather than writing a selection
that does not match. Both scripts read only committed artefacts and write only
under `final/`. Inputs:

- `outputs/selection/llm_select/LLM_SELECT_RESULTS.csv` — 2,890 rows
- `outputs/selection/llm_select/results/<code>/<POS>_<set>/rank_rep{1..5}.json`
- `outputs/selection/llm_select/data/<code>/<POS>_<set>/candidates.parquet`,
  `targets.parquet`, `candidates.csv`, `descriptions.csv`

The only quantity not already present in `LLM_SELECT_RESULTS.csv` is `top15_reps`:
for each unit and feature, how many of the 5 `rank_rep*.json` files list it within
the first 15 entries of `ranking`. It is written into
`final/LLM_SELECT_SELECTION.csv` so the selection can be re-derived without
re-reading the result files.

The classical arm was not consulted at any point in deriving this rule. No
threshold, feature count or category weighting was taken from it.
