# Feature engineering and feature selection for football player career, valuation and transfer-outcome prediction

**A complete methodological and empirical research record**

Compiled 2026-12-24. Status: **feature engineering and feature selection are closed for all three
prediction objectives across all three research approaches.** No predictive model has been fitted at
any point in this stage, and no claim in this document rests on downstream predictive performance.

| | |
|---|---|
| prediction objectives | 3 (career classification, market value, destination performance) |
| classification versions | 2 (A and B), kept as separate experimental arms throughout |
| research approaches | 3 (classical · innovative · hybrid) |
| experimental units | **32** = 4 objective-arms x 4 positions x 2 history settings |
| approach x unit cells | **96**, every one complete and verified |
| source observations | 372,761 (298,316 development · 74,445 test) |

This record is written to be the foundation of an academic paper's methodology and feature
engineering results sections. Every quantity is generated from the preserved artefacts by the
scripts in `scripts/`, not transcribed by hand; where a figure is quoted from a source document, the
document is named so the claim can be followed back.

---

## Contents

| section | subject |
|---|---|
| [A](#a--research-objectives-and-experimental-design) | Research objectives and experimental design |
| [B](#b--classical-feature-engineering) | Classical feature engineering |
| [C](#c--classical-statistical-feature-selection) | Classical statistical feature selection |
| [D](#d--innovative-feature-generation--malmas) | Innovative feature generation — MALMAS |
| [E](#e--innovative-feature-selection--llm-select) | Innovative feature selection — LLM SELECT |
| [F](#f--the-hybrid-approach) | The hybrid approach |
| [G](#g--comparative-results-and-research-findings) | Comparative results and research findings |
| [H](#h--decisions-limitations-and-reproducibility) | Decisions, limitations and reproducibility |

Supporting tables are in [`tables/`](tables/), generated appendices in
[`appendices/`](appendices/), and the generating code in [`scripts/`](scripts/); every table's
provenance and the reconciliation checks are indexed in
[`TABLES_AND_APPENDICES.md`](TABLES_AND_APPENDICES.md). A reader who wants
the short version should read [`../supplementary_materials/FEATURE_ENGINEERING_SUMMARY.md`](../supplementary_materials/FEATURE_ENGINEERING_SUMMARY.md)
instead of this document.

---

## A — Research objectives and experimental design

### A.1 Motivation

A football club deciding whether to sign a player asks three different questions, and they are not
reducible to one another:

1. **What will this player become?** — a question about career trajectory, answered on a horizon of
   several years, and the question a recruitment department asks about a 20-year-old.
2. **What will this player be worth?** — a question about the market's future valuation, which is
   the club's financial exposure and its resale position.
3. **How will this player actually perform for *us*?** — a question about transfer outcome: the
   same player, measured in a different competitive environment.

The research treats these as three separate prediction objectives over one shared raw information
base, rather than as one problem with three readouts. The reason is empirical and is established in
the record: the inputs that describe a player's current standing are *not* the inputs that describe
how that standing will change. For the market-value objective this was measured directly — all
non-economic inputs together explain **0.624–0.689** of the rank variance of the *current*
valuation and only **0.089–0.118** of its *change*, and competitive context alone falls from 0.475–0.565
to 0.003–0.006 (`market_value/OBJECTIVE.md` §4). Age is the only information block that explains the
change better than the level, by a factor of three to six. A single feature set serving all three
objectives would therefore be a methodological assumption, not a simplification, and the research
does not make it.

### A.2 The three prediction objectives

#### Career classification

A three-class ordinal outcome — **Regular · Elite · Superstar** — describing what a player's career
becomes over an outcome window of five qualifying seasons. The input universe is the eight-league
scope of the preliminary study (the Top Five plus Eredivisie, Primeira Liga and the Championship)
with a row-level qualifying bar of **450 minutes**. Research time is not calendar time: a player's
*Research Season* (RS) index is the dense rank of his own qualifying calendar years, so genuine
career gaps survive rather than being closed.

The label architecture itself is inherited frozen from the preliminary study
(`stage_01_data_construction/scripts/s08_classification_b.py`, which reimplements `VERIFY_Q1.py`
over a supplied window). **Superstar** is a frozen rule in `classlib`. **Elite** is reached by any
of three route families, and a player who reaches none is **Regular**:

| route family | criteria |
|---|---|
| **direct** | any of the six achievement keys `GA_ELITE`, `CS_ELITE`, `SCORE_TOP5_ANY`, `ASSIST_TOP_ANY`, `TOTS_ANY`, `BDOR_YASHIN_LIST`; or `MV_ELITE` — a best market-value rank within the top 28, or a mean positional percentile at or below 0.60 |
| **established** | `A_market` (two or more Top-Five seasons, mean minutes share at or above 0.40, best MV rank within 70) or `B_successful_club` (two or more seasons at a top-30 club with a minutes share at or above 0.50, plus a market or second club condition) |
| **performance** | two or more Top-Five seasons, a position-specific performance concept met in at least two seasons, mean minutes share at or above 0.60, and at least one support condition (peak goals+assists at or above 12, two top-30 club seasons, or mean minutes share at or above 0.80) |

The position-specific performance concepts are explicit — for a midfielder, for instance, assists
at or above the 75th percentile combined with key passes or xA at the same level, *or* progressive
passes with passing accuracy, *or* defensive duels won with adjusted interceptions.

**The distinction between Classification A and Classification B is the outcome window, and nothing
else.** The classification machinery is re-run, not re-invented:

| | Version A | Version B at input depth H |
|---|---|---|
| outcome window | `ys[5:10]` — RS6 to RS10, **fixed** | `ys[H:H+5]` — the five qualifying seasons after the input depth |
| eligibility | `len(ys) >= 6` | `len(ys) >= H + 3` |
| label per player | **one label, identical at every depth** | **re-derived at each depth** |
| population | 2,101 players (frozen) | wider; every Version A player is included |
| class distribution | Superstar 74 · Elite 374 · Regular 1,653 | varies by depth |
| observations | 8,404 (6,856 development · 1,548 test) | 9,712 (7,887 · 1,825) |

Version A is the frozen replication of the preliminary protocol and serves as the control: re-running
it through the Version B code reproduces the frozen result exactly — 2,101 eligible players,
74/374/1,653, and **player-by-player agreement on 2,101 of 2,101**. Version B re-poses the question
at four input depths, which is what makes the *depth* result interpretable: under Version A a
player's label is the same whether one season or five are observed, so any depth effect is purely an
input effect; under Version B the question itself moves with the input depth.

Keeping both arms separate throughout is therefore a design requirement, not redundancy. The record
is explicit that **version agreement is not replication** — every Version A player is in Version B,
so the only genuine replication axis in this objective is position
(`career_classification/RESEARCH_RECORD.md` §4.8).

#### Market value

> Given everything observable about a player at the end of an anchor season Y, how will the market's
> valuation of that player **change** over the following one, two and three years?

The approved targets are **y_H = log(MV[Y+H]) − log(MV[Y])** for H = 1, 2, 3 — the log ratio of the
season-end valuation H seasons later to that of the anchor season. Re-derived from the absolute
valuations, the maximum absolute error is 1.9e-6.

Four properties of this definition govern everything downstream:

- **The baseline is itself a candidate input.** `mv_season_end_eur` equals the target's own
  denominator on 1.000000 of development rows. The dominant structural relationship in the objective
  is therefore mean reversion, and a feature's association with the target is a different question
  from its association with the valuation.
- **The target is semi-discrete.** 20–28% of +1y targets are *exactly* zero and the median +1y target
  is exactly 0.0000 in every position — a property of the measurement process (valuations are revised
  in discrete steps at discrete times), not of the players.
- **The absolute future valuations are prohibited inputs** (`mv_t1_eur`, `mv_t2_eur`, `mv_t3_eur`),
  verified unreachable from any cell's `predictive_inputs`.
- **The horizon is a season index, not a date window.** Median elapsed time is exactly 365 / 731 /
  1096 days, with a tie-break rule and a ±182-day validity guard.

The three horizons are **not nested**: a row can carry +2y without +1y (520 such rows for
goalkeepers, 1,488 for defenders), because coverage is a property of the valuation series rather
than a filter applied in order. Dispersion grows by a factor of about 1.6 from +1y to +3y while the
centre barely moves, so the horizons are three signal-to-noise regimes over the same inputs rather
than three difficulties of one problem. This is the direct reason that **screening statistics are
computed per target while the representation and the selected feature list are one per cell.**

#### Destination performance

One row is **one observed club-to-club transfer**: a source player-season (the last before the move)
paired with a destination player-season (the first after it). The prediction cutoff is
`transfer_cutoff`. Pre-transfer and post-transfer performance are never combined — the objective
reads the source spell, already truncated at the transfer, and takes its labels from the destination
spell.

The defining property is that **every one of the 36 targets is the destination-season value of a
metric that also exists, under exactly the same name, as a source-side input** (6 targets for
goalkeepers, 10 for each outfield position). The task is *predict the same quantity in a different
competitive environment*, and every proposal is judged against the **same-metric persistence**
baseline: median Spearman **0.5298**, range 0.1313 to 0.7827.

### A.3 Observation units, populations and horizons

| | career classification A | career classification B | market value | destination performance |
|---|---|---|---|---|
| observation unit | player x input depth | player x input depth | player-season (anchor) | one club-to-club transfer |
| target | `final_class` (3 ordinal classes) | `final_class`, re-derived per depth | `y_H`, H = 1, 2, 3 | 36 destination-season metrics |
| targets per unit | 1 | 1 | 3 | GK 6 · outfield 10 |
| horizon | 5 qualifying seasons (RS6–RS10) | 5 qualifying seasons after depth H | +1, +2, +3 seasons | the first season after the move |
| league scope | eight-league universe | eight-league universe | 131-league common scope | 131-league common scope |
| observations | 8,404 | 9,712 | 261,743 | 92,902 |
| development / test | 6,856 / 1,548 | 7,887 / 1,825 | 209,491 / 52,252 | 74,082 / 18,820 |

The 131-league common scope is adopted exactly from the Professional Level Index methodology: 194
senior competitions, less 4 development competitions, then a data screen (metrics present at 95%
coverage for at least 60 metrics, at least 1,500 player-seasons, at least 5 seasons) leaving **131
competitions and 425,849 scoreable player-seasons.**

### A.4 Position-specific modelling

Every objective is modelled separately for **GK, DEF, MID and FWD**, with position-specific
professional metric sets:

| position | approved professional metrics |
|---|---:|
| GK | **21** |
| DEF | **71** |
| MID | **71** |
| FWD | **68** |

DEF and MID are identical in membership. The separation is not a convenience: the single-season EDA
established that the largest axis of variation in the raw per-90 vocabulary is **role, not quality** —
the correlation ratio of sub-position on the first principal component is **0.551–0.845** in all six
outfield cells. Raw per-90 volumes substantially measure what job a player is given, so pooling
positions would confound role with ability. Goalkeepers are additionally structurally distinct:
`pos_primary`, `pos_list`, `tier_best` and `n_comps` are each *constant* on both goalkeeper
classification cells, and 20 of 21 availability indicators are constant there.

### A.5 Single-season and multi-season representations

Both settings are built for every objective, and they are kept as **separate representations with
separate selections** throughout. A unified representation was investigated and rejected: 4.3–7.8% of
all delivered cells would be structurally undefined, and a unified defender cell would screen
candidates on 100% / 79.9% / 34.4% of rows and then rank them against one another for a single
budget.

| | what `single` is | what `multi` is | relationship |
|---|---|---|---|
| classification | the RS1 stratum — one observed season, one row per player | depths 2, 3 and 5 stacked | same players, different depths |
| market value | the depth-1 stratum — one observed season per player | depths 2, 3 and 5 stacked, about 3.3 rows per player | same players, different depths |
| destination performance | transfers with **one** observed source season | transfers with **two to five** | **disjoint row sets** |

The destination-performance case is the one to state carefully: there, `single` and `multi` partition
the transfers by how much source history exists, so the two settings describe *different transfers*.
For the other objectives the settings describe the same players observed to different depths.

**How variable history lengths are handled.** The multi-season representation uses an **adaptive,
NaN-aware reduction over whatever slots are available**, not a fixed five-slot expression. This was
a measured decision: written adaptively, a 2–5 history feature is computable for **99.93–99.95%** of
that stratum, against **32.5–41.8%** for a fixed five-slot expression. Two rules follow from it:

- **One column set at every depth.** A depth-specific schema would make candidates incomparable
  within the same cell.
- **`x / 0` is undefined, never zero.** A ratio with no denominator is not a zero ratio; conflating
  them fabricates a measurement.

The multi-season current-season base equals the single-season base **column for column** — the
historical representation extends the approved foundation rather than replacing it.

### A.6 Development/Test separation and temporal restrictions

**One shared, player-grouped split of approximately 80/20**, drawn once and applied to both
classification versions, so cross-version leakage is *structurally* zero rather than merely tested.
Verified zero player overlap between development and test in every position of every objective.
Development does all the work; the test split is read once, at the end — a single holdout, to avoid
spending data on a separate feature-engineering population.

**The test split has not been read at any point in this stage, in any approach.**

Temporal information restrictions in force:

| restriction | mechanism |
|---|---|
| prohibited columns | a column is one of five information classes; validation asserts no prohibited column appears in any `predictive_inputs` list in any of the 32 cells |
| inputs are read from the specification, never from `df.columns` | the schema also carries availability indicators, reference keys and outcome-period columns, which reading `df.columns` would silently admit |
| transfer-date cutoffs | all 8,821 dated fees fall at or before their own season's transfer cutoff, 0 violations |
| injury-bound and slot cutoffs | 0 violations across the classification build |
| static physical attributes taken from the cutoff season | `height` equals the slot-1 panel value on 12,261 of 12,261 multi rows, and the test discriminates (slot-1 and slot-5 height differ on 36 depth-5 rows, all of which carry slot 1) |
| league and club identity stay reference information | 272 registry rows, none an input, in every historical slot |

**One known retrospective variable is carried with its limitation rather than resolved.** The Club
Tier averaging window is centred on the season it describes and *includes* it. For destination
performance that season is the one being predicted, so `club_tier_d`'s association with a destination
outcome is partly contemporaneous — and it is the strongest single association measured anywhere in
that EDA (GK `Shots against per 90`, rho 0.40). This is flagged in the shared raw-input layer, in the
objective's README, and again in section H. `tier_d` is unaffected.

### A.7 Why three approaches are compared

The three approaches differ along **two independent axes** — who proposes the features, and who
selects them:

| | feature construction | feature selection |
|---|---|---|
| **Classical** | human, theory-driven, from professional football reasoning and measured evidence | classical statistics (effect sizes, thresholds, redundancy) |
| **Innovative** | **MALMAS** — a multi-agent LLM system generating candidate features | **LLM SELECT** — an LLM scoring and ranking features from their descriptions |
| **Hybrid** | **MALMAS** (same generated features as the innovative arm) | **the approved classical statistics** (the same procedure as the classical arm) |

The hybrid arm is what makes the comparison interpretable. Classical and innovative differ in *both*
construction and selection at once, so a difference between them cannot be attributed to either.
The hybrid arm holds the candidate pool fixed at the innovative arm's pool and changes only the
selector, which isolates **selection**; and it holds the selector fixed at the classical procedure
and changes only the pool, which isolates **construction**. The three arms therefore form a 2x2
design with one cell deliberately not run (classical construction + LLM selection), because the
research question is about the generated features, not about re-selecting the human ones.

### A.8 The agreed original feature sets

The "original predictors" are the classically approved candidate inputs and engineered constructions
for each objective — the feature sets a conventional study would have arrived at. They span four
information categories:

| category | content |
|---|---|
| **professional** | the approved position-specific metric sets (GK 21 · DEF 71 · MID 71 · FWD 68) and every engineered construction built from them |
| **contextual** | league tier, club tier, playing exposure (minutes, matches), sub-position, physical attributes (height, foot), age |
| **economic** | season-start and season-end market valuation, and in the multi-season settings the historical transfer-fee record |
| **historical** | in the multi-season settings only: the historical operators over the above — averages, peaks, recent form, changes, trajectories and comparisons against prior seasons |

Seven raw fields were **excluded**, each for a measurement rather than a preference, and two that
might have been dropped were instead **reclassified** as structured sources
(`passport_country`, `pos_list`) — raw information to build from, not inputs as they stand. **No
player was excluded for want of non-professional information.** Section B.1 gives the exclusions with
their measured reasons.

### A.9 Candidate pools versus final vectors — the precise distinction

This distinction is the single most important thing to hold steady when reading the comparative
results, because the three approaches do **not** start from the same pool.

```
                        CLASSICAL                 INNOVATIVE / HYBRID
                        ---------                 -------------------
  original predictors   approved raw inputs       the LATEST-SEASON original
  entering the pool     + engineered              predictors (one slot), NOT every
                        constructions, at         raw historical slot
                        every historical slot
                              |                            |
                              |                     + materialised MALMAS
                              |                       generated features
                              v                            v
  pre-selection pool    3,568 candidates          3,857 candidates
                        over 32 units             (2,368 original / 1,489 generated)
                              |                            |
                              |                    +-------+-------+
                              v                    v               v
  selection             classical statistics   LLM SELECT     classical statistics
                              |                    |               |
                              v                    v               v
  final vector          2,039 variables       2,246 variables  2,093 variables
```

Three facts follow, and all three matter for section G:

1. **The innovative and hybrid arms share their pre-selection pool exactly.** Both read the same
   `candidates.parquet` per unit. Any difference between them is attributable to the selector alone.
   This is verified, not assumed (section F.2).
2. **The classical pool is not nested inside the hybrid pool, nor the reverse.** The classical pool
   carries every approved original predictor at every historical slot; the generated pool carries the
   latest-season original predictors alongside the MALMAS features, because the generated features
   already consume the history. Section F.4 states what this does and does not permit.
3. **"Selected variables" and "feature columns" are different counting units**, and the three arms
   do not treat them alike. A categorical variable is one selected variable but expands to several
   encoded columns. The classical and hybrid arms **one-hot encode after selection**, so their column
   counts exceed their variable counts (2,039 -> 2,165 and 2,093 -> 2,294). The innovative arm does
   **not** encode: LLM SELECT was run as a selection exercise rather than dataset preparation, and
   its 32 delivered matrices carry 2,246 feature columns for 2,246 selected variables with **24
   categorical variables left in their original form** (verified by dtype across all 32 units).
   **Selected variables is therefore the only counting unit comparable across all three arms**, and
   it is the unit used for every cross-arm comparison in section G. Mixing the two units is the
   commonest way to misread a retention table.

### A.10 The three pipelines

```
 ============================  SHARED FOUNDATION  ============================

   Stage 1 - data construction            spells -> player-seasons -> valuations
   stage_01_data_construction/            -> class definitions -> club history
                                          -> metric panels -> assembly -> split
                                             OUT: data/_core/*.parquet
                        |
   Shared enriched raw layer v3.1          32 datasets - 7,136 raw candidate inputs
   stage_01_.../enriched/                  577 checks, 0 failed
                                           five information classes; prohibited
                                           columns asserted unreachable
                        |
        +---------------+-----------------------------+
        |                                             |
 ===== CLASSICAL =====                      ===== GENERATED =====
        |                                             |
  Preparatory study                            MALMAS  (stage_03_advanced/)
  what may enter, and why                      multi-agent LLM generation over
  7 exclusions, each measured                  the full historical input
        |                                             |
  Single-season EDA                            1,893 generated features
  5 parts, 105 -> 44 -> 15/17                  materialised per unit
  constructions                                      |
        |                                      equivalence removal
  Historical extension                         404 duplicates removed
  operators over available slots                     |
        |                                      pre-selection pool
  candidate pool                               3,857 candidates
  3,568 candidates                             (2,368 orig / 1,489 gen)
        |                                             |
        |                                      +------+------+
        v                                      v             v
  CLASSICAL STATISTICAL                  LLM SELECT     CLASSICAL STATISTICAL
  SELECTION                              score + rank   SELECTION (reused)
  per-objective rules                    5 repetitions  identical procedure
        |                                      |             |
        v                                      v             v
   2,039 variables                      2,246 variables  2,093 variables
   2,165 columns                        2,246 columns    2,294 columns
   (one-hot encoded)                    (NOT encoded:    (one-hot encoded)
                                         24 categoricals
                                         left as-is)
        |                                      |             |
   ARM 1: CLASSICAL                     ARM 2:           ARM 3: HYBRID
                                        INNOVATIVE

 Development rows only in every arm. Test never read.
 Classical datasets are materialised for BOTH splits; the generated-feature arms
 are Development-only, because MALMAS features are not yet computed for Test rows.
```

The last line is a real asymmetry and is not glossed over: see section H.8.
