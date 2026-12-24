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
---

## B — Classical feature engineering

The classical arm is the human, theory-driven branch: every construction was proposed from
professional football reasoning, measured against the data, and then approved, revised or rejected
on that measurement. This section describes the process as it actually ran, objective by objective.

Two conventions hold throughout and are worth stating once:

- **No approved raw metric was ever removed during construction.** Removal is a selection decision
  and belongs to the selection stage. The construction stage adds and, where a construction fails a
  *validity* test, declines to add.
- **Construction never rejects on effect size.** This rule was learned the hard way and is discussed
  in B.2.2.

### B.1 The shared raw information base

All three objectives read one shared enriched raw layer (`stage_01_data_construction/enriched/`,
v3.1): **32 datasets, 7,136 raw candidate inputs, 577 validation checks, 0 failed.** The layer
classifies every column into one of five information classes — direct raw candidate input, raw
information for feature engineering, supporting information, prediction target, or prohibited — and
validation asserts that **no prohibited column appears in any `predictive_inputs` list in any of the
32 cells.**

One rule in the layer deserves emphasis because it prevented a whole class of silent error:
**inputs are taken from `INPUT_SPECIFICATION.json`, never from `df.columns`.** The stored schema also
carries availability indicators, contextual reference keys, outcome-period columns and the
deliberately excluded fields; reading `df.columns` would have admitted all of them without comment.

**Seven fields were excluded, each for a measurement rather than a preference:**

| excluded field | the measured reason |
|---|---|
| `inj_games_missed` | computed from the **resolved end** of an injury, so its own window extends past the prediction cutoff. 1,898 of 43,348 overlapping records (4.38%) end after their season end, affecting 1,825 of 22,059 non-zero player-seasons (8.27%) |
| `birth_country` | **equals the first element of `passport_country` on 1.0000 of rows** in all eight cells — exact, not approximate |
| `weight` | **not a per-season measurement.** It varies across seasons for 3.73% of multi-season players while `height`, which cannot change, varies for 4.06% with the same age pattern: the series tracks source revision, not the player |
| `tm_prior_paid_sale` | **identical to `paid_transfer_count > 0` in every cell**; the count is strictly more informative |
| `tm_identity_present` | join and provenance only; 0.9976–1.0000 on development cells, so near-constant regardless |
| `contract_expires` | a 2026 export-time snapshot, not a historical value — `Premier League 15-16` shows contract-expiry years from 2024 to 2028 |
| `on_loan` | the same snapshot problem; `On loan` counts rise monotonically with season |

Two fields that might have been dropped were instead **kept and reclassified** as *structured
sources* — raw information to build from rather than inputs as they stand: `passport_country` (44–261
raw strings per cell) and `pos_list` (3,255 distinct values overall). **No player was excluded for
want of non-professional information.**

The binding data constraints carried into every EDA were measured rather than assumed:

- **Market value is the only materially incomplete block**, and it is worst exactly where work
  begins: in the classification single-season setting both valuation endpoints are present on only
  **0.8492–0.8625** of DEF/MID/FWD rows. In the market-value objective `mv_season_start_eur` has
  coverage **0.679–0.755** and is **not missing at random** — rows without it are cheaper (mean log
  value 12.12 against 12.58 for defenders), younger (22.4 against 23.7) and have a **much higher mean
  +1y target (+0.282 against +0.120)**. Any construction using both economic inputs is therefore
  defined on a systematically different, lower-growth subpopulation.
- **An injury zero means "nothing documented", not "no injury".** 50.4% of in-scope player-seasons are
  all-zero, and of those only 1.55% belong to a player with no Transfermarkt identity.
- **"Movement with no documented positive fee" is one bucket** covering 38.29% of spells. The source
  cannot separate a free transfer, an undisclosed fee, a loan, a loan return, a youth move or an
  unrecorded fee.
- **Most availability indicators are constant** — 60–64 of the 68–71 per cell, and 20 of 21 on both
  goalkeeper cells.

### B.2 Career classification — the single-season representation

#### B.2.1 How the original predictors were determined

The professional metric sets (GK 21 · DEF 71 · MID 71 · FWD 68) are the approved sets, carried
unchanged and verified preserved in all 16 enriched cells. The non-professional candidate inputs were
settled block by block in the preparatory study: demographic and physical (`age`, `height`, `foot`),
playing exposure (`minutes`, `matches`), positional (`pos_primary`, outfield only — it is constant on
goalkeepers), competitive context (`tier`), market value (`mv_start_eur`, `mv_end_eur`), injuries
(three fields) and, in the multi-season setting only, six historical transfer fields.

The resulting candidate input counts were verified against the implementation and all 16 match:
single **GK 32 · DEF 83 · MID 83 · FWD 80**; depth 5 **GK 182 · DEF 437 · MID 437 · FWD 422**.

#### B.2.2 The five-part EDA, and why the parts disagree

The single-season EDA ran as five parts over 58 scripts, 201 evidence files and 27 figures. **The
parts disagree with one another systematically, and that disagreement is itself a result.**

| | Part I | Part II | Part III | Part IV | Part V |
|---|---|---|---|---|---|
| stage | marginal description | conditional / incremental | construction | review | narrowing |
| pool | 10 proposals | 10 tested | **105 constructions** | 44 reviewed, 278 cells | 15 agreed |
| the comparison | none | against a block | against the best component | against **all** components | duplication against the source volume |
| rejects for weak signal? | no | **yes — the error** | no, by rule | no — validity only | no |
| raw inputs dropped | none | none | none | none | none |
| verifier | `f07`, 35 claims | `g09`, 176 | `h16`, 156 | `j08` | `k10` |

**Part II's error is kept in the record because it is instructive.** Part II rejected candidates on
ΔAUC. Those verdicts were later **demoted to recorded measurements rather than deleted**, because a
construction stage must not reject on effect size. The decisive case: `progression_share`, the one
Part II candidate that actually *improved* the model, has a marginal association **0.227 worse** than
its best component. A pool curated on marginal effect size would have deleted the one thing that
worked. This is the origin of the standing rule in B's preamble.

**The findings that shaped every later decision:**

1. **Marginal strength does not predict conditional contribution.** `AGE` is the weakest marginal
   block (AUC 0.569) yet the largest contributor when entered last (+0.0364); `PERFORMANCE` is third
   strongest alone (0.748) and **−0.0077** entered last.
2. **The largest axis of variation is role, not quality.** η²(sub-position) on PC1 is **0.551–0.845**
   in all six outfield cells — raw per-90 volumes largely measure what job a player is given.
3. **Most metrics are ELITE-STEP** — 98 of 462 separate Regular from Elite and then go flat. *The
   vocabulary finds a good professional and is largely blind to a great one.*
4. **Club Tier is orthogonal to League Tier** (ρ −0.078 to +0.029) with twice the spread; League Tier
   is near-binary in this objective.
5. **Age x club strength is the clearest conditional relationship** — club strength separates outcomes
   **6.79x** for players aged 26 or over against **1.98x** for those 21 or under, in 8 of 8 cells.

#### B.2.3 The families *not* built, and the evidence

Four construction families were investigated and declined. Each is a negative result with a number
attached:

| not supported | evidence |
|---|---|
| binned / threshold / top-band features | the quartile form predicts **worse in 58 of 64** metric-cells |
| raw `metric x context` products | helps in **2 of 8** cells, mean ΔAUC **−0.0013**; and all four interaction products are dominated by whichever factor varies more in relative terms, in **32 of 32** cells |
| player-type clusters, profile distinctiveness | silhouette **0.195–0.281**; **0 of 24** established |
| `performance / age` — Part I's own top candidate | improves on its ingredients in **0 of 8** cells |

#### B.2.4 The duplication test, and a correction that belongs in the paper

Part V decided the final inventory with a **duplication test**: a construction that multiplies a
volume by a success rate reorders players only insofar as the rate varies, and passing accuracy
barely does (CV 0.075). Six of eleven successful-action constructions proved close to the volume they
were built from.

The specification then records a **methodological self-correction** that is worth carrying into the
paper. The earlier round described `(1 − ρ) / 2` as "the share of player pairs the two quantities
order differently". **That identity belongs to Kendall's tau, not to Spearman's rho**, which is
Pearson's correlation on ranks and does not decompose into pair concordance. The discordance was
re-measured properly with Kendall's tau:

| id | feature | ρ with its volume | τ | as previously stated | correct discordance |
|---|---|---:|---:|---:|---:|
| `F029` **(retained)** | accurate through passes | 0.8143 | 0.6269 | 9.28% | **18.65%** |
| `F027` **(retained)** | shots on target | 0.8304 | 0.6436 | 8.48% | **17.82%** |
| `F034` **(retained)** | accurate smart passes | 0.9070 | 0.7478 | 4.65% | **12.61%** |
| `F006` **(retained, FWD)** | offensive duels won | 0.9518 | 0.8137 | 2.41% | **9.31%** |
| `F036` (excluded) | accurate passes | 0.9789 | 0.8788 | 1.05% | **6.06%** |
| `F037` (excluded) | accurate progressive passes | 0.9787 | 0.8770 | 1.07% | **6.15%** |
| `F028` (excluded) | successful dribbles | 0.9702 | 0.8538 | 1.49% | **7.31%** |
| `F099` (excluded) | accurate forward passes | 0.9658 | 0.8474 | 1.71% | **7.63%** |
| `F096` (excluded) | accurate passes to final third | 0.9529 | 0.8176 | 2.35% | **9.12%** |

**What changed and what did not.** The true discordance is 2.0 to 5.8 times the figure originally
quoted, so the verbal claim that the excluded constructions "are" their own volume was overstated:
`F036` disagrees with `Passes per 90` about **6.06%** of pairs, roughly one pair in sixteen rather
than one in a hundred. **The inventory is unchanged** — the two measures rank the eleven
constructions almost identically (rank agreement 0.991) and the boundary falls between the same
constructions: every retained construction is above **10.78%** at its weakest position and every
excluded one below **9.12%**. The correction changes the strength of the claim, not the decision, and
the corrected form is the one that belongs in the paper.

#### B.2.5 The resulting single-season candidate vector

**15 engineered definitions** (GK 3 · DEF 11 · MID 11 · FWD 14), identical between Versions A and B,
with every approved raw input preserved beside them:

| id | feature | definition | scope |
|---|---|---|---|
| `F041` | valuation change | `mv_end_eur − mv_start_eur` | all |
| `F042` | valuation growth factor | `mv_end_eur / mv_start_eur` | all |
| `F024` | forward pass share | `Forward passes per 90 / Passes per 90` | GK |
| `F001` | expected involvement | `xG per 90 + xA per 90` | outfield |
| `F009` | goal involvement | `Goals per 90 + Assists per 90` | outfield |
| `F005` | offensive duel share | `Offensive duels per 90 / Duels per 90` | outfield |
| `F086` | smart pass share | `Smart passes per 90 / Passes per 90` | outfield |
| `F087` | through pass share | `Through passes per 90 / Passes per 90` | outfield |
| `F027` | shots on target | `Shots per 90 x Shots on target, % / 100` | outfield |
| `F029` | accurate through passes | `Through passes per 90 x Accurate through passes, % / 100` | outfield |
| `F034` | accurate smart passes | `Smart passes per 90 x Accurate smart passes, % / 100` | outfield |
| `F046` | chance quality | `xG per 90 / Shots per 90` | outfield |
| `F006` | offensive duels won | `Offensive duels per 90 x Offensive duels won, % / 100` | FWD |
| `Q_XG` | chance volume squared | `(xG per 90) ^ 2` | FWD |
| `Q_SH` | shot volume squared | `(Shots per 90) ^ 2` | FWD |

Candidate dimensions: single **GK 36 · DEF 95 · MID 95 · FWD 95**.

### B.3 Career classification — the multi-season extension

#### B.3.1 The slot convention and the representation rule

The enriched panel stores each window as per-season slots `_s1` … `_s5`, with **`_s1` the most recent
observed season** for every column family. This was re-verified from source records rather than
assumed: matching every occupied slot's stored minutes against the panel gives **36,670 agreements
and 0 disagreements**, with `_s1` holding the most recent season in **12,261 of 12,261** rows; across
all four objectives **295,061 rows are strictly newest-first, 0 violations**. The build then reverses
the occupied prefix so every construction sees time running forwards — reading slots in file order
would silently invert the sign of every directional feature while leaving peaks and totals untouched.

Windows exist at depths **2, 3 and 5** (there is no depth-4 window in this objective). At depth 2
the `vs_prev`, `vs_mean_prior` and `slope` operators evaluate to the same number exactly — verified
for every metric and position — and separate at depth 5. **This structural equivalence is documented
rather than repaired**, and it does not justify a depth-specific schema.

#### B.3.2 The four historical operators

| operator | definition | professional concept |
|---|---|---|
| `vs_prev` | `m_t − m_{t−1}` | change since the previous observed season |
| `vs_mean_prior` | `m_t − mean(m over the earlier observed seasons)` | the current season against his own normal level |
| `vs_peak` | `dir x (m_t − best)`, best = max if higher is better, min if lower is better | how far short of his own best season he is; 0 means at it |
| `slope` | OLS slope of `m` on the observed-season index | direction and strength of development |

The slope is closed-form: **nothing is fitted.** `vs_peak` respects metric direction — for
`Conceded goals per 90` the peak is the *minimum* and the construction is negated, so 0 always means
"at his own best" whichever way the metric runs. Every registry row carries a `higher_is_better` flag
so no downstream reader has to infer it.

#### B.3.3 The five historical blocks

| block | content | features |
|---|---|---:|
| **A** economic development | `A1_mv_vs_peak`, `A2_mv_log_change`, `A3_mv_log_slope`, `A4_seasons_since_peak`, `A5_max_fee_log`, `A6_years_since_max_fee` | 6, all positions |
| **B** professional development | position metric groups x operators: group A and B take all four operators, group C takes `vs_prev` and `slope` only, group D (`F001`, `F009`) takes `vs_peak` only | GK 20 · DEF 44 · MID 46 · FWD 46 |
| **C** competitive-level development | `C1_league_at_best`, `C2_league_step_vs_prev`, `C3_league_net_progression` | 3 |
| **D** playing-time development | `D1_minutes_vs_prev` | 1 |
| **E** historical-window information | `E1_observed_seasons`, `E2_calendar_span` | 2 |

**Group D is not redundant with the component peaks.** `BD_F001_vs_peak` and `BD_F009_vs_peak` sum
their components *within each season first* and then take the maximum over seasons. Because `max()`
is not linear, the aggregate's peak-relative value differs from the sum of its components' in about
half of all rows — a player's best *combined* season is usually not the season of both component
bests. The linear operators on these aggregates *are* exactly redundant, which is why group D carries
only the peak.

**The honest report on block B.** It is a large, uniformly weak block: 82 features, median |ρ|
**0.035**, with 89 of 312 cells reaching p < 0.05. *Its value is professional coverage, not individual
strength, and no selection decision was taken from these figures.* The strongest constructions are
`BA_key_passes_slope` (ρ 0.105), `BC_fwd_passes_slope` (0.099) and
`BA_key_passes_vs_mean_prior` (0.089). The newly approved `vs_prev` family is the weakest operator
family in the representation — 22 constructions, median |ρ| 0.026, 9 of 80 cells significant — and was
**retained deliberately**: a single-season change is a distinct professional statement from a
trajectory, and at a pre-selection stage weak association is not grounds for exclusion.

Two further checks were run on the block and both support its construction. A development feature
that merely tracks the current level is not carrying development: only **1 of 80** constructions
exceeds |ρ| 0.7 against the cutoff level of its own source metric, and the median is 0.412 — the
closest trackers are bounded percentage metrics, where a player near a ceiling has little room to
move. And the operators overlap less than they might: pooled across depths (an upper bound, since
depth 2 makes three of the four identical by construction), `vs_prev` and `slope` are the most
distinct pair at median |ρ| 0.677, `vs_mean_prior` and `vs_peak` the least at 0.872. Both were
retained by explicit decision, on the ground that **correlation measures how often two features order
players alike, not whether they mean the same thing** — a player above his own normal level but short
of his best season falls precisely between them.

Candidate dimensions: multi **GK 68 · DEF 151 · MID 153 · FWD 153**. Validation: **314 checks, 0
failed.**

### B.4 Market value

#### B.4.1 The approved representation

| component | GK | DEF | MID | FWD |
|---|---:|---:|---:|---:|
| original raw inputs | 33 | 84 | 84 | 81 |
| single-season engineered | 7 | 17 | 17 | 17 |
| **single-season vector** | **40** | **101** | **101** | **98** |
| economic development (A) | 5 | 5 | 5 | 5 |
| professional development (B), with combined peaks | 8 | 46 | 46 | 46 |
| league-level development (C) | 3 | 3 | 3 | 3 |
| playing-time development (E) | 5 | 5 | 5 | 5 |
| **multi-season vector** | **61** | **160** | **160** | **157** |

One consistent representation across history depths **and across prediction horizons**: the column
set is identical at depths 2, 3, 4 and 5 and identical for the +1y, +2y and +3y targets.

#### B.4.2 The 17 single-season constructions

Each was proposed with an explicit professional motivation and measured with both a direct and a
partial association against all three horizons. The partial is the informative one, because the
objective's dominant structural relationship is mean reversion against a baseline the model already
sees.

| id | construction | formula | positions |
|---|---|---|---|
| `A1` | log season-end market value | `log(mv_season_end_eur)` | all |
| `A2` | within-season log change in market value | `log(mv_end) − log(mv_start)` | all |
| `A5` | value relative to the player's own league | `log(mv_end) − median log(mv_end)` over development rows of the same league in seasons ≤ Y; **undefined** where that league has fewer than 10 such rows | all |
| `B1` | minutes per appearance | `minutes / matches` | all |
| `C2` | value relative to the Club Tier median | `log(mv_end) − median log(mv_end)` within `club_tier`, seasons ≤ Y | all |
| `D2` | goals and assists per 90 | `Goals per 90 + Assists per 90` | outfield |
| `D3` | finishing over expectation | `Goals per 90 − xG per 90` | outfield |
| `D7` | successful duels per 90 | `Duels per 90 x Duels won, % / 100` | outfield |
| `E4` | log value interacted with age | `log(mv_end) x age` | all |
| `R2` | progressive-run share of progression | `Progressive runs / (Progressive passes + Progressive runs)` | outfield |
| `R3` | successful dribbles per 90 | `Dribbles per 90 x Successful dribbles, % / 100` | outfield |
| `R6` | successful through passes per 90 | `Through passes per 90 x Accurate through passes, % / 100` | outfield |
| `S1` | shots on target per 90 | `Shots per 90 x Shots on target, % / 100` | outfield |
| `U1` | aerial duels won per 90 | `Aerial duels per 90 x Aerial duels won, % / 100` | all |
| `U2` | offensive duels won per 90 | `Offensive duels per 90 x Offensive duels won, % / 100` | outfield |
| `U3` | defensive duels won per 90 | `Defensive duels per 90 x Defensive duels won, % / 100` | outfield |
| `T1` | expected involvement per 90 | `xG per 90 + xA per 90` | outfield |

The professional reasoning is recorded one line per construction. Three carry the objective's
central ideas: **`A5`** prices the player against his own league's normal, because the league is the
market a selling club actually sells into; **`C2`** separates "well paid for this club" from "at a
well-paying club"; and **`E4`** encodes that the same price means something different at 19 and at 31,
the single most important interaction in valuation. The largest single association in the
single-season vector is `E4` (ρ −0.4137 to −0.2555 across positions), and it falls to −0.1793 to
−0.1019 once age is controlled — which is the correct reading of an interaction built from age.

#### B.4.3 The historical operators and blocks

The same four operators as classification, with definitions restated for the log-valuation context:
`vs_prev` (`v_k − v_{k−1}`), `vs_mean_prior` (`v_k − mean(v_1…v_{k−1})`), `vs_peak`
(`v_k − max(v_1…v_k)`, bounded above at zero) and `slope` (OLS on the observed-season index). **All
four are applied to every approved professional source metric, and the decision is taken at the
source-metric level**: a metric is either in the historical representation with all four operators or
out of it. No operator is selected independently and no construction has to clear a statistical
threshold of its own — *that is what the selection stage is for.*

Block A (economic development) is the one to read carefully, because it demonstrates the method:

| id | construction | ρ (direct) | partial ρ |
|---|---|---|---|
| `HA1` | value against its own historical peak | +0.1875 to +0.2436 | +0.0091 to +0.0779 |
| `HA3` | trajectory of the valuation across the window | +0.1203 to +0.2013 | −0.1076 to +0.0214 |
| `HA4` | observed seasons since the valuation peak | −0.2635 to −0.2018 | −0.0810 to −0.0314 |
| `HA5` | value against the mean of prior seasons | +0.1310 to +0.2125 | −0.0961 to +0.0405 |
| `HA7` | largest transfer fee ever paid, log units | −0.2398 to −0.0854 | −0.0171 to +0.0481 |

**The economic block carries by far the largest raw associations in the representation (|ρ| around
0.20) and much the smallest once age and current value are controlled (|partial| around 0.035). That
gap is the point**: most of what these columns know is the current price level, which the vector
already carries in `A1`. What survives the control is the part about the trajectory, and that is what
they are carried for. `HA7` is included on a professional argument that measurement supports — *a
valuation is an estimate; a fee is a realised price* — and in the classification study the equivalent
construction was the single strongest feature in the entire historical representation.

### B.5 Destination performance

#### B.5.1 What the EDA established

Five findings drive the whole proposal, and each is a measurement:

1. **Persistence is strong but uneven, and the pattern is professional.** Style and volume metrics
   travel with the player (FWD `Dribbles per 90` 0.78, DEF `Aerial duels per 90` 0.74); team outcomes
   do not (GK `Shots against per 90` 0.13, `Conceded goals per 90` 0.145).
2. **League tier is preserved across a transfer (ρ 0.71–0.75); club tier is not (ρ −0.02 to +0.07).**
   The standing of the club a player joins is close to genuinely new information.
3. **The environment effect is signed by metric family.** 28 of 36 metrics are suppressed by moving up
   a division and inflated by moving down; the eight exceptions are all defensive-workload or
   goals-against metrics.
4. **Playing time moderates persistence on 35 of 36 (position, target) pairs** — and the single
   exception, GK `Conceded goals per 90`, gets *worse* with more minutes, because the extra
   observations are of the team rather than the player.
5. **Rescaling a metric by a league norm destroys information; the destination norm as a separate
   feature carries it.** The intuitive construction is the wrong one, and only measurement separates
   them.

#### B.5.2 Four proposal rounds, then approval

Round one proposed 18 constructions, of which six were approved. Round two measured 35 further
economic, composition and contextual constructions and proposed eight. Round three recomputed the
norm construction under per-position norms and reconsidered two combined measures. Round four rebuilt
the norm from the full player-season resource and re-read every measured construction under a
multi-output summary, reinstating six. **Approval closed the stage at 17 constructions, with 17
excluded** — an unusually clean 50/50 split that is itself worth reporting.

| approved | column |
|---|---|
| league tier change | `fe_league_tier_change` |
| club tier change | `fe_club_tier_change` |
| destination-league positional norm | `fe_norm__<metric>` |
| minutes per match | `fe_minutes_per_match` |
| valuation relative to the destination league | `fe_valuation_vs_dest_league` |
| possession involvement | `fe_possession_involvement` |
| defensive action volume | `fe_defensive_action_volume` |
| within-season market-value change | `fe_mv_within_season_change` |
| xG per shot | `fe_xg_per_shot` |
| progressive share of passing | `fe_progressive_pass_share` |
| progressive-run share of progression | `fe_progressive_run_share` |
| goals and assists per 90 | `fe_goals_assists` |
| expected involvement (xG + xA) | `fe_expected_involvement` |
| aerial duels won per 90 | `fe_aerial_duels_won` |
| successful dribbles per 90 | `fe_successful_dribbles` |
| offensive duels won per 90 | `fe_offensive_duels_won` |
| defensive share of successful actions | `fe_defensive_action_share` |

The 17 excluded were: upward-move and downward-move indicators, league norm gap, shrunk source
value, age distance from peak, mid-season arrival, calendar-format change, return to a former club,
destination not a first team, days between season starts, total duel volume, forward-pass share,
box-touch share of involvement, long-pass share, fouls per defensive duel, total progression per 90,
and accurate long passes per 90.

#### B.5.3 The historical extension — where this objective departs from the template

The market-value operators were applied first, unchanged, and **returned near-zero direct
correlations with large negative partials.** That is a signpost rather than a puzzle: with the cutoff
value controlled, the only variation left in `v_cut − mean(prior)` is minus the variation in
`mean(prior)`, so a large negative partial on a difference feature says *the level is what predicts.*
Measured directly:

| position | multi-season mean, direct ρ | cutoff season alone | gain | partial, controlling the cutoff |
|---|---:|---:|---:|---:|
| GK | **+0.4213** | +0.3656 | +0.0557 | **+0.2338** |
| DEF | **+0.5922** | +0.5099 | +0.0616 | **+0.3492** |
| MID | **+0.7229** | +0.6702 | +0.0568 | **+0.3775** |
| FWD | **+0.6217** | +0.5292 | +0.0858 | **+0.3448** |
| **all** | **+0.6058** | +0.5186 | +0.0616 | **+0.3495** |

**The multi-season mean beats the cutoff season on 36 of 36 (position, metric) pairs — every one —
and its partial of +0.35 exceeds any association measured in the single-season stage**, where the
strongest engineered partial was +0.3202.

Professionally this is the expected answer: one season is a noisy estimate of how good a player is at
something, his observed history is a better one, and in an objective dominated by same-metric
persistence a better estimate of the quantity being persisted is worth more than any new
construction. **It is also the exact opposite of the market-value answer, for a principled reason.**
There the target *is* a change in valuation, so change features are the natural parameterisation and
the level is already carried by the current price; here the target is the **level** of a metric in a
new environment. The approved operator set therefore keeps the four-operator structure of the other
two objectives and **substitutes the multi-season `mean` for their `vs_mean_prior`** — the adaptation
the evidence calls for, at the same width.

| operator | definition |
|---|---|
| `mean` | `mean(v_s1 … v_s<depth>)` — the best available estimate of the level |
| `vs_prev` | `v_s1 − v_s2` — the most recent step, in full, including its noise |
| `vs_peak` | `min(v_s1 − max(v_s1 … v_s<depth>), 0)` — 0 means at his own best |
| `slope` | OLS slope on the chronological observed-season index |

| block | constructions | GK | DEF | MID | FWD |
|---|---|---:|---:|---:|---:|
| **A** economic | `HA1`–`HA5`, `HA7`, `HA9` | 7 | 7 | 7 | 7 |
| **B1** scoring metrics | the position's target metrics x 4 operators | 24 | 40 | 40 | 40 |
| **B2** shared vocabulary | the shared vocabulary x 4 operators | 12 | 16 | 16 | 4 |
| **B3** combined peaks | `HG_T1_vs_peak`, `HG_D2_vs_peak` | 0 | 2 | 2 | 2 |
| **C** league level | `HC1`, `HC2`, `HC3` | 3 | 3 | 3 | 3 |
| **D** playing time | `HD1`, `HD2`, `HD3` | 3 | 3 | 3 | 3 |
| **historical additions** | | **49** | **71** | **71** | **59** |

Candidate dimensions: single **GK 46 · DEF 109 · MID 112 · FWD 107**; multi **GK 95 · DEF 180 ·
MID 183 · FWD 166**. Validation: **84 checks** (single) and **128 checks** (multi), all passing.

#### B.5.4 The historical exclusions, with their evidence

This register is the clearest demonstration in the whole study that exclusions were measured:

| excluded | the evidence |
|---|---|
| `vs_mean_prior` from block B | measured at a primary partial of 0.0090–0.2708, comparable to the other change operators — but it is an **exact linear combination** of the cutoff value, the mean and the depth, so excluding it keeps the four-operator width at no informational cost the mean does not already cover |
| `HA8` seasons since the largest prior fee | coverage **0.2326** here against near-complete coverage in career classification (a player-level panel rather than a transfer-level one), *and* it was classification's weakest economic feature (partial 0.002). **Low coverage and no association together; either alone would not have been sufficient** |
| `HA10` fee-record growth | needs a fee at the oldest slot as well as the cutoff; coverage 0.3648 |
| the most-recent-fee construction | duplicates `HA7` to within **0.0006** at every position — for most players the largest prior fee *is* the most recent |
| the window mean of log valuation | the level of the market's assessment is already carried by `mv_pre_transfer_eur` and the single-season valuation construction. The one block where the level adds nothing and the change forms carry everything |
| the recorded `tier_best` constructions | inert, 0.0023–0.0039 |
| all club-tier historical constructions | review instruction; neither of the other objectives carries a club-tier level-share construction either |
| block E (`HE1`, `HE2`) | withdrawn at approval; both were proposed with the caveat that they are confounded with league coverage rather than measuring the player |
| the window peak in block B beyond `vs_peak` | once the cutoff value and the mean are both controlled it carries 0.0265 and is positive on only **12 of 36** pairs |

**One published formula was caught as degenerate by the review and withdrawn.** The published `HC1`,
`min(tier_cut − min(tier), 0)`, is **constant on every row** — a smaller tier number is a stronger
division, so the clamp always returns zero; verified as 1 distinct value at all four positions.
Separately, the measurement reported for it had used `nanmax`, so it had evaluated the cutoff against
the *weakest* level — a third different quantity. Both the formula and the quantity measured for it
were withdrawn. This is recorded because it is the kind of error that survives into publication
unless something explicitly checks for constancy.

### B.6 The three historical representations, compared

| | career classification | market value | destination performance |
|---|---|---|---|
| A economic | 6 | 5 | **7** |
| B professional | 18 / 48 / 46 / 48 | 8 / 46 / 46 / 46 | **36 / 58 / 58 / 46** |
| C competitive level | 4 | 3 | **3** |
| D playing time | 4 | 5 | **3** |
| other | 2 | — | **0** |
| **historical total** | **34 / 64 / 62 / 64** | **21 / 59 / 59 / 59** | **49 / 71 / 71 / 59** |
| operators per metric | 4 | 4 | **4** |
| of which the LEVEL | 0 | 0 | **1 (`mean`)** |
| metrics in block B | 3 / 6 / 6 / 7 | 2 / 11 / 11 / 11 | **9 / 14 / 14 / 11** |

The three representations are deliberately the same **width** — four operators per source metric,
decided at the source-metric level — while differing in **content** exactly where the target demands
it. The destination-performance representation is larger at goalkeeper for a structural reason: that
objective scores keepers on six metrics where market value prices them on two, so the goalkeeper
block is three times as wide before any choice is made.

**The single most transferable methodological finding in this section** is that the *same* operator
family, applied to three different targets, gives three different answers about which operator
matters — change operators for a change target, the level operator for a level target — and that this
was discovered by measurement after the template was applied unchanged, not anticipated. A study that
had fixed its operator set from the first objective would have carried the wrong parameterisation
into the third.
---

## C — Classical statistical feature selection

### C.1 Why the three objectives do not share one selection method

The three objectives have **different target types**, and a relevance measure has to be admissible
against the target it is screened on. This is the whole reason the methods differ:

| | career classification | market value | destination performance |
|---|---|---|---|
| target | **3-class ordinal** (Regular < Elite < Superstar) | **continuous**, `y_H` | **continuous**, a vector of 6–10 distinct outcomes |
| targets per unit | 1 | 3 (one quantity at three lags) | 6 or 10 (different professional outcomes) |
| relevance measures | **three** effect sizes, pass **2 of 3** | **two** measures, pass **either** | **two** measures, pass **either** |
| aggregation over targets | not applicable | best over the three horizons | best over the target vector (`any`) |
| threshold | η² ≥ 0.0085 · \|ρ\| ≥ 0.085 · max\|δ\| ≥ 0.12495 (15% relaxation) | **0.050** on the correlation scale | **0.100** on the correlation scale |
| redundancy | Pearson \|r\| ≥ 0.90, five-step resolution | identical | identical |
| categorical screening | ω² at the variable level | correlation ratio alone, after level pooling | identical to market value |
| one-hot encoding | **no dropped reference level** | drop-first | drop-first |
| permutation null | **yes** — restricted player-block, 50 per dataset | no, by review instruction | no |

What is **shared** is as important as what differs: the same Pearson redundancy rule at the same
threshold with the same five-step resolution, the same development-only discipline, the same
principle that screening is univariate and precedes modelling, and the same refusal to use
significance tests or model-based importance as admission criteria.

The two continuous objectives share a selector implementation (`gsel.py`) and differ only in their
threshold; the classification objective has its own (`clsfs.py`) because an ordinal three-class
target admits measures that a continuous target does not.

### C.2 The statistical measures

#### C.2.1 Eta squared — the correlation ratio

**Definition.** For a feature grouped into *k* groups with the target as the response:

```
    eta^2 = SS_between / SS_total
```

In the classification objective the layout is the other way around and this must be stated
carefully, because it is the commonest misreading: **η² there is a decomposition of the feature, not
of the target.** The feature is the response in the one-way layout and the class is the grouping
factor, so η² answers *"how much of the spread in this metric lies between classes rather than within
them."* It is **not** the share of class-membership variance explained by the feature, and it is not
a measure of how well the feature would predict the class.

In the two continuous objectives the direction is reversed: it is the **feature** that is grouped
(into deciles, or into its own levels where it has few distinct values) and the **target** whose
variance is decomposed. This is the opposite of discretising the response, and it is precisely what
makes the measure admissible under the constraint that a continuous target must not be turned into
classes.

**The bias correction, and why it is necessary rather than cosmetic.** The uncorrected η² is
upward-biased by roughly `(k−1)/n` purely from grouping; with ten groups it reports a non-zero value
for independent data. The continuous objectives therefore use the Kelley (1935) correction:

```
    eps^2 = ( SS_between - (k-1) * MS_within ) / SS_total
    eta   = sqrt( max(eps^2, 0) )
```

reported on the correlation scale. Without the correction the measure would admit variables on the
strength of its own bias.

**Interpretation.** η = 0.100 means 1% of the relevant variance lies between groups. **Strengths:**
it detects non-monotone structure — U-shapes and thresholds — because it only asks whether the target
*differs* across feature groups, not whether it moves in a consistent direction; and it handles
unordered categoricals natively, since a categorical *is* a grouping. **Limitations:** it is built
from group means and a total sum of squares, so it is scale-dependent, sensitive to outliers, and not
invariant to monotone transformation of the feature; it is undefined where a feature cannot be
grouped at all; and it is positively biased in small populations, which is worst exactly where
samples are smallest (section H).

**A calibration check was run rather than assumed.** On a synthetic linear relation the two measures
agree (|ρ| 0.29, η 0.25). On a pure U-shape, where |ρ| = 0.0067, **η = 0.6791**. On independent
series both return approximately zero. The measure behaves as the theory says it should.

#### C.2.2 Spearman's rank correlation

**Definition.** Pearson's product-moment correlation computed on the ranks of the two variables. In
the classification objective it is taken between the feature and the **class rank**, which is the only
criterion in that objective that uses the order Regular < Elite < Superstar.

**Why it is appropriate.** It is rank-based, so it is invariant to the monotone transformations that
are endemic to football data — per-90 rates, percentage shares, logged monetary quantities — and
insensitive to the heavy right tails that market values and event counts both carry. It is directly
interpretable on the correlation scale, which is what makes a published effect-size convention
applicable to it at all.

**Limitations.** It measures **monotone** association only. A feature whose relationship with the
target is U-shaped, threshold-like or otherwise non-monotone can have a Spearman correlation near
zero while being strongly informative. And **it is undefined for an unordered categorical**: `foot`
and `pos_primary` have no ranking, so no rank correlation exists.

#### C.2.3 Cliff's delta (classification only)

**Definition.** For two classes, δ is the difference between the probability that a randomly drawn
member of one class exceeds a randomly drawn member of the other and the reverse probability — a
measure of **stochastic dominance**. The criterion used is `max|δ|` over the three class contrasts
(Regular→Elite, Elite→Superstar, Regular→Superstar).

**Why it is in the set.** It is **the only criterion that can fire on a single class boundary.** A
feature that separates Superstars from everyone else while leaving Regular and Elite
indistinguishable has ρ near zero and may have modest η², but a large δ on one contrast.

**The complementarity is measured, not asserted.** Across the 1,652 screened feature-cells there are
**216 cells where the Elite→Superstar contrast separates (|δ| ≥ 0.147) while Regular→Elite does not
(< 0.10)** — exactly the class-specific case a purely monotone criterion cannot see. Of the 80 of
those that are selected, **53 fail Spearman entirely** and qualify on η² and Cliff. The clearest
instances are two goalkeeper features with ρ = −0.003 and ρ = +0.004 — no monotone trend whatever —
carrying Cliff deltas of 0.230 and 0.259.

#### C.2.4 Pearson's correlation (redundancy only)

Used for redundancy and **deliberately not** for relevance. The redundancy question concerns
near-linear duplication, which is what destabilises coefficient estimates in linear and regularised
models and what makes an attribution to any one of a duplicate set arbitrary. Pearson measures exactly
that. Spearman-based detection was assessed as an addition and does not change the picture: the pairs
it finds and Pearson does not are *monotone-but-nonlinear* pairs, which are not redundant in the sense
that matters here — they carry different information about the shape of the relationship.

#### C.2.5 Why two measures are the minimum, not belt-and-braces

For the continuous objectives this was tested three ways, and the third argument is the strongest and
most easily overlooked.

**(a) They largely agree, as they should.** Across all 2,634 measured (dataset, variable, horizon)
cells in the market-value pool the two statistics have a rank correlation of **0.8655** — most real
associations are monotone.

**(b) The curvature test — the decisive one.** For every variable the correlation ratio admits and
Spearman does not, the extra variance a quadratic in `rank(x)` explains over a linear term was
measured against a reference sample:

| group | variables | median curvature | share above 0.001 |
|---|---:|---:|---:|
| admitted by the correlation ratio alone | 83 | **0.00296** | **73.5%** |
| reference sample | 160 | 0.00025 | 20.0% |

The variables the correlation ratio admits alone carry **11.9 times** the median curvature of the
reference group. The extra admissions are not noise squeaking past a second test; they are variables
whose relationship with the target is genuinely non-monotone.

**(c) Coverage — each measure reaches variables the other cannot measure at all.** Spearman is
undefined for an unordered categorical, so **14 variable-dataset pairs** in the market-value pool can
only be screened by the correlation ratio; under a Spearman-only rule their fate would be decided by
the encoding rather than by evidence. Conversely the correlation ratio is undefined where a feature
cannot be grouped — which surfaced during implementation as a **defect rather than a property**:
deciles were applied to every numeric feature, so a binary feature (`HC1`) and a feature with 92%
zeros (`Back passes received as GK per 90`) collapsed to a single bin and were reported as undefined.
The grouping was corrected to use the distinct values of a feature that has few of them. **The
correction is documented because it changed one retention verdict** (see C.6).

**In destination performance the case is stronger still.** At the adopted threshold the correlation
ratio admits **99 historical features that Spearman rejects**, against 3 the other way:

| threshold | Spearman only | correlation ratio only | both | neither |
|---:|---:|---:|---:|---:|
| 0.100 | 3 | **99** | 96 | 52 |
| 0.085 | 1 | 97 | 120 | 32 |
| 0.070 | 2 | 96 | 132 | 20 |
| 0.050 | 2 | 71 | 168 | 9 |

The reason is structural: three of the four approved historical operators are **change** forms, and a
change form carries near-zero *monotone* association with a level target by construction while
retaining genuine non-monotone structure — a player who declined sharply and one who improved sharply
are both unlike a player who did neither. **Without the second measure the historical representation
would not survive this threshold at all.**

### C.3 Thresholds and decision rules, exactly as approved

#### C.3.1 The literature reference point, and its honest status

| quantity | small | medium | large | source |
|---|---:|---:|---:|---|
| correlation `r` (and by extension ρ) | **0.10** | 0.30 | 0.50 | Cohen (1988), *Statistical Power Analysis for the Behavioral Sciences*, ch. 3 |
| variance explained η² / R² | **0.01** | 0.06 | 0.14 | Cohen (1988), ch. 8–9, via f = 0.10 / 0.25 / 0.40 |
| η = sqrt(η²), on the correlation scale | **0.100** | 0.245 | 0.374 | derived from the row above |
| Cliff's δ | **0.147** | 0.33 | 0.474 | Romano et al. (2006), calibrated to Cohen's d = 0.20 |
| Pearson \|r\| for near-collinearity | **0.90** | | | Hall (1999); also the preliminary study's own threshold |

The two conventions **coincide at the small-effect floor** — `sqrt(0.01) = 0.100`, Cohen's small `r`
to three decimal places. This is not a coincidence to be exploited but an algebraic necessity: a
correlation of `r` corresponds to `r²` of variance explained, so once the variance-based convention
is square-rooted the two scales must agree. It is what licenses **a single threshold value applied to
both measures** rather than two separately-tuned numbers.

**The record is explicit that these are conventions for describing an effect, not thresholds validated
for feature selection.** Cohen's benchmarks were proposed to help researchers interpret the magnitude
of a reported effect in behavioural research; they were never derived, and have never been validated,
as decision boundaries for admitting a predictor to a model. Romano et al. calibrate δ to Cohen's d
and inherit the same status. *Nothing in that literature licenses the claim that a feature at
η² = 0.011 belongs in a model and one at η² = 0.009 does not.* Cohen's own caution — that these are
conventions for use when no better basis exists in the substantive area — is reproduced in the
methodology rather than dropped.

They were adopted as a **starting point** for three stated reasons: they are external to this data, so
the initial reference point is not chosen from the thing being measured; they are citable, so the
methodology is reproducible by a reader without the data; and they are on the natural scale of each
statistic, so one threshold vector applies without a rescaling step.

One further point of statistical hygiene is recorded. η² is computed as `F(k−1) / (F(k−1) + (n−k))`,
algebraically identical to `SS_between / SS_total`. **As a description of the sample that ratio is
exact and assumes nothing about the feature's distribution** — it is a sum-of-squares decomposition,
not a test. The normality and equal-variance assumptions of ANOVA govern the *inferential* reading of
F: its p-value and confidence interval. **No p-value is taken from the F statistic anywhere in this
study.** An earlier draft stated that η² "inherits the ANOVA assumptions", conflating the two; that
claim was withdrawn and replaced by the narrower one, and the consequences of assumption violation
are confined to estimation quality (a heavy-tailed feature gives a noisier η², a small population a
positively biased one) rather than to validity.

#### C.3.2 Career classification — three criteria, pass 2 of 3

A candidate is **relevant** when it passes at least **two** of:

```
    eta^2        >= 0.00850
    |rho|        >= 0.08500
    max |delta|  >= 0.12495
```

**Why 2 of 3 and not 1 or 3.** The three measure different things and fail in different places;
requiring all three is too strict and any one too lax. The rule was compared against alternatives
rather than assumed.

**The threshold ladder** is uniform — every threshold relaxed by the same proportion, so
configurations differ in one parameter — and all four rungs keep 2-of-3, the categorical procedure
and the redundancy procedure unchanged:

| relaxation | η² | \|ρ\| | max\|δ\| | relevant | removed | **final** | final % |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0% (the literature benchmarks) | 0.01000 | 0.1000 | 0.14700 | 829 | 122 | 707 | 41.8% |
| **15% — ADOPTED** | **0.00850** | **0.0850** | **0.12495** | **925** | **129** | **796** | **47.0%** |
| 30% | 0.00700 | 0.0700 | 0.10290 | 1,022 | 141 | 881 | 52.1% |
| 50% | 0.00500 | 0.0500 | 0.07350 | 1,183 | 161 | 1,022 | 60.4% |

**The two removal counts are different quantities and are reported separately.** At the adopted
configuration redundancy makes **133 encoded-column removals**, of which 4 are `foot` indicator
columns; it therefore removes **129 candidate variables**. Dropping one indicator does not remove the
categorical variable it came from — the variable's other levels remain encoded and the variable stays
selected — so 133 − 4 = 129 reconciles the two units exactly, and the same arithmetic holds at every
rung (126−4=122, 145−4=141, 165−4=161) because the same four indicators are pruned in every
configuration.

#### C.3.3 Market value — two measures, either, at 0.050

A candidate is retained when **|Spearman| ≥ 0.050 OR bias-corrected η ≥ 0.050 at any of the three
horizons**, then survives Pearson redundancy at |r| ≥ 0.90. This retains **452 of 878** candidate
variables (51.5%), becoming 470 model-ready columns.

**The relaxation from 0.100 to 0.050 is entirely this study's decision** and is presented as such: no
literature supports 0.050 as an effect-size benchmark; it is half the published small-effect floor.
Three adaptations beyond the citation are disclosed:

| adaptation | status |
|---|---|
| using a **hypothesis-level** effect-size convention as a **feature-screening** threshold | study-specific. Cohen's conventions describe whether a single estimated effect is worth discussing, not whether a predictor is worth offering to a model alongside hundreds of others |
| **relaxing** the floor from 0.100 to 0.050 | entirely this study's decision, justified by measured consequences on this data |
| applying the relaxation **on the correlation scale** for both measures | study-specific. The companion classification study relaxed the *variance* quantity (η² ≥ 0.0085 = η ≥ 0.0922); applying it to η directly is marginally more permissive. **Disclosed rather than reconciled**, because the correlation scale is what makes one threshold vector coherent across both measures |

That last row is a genuine, documented inconsistency between two of this project's own objectives,
and the record states it plainly instead of harmonising it after the fact.

#### C.3.4 Destination performance — two measures, either, at 0.100

The same rule with the same measures and the same redundancy procedure, aggregated over the target
vector by the `any` rule, at **0.100** — the published benchmark, *not* relaxed. This retains **791 of
998** (79.3%).

**Why `any`.** This objective's targets are not one quantity at three lags; they are **different
professional outcomes** — passing accuracy, aerial duels, interceptions, progressive runs, shot
volume. A feature may be informative for one and silent on the others, and that is the ordinary case
rather than a defect. A rule that averaged across the target vector would ask whether a feature is
associated with the outcomes *as a group*, which rewards generalism and penalises specialisation: *a
centre-back's aerial history would be removed precisely because it says nothing about passing
accuracy.*

**Why 0.100 was retained where market value relaxed to 0.050** — this is the most interesting
methodological decision in the selection stage:

> **The `any` rule is mechanically more permissive the more targets there are.** The best of ten
> statistics clears a fixed floor more easily than the best of three. Applying the market-value
> relaxation *and* a target vector three times as wide would compound two sources of permissiveness.
> Retaining the published benchmark offsets the wider target vector, so **the two objectives apply
> screens of comparable stringency despite the different number of targets.**

The threshold here therefore needs no study-specific justification of its own: it is the literature
value. The two objectives differ in their threshold precisely so that they do *not* differ in their
stringency.

The measured cost is recorded rather than avoided. At 0.100 the league-level block retains 2 of 12
features and playing-time development 3 of 12, against 9 and 10 at 0.050. **The decision is that a
threshold with a published basis is preferable to a study-specific relaxation adopted to protect two
specific blocks, particularly when the relevance rule is already the permissive one.**

### C.4 Multiple prediction targets

Both continuous objectives share one representation and one selected feature list per cell while
computing **screening statistics per target**. The reasons are structural rather than stylistic:

- In market value the three horizons are **not nested** — a row can carry +2y without +1y — so the
  shared representation serves three overlapping but distinct row sets.
- In destination performance the targets are different outcomes rather than lags.

The aggregation rule was chosen by measurement. Five rules were evaluated over the dp target vector,
each at four thresholds, each followed by the identical redundancy step:

| rule | aggregation | selected at t = 0.100 | retention |
|---|---|---:|---:|
| **`any`** | max over the target vector ≥ t | **791** | **79.3%** |
| `top2` | mean of the two largest ≥ t | 758 | 76.0% |
| `k2` | at least two targets individually ≥ t | 726 | 72.7% |
| `mean` | mean over the target vector ≥ t | 547 | 54.8% |
| `median` | median over the target vector ≥ t | 508 | 50.9% |

And the rules can only disagree about a minority of the pool:

| | t=0.100 | t=0.085 | t=0.070 | t=0.050 |
|---|---:|---:|---:|---:|
| relevant on at least one target | 870 | 920 | 954 | 984 |
| of those, informative for **exactly one** | **65** (7.5%) | 66 (7.2%) | 44 (4.6%) | 29 (2.9%) |

**At the adopted threshold only 65 of 870 relevant features — 7.5% — are informative for exactly one
target**; the typical feature clears most of its target vector. The aggregation rules can therefore
only disagree about that minority, and `any` is the rule that retains them, which is the professional
requirement stated above. The median share of its own target vector that a feature clears is 70% for
raw features, 60% for engineered and **33% for historical** — the historical block being the one the
aggregation rule most affects.

### C.5 Numerical, ordinal and unordered categorical features

| feature kind | relevance screening | encoding |
|---|---|---|
| **numerical** | all measures, on raw values | none |
| **ordinal** (`tier`, `club_tier`) | **treated as numeric and kept ordinal** — one-hot encoding would discard the order and multiply the candidate count | none |
| **unordered categorical** (`foot`, `pos_primary`, MALMAS band constructions) | **correlation ratio only** — Spearman is undefined without a ranking | one-hot after selection |

**The categorical procedure in the continuous objectives:** levels held by fewer than **10 distinct
players** are pooled before encoding, the variable is screened by the correlation ratio alone as a
grouping, and the surviving variable is one-hot encoded **after** selection with a dropped first
level. A categorical variable counts as **one candidate however many levels it has.**

**The classification objective differs in one respect that is a deliberate interpretive choice.**
Categoricals are decided at the variable level using ω², and then one-hot encoded **with no dropped
reference level**, because dropping one would make the retained indicators mean "difference from an
arbitrary baseline" rather than "this level". This is why the classification arm reports 51 indicator
columns against 28 categorical variables and why its column and variable arithmetic needs the
reconciliation given in C.3.2.

### C.6 Missing values, support requirements and repeated players

**Nothing is imputed at any point in the selection stage.** Every statistic is computed on the rows
where the quantities involved are observed, and the number of such rows is recorded.

| concern | how it is handled |
|---|---|
| **missing values** | pairwise-complete computation; no imputation. `x / 0` is undefined, never zero — a ratio with no denominator is not a zero ratio, and conflating them fabricates a measurement |
| **coverage gate** | a classification candidate below 50% coverage is **parked at the validity gate before any statistic is computed**, not screened and rejected. 12 candidates were parked |
| **minimum group size** | a categorical level with fewer than 10 distinct players is pooled; a decile group needs at least 10 observations |
| **minimum rows for a rank correlation** | destination performance returns an undefined Spearman below 30 usable rows rather than a noisy number |
| **minimum rows per horizon** | market value requires at least 200 rows for a horizon to be measured at all |
| **minimum class members** | a classification contrast is evaluated only where both classes have at least 10 distinct players; otherwise that Cliff delta is undefined and the 2-of-3 rule is evaluated on what exists |
| **repeated players** | the split is **player-grouped** in every objective, so no player appears in both development and test. Within development, repeated observations are handled by the permutation design (below) and by resolving redundancy on each pair's **common rows** |
| **redundancy on partial overlap** | each correlated pair is resolved on the rows where **both** features are observed, not on full rows — because removing one of a near-identical pair is a representation decision and must be taken on the evidence that exists for both |

### C.7 The redundancy procedure

Relevance screening is univariate and therefore blind to duplication: two near-identical
constructions both pass and both would enter the dataset. The redundancy step asks a different
question — not *is this feature associated with the target* but *does this feature carry information
another retained feature does not*.

**Why 0.90.** At |r| ≥ 0.90 a pair shares at least 81% of its variance. **This is a near-duplication
threshold, not a decorrelation threshold.** A lower cut such as 0.80 would begin removing features
that are genuinely related but distinct — a metric and its own historical operator, for instance —
which would undo the representation the feature-engineering stage approved. *The procedure is
intended to remove duplicates, not to orthogonalise the feature space.*

**The five-step resolution rule.** Pairs are processed in descending |r| and each is resolved on the
pair's common rows by a fixed ordering:

1. the number of relevance criteria passed;
2. the correlation ratio, where the margin is **material** (η² difference ≥ 0.005);
3. coverage — the number of rows on which the feature is observed;
4. the correlation ratio, where the margin is immaterial;
5. lexicographic order, as a deterministic tie-break.

The ordering is deliberate: a variable that passes both criteria is preferred to one that passes one;
among equals, the one that explains more target variance; among those, the one observed on more rows.
Step 5 exists so that the procedure is **reproducible**, not so that names matter.

**An empirical observation worth reporting.** In destination performance the redundancy step removes
a nearly constant **72–91 features whatever the rule and threshold**. It is structural — a property of
the representation rather than of the screen — and it indicates that the approved representation is
largely free of near-duplicates at |r| ≥ 0.90.

### C.8 Permutation analysis (career classification)

The classification objective is the one that quantifies its own **rate of chance passage**, which is
the question "which candidates show measured association at a *stated and quantified* rate of chance
passage?"

**The null is a restricted player-block permutation**, not a row shuffle. Shuffling rows would break
the repeated-player structure and understate chance passage. Instead **each player's whole label
block is permuted among players with the same number of rows**, which preserves the class multiset,
the within-player label pattern and the cluster sizes. 50 permutations per dataset.

| relaxation | null, relevance | null, complete | observed, relevance | observed, complete | **gap** | **ratio** | estimated FDP |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0% | 6.0% | 5.4% | 49.6% | 42.3% | 36.8 pts | **7.81** | 7.8% |
| **15%** | **9.1%** | **8.2%** | **55.4%** | **47.6%** | **39.5 pts** | **5.84** | **9.8%** |
| 30% | 14.2% | 12.5% | 61.3% | 52.8% | 40.3 pts | 4.21 | 12.8% |
| 50% | 26.9% | 23.5% | 71.1% | 61.3% | 37.8 pts | 2.60 | 19.4% |

**What the gap column is and is not.** It is the arithmetic difference between two measured pass
rates. It is **not** a count or proportion of genuine predictive signal, and it must not be read as
"39.5% of candidates are real". A univariate filter cannot identify *which* individual features are
informative, and the permutation null describes the behaviour of the **rule**, not the status of any
feature. It is used for one narrow purpose — comparing configurations of the same rule on the same
data.

**One approximation is disclosed, and it is confined to the "complete" null columns.** Every
*observed* figure uses the approved five-step rule, which recomputes both features on each correlated
pair's common rows. The *null* figures in the "complete" columns apply the same walk order and the
same |r| ≥ 0.90 criterion but resolve retention ties on **full-row** statistics, because recomputing
common-row statistics inside 50 permutations x 16 datasets x 4 configurations is not affordable. The
two rules can differ only where a correlated pair has incomplete overlap — **10 of the 133 decisions**
at the adopted configuration; for the other 123 the common rows *are* the full rows and the rules
coincide by construction. **The relevance-stage null columns are exact.** No selected feature set
depends on the approximation.

### C.9 Why 15% and why 0.050 — the rationale, not just the number

#### Career classification

**The marginal return on relaxation turns after 15%.** The gap widens by **+2.7 points** from 0% to
15%, by a further **+0.8 points** from 15% to 30%, and then **narrows by 2.5 points** from 30% to 50%:
past the middle of the ladder the null pass rate grows faster than the observed one. The ratio falls
monotonically throughout, so **there is no configuration at which relaxation is free** — the 15% rung
is where the trade stops paying, not a point of no cost.

#### Market value

The decision was taken after the sensitivity analysis with the measurements in hand, and the record
describes it as a judgment about **where the burden of proof should sit** rather than a result the
measurements settle. Four arguments, each with a measurement behind it:

1. **The stricter settings remove professionally meaningful information at a rate the evidence does
   not justify.** At the published floor the raw professional catalogue retains **7.4%**, the
   `vs_prev` operator retains **0 of 35** constructions and the league-level block retains **1 of
   12**. *A screening rule that eliminates a whole construction class is making a
   feature-engineering decision under a selection label.* From 0.070 downward nothing approved is
   eliminated wholesale.
2. **The associations admitted at 0.050 are resolvable on this data** — between **3.2 standard
   errors** (single-season GK, n = 3,993) and **12.4** (multi-season DEF, n = 61,241) from zero. The
   common objections were tested: there is no pile-up at the boundary (the bands [0.050,0.070),
   [0.070,0.085) and [0.085,0.100) have the same internal shape, with 20–21% in their lowest fifth),
   and no dimensionality pressure (the tightest feature-to-observation ratio is 1:166).
3. **Selection precedes modelling and should not pre-empt it.** A marginal feature retained here can
   still be discarded by a regularised model or a tree ensemble, which weigh it jointly with
   everything else; a feature removed here cannot be recovered by any of them. **The asymmetry of
   those two errors is the core of the argument.**
4. **It still performs real reduction** — 48.5% of candidates are removed; 426 of 878 variables fail.

The threshold's effect on the categories is the basis of the decision and deserves to be seen:

| category | candidates | 0.100 | 0.085 | 0.070 | 0.050 |
|---|---:|---:|---:|---:|---:|
| raw professional | 462 | 34 (7.4%) | 54 (11.7%) | 90 (19.5%) | 155 (33.5%) |
| raw non-professional | 102 | 37 (36.3%) | 44 (43.1%) | 51 (50.0%) | 62 (60.8%) |
| single-season engineered | 116 | 45 (38.8%) | 49 (42.2%) | 55 (47.4%) | 63 (54.3%) |
| historical economic (A) | 20 | 19 (95.0%) | 19 (95.0%) | 19 (95.0%) | 19 (95.0%) |
| historical professional (B) | 146 | 63 (43.2%) | 80 (54.8%) | 94 (64.4%) | 123 (84.2%) |
| historical league-level (C) | 12 | 1 (8.3%) | 4 (33.3%) | 9 (75.0%) | 11 (91.7%) |
| historical playing-time (E) | 20 | 11 (55.0%) | 12 (60.0%) | 15 (75.0%) | 19 (95.0%) |

**The headline number conceals a split that matters.** At the published floor the *inherited* raw
professional catalogue retains 7.4% while the *designed* historical professional block retains 43.2%.
**The part of the representation this study contributed holds up substantially better than the part
it inherited, and the two should not be argued as one quantity.**

By historical operator the pattern is sharper still, and it is a structural finding about the
operators rather than about the threshold:

| operator | constructions | 0.100 | 0.085 | 0.070 | 0.050 |
|---|---:|---:|---:|---:|---:|
| `vs_prev` | 35 | **0 (0.0%)** | 2 (5.7%) | 5 (14.3%) | 13 (37.1%) |
| `vs_mean_prior` | 35 | 2 (5.7%) | 4 (11.4%) | 14 (40.0%) | 34 (97.1%) |
| `vs_peak` | 41 | 26 (63.4%) | 39 (95.1%) | 40 (97.6%) | 41 (100.0%) |
| `slope` | 35 | **35 (100.0%)** | 35 (100.0%) | 35 (100.0%) | 35 (100.0%) |

The honest cost side is stated too: the last step from 0.070 to 0.050 is the least favourable of the
three, adding 121 features of which **54.5% are raw professional metrics** inherited with the data
rather than motivated by this study.

### C.10 Alternatives considered and declined

Every entry was investigated and declined on evidence. This register is one of the more useful
artefacts for a paper, because it shows the method was chosen rather than defaulted to.

| rejected | in favour of | the measurement that decided it |
|---|---|---|
| **F-statistic / p-value screening** | three effect sizes, 2-of-3 | **71.3% of pure noise passes `F > 0.4`** — a ratio of 1.25 observed to null. It does not discriminate |
| Kruskal–Wallis ε² in place of η² | η² | rank correlation 0.9351, 92.1% agreement — but **61 selections (3.69%) move**, so adopting it would change the answer without a reason to prefer it |
| **mutual information** | the three effect sizes | rank correlation only **0.6808** — it ranks features differently. **Recorded as a limitation**: the features it would favour are never examined |
| Somers' D / Stuart τ-c for the ordinal class | Spearman ρ | D(Y\|X) rank correlation with \|ρ\| is 0.9707; the simpler, already-computed statistic loses nothing measurable |
| ω² in place of η² for numerics | η², with the bias recorded | the gap is approximately 2/n and so largest where n is smallest — median **0.0182** in `clsA_GK_single`, more than twice the adopted threshold. Substituting it would move 35 of 1,652 selections |
| **distance correlation** | the two measures | its **seed-to-seed spread** (median 0.0105, 90th percentile 0.0209, max 0.0337) is of the same order as the thresholds being evaluated. *A criterion whose value moves by a third of the threshold when the random seed changes is not a defensible screening rule* |
| **partial Spearman** (controlling age and current value) | plain Spearman | rank correlation with plain Spearman only **0.1889** and median *lower* by 0.0101 — it answers a different question (incremental association), and using it to exclude would remove features whose association is real but shared with age |
| a bootstrap-stability requirement | none | would have required refitting hundreds of times **with no stated decision rule attached to the result** |
| a 500-observation floor | keeping all 16 classification cells | five cells fall below it; excluding them would have deleted the goalkeeper evidence entirely. They are retained and declared under-powered |
| a feature budget or per-position quota | no budget anywhere | **a budget makes retention a function of the budget, not of the data.** Measured retention ranges 22–82 columns and that range is itself a finding |
| permutation floors and model-based importance as *inclusion* criteria | effect sizes | excluded by review instruction. The consequence is stated plainly: an earlier round judged the `vs_peak` operator weak against a permutation floor, and under the adopted effect-size framing it is the **strongest** operator in the historical block. *The two framings answer different questions, and the adopted one is stated rather than silently substituted* |

### C.11 The classical selection result

| objective | candidates | relevant | selected variables | encoded columns | retention |
|---|---:|---:|---:|---:|---:|
| classification A | 846 | 445 | **386** | 400 | 45.6% |
| classification B | 846 | 480 | **410** | 438 | 48.5% |
| market value | 878 | 517 | **452** | 470 | 51.5% |
| destination performance | 998 | 870 | **791** | 857 | 79.3% |
| **total** | **3,568** | **2,312** | **2,039** | **2,165** | **57.1%** |

Validation: classification **79 checks** on the frozen selection (plus 172 on the methodology
investigation), market value **SELECTION_VALIDATION.txt**, destination performance **127 checks** —
all passing.

The retention spread across objectives (45.6% to 79.3%) is **not** evidence that destination
performance has better features. It is a consequence of three things working together: that
objective's `any` rule over a 6–10 wide target vector, the dominance of same-metric persistence in
its targets, and a candidate pool in which most features are source-side versions of the very
quantities being predicted. Section G returns to this.
---

## D — Innovative feature generation — MALMAS

### D.1 The published method

#### D.1.1 Bibliographic reference and publication status

> Fengxian Dong, Zhi Zheng, Xiao Han, Wei Chen, Jingqing Ruan, Tong Xu, Yong Chen and Enhong Chen.
> **"Memory-Augmented LLM-based Multi-Agent System for Automated Feature Generation on Tabular
> Data."** *Proceedings of the 64th Annual Meeting of the Association for Computational Linguistics
> (Volume 1: Long Papers)*, ACL 2026. ACL Anthology ID **2026.acl-long.503**. Preprint
> **arXiv:2604.20261** (submitted 22 April 2026).
> Affiliations: University of Science and Technology of China; Zhejiang University of Technology;
> Meituan.

**Publication status — and a correction to this project's own earlier record.** When the method was
reviewed for this study (2026-12-19) the artefact available was an **anonymous ACL 2026 submission**
on OpenReview, forum ID `GQmJkf1fVl`, with a contact address at USTC, and the project's technical
review records it as such. **It has since been accepted and published** in the ACL 2026 proceedings
with the named authors above. The paper should cite the published version, not the anonymous
submission. This is recorded in section H.1 as correction C1.

#### D.1.2 The implementation that was read

| field | value |
|---|---|
| remote | `https://github.com/MINE-USTC/MALMAS.git` (the ACL Anthology entry also lists `github.com/fxdong24/MALMAS`) |
| commit inspected | **`241c40578e659a3cc9100ec733e750db45dfc2ed`** |
| commit date | 2026-04-23 |
| inspected on | 2026-12-19 |
| clone location | session scratchpad, **outside the project tree**, read-only, never executed from there |
| licence at repository root | **none** |

Twenty-one files were read in full and recorded with their SHA-256 digests in
`stage_03_advanced/reference/MALMAS_SOURCE_MANIFEST.md`, so every claim about upstream behaviour can
be checked against the exact bytes read. The repository holds 93 Python modules, 8 prompt templates,
21 bundled datasets and 13 commits.

**Two facts about the upstream artefact are recorded because they bear on reproducibility:**

1. **The repository carries no explicit licence** — no `LICENSE`, `COPYING` or `NOTICE` at the root,
   no licence statement in the README, no licence field in packaging metadata. The only licence in
   the tree is `baselines/LLMFE_demo/LICENSE` (MIT, Copyright (c) 2025 Nikhil Abhyankar), which
   belongs to a vendored third-party *baseline* and does not apply to MALMAS. The study's position,
   recorded once: the absence is not treated as a blocker, the use is strictly academic and
   non-commercial, the method is attributed to its authors wherever used, the paper and the exact
   commit are cited, every adaptation is documented, and **no part of the `baselines/` tree is
   carried**.
2. **`main_demo/ablations.py` is documented but absent.** The README lists it in the project
   structure and the bundled notebooks import
   `MALMAS_random_experiments_without_memory_async` from it. The file is not in the repository, so
   **the memory-ablation path described in the paper cannot be reproduced from the code as
   published.**

#### D.1.3 Theoretical motivation and architecture

The method addresses automated feature generation on tabular data. Its premise is that a single LLM
prompted to invent features explores a large, poorly structured space inefficiently, whereas
**partitioning the search among specialised agents and accumulating memory across rounds** makes the
search both broader and cumulative. The agents split the search along three declared axes —
transformation complexity, data scope, and data-type dependency — and a **Router Agent** coordinates
them. A **multi-level memory** carries credit assignment and strategy updates between rounds, so
later rounds are informed by what earlier rounds learned rather than restarting.

The six specialised agents, as named in the upstream prompt templates:

| agent | specialisation |
|---|---|
| `unaryfeature` | single-column transformations |
| `crosscompositional` | combinations across columns |
| `aggregationconstruct` | aggregation-based constructions |
| `temporalfeature` | time-structured constructions |
| `localtransform` | locally scoped transformations |
| `localpattern` | local pattern extraction |

with `router.txt` for coordination and `codegeneration.txt` for emitting executable code.

Each candidate is proposed **as executable code**, compiled, materialised, and scored by the
incremental gain it adds to a baseline model. Candidates that improve the baseline are accepted and
a bounded number per agent-round is **persisted into the shared baseline**, so later rounds build on
earlier ones. In the authors' own experiments the configuration is fixed at **R = 4 rounds** with the
**DeepSeek-V3 API** as the LLM backbone, and they report the best average rank (1.37) against both
classical baselines (DFS, AutoFeat, OpenFE) and other LLM-based methods (CAAFE, OCTree, LLMFE).

### D.2 The implementation in this research

#### D.2.1 Approach: fidelity rather than reimplementation

> *"The objective is methodological fidelity to MALMAS, not a framework inspired by it."*

The authors' implementation at the pinned commit is the technical foundation and **runs
unmodified**. The study supplies an **adapter** — six substituted functions across eight bindings
plus one wrapper — rather than a reimplementation, and keeps the upstream tree out of the project,
read-only and digest-verified. Everything not explicitly substituted runs exactly as the authors
wrote it. The `baselines/` tree, which vendors DFS, AutoFeat, OpenFE, CAAFE, OCTree and LLMFE under
separate upstream licences, is not carried: the design has exactly three methodologies and no
additional methodological baseline.

#### D.2.2 The frozen production configuration

Frozen before production and unchanged throughout all 32 cells:

| parameter | value | status |
|---|---|---|
| rounds | **3** | methodological (D.4.3) |
| agents | **6** | by design, not tuned |
| candidates per agent-round | **at most 10, no minimum** | methodological (D.4.4) |
| XGBoost trees | **200** | methodological (D.4.2) |
| cross-validation | **5 player-grouped folds** | methodological (D.4.1) |
| evaluation sample | **10,000 rows, `market_value/*/multi` only** | methodological (D.4.5) |
| model | **`claude-haiku-5-5`** | — |
| effort | **low** | methodological (D.4.6) |
| temperature | **not sent** on any call | — |
| max output tokens | 24,000 | — |
| persistence per agent-round | **4** (`long_memory_feature_num`) | — |
| parallel fits | 5 workers x 2 threads | technical, bit-identical |
| acceptance | **`gain > 0`**, no noise-based rejection | standing constraint |
| grid | 32 cells (4 objective-arms x 4 positions x 2 settings) | — |

Spend controls: **$0.40 per cell, $8.00 total, 120 calls per cell**, halt after 2 consecutive
failures. The measured peak was **$0.2556** against the $0.40 cap.

`gain` is the **mean across targets** for multi-target cells, computed per target on that target's
own valid rows and equal-weighted. Acceptance is `gain > 0` with **no noise-based rejection** — a
standing constraint that was revisited when thin margins came to light and deliberately upheld.

#### D.2.3 The evaluation baseline — Configuration B

This is the single most consequential implementation decision and it needs stating precisely.

A candidate's gain is measured against a **baseline model**, and the baseline's input set had to be
chosen. Two options were defined:

| | baseline input set |
|---|---|
| **Configuration A** | the whole input frame — every predictive input, including all historical slots |
| **Configuration B** (adopted) | **static columns plus slot 1 only** — the player constants and the cutoff season |

**Why B.** At depth 5 the Configuration B baseline is **20.4%–21.7% of Configuration A** in input
count. Measured on real cells, Configuration A costs **4.2x–6.1x more per model fit**; projected over
the grid, the same runs would have taken approximately **481 hours against 82.6**. The decision was
originally approved on an arithmetic argument about input counts and was later supported by direct
measurement of what the alternative would cost. It is the difference between a feasible and an
infeasible study.

The concrete effect on the candidate pool is large and is the reason the generated arm's pool looks
the way it does. For destination performance the shared layer offers up to 444 predictive inputs at
depth 5, of which the **evaluation baseline is 92**:

| unit | specification inputs | **Configuration B originals** |
|---|---:|---:|
| GK/single | 35 | **35** |
| GK/multi | 189 | **41** |
| DEF/single | 86 | **86** |
| DEF/multi | 444 | **92** |
| MID/single | 86 | **86** |
| MID/multi | 444 | **92** |
| FWD/single | 83 | **83** |
| FWD/multi | 429 | **89** |

#### D.2.4 Why the pool keeps latest-season originals rather than every historical slot

This follows directly from Configuration B, and it is the answer to a question a reader will
reasonably ask about the comparison in section G.

The candidate pool entering selection is **Configuration B originals plus the materialised
MALMAS-generated features**. The raw `_s2`–`_s5` slot columns are **not** candidates. The reason is
not convenience:

- They were **source material for generation** — the agents could read them and build from them — but
  they were **never part of MALMAS's own evaluation baseline**. Every generated feature's `gain` was
  measured against static columns plus slot 1, so admitting the raw historical slots to the pool
  afterwards would mean selecting over inputs against which nothing was ever evaluated.
- **The generated features already consume the history.** A temporal construction that reduces over
  the observed slots *is* the historical information, expressed as one column. Carrying both it and
  its five source slots would double-count the same information and inflate the pool with columns the
  generation mechanism had already summarised.
- The classical arm makes the opposite and equally defensible choice — it carries approved operators
  at every slot — which is precisely why the two pools are **not nested**. Section F.4 states what
  that permits and forbids in the comparison.

#### D.2.5 Information available to the agents, and information withheld

The agents received, per cell: the **task description** (including the historical objective, where
the slot axis is this study's structure and not upstream's), the **literal column names**, each
column's **meaning, category, denominator and availability flag**, and **distribution statistics**.
The payload was compressed by 37% — compact separators plus dropping a field that merely repeated its
own key — with *nothing informational dropped*; a further 8% was available by abbreviating key names
and was **rejected**, because it would trade the model's comprehension for 4% of a cost category that
is only 19% of the bill.

A deliberate and slightly counter-intuitive result: giving **every** agent the full distribution
block costs **14,282 input tokens against 16,497** for the previous five distribution-less agents —
**13% fewer input tokens for richer input**, because the compression paid for the enrichment.

**Withheld, to prevent leakage:**

| withheld | mechanism |
|---|---|
| **the test split** | never touched at any point; evaluation is development-only |
| **target-conditioned group means** | upstream's `enrich_field_info_for_local_pattern` injects a target-conditioned group mean (`target_bin_avg`) into the agent namespace — **target leakage by construction.** Satisfied structurally: the study builds its own `enrich_description` and upstream's enricher is **never called** |
| **prohibited columns** | the shared layer's class-2 and class-3 columns are readable-for-construction but not model inputs; six class-3 columns are withheld by name |
| **other generated features** | candidates read raw permitted inputs only, never other generated features — a standing constraint |
| **future-period columns** | the five-class information model asserts no prohibited column is reachable |

Three guards enforce this at runtime: an **input-boundary guard**, a **season-provenance guard** and
a **dependency guard**. Upstream has none of them.

#### D.2.6 Differences from the published method

The adaptations are registered individually. The **M-series** are methodological — they change what
the mechanism does — and the **T-series** are technical.

| # | this study | upstream | why |
|---|---|---|---|
| **M1** | NaN **preserved** and routed natively by XGBoost | `preprocess_X` fills every numeric NaN with **0** | 0 is a meaningful value for a per-90 metric and a structural season absence is not a zero; filling destroys both distinctions at once |
| **M2** | `StratifiedGroupKFold(5)` on `pid`, fixed once per cell | `KFold(5, shuffle=True)` — ungrouped, unstratified | the multi cells carry 1.62–3.33 rows per player; ungrouped folds leak a player across the split |
| **M3** | per-target gains on each target's own valid rows, equal-weight mean | a single `target_column` | 112 target evaluations over 32 cells; market value's `y_3` is valid on 53.9%–63.0% of rows |
| **M4** | pooled **relative** RMSE improvement, epsilon-guarded | `nrmse = RMSE / mean(y)` | the targets are log ratios centred near zero whose mean **changes sign between settings**; a mean is not a scale for them |
| **M5** | the generation JSON joined back onto the gain frame | upstream reads `row.get('logic')` from a frame that never carries it | without it **every** persisted description reads "No description available" |
| **M6** | `target_bin_avg` never enters the agent namespace | upstream injects a target-conditioned group mean | **target leakage by construction** |
| **M7** | input-boundary, season-provenance and dependency guards | none | the shared layer's classes 2 and 3 are readable-for-construction but not model inputs |
| **M8** | `min_slots_required` inferred from **semantics**, not reach | none | a feature that reads all five slots but reduces over the observed ones requires **one**; judging by reach would reject exactly the adaptive features the method wants |
| **M9** | the historical objective stated in the task description | none | the slot axis is this study's structure; no formula is supplied and nothing is discouraged |
| **M10** | **Configuration B** as the evaluation baseline | baseline = the whole input frame | feasibility (D.2.3) |
| **T1** | upstream out of tree, read-only, digest-verified | — | fidelity; no modified source is produced or redistributed |
| **T2** | Claude client with a full per-call record | upstream targets an OpenAI-compatible endpoint and records nothing | reproducibility |
| **T3** | allow-listed namespace (`pd`, `np`, `math` only); any other import is a **rejection**; out-of-process execution with a wall clock | upstream `exec`s model output **in the host process** and dynamically imports whatever the model asked for | safety |
| **T4** | hard, terminating call and spend budgets | upstream's retry loop is **unbounded** | cost control |
| **T5** | every prompt, response, candidate, gain, dependency and disposition written | upstream discards nearly all of it | evidence |

The LLM backbone also differs — **Claude Haiku 5.5** here against DeepSeek-V3 upstream — and the round
count is **3 against the authors' 4**, for the reasons in D.4.3.

### D.3 The pilot programme

Three paid pilots, each chosen to answer a question the others could not, all on `claude-haiku-5-5`,
`effort=low`, no temperature, 5 player-grouped folds:

| pilot | cell | rows | targets | rounds | calls | input tok | output tok | spend | wall |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **P1** | classification_A/MID/single | 553 | 1 | 4 | 78 | 892,226 | 229,648 | $0.2040 | 0.81 h |
| **P2** | destination_performance/GK/multi | 3,461 | 6 | 3 | 51 | 374,732 | 166,721 | $0.1208 | 0.71 h |
| **P3** | market_value/DEF/multi | 61,241 → 9,992 | 3 | 3 | 80 | 1,181,147 | 280,772 | $0.2585 | 0.89 h |

The three were deliberately spread across the cost drivers: P1 the smallest population with one
target and the most rounds, P2 mid-sized with six targets, P3 the largest, sampled, with three. They
generated 373, 135 and 150 candidates respectively.

**P1 required four attempts** before producing a complete round ledger; the earlier three are
retained unmodified. Their failures were all technical, and the paid work was recovered rather than
repurchased: P1's fourth attempt completed four rounds and then failed at parquet export on
cross-agent duplicate feature names, after which **81 of 81 persisted features were recovered
offline** from the run's own logs and definitions. **No API call was paid for twice.**

#### D.3.1 The cost structure that determined where the levers are

Output tokens are **81% of spend**; of those, *thinking* — the gap between billed output tokens and
returned text — is 38%–61% depending on the characters-per-token assumption. Two consequences shaped
every later decision.

First, **generation cost is driven by output**, so LLM effort is the generation-side lever.

Second, and far less obvious: **evaluation cost is substantially row-independent.** Fitting
`s = a + b·rows + c·targets` across five measured sample sizes gave

```
    s/candidate = 6.894 + 0.00085 * rows + 2.231 * targets      (residuals +/- 3.6 s)
```

At `market_value/DEF/multi`'s scale the row-independent part is **42% of per-candidate cost** — five
folds times the targets of model construction, encoding, baseline preparation and scoring, none of
which shrinks when the sample does. **This is why the candidate cap returns far more than sampling**
(−56% against −10% of grid evaluation cost), and the record calls it the single most useful
measurement in the whole configuration exercise.

### D.4 The configuration decisions, with their evidence

The record maintains a distinction that this document preserves: **a technical correction repairs a
defect so the mechanism does what it was already specified to do; a methodological decision changes
which features the method accepts.** Every methodological decision was approved before use, and **no
technical correction is offered as evidence for any methodological choice.**

#### D.4.1 Cross-validation folds — adopted 5, rejected 3

The decisive experiment replayed P1's 18 real feature definitions, scored 30 candidate columns and
compared **the sign of `gain`**, because `gain > 0` is the acceptance rule and the sign is the only
thing acceptance depends on.

| configuration | time | speed-up | decisions preserved | sign flips | gain correlation |
|---|---:|---:|---:|---:|---:|
| 500 trees / 5 folds (reference) | 1,262 s | — | — | — | — |
| 200 trees / 5 folds | 380 s | 3.32x | **25/30 (83%)** | 5 | **+0.776** |
| 100 trees / 5 folds | 224 s | 5.62x | 20/30 (67%) | 10 | +0.324 |
| 500 trees / **3 folds** | 455 s | 2.77x | 16/30 (53%) | 14 | **−0.744** |

**Three folds was rejected emphatically.** The gain correlation is *negative*: with 553 development
rows, dropping to three folds removes enough training data per fold that the gain signal does not
merely get noisier, **it inverts** relative to the five-fold reference. Preserving 53% of acceptance
decisions while anti-correlating with the reference makes it the worst available trade in the entire
configuration space.

#### D.4.2 XGBoost trees — adopted 200, rejected 500 and 100

From the same experiment: 200 trees preserves 83% of acceptance decisions at +0.776 gain correlation
for a 3.32x speed-up; 100 trees preserves only 67% at +0.324.

**This is recorded as a methodological decision, not an optimisation, and the distinction is
load-bearing.** At 200 trees, five of thirty candidates change acceptance status, and the flips are
not rounding — features move from `+0.00450` to `−0.00015`, `+0.00241` to `−0.00144`, `+0.00057` to
`−0.00243`. *The paper should state that the tree count was reduced for tractability and that this
changes which features are accepted, rather than presenting 200 as neutral.*

A related observation, recorded as a property of the acceptance rule and explicitly **not** as an
argument for changing it: two flipped candidates were accepted at 500 trees on a gain of `+0.00027`.
**Some acceptances rest on very thin margins.**

#### D.4.3 Rounds — adopted 3, rejected 4 and 2

**This decision began with a correction of the study's own reporting, which the record preserves.**
Mid-run it was reported that rounds 1–2 were persisting features about 0.95-correlated with the
baseline, and four rounds were argued against on that basis. That was wrong: the ledger's
`max_abs_corr_with_prior_baseline` compares each new feature against *all* baseline columns including
the raw inputs, so a simple transform scores about 0.95 against its own input by construction. **It
measures derivation, not redundancy.** The correct comparison is against previously persisted
*generated* features:

| round | persisted | median max abs corr vs earlier generated | > 0.95 | > 0.99 |
|---|---:|---:|---:|---:|
| r0 | 22 | — | — | — |
| r1 | 19 | 0.528 | 1/19 | 0/19 |
| r2 | 21 | 0.677 | 2/21 | 0/21 |
| r3 | 19 | 0.695 | 1/19 | 0/19 |

Cumulative features with no near-twin (abs corr ≤ 0.95): r0 18, r1 35, r2 **49**, r3 **60**.

**Two rounds was rejected** — 35 of 60 distinct features, 58% of the pool. **Three rounds yields 49 of
60, 82%.** Round 4 contributes a further 11 distinct features, diminishing but real and demonstrably
not duplicates.

So why was four rejected? On P1 alone, round 4's 24% share of evaluation cost against its 18% share
of yield makes four rounds defensible. **The decision turned on a finding P1 could not have produced
by itself: the economics invert with cell size.** The number of candidates a round produces does not
grow with the population — P1 generated 82 candidates in round 4 whether the cell had 553 rows or
22,000 — while the cost of evaluating them grows steeply. Round 4 therefore buys roughly the same 11
distinct features everywhere, at **3.1x the price on P2 and 6.0x on P3**.

**An honest limitation, recorded as such:** the better configuration is almost certainly *not a
single global number* — four rounds on small cells and three on large ones dominates either uniform
choice. A uniform three was adopted because it is simpler to describe and defensible everywhere; the
non-uniform alternative was not pursued. *This is a known concession, not an oversight.*

#### D.4.4 Candidates per agent-round — adopted "at most 10, no minimum"

The cap is the **largest cost lever in the configuration space**, for the row-independence reason
established in D.3.1. **But the evidence against a naive cap was strong, and the record keeps it.**

Reconstructing the order in which each agent *wrote* its features, from the assignment sequence in
its own saved code, of P1's 81 persisted features: 31 were within the agent's first 10, and **14 came
after position 10** — a truncating cap would have discarded them. (36 could not be located by name;
the extraction covers 191 of 373 assignments, so this is a **56% sample, not the whole run**.)

And the 14 were not stragglers: **their median gain is +0.01015 against +0.00606 for all 81
persisted.** `temporalfeature` wrote its three best at positions 13, 15 and 17 of 17. **Agents do not
write their strongest ideas first.**

The resolution was to **change the ordering problem rather than accept it**:

- *In the prompt:* "Produce **at most 10** features. There is no minimum. Choose the strongest ideas
  in your specialisation — do not add transformations to fill the allowance. If you have three good
  ideas, return three."
- *Enforcement:* if an agent returns more than 10, keep **its own first 10 in its own declared
  order** and record the overflow. **Never reorder by gain** — gain is unknown before evaluation, and
  reordering would require paying for the evaluation the cap exists to avoid.

The agent is *asked to select*, which is a different task from the one the measurement describes —
those agents were never told to prioritise. **Truncation is the backstop, not the mechanism**, and
"no minimum" is part of the decision, to stop agents padding with weak transformations.

Two residual risks are recorded: whether agents self-prioritise well when asked, and whether scarce
professional families survive. Simulating a 10-cap on P1 by measured gain — an upper bound, not an
expectation — retained **all nine families**, but the scarce ones remained thin (temporal 4,
efficiency 2, economic 1), so the prompt names under-represented families rather than relying on the
cap to protect them.

#### D.4.5 Evaluation sampling — adopted 10,000 rows, scoped to `market_value/*/multi`

Measured by setting the sampler's target and rebuilding the run, so the **real player-grouped
stratified sampler** produced each population:

| sampler target | realised rows | players (of 18,390) | s/candidate | saving |
|---:|---:|---:|---:|---:|
| 22,180 (then-approved) | 22,116 | 6,661 | 30.90 | — |
| **10,000** | **9,992** | **3,004** | **24.59** | **−20%** |
| 5,000 | 5,024 | 1,501 | 21.50 | −30% |

**Halving the sample does not halve the cost.** 5,000 was rejected: it buys ten more percentage
points while halving the players represented. Reliability supports 10,000 — median `abs(gain)/SE`
projects to 3.28 at 10,000 against 4.89 at 22,116.

**The scope restriction is the part most likely to be misread and is stated explicitly: sampling
applies only to `market_value/*/multi`** — 4 of 32 cells. The most expensive cells in the study,
`destination_performance/*/multi` at up to 21,763 rows x **ten** targets, are **not** sampled and were
evaluated on their complete development populations.

Five constraints hold unchanged under sampling: whole players are drawn within strata; the population
is built **once per cell** and used unchanged for every candidate in it; population-dependent
statistics remain on the complete permitted fold-training reference population; **test rows are never
touched**; and **nothing here reaches feature materialisation** — the exported matrices carry every
row of the complete development population, not the sample.

Sampling is classed as a **methodological decision** because it changes the population on which gains
are measured and hence which features are accepted.

#### D.4.6 LLM effort — adopted low

Supported as a cost lever on the D.3.1 evidence. Measured override cost at `effort=medium` on a
comparable cell was $0.1619.

**One claim was explicitly withheld**, and the distinction matters: `effort=low` must **not** be
credited with fixing response truncation. The root-cause fix for truncation was removing the
per-field mandate from the agent prompts — a separate change, verified separately. *Had the two been
conflated, a later truncation regression would have been misattributed to effort.*

### D.5 Production results — all 32 cells

Re-derived for this document from the preserved run artefacts (`outputs/REGISTRY.csv` and each
cell's `candidates.csv`, `provenance.csv` and `manifest.json`) by
[`scripts/a02_malmas.py`](scripts/a02_malmas.py); full table in
[`tables/T02_malmas_production.csv`](tables/T02_malmas_production.csv).

| | |
|---|---|
| candidates generated and evaluated | **4,491** |
| accepted (`gain > 0`) | **1,953** (43.5%) |
| **materialised features** | **1,893** |
| distinct executable modules | 751 |
| API calls | 1,947 |
| total spend | **$4.8727** |
| mean cost per call | $0.0025 |

| objective | cells | candidates | accepted | acceptance | features | spend |
|---|---:|---:|---:|---:|---:|---:|
| classification_A | 8 | 1,128 | 442 | **39.2%** | 427 | $1.1903 |
| classification_B | 8 | 1,073 | 445 | **41.5%** | 432 | $1.2277 |
| market_value | 8 | 1,156 | 548 | **47.4%** | 530 | $1.2189 |
| destination_performance | 8 | 1,134 | 518 | **45.7%** | 504 | $1.2359 |

**Generation is strikingly uniform in cost and volume across objectives** — 1,073 to 1,156 candidates
and $1.19 to $1.24 per objective — which is the direct consequence of the candidate cap and the fixed
agent and round counts. *What differs between objectives is not how much was generated but how much
survived.*

#### D.5.1 A correction: acceptance does not rise monotonically with target count

The project's methodology record, written while seven cells were still running, reports that
"acceptance rate rises sharply with target count — 39.2% at one target, 47.4% at three, 76.7% at
ten." **That claim rested on a single destination-performance cell, and the completed grid does not
support it.** The dp figure of 76.7% was `destination_performance/DEF/multi`, which turns out to be
**the maximum of the eight**:

| dp cell | targets | candidates | accepted | acceptance |
|---|---:|---:|---:|---:|
| DEF/multi | 10 | 159 | 122 | **0.767** |
| MID/multi | 10 | 156 | 106 | 0.679 |
| FWD/multi | 10 | 147 | 82 | 0.558 |
| GK/single | 6 | 126 | 66 | 0.524 |
| FWD/single | 10 | 135 | 52 | 0.385 |
| DEF/single | 10 | 134 | 37 | 0.276 |
| MID/single | 10 | 149 | 29 | 0.195 |
| GK/multi | 6 | 128 | 24 | **0.188** |

Within one objective and one target count the rate ranges from **0.188 to 0.767**, and it is not
ordered by target count: GK/single with **6** targets (0.524) exceeds MID/single with **10** (0.195).
At objective level the completed rates are **39.2% (1 target), 41.5% (1), 47.4% (3) and 45.7%
(6–10)** — destination performance sits *below* market value despite carrying two to three times as
many targets.

**The underlying mechanism is still real and still worth reporting:** because `gain` is the mean
across targets, a candidate helping any subset of ten targets can clear `gain > 0` while a
single-target candidate must help that one target. What the completed grid shows is that this
mechanism is **dominated by cell-level factors** — population size, history depth and how much of the
target is already explained by same-metric persistence — rather than producing a clean monotone
relationship. The correction is registered as **C2** in section H.1.

What *does* survive unchanged is the warning attached to it: **feature counts are not comparable
across objectives without noting the acceptance rule.** The richest cell in the study,
`destination_performance/DEF/multi`, produced **119** features against **9** for
`classification_A/GK/single` — a 13-fold range.

#### D.5.2 Feature types and examples

The generated features span nine professional families. Characteristic constructions include
band-style discretisations of continuous quantities (`age_band_at_cutoff`,
`shot_stopping_over_expectation_band`, `playing_time_reliability_band`), cross-column composites
(`position_by_destination_tier`), stability and concentration measures
(`injury_concentration_ratio`, `passes_volume_discontinuity_flag`) and transformed rates
(`log1p_short_pass_failure`). Section G.5 reports which families the two selectors retain.

Two observations about the generated vocabulary that matter for interpretation:

- **Band constructions are prominent**, and they are categorical. This is why the hybrid arm had to
  apply the approved categorical procedure to 27 non-numeric candidates in destination performance
  where the classical pool held only two (section F.3).
- **Provenance is not always reliable.** One generated feature, `log1p_short_pass_failure`, records
  `source_columns: age` in its MALMAS provenance while its own definition computes it from "Accurate
  short / medium passes, %". The taxonomy in section G therefore resolves categories from feature
  *definitions* in preference to recorded provenance.

#### D.5.3 Duplicate generation and the verified equivalence-removal procedure

Generated features are **not** guaranteed distinct — different agents, and the same agent in different
rounds, can arrive at the same construction.

**The test is affine equivalence, not correlation**, and the distinction was learned by getting it
wrong first. Correlation narrows the search: candidates are grouped into connected components at
**|r| > 0.999**. Within a component a feature is removed only when it is an **exact rescaling** of a
feature that is kept — the residual of `a ~ alpha*b + beta` below **1e-6** of `a`'s standard
deviation. Across the 263 removals in the 24 classification and market-value units the **largest
residual is 8.6e-07**, so every removal is a genuine numerical equivalent.

**High correlation alone is never sufficient.** An earlier pass kept one feature per |r| > 0.999
component, which discarded **22 professionally distinct features** — within-tier z-scores, "completed
passes" volumes, tier-relative rates — that merely correlated with a raw metric. Those are retained:
`interceptions_z_within_tier` answers *"is this player above their tier's norm?"*, which is not the
question `Interceptions per 90` answers, and it carries 1.7% independent residual variance. Keeper
preference within an equivalence class is an **original** over a generated feature, then the lowest
missingness, then the name.

Of the 263 removals in those 24 units, **134 are bit-identical** and 129 are exact rescalings. The
eight original-versus-generated removals there are all at r = 1.0000: six volume-gated percentages
(`through_pass_accuracy_gated` equals `Accurate through passes, %` where defined, but is 75.0%
missing against 6.6% — strictly dominated), `height_plausible_cm` against `height`, and
`back_pass_error_share`, which is 100 minus `Accurate back passes, %`.

Measured across all 32 cells:

| | count |
|---|---:|
| original predictors entering | 2,368 |
| generated features entering | 1,893 |
| combined before removal | 4,261 |
| **removed as duplicates** | **404** |
| → original vs original (`d_oo`) | **0** |
| → generated vs generated (`d_gg`) | **395** |
| → original vs generated (`d_og`) | **9** |
| **final candidate pool** | **3,857** |

**Three findings here deserve to reach the paper.**

1. **`d_oo` is exactly 0.** The approved original predictors contain *no* near-duplicate pairs at
   |r| > 0.999 anywhere in the 32 units — an independent confirmation that the classical construction
   and its own redundancy discipline did their job.
2. **97.8% of all duplication (395 of 404) is generated-against-generated.** MALMAS's agents
   rediscover each other's constructions far more often than they rediscover the human ones. This is
   the clearest available measure of redundancy *within* multi-agent generation, and it is a direct
   consequence of partitioning a search space among six agents who cannot see each other's output
   within a round.
3. **Only 9 generated features duplicated an original.** The generated vocabulary is, numerically
   speaking, almost entirely *new* relative to the approved predictors — whatever its value.

#### D.5.4 Computational cost and runtime

| | |
|---|---|
| total API spend | **$4.8727** across 1,947 calls |
| mean per cell | about $0.15 |
| token split | approximately 83% input / 17% output by volume; **81% of *spend* is output** |
| budget headroom | peak cell $0.2556 against a $0.40 cap; $8.00 total cap |

Against the originally configured starting point (500 trees, 4 rounds, uncapped candidates, no
sampling), the adopted configuration is roughly **4x cheaper in evaluation runtime**. The components
were measured separately as **2.18x** from the tree reduction (methodological) and **2.49x** from
parallelism (technical, bit-identical). **Their product, 5.43x, was the originally projected combined
figure and it did not hold**: re-measurement gave about **4.2x**, because the two levers overlap —
fewer trees shortens exactly the fits that parallelism was already overlapping. *This is recorded
rather than smoothed over, because multiplying independently measured speed-ups is a mistake the
paper should not repeat.*

**The quality price is explicit and quantified: 17% of acceptance decisions change at 200 trees, and
18% of the distinct-feature pool is forgone by stopping at three rounds.**

### D.6 Limitations and observed failure modes

#### D.6.1 Estimates that proved wrong, recorded deliberately

> *"A methodology section that reports only the estimates that held would misrepresent how the
> configuration was chosen."*

- **Grid runtime was revised three times: 8.8 h → 30.6 h → 68.5 h.** The early figures assumed a
  *global* evaluation sample cap. Sampling is scoped to `market_value/*/multi`, so the ten-target
  destination-performance cells are unsampled. **The projection was not merely imprecise; its premise
  was wrong**, and the error was discovered only when the cells were actually run.
- **A cost-model refit on 24 completed cells was discarded as unusable.** It produced a *negative*
  coefficient on `rows x targets` and predicted 0.0 h for a cell already 90 minutes into execution.
- **A within-cell extrapolation was wrong by about 4x.** From the first 8 candidates of round 2 of
  `destination_performance/DEF/multi`, 1,161 s/candidate and 15+ further hours were projected; the
  round completed at about 310 s/candidate. **Early-round-fragment extrapolation is unreliable and
  should not appear in the paper as a method.**
- **One substantive claim was wrong and was corrected.** It was reported that zero candidates were
  affected by the population-leakage fix, from a coarse column that cannot see the `pct` flag or a
  callable. Source scanning showed **19 of 74 modules** use a newly-covered operation. The gap was
  real; the conclusion survived, but only after being re-established on sound evidence.

#### D.6.2 Technical defects found and repaired

Eleven defects were found and repaired before and during production. They are registered in full in
the methodology record; the ones with research consequence are:

| defect | consequence had it stood |
|---|---|
| population-dependent operations not fold-masked (46 columns leaking) | **leakage into gain estimates.** Corrected, then proven not to change pilot conclusions three ways: 19/74 modules use a newly-covered op, all 88 persisted features rebuild **bit-identical**, and under a real fold mask 0 refused / 0 leaked |
| agents given sanitised rather than literal column names | features built on non-existent columns return NaN for every row and are rejected |
| provenance covered only features logging a `persisted` event — **1,005 of 1,389** | **384 materialised features would have shipped with no meaning, formula or gain.** Provenance is now derived from each matrix's own columns |
| rejections raised and printed upstream but never logged | a grep of all production runs for `input_boundary_violation` returned 0 files **while rejections were in fact occurring** |
| four sandbox escapes | candidate code could reach outside its boundary |
| `top_k=5` was dead code; the real persistence limit is `long_memory_feature_num=4` | the documentation would have misstated the persistence rule |
| join key resolved from a frame never containing `obs_id`, plus an unconditional "pid always travels" line | turned *no key found* into *the key is pid*; one cell was refused its completion marker |

Verification before production: **20 offline test scripts, 536 assertions, 0 failed.** Checkpoint
integrity was additionally tested against seven deliberate corruption scenarios on copies of a real
completed cell, including a same-size rewrite (caught by digest) and a torn spend line. The build
validation recorded **145 assertions, 0 failed** and **25 defects found and fixed, 12 of which would
have corrupted or killed a paid run rather than failing cleanly**; fourteen were invisible to the
mocked battery and nine of those appeared only against a live model.

#### D.6.3 Standing limitations

1. **Acceptance margins can be very thin.** Some candidates are accepted on a gain of `+0.00027`. No
   noise-based rejection is applied, by standing constraint, so this is a known characteristic of the
   pool rather than a defect.
2. **The round count is a known concession** (D.4.3): a non-uniform schedule would dominate.
3. **The tree reduction changes which features are accepted** (D.4.2) — 17% of decisions.
4. **Sampling changes the evaluation population for 4 of 32 cells** (D.4.5).
5. **Generated features are population-dependent.** They were defined and evaluated on the
   development population of their own cell; a feature whose definition involves a
   population-relative quantity is specific to it.
6. **The memory ablation cannot be reproduced** from the published code (D.1.2).
7. **MALMAS provenance is not always self-consistent** (D.5.2), which is why the taxonomy prefers
   definitions.

#### D.6.4 Reproducibility

Each cell is a fresh process writing a self-contained run directory: configuration, effective
request shape, per-round checkpoints, append-only `api_calls.jsonl`, **every candidate whether
accepted or not**, the executable module for each feature, and `COMPLETE.json` carrying a
per-artefact SHA-256. Completion is **digest-verified**: a cell is marked complete only after
presence, manifest status, a line-by-line spend-log parse, provenance-versus-matrix agreement and
join-key uniqueness all pass. Resume is per-cell, so an interrupted grid repeats no completed work
and no paid call. **All pilot artefacts are retained unmodified, including the failed attempts.**

API credentials were handled under a standing constraint: a dedicated key supplied only through a
named environment variable, never requested in conversation, never hardcoded, never written to
configuration, logs, manifests or artefacts, and never exposed to generated feature code or its
execution environment.
---

## E — Innovative feature selection — LLM SELECT

### E.1 The published method

> Daniel P. Jeong, Zachary C. Lipton and Pradeep Ravikumar. **"LLM-Select: Feature Selection with
> Large Language Models."** *Transactions on Machine Learning Research* (TMLR), 2025.
> arXiv:**2407.02694** (v1 2 July 2024; v2 17 April 2025). Reference implementation:
> `github.com/taekb/llm-select`.

**Publication status: published**, in a peer-reviewed venue (TMLR 2025), with named authors. Unlike
MALMAS, no correction is needed here — the project's record of this citation is accurate.

The paper's core claim is that an LLM can identify predictive features **from feature names and a
task description alone**, without access to the downstream training data, and that at sufficient
model scale this is often competitive with data-driven methods such as the LASSO. The authors also
report that the scores correlate increasingly well with conventional feature-importance measures,
such as Shapley values, as model size grows.

#### E.1.1 The three components, and which were used

| component | mechanism | used here |
|---|---|---|
| **LLM-Score** | one call per feature; returns `{reasoning, score}` with the score in [0, 1], **parsed from text rather than from logprobs**. Repetitions combined by `nanmean` | **yes, 5 repetitions** |
| **LLM-Rank** | one call per unit; returns a complete ordering of every candidate, instructed to exclude none. Repetitions combined by Borda count **within the method only** | **yes, 5 repetitions** |
| **LLM-Seq** | sequential selection in a dialogue, training a model at each step and feeding the performance back to the selector | **not run** |

**Why LLM-Seq was excluded.** It is a **wrapper**: it consumes downstream model performance, which
would make the selector data-dependent and *destroy the comparison this study is built on* — the
innovative selector is required to be data-free so that the difference from the statistical selector
is a difference in *kind*, not merely in information. The exclusion is methodological, and the record
is explicit that **cost was not the reason**: on the approved pools LLM-Seq would have run at full
depth in about 6.8 hours for roughly $0.81 with prompt caching. It was excluded on the methodological
ground alone, which is worth stating because an exclusion that happens to be cheap invites the
suspicion that it was made for economy.

**No cross-method aggregation, no stopping rule, no fixed k.** Score and Rank are reported side by
side and the selection threshold is decided after the results are reviewed — which is where the
original paper leaves it too.

### E.2 The candidate pool

**The pool is identical to the hybrid arm's**, by construction: Configuration B originals plus the
materialised MALMAS-generated features, read from the same `candidates.parquet` per unit. Section F.2
verifies this rather than asserting it.

| | 24 units (cA, cB, mv) | 8 units (dp) | **total** |
|---|---:|---:|---:|
| original (Configuration B) | 1,764 | 604 | **2,368** |
| MALMAS-generated | 1,126 | 289 | **1,489** |
| **candidates** | **2,890** | **967** | **3,857** |

(The generated column is after duplicate removal; see D.5.3, where the full 1,893 materialised
features and the 404 removals are accounted for.)

The raw `_s2`–`_s5` slot columns are **not** candidates, for the Configuration B reason given in
D.2.4: *the selection pool and the baseline every gain was measured against are the same object by
construction.*

Each unit's delivered data is four files: `candidates.parquet` (identity keys plus fully materialised
values), `targets.parquet` (**a separate file**, so a target cannot be reached from the candidate
matrix), `descriptions.csv` (the description given to the model, with its source) and
`duplicates_removed.csv` (every removal with its affine residual and its r).

**All 32 units verified**: row counts match the registry, identity columns align between candidates
and targets, no target column appears among the candidates, keys are unique, no feature is constant
or all-null, and descriptions cover every candidate with none null. Value fill rate is 97.5%–99.8%. A
smoke test trains a model on a classification unit and a regression unit, so the matrices are known
to be **trainable, not merely well-formed**. The original MALMAS artefacts are untouched: 26 of 26
completed run directories pass the SHA-256 digest recheck after all of this work.

### E.3 What the model was given, and what was withheld

#### E.3.1 The descriptions

The original passes **bare feature names**, which are self-describing in its benchmarks
(`age`, `sex`, `cholesterol`). This study's names are not: they are vendor labels such as
`PAdj Interceptions` and agent-generated identifiers such as `two_way_duel_ratio_s1`. **Features are
therefore described, not merely named** — adaptation A1.

Descriptions come from **authored sources, none invented for this run**:

| source | coverage |
|---|---|
| the metric dictionary built from `METRIC_UNIVERSE_INVENTORY.md` | 81 approved professional metrics |
| the shared raw input specification | 21 contextual columns |
| each generated feature's own `interpretation` and `formula` from its run provenance | the MALMAS features |

Alongside the descriptions each prompt carries the **task and population constants**: what is being
predicted, for which position, over which history setting.

#### E.3.2 What was withheld, and why

**Target statistics, MALMAS gains and downstream performance information were all withheld.** The
reason is the integrity of the comparison: the whole point of the innovative selector is that it
judges a feature from its *professional meaning*, not from its measured association. Supplying any of
the following would have collapsed the distinction between the two selectors:

| withheld | if supplied, the consequence |
|---|---|
| **target values and any statistic of them** | the selector becomes a filter method with an LLM front-end |
| **MALMAS `gain`** | the selector inherits the acceptance decision MALMAS already made, so the arm would measure MALMAS twice |
| **downstream model performance** | the selector becomes a wrapper — the reason LLM-Seq was excluded |
| **any correlation with the outcome** | same as the first row |

**Two independent guards, both of which must pass before a prompt can leave the process:**

1. **Structural.** A prompt is assembled only from the task/population constants plus `feature` and
   `description`. `assert_descriptions_data_free` refuses to proceed if the description table carries
   any column named for an evaluation quantity (`gain`, `auc`, `rmse`, `score`, a target name).
   `build_descriptions.py` **never reads `gain` at all.**
2. **Textual.** `assert_data_free` scans each assembled prompt for target-conditioned patterns —
   target column names, a gain value, a model metric, a correlation with the outcome.

The textual guard is **deliberately narrow, and the record explains why**: a first version matched the
bare word "accuracy" and rejected **22 of 124 legitimate descriptions**, because *passing accuracy is
what the feature measures*. A guard tuned to catch every occurrence of an evaluation word would have
made the professional vocabulary unusable. This is a good illustration of a general problem in
leakage guards for domain data: the leakage vocabulary and the domain vocabulary overlap.

**No observation, target value, gain or correlation reaches any prompt.**

### E.4 Execution

#### E.4.1 Configuration

| | |
|---|---|
| model | **Claude Haiku 5.5** (`claude-haiku-5-5`), no silent fallback |
| LLM-Score | **5 repetitions**, one call per feature per repetition |
| LLM-Rank | **5 repetitions**, one call per unit per repetition |
| LLM-Seq | not run |
| temperature | **not sent** |
| max output tokens | 8,000 for rankings |
| calls | **14,570** for the 24 units (2,890 x 5 + 24 x 5), plus the dp units |

**Adaptations, documented:**

| | adaptation | why |
|---|---|---|
| **A1** | features are **described**, not merely named | the original's names are self-describing; ours are vendor labels and agent identifiers |
| **A2** | the ranking is returned as **indices** into the numbered list, not names | exact lookup instead of fuzzy string matching, and roughly **half the output tokens**; the largest ordering is 167 items |
| **A3** | **no `temperature` is sent** | Claude Haiku 5.5 **rejects any temperature with a 400**, so *the paper's temperature-0 greedy decoding cannot be reproduced*. Whether the five repetitions then differ at all was **measured** rather than assumed |

A3 is a genuine fidelity gap rather than a design choice, and the study treated it as one: the
consequence was measured instead of being argued about.

#### E.4.2 Offline validation before any paid call

The whole pipeline was executed against a mock responder: **14,570 calls, 0 parse failures, every
ranking a complete permutation**, aggregation producing 2,890 rows over 24 units with the variance and
rank-correlation paths exercised, and the pilot gate and pilot-to-full transition both run end to
end.

**Three defects were found this way, none of which would have been visible otherwise:** the
over-broad data-free guard; offline results occupying the filenames a real run writes, which would
have made the full run **skip every unit as already done**; and a mock seeded so that every
repetition returned an identical score, **hiding the aggregation's variance path entirely.**

#### E.4.3 The live pilot: a failure, and the repair procedure it produced

**51 calls, $0.010124, 42 seconds.** LLM-Score passed every check on both units. **LLM-Rank failed on
the largest unit**: `market_value/MID/multi` returned **165 of 167** candidates, omitting
`Third assists per 90_s1` (index 67) and `chance_entry_accuracy_observed_mean` (index 107).

**Diagnosis — not truncation.** The response ended with plausible least-useful features, used about
1,400 of 8,000 permitted output tokens, and the omitted features' neighbours in the input list landed
at ranks 21, 28, 49 and 107 — no positional pattern. **The model simply dropped two indices while
enumerating 167 of them.**

**The retry was the real defect.** It re-sent a byte-identical prompt, so the second attempt was the
same coin tossed again, and it also came back short. *A retry that carries no information about the
failure cannot be expected to correct it.*

**The correction — three stages, and never an append:**

| stage | what it does |
|---|---|
| 1. ranking | the ordering prompt as before |
| 2. **informed retry** | the same task, but stating that the previous attempt was rejected, **naming the omitted indices**, and requiring they be placed "where they genuinely belong on merit, not grouped together and not pushed to the end" |
| 3. **constrained repair** | the model is shown the ranking it produced and asked, for each omitted feature with its description, **which position it should occupy**; the feature is inserted there |

The repair asks for a judgement of the same kind the model made for every other feature. **Nothing is
appended to the bottom and nothing is treated as less important by default.** A feature the model
declines to place is **reported as unplaced, never inserted silently.**

**Acceptance is a permutation test**: `sorted(order) == [1..n]`. A ranking that fails it is recorded
as incomplete and the gate fails on it. The aggregator independently **refuses to award Borda points
from an incomplete ranking**, since the omitted features would otherwise be penalised for an
enumeration slip rather than on merit. The parser now also reports duplicate and out-of-range indices
instead of silently absorbing them.

This was validated offline with a mock that **reproduces the live failure deliberately** — dropping
two indices at stage 1 and one at stage 2 — so a single offline run exercises all three stages and
the permutation test.

#### E.4.4 Why five repetitions are justified

Adaptation A3 removes the original's deterministic decoding, so the first question is whether
repetition does anything at all. Measured on the live pilot: mean within-feature standard deviation
across repetitions **0.0229** and **0.0192** on the two units, with 6 of 12 and 5 of 12 features
returning an *identical* score both times.

**So decoding is not deterministic, but the variation is modest.** Averaging five samples is worth
doing, is what the original prescribes, and is *neither merely averaging noise nor a no-op* — a
conclusion reached by measurement rather than by assumption.

Across the full production run, over all 32 units:

| | mean | min | max |
|---|---:|---:|---:|
| within-feature SD across the 5 Score repetitions | **0.0349** | 0.0304 | 0.0512 |
| Spearman(mean Score, aggregated Rank) | **0.6829** | 0.3871 | 0.8665 |

by objective:

| objective | units | mean SD | mean Spearman(Score, Rank) |
|---|---:|---:|---:|
| classification_A | 8 | 0.0331 | **0.6243** |
| classification_B | 8 | 0.0339 | 0.6848 |
| destination_performance | 8 | 0.0387 | 0.7041 |
| market_value | 8 | 0.0337 | **0.7185** |

Observed score range across the pool: **0.020 to 0.924.**

**Score is far more self-consistent than Rank.** Score agrees with itself across repetitions at
**0.946**; Rank agrees with itself at only **0.637** — barely higher than its agreement with Score
(0.676) — and its reliability *degrades with candidate count* (correlation −0.608 between unit size
and repetition agreement). This asymmetry determines how the two are combined.

#### E.4.5 How a shared vector is obtained for each multi-target objective

This is a structural difference from the statistical selectors worth stating plainly. **LLM SELECT
scores a feature once per *unit*, not once per target.** The prompt carries the unit's task
description — which for market value names the one-, two- and three-year horizons as one prediction
task, and for destination performance names the destination-season outcomes as one task — so the model
is asked about the feature's usefulness *for that task as a whole*.

**The shared vector is therefore intrinsic to the method rather than produced by an aggregation
rule.** The statistical selectors measure each target separately and then aggregate (`any` over the
target vector); the LLM selector never produces per-target quantities to aggregate. The two arms
arrive at one vector per unit by genuinely different routes, and no aggregation rule had to be chosen
for the innovative arm.

### E.5 The selection rule and the sensitivity analysis behind it

#### E.5.1 The rule

> **A candidate is retained in its unit if it satisfies either criterion:**
> **mean LLM-Score ≥ 0.35**, **or** it appears in the **top 15** of at least **4 of the 5** LLM-Rank
> repetitions.

Applied to the 24 classification and market-value units this retains **1,619 of 2,890 features
(56.0%)** — 914 original and 705 generated, with **7 admitted by Rank promotion alone.**

#### E.5.2 The sensitivity grid

Twenty configurations were evaluated — five Score thresholds crossed with four rank clauses — plus the
five Score-only baselines. **The rank clause can only add features; it never removes one.** That
asymmetry was established before the grid was run: used as a veto, Rank reproducibly rejects only
**9 of 765** features, because its own repetition-to-repetition agreement (0.637) is barely higher
than its agreement with Score (0.676), whereas Score agrees with itself at 0.946. *A criterion that
cannot reproduce its own verdicts must not be allowed to remove anything.*

| T | promotion | retained | % | orig | gen | +rank | min obs per feature |
|---:|---|---:|---:|---:|---:|---:|---:|
| 0.30 | score only | 1,937 | 67.0% | 1,087 | 850 | – | 3.5 |
| 0.30 | top-15 ≥4/5 | 1,942 | 67.2% | 1,087 | 855 | 5 | 3.5 |
| **0.35** | score only | 1,612 | 55.8% | 912 | 700 | – | 4.1 |
| **0.35** | **top-15 ≥4/5 — APPROVED** | **1,619** | **56.0%** | **914** | **705** | **7** | **3.9** |
| 0.40 | score only | 1,277 | 44.2% | 712 | 565 | – | 5.2 |
| 0.40 | **top-15 ≥4/5 — RECOMMENDED** | **1,292** | **44.7%** | 720 | 572 | 15 | 4.8 |
| 0.45 | top-15 ≥4/5 | 985 | 34.1% | 538 | 447 | 22 | 6.1 |
| 0.50 | top-15 ≥4/5 | 805 | 27.9% | 427 | 378 | 40 | 6.9 |

**The Score threshold does essentially all of the work.** Across the whole grid the rank clause moves
the total by between 2 and 56 features — at most 1.9% of the selection — while moving T by one step
moves it by 300 to 400. **The rank clause is also only active at the strict end**: it adds 2–11
features at T = 0.30 and 19–56 at T = 0.50, because at a permissive threshold almost everything Rank
likes is already above the line.

#### E.5.3 The recommendation, the approval, and the gap between them

**This is a case where the analysis and the decision differ, and both are preserved in the record.**

The analysis **recommended T = 0.40**, on five arguments:

1. **It is anchored in the data, not chosen for a target count.** The pool mean score is **0.389** and
   the median **0.374**, so T = 0.40 is "at or above the average usefulness the model assigned to this
   pool". The score distribution is unimodal and smooth with **no gap or elbow** (308 distinct values
   over 2,890 candidates), so *no threshold is suggested by its shape* and the pool mean is the most
   defensible available anchor.
2. **It is the last setting before the professional-content cliff**: on the step to 0.45, defender
   aerial play falls 42% → 8%, defender duels and defensive actions 53% → 33%, midfield passing
   50% → 35%, goalkeeping 48% → 35%.
3. **It keeps the market-value vectors recognisably about football** — 43% professional content
   against 33% at 0.45.
4. **It is still a real selection**, removing 55% of the pool, where 0.35 and 0.30 retain 56% and 67%
   — "closer to passing the pool through than selecting from it".
5. **It respects the sample-size floor** at 4.8 observations per feature in the tightest unit.

**T = 0.35 was approved** — one step more permissive. The approving judgement was that 0.40 still
sacrificed too much feature diversity, and the grid supports that reading: **0.35 raises passing
retention from 34% to 50%, progression from 61% to 87% and defensive actions from 31% to 46%, and
keeps the market-value vectors at 55% professional content rather than 43%.** The cost is the
sample-size floor — **a minimum of 3.9 observations per feature rather than 4.8, and 8 units rather
than 6 below 10 observations per feature** — which transfers downstream as a regularisation
requirement.

The record's own formulation is the right one for the paper: *"The analysis recommended 0.40; 0.35 was
approved; both are recorded."* Everything in the sensitivity analysis stands as the evidence base and
is unmodified.

#### E.5.4 Why top-15 and at least 4 of 5

- **`m ≥ 4` is a reproducibility gate, not a preference.** It is **the smallest majority a 3-2 bimodal
  split cannot pass**, and it is exactly what keeps eight attacking metrics out of
  `classification_A/DEF/single`. *Admitting attacking output for defenders at scores of 0.19 to 0.26
  would be visible in the write-up and indefensible.*
- **`K = 15` over `K = 10`** doubles the yield (15 against 7) while adding only coherent features:
  `age` for two development units, goalkeeper `height` and `Shots against per 90`, and two generated
  goalkeeper shot-quality features. Both settings exclude the bimodal artefact; 15 simply recovers
  more of the genuine Score blind spot.
- **The clause is cheap and bounded** — 15 features at the recommended setting, 1.2% of the selection.
  *It is worth including because of which features they are, not how many.*

#### E.5.5 What the rank clause is for

LLM-Score reads each feature **in isolation**, and under-rates two things:

1. **metrics whose value depends on the unit's target** — age matters enormously for a development
   classification and little for a one-season valuation change; and
2. **metrics that read as team outcomes but are position attributes** — goals conceded, for a
   goalkeeper.

LLM-Rank sees all candidates at once and corrects both, **which is the mechanism LLM-Select's authors
claim for it.** It is unreliable *as a ranking*, so it is used only where it is reliable: as a
near-unanimous **promotion** signal, never as a veto. This is a study-specific adaptation of how the
two components relate — the original reports them side by side without combining them.

### E.6 Cost and runtime

| component | calls | input tokens | output tokens | cost |
|---|---:|---:|---:|---:|
| LLM-Score x5 | 14,450 | 5,658,090 | 1,589,500 | **$1.36** |
| LLM-Rank x5 | 120 | 1,011,378 | 46,240 | **$0.12** |
| **total (24 units)** | **14,570** | **6,669,468** | **1,635,740** | **$1.48** |

Rates: Haiku 5.5 at $0.10 / $0.50 per MTok — the rates that reproduce the measured MALMAS spend to the
cent. The largest ranking prompt was `market_value/MID/multi` at 167 candidates, about 13,111 input
tokens, with expected output of about 534 tokens against a `max_tokens` of 8,000.

**Runtime** was projected rather than measured at the time of the record: roughly **1.5 hours
expected** (14,450 score calls at about 2.2 s at 8 concurrent workers, plus about 0.4 h for the 120
rankings with retries and repair), with a conservative bound of about 3.5 h. The pilot's headline
0.86 s/call is throughput over a deliberately rank-heavy mix and is not the right figure to
extrapolate; the re-run records per-method latency so the figure is reported rather than inferred.

Budget ceilings are hard and terminate the run: pilot $0.50 / 400 calls, full $6.00 / 20,000 calls.
Every result file is written per unit per repetition and the runner skips what already exists, so an
interrupted run resumes **without re-billing completed work**.

### E.7 Results

| objective | pool | selected | retention |
|---|---:|---:|---:|
| classification_A | 948 | **540** | 57.0% |
| classification_B | 933 | **588** | 63.0% |
| market_value | 1,009 | **491** | 48.7% |
| destination_performance | 967 | **627** | 64.8% |
| **total** | **3,857** | **2,246** | **58.2%** |

Per-unit results are in [`tables/T04_three_approaches.csv`](tables/T04_three_approaches.csv) and the
complete selected inventory in [`appendices/`](appendices/).

**A delivery difference that matters for the comparison** (and is easy to miss): LLM SELECT's
delivered matrices carry **2,246 feature columns for 2,246 selected variables**, with **24 categorical
variables left in their original unencoded form**. The arm was run as a *selection* exercise, not as
dataset preparation. The classical and hybrid arms one-hot encode after selection, so their column
counts exceed their variable counts. **Selected variables is the only counting unit comparable across
all three arms**, and section G uses it throughout.

### E.8 Limitations

1. **Temperature-0 decoding could not be reproduced** (A3). The consequence was measured — modest but
   non-zero repetition variance — rather than assumed away.
2. **LLM-Rank is unreliable as a ranking.** Repetition agreement 0.637, degrading with candidate
   count. It is used only as a bounded promotion signal, and the study says so.
3. **Rankings can be structurally incomplete.** The model dropped indices while enumerating 167 of
   them. A three-stage repair exists and is validated, but *the underlying behaviour is a property of
   the method at this scale*, not a one-off.
4. **The threshold is a judgement, anchored but not determined by the data.** The score distribution
   has no elbow; 0.40 was anchored on the pool mean and 0.35 was approved above it. Neither is
   optimal in any established sense.
5. **The sample-size floor is tight in small units** — a minimum of 3.9 observations per selected
   feature, with 8 units below 10 — which is a regularisation requirement downstream, not a resolved
   problem.
6. **The selector judges descriptions, not data.** A feature with a poor or misleading description is
   penalised for its description. This is inherent to a data-free selector and is the price of the
   comparison being clean; it also means the **quality of the description layer is part of the
   method**, which the original does not have to contend with because its names are self-describing.
7. **No predictive claim.** A high LLM score is the model's assessment of professional usefulness. It
   is not evidence of predictive contribution, and none has been measured.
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
---

## G — Comparative results and research findings

> **The constraint that governs this whole section.** Feature retention, statistical relevance and
> LLM-assessed usefulness are **not** evidence of predictive superiority. **No downstream model has
> been trained in this stage**, so nothing here ranks the three approaches by accuracy. What the
> section establishes is *how each method behaves* — what it keeps, what it discards, and where the
> methods disagree. Every claim below is of that kind.

### G.1 Counting units, and why only one is comparable across all three arms

Before any table: **the three arms do not deliver the same kind of object**, and comparing the wrong
quantity would produce a spurious result.

| arm | delivers | categorical handling |
|---|---|---|
| classical | selected variables **and** one-hot encoded model-ready columns | encoded after selection |
| hybrid | selected variables **and** one-hot encoded model-ready columns | encoded after selection |
| LLM SELECT | selected variables only | **24 categorical variables left unencoded** |

Verified by dtype across all 32 units: LLM SELECT's matrices carry **2,246 feature columns for 2,246
selected variables**, because the arm was run as a *selection* exercise rather than as dataset
preparation. The classical and hybrid arms' column counts exceed their variable counts.

> **Selected variables is therefore the only counting unit comparable across all three arms, and it
> is used for every cross-arm comparison in this section.** Encoded column counts are reported only
> within an arm.

### G.2 Candidate pools and final vectors — the headline table

| | classical | **innovative (LLM SELECT)** | **hybrid** |
|---|---|---|---|
| candidate pool | hand-engineered classical pool | Configuration B originals + MALMAS generated | **the same pool as LLM SELECT** |
| selection | statistical (per objective) | LLM-Score / LLM-Rank | **the same statistics as classical** |

| objective | classical cand → sel | retention | LLM SELECT pool → sel | retention | hybrid pool → sel | retention |
|---|---:|---:|---:|---:|---:|---:|
| classification_A | 846 → **386** | 45.6% | 948 → **540** | 57.0% | 948 → **444** | 46.8% |
| classification_B | 846 → **410** | 48.5% | 933 → **588** | 63.0% | 933 → **482** | 51.7% |
| market_value | 878 → **452** | 51.5% | 1,009 → **491** | 48.7% | 1,009 → **441** | 43.7% |
| destination_performance | 998 → **791** | 79.3% | 967 → **627** | 64.8% | 967 → **726** | 75.1% |
| **total** | **3,568 → 2,039** | **57.1%** | **3,857 → 2,246** | **58.2%** | **3,857 → 2,093** | **54.3%** |

Encoded columns, within-arm only: classical **2,165**, hybrid **2,294**, LLM SELECT **2,246**
(unencoded).

**Pool composition.** Originals **2,368** + generated **1,489** = **3,857** for the two innovative-pool
arms, after removing 404 verified duplicates from 4,261 combined (D.5.3). The classical pool of 3,568
is a different design, not a subset (F.4).

**First observation, and it is a negative one that matters.** The three arms land within a few
percentage points of each other on *overall* retention — 54.3%, 57.1%, 58.2%. **Aggregate retention
does not distinguish the methods.** Everything informative is in the composition, not the count.

### G.3 Retention by position and history setting

From [`tables/T05_retention_by_cell.csv`](tables/T05_retention_by_cell.csv):

| position | setting | pool | LLM SELECT | hybrid | classical cand → sel |
|---|---|---:|---:|---:|---:|
| GK | single | 248 | **65.3%** | 53.6% | 158 → 112 (70.9%) |
| GK | multi | 317 | **70.0%** | 60.6% | 292 → 188 (64.4%) |
| DEF | single | 505 | 49.9% | 40.8% | 400 → 201 (50.2%) |
| DEF | multi | 604 | 53.0% | 53.6% | 642 → 336 (52.3%) |
| MID | single | 474 | **62.4%** | 47.0% | 403 → 216 (53.6%) |
| MID | multi | 612 | 61.4% | 58.3% | 649 → 368 (56.7%) |
| FWD | single | 538 | 54.1% | 53.7% | 395 → 252 (63.8%) |
| FWD | multi | 559 | 58.5% | **66.0%** | 629 → 366 (58.2%) |

**Goalkeepers retain highest in every arm.** This is the position with the smallest populations
(110–330 rows for classification), and section F.8 establishes why that is a warning rather than a
result: under permuted labels **40.5% of goalkeeper candidates still pass the relevance screen,
against 6.6% for outfield**, with an observed-to-null ratio of **1.87 for goalkeepers against 17.41
for outfield**. *High goalkeeper retention is substantially a small-sample artefact and must be
reported as such.*

**Multi-season retains higher than single-season for both selectors on the shared pool** — 59.5%
against 56.7% for LLM SELECT, and 59.4% against 48.2% for the hybrid. The hybrid gap is much the larger
and has a mechanical component: the multi pools are bigger, so more features clear a fixed threshold
in absolute terms, while the redundancy rule removes proportionally fewer because the generated
historical constructions are less mutually correlated than slot-wise repetitions of one metric would
be.

### G.4 Professional, contextual and economic content

Both selectors acted on the **identical pool**, and the definition-based taxonomy (F.5) covers all
3,857 candidates, so this comparison is strictly like-for-like: **same features, same category
definitions, same counting unit.**
[`tables/T08_nature_origin_retention.csv`](tables/T08_nature_origin_retention.csv).

| nature | pool | LLM SELECT | hybrid |
|---|---:|---:|---:|
| contextual | 783 | **70.9%** | 61.2% |
| professional | 3,073 | **55.0%** | 52.5% |

**Both selectors retain contextual features more readily than professional ones** — the LLM by 15.9
percentage points, the statistics by 8.7. This is the study's most robust compositional finding
because it survives a change of selection method entirely, on a fixed pool.

Per objective ([`tables/T10_objective_nature_retention.csv`](tables/T10_objective_nature_retention.csv)):

| objective | contextual: LLM / hybrid | professional: LLM / hybrid |
|---|---:|---:|
| classification_A | 70.5% / 56.3% | 53.7% / 44.6% |
| classification_B | 72.0% / 66.1% | 60.8% / 48.0% |
| market_value | **82.5% / 63.1%** | **39.4% / 38.4%** |
| destination_performance | 57.2% / 58.8% | **66.8% / 79.1%** |

**Destination performance reverses the pattern under both selectors.** It is the only objective where
professional content is retained more than contextual, and it does so for the LLM (66.8% vs 57.2%)
and for the statistics (79.1% vs 58.8%) alike. The interpretation offered in F.7.1 holds: destination
performance predicts next-season *football performance*, for which a player's own professional metrics
are directly on-target, whereas career class and market value are partly determined by career stage,
league and club context.

**Market value is the mirror image**: professional content retained at under 40% by both selectors,
contextual at 63%–83%. For a valuation target this is professionally coherent rather than surprising
— and it is precisely the evidence that motivates a separate professional-level index (supplementary
document 4.1).

#### G.4.1 Retention within individual professional categories

[`tables/T09_category_retention.csv`](tables/T09_category_retention.csv). Sorted by the size of the
disagreement between the two selectors:

| nature | category | pool | LLM SELECT | hybrid | gap (pp) |
|---|---|---:|---:|---:|---:|
| contextual | **position and identity** | 24 | **0.0%** | 54.2% | **−54.2** |
| contextual | **playing time and availability** | 104 | **98.1%** | 51.0% | **+47.1** |
| contextual | **competition and club context** | 117 | **100.0%** | 64.1% | **+35.9** |
| contextual | **physical and anthropometric** | 64 | **10.9%** | 46.9% | **−36.0** |
| professional | **Discipline and fouls** | 95 | **18.9%** | 50.5% | **−31.6** |
| professional | **Dribbling** | 84 | 66.7% | 36.9% | **+29.8** |
| contextual | contextual (composite) | 122 | 82.0% | 56.6% | +25.4 |
| contextual | age and career stage | 45 | 97.8% | 75.6% | +22.2 |
| professional | Progression | 203 | 84.7% | 67.5% | +17.2 |
| contextual | transfer history | 104 | 52.9% | 68.3% | −15.4 |
| professional | Crossing | 284 | 23.2% | 37.7% | −14.5 |
| professional | professional (composite) | 339 | 62.2% | 49.3% | +12.9 |
| professional | Aerial play | 65 | 30.8% | 43.1% | −12.3 |
| professional | Defensive actions | 194 | 55.7% | 44.8% | +10.9 |
| professional | Goalkeeping | 133 | 64.7% | 57.1% | +7.6 |
| contextual | injury and availability | 113 | 38.1% | 45.1% | −7.0 |
| professional | Duels | 260 | 56.9% | 51.5% | +5.4 |
| contextual | market valuation | 90 | 96.7% | 92.2% | +4.5 |
| professional | Finishing and shot volume | 369 | 55.0% | 57.5% | −2.5 |
| professional | Passing volume, accuracy and range | 640 | 54.7% | 53.3% | +1.4 |
| professional | Chance creation | 363 | 60.9% | 60.3% | +0.6 |

**This table is the richest comparative result in the study, and the pattern in it is systematic
rather than noisy.**

**Where the LLM is far more permissive, the category is "obviously relevant to a career" on
professional reasoning:** playing time 98.1%, competition and club context **100.0% — every single
one of 117 candidates**, age and career stage 97.8%, market valuation 96.7%. These are exactly the
variables a human analyst would name first if asked what determines a player's trajectory. **The
statistics admit about half to two-thirds of them.**

**Where the LLM is far more restrictive, the category reads as a weak or indirect signal in
isolation:** position and identity **0.0% — it rejected all 24**, physical and anthropometric 10.9%,
discipline and fouls 18.9%, crossing 23.2%. The statistics retain roughly half of each.

**And where both agree closely, the category is a core professional metric family:** passing (+1.4),
chance creation (+0.6), finishing (−2.5), duels (+5.4). *The two methods converge on the heart of the
professional vocabulary and diverge on its periphery and on context.*

Two of these deserve separate comment because they were anticipated by the methodological record:

- **`position and identity` at 0.0%.** LLM-Score reads each feature in isolation and asks whether it
  is professionally useful; a position label is not *useful* so much as *structural*. The statistics
  measure association and find it, because position is strongly associated with almost every
  football outcome. **Neither verdict is wrong — they answer different questions**, which is the
  cleanest illustration in the study of what a data-free selector does and does not do.
- **`Crossing` at 23.2% LLM / 37.7% hybrid, with 155 of 284 rejected by both.** Crossing is the
  largest category both selectors largely reject. It is position-conditional — valuable for a
  full-back or winger, close to irrelevant for a centre-back or goalkeeper — and the units are
  position-specific, so most crossing candidates sit in units where they do not belong.

### G.5 Representation and contribution of MALMAS-generated features

| origin | pool | LLM SELECT | hybrid |
|---|---:|---:|---:|
| original (Configuration B) | 2,368 | 1,275 (**53.8%**) | 1,326 (**56.0%**) |
| MALMAS-generated | 1,489 | 971 (**65.2%**) | 767 (**51.5%**) |

**This is a clean and striking result: the two selectors disagree about machine-generated features in
opposite directions.**

- **LLM SELECT prefers the generated features** — 65.2% against 53.8% for the originals, a gap of
  **+11.4 points**.
- **The statistical selector prefers the originals** — 56.0% against 51.5%, a gap of **−4.5 points**.

Broken down by nature, the effect is concentrated in one cell
([`tables/T08_nature_origin_retention.csv`](tables/T08_nature_origin_retention.csv)):

| nature | origin | pool | LLM SELECT | hybrid | gap (pp) |
|---|---|---:|---:|---:|---:|
| contextual | **generated** | 263 | **85.9%** | 59.3% | **+26.6** |
| contextual | original | 520 | 63.3% | 62.1% | +1.2 |
| professional | **generated** | 1,225 | **60.8%** | 49.8% | **+11.0** |
| professional | original | 1,848 | 51.2% | **54.3%** | −3.1 |

**On original features the two selectors nearly agree** (+1.2 and −3.1 points). **On generated
features they diverge sharply** (+26.6 and +11.0). The whole origin effect is an effect on the
*generated* layer.

**A candid interpretation is required here, and it cuts against the generated arm.** LLM-Score judges
a feature from its **description**, and a MALMAS-generated feature's description is *its own authored
`interpretation` and `formula`* — written by an LLM, for an LLM, in explicit, purposeful language
("the share of a player's duels that are won in the defensive third"). An approved original predictor
arrives as a vendor label (`PAdj Interceptions`) with a dictionary gloss. **A selector that reads
descriptions may be rewarding description quality, not feature quality.** This is a limitation of the
innovative arm's selection stage that the comparison exposes, and it should be stated in the paper
rather than left for a reviewer to find. It is recorded as limitation 11 in H.3.3.

The complementary reading is also available and is not excluded by this evidence: MALMAS generated
its features *against a measured gain criterion*, so the generated layer is pre-filtered for
association in a way the original layer is not — which would explain the statistical selector
retaining them at a rate close to the originals despite their being far more numerous. **The two
readings cannot be separated without downstream evaluation.**

Within the hybrid arm the originals and generated features behave almost identically once nature is
held fixed, which is why the record's own summary is that *"the headline parity is not a composition
artefact."*

### G.6 Where the two selectors disagree — the cleanest comparison in the study

This comparison rests on a **verified identical pool** (F.2), identical counting unit (G.1) and two
genuinely independent decisions — LLM SELECT's scores and rankings were never read by the hybrid arm.
It is therefore the one place where a difference is attributable to the **selection method alone**.
[`tables/T06_selector_overlap.csv`](tables/T06_selector_overlap.csv).

| | count | share of pool |
|---|---:|---:|
| selected by **both** | **1,344** | 34.8% |
| selected by **LLM SELECT only** | **902** | 23.4% |
| selected by **hybrid only** | **749** | 19.4% |
| selected by **neither** | **862** | 22.4% |
| **pool** | **3,857** | 100% |

| | value |
|---|---:|
| **raw agreement** (both + neither) | **57.2%** |
| **Jaccard** (both / union of the two selections) | **0.449** |

> **Two methods applied to the identical candidate pool agree on barely more than half of all
> decisions, and the features they both choose are only about a third of the pool.**

Per objective:

| objective | pool | both | LLM only | hybrid only | neither | Jaccard | agreement |
|---|---:|---:|---:|---:|---:|---:|---:|
| classification_A | 948 | 278 | 262 | 166 | 242 | 0.394 | 54.9% |
| classification_B | 933 | 332 | 256 | 150 | 195 | 0.450 | 56.5% |
| market_value | 1,009 | 271 | 220 | 170 | 348 | 0.410 | **61.4%** |
| destination_performance | 967 | **463** | 164 | 263 | 77 | **0.520** | 55.8% |

The two objectives at the extremes are instructive. **Market value has the highest raw agreement
(61.4%) because both selectors reject a great deal** — 348 features chosen by neither, the largest
such block. **Destination performance has the highest Jaccard (0.520) because both selectors retain a
great deal** — only 77 features rejected by both. *Agreement and Jaccard move in opposite directions
here, which is why both are reported: a single agreement figure would misdescribe either objective.*

The categories the selectors disagree about most in absolute terms
([`tables/T11_disagreement_by_nature.csv`](tables/T11_disagreement_by_nature.csv)) are the largest
ones — passing (301 of 640 decisions disputed, 47.0%), finishing (179 of 369, 48.5%), professional
composites (152 of 339, 44.8%) — with **defensive actions the most contested relative to its size
(52.1%)** and `transfer history` close behind (51.9%).

### G.7 Single-season against multi-season

| | classical | LLM SELECT | hybrid |
|---|---:|---:|---:|
| single-season units, candidates → selected | 1,356 → **781** (57.6%) | 1,765 → **1,001** (56.7%) | 1,765 → **851** (48.2%) |
| multi-season units, candidates → selected | 2,212 → **1,258** (56.9%) | 2,092 → **1,245** (59.5%) | 2,092 → **1,242** (59.4%) |

**The classical arm's retention barely moves between the two representations** (57.6% against 56.9%),
and the innovative selector's moves only a little (56.7% to 59.5%). **The hybrid statistical selector
is the one that separates them sharply — 48.2% single against 59.4% multi, a gap of 11.2 points.**

The asymmetry is informative. The LLM judges each feature on its professional meaning, which does not
change when the unit has more history available, so its retention is close to representation-invariant.
The statistical selector measures association on the unit's own rows, and the multi-season units carry
both more candidates and more rows per candidate, so more features clear a fixed threshold. What
changes between representations is therefore mostly *what the statistics can detect*, not what the
domain reasoning considers relevant.

What is retained also changes, and the classical arm has the sharpest evidence for this because its
pool is explicitly organised by historical block (G.8).

The study's representation decision — one consistent vector across differently sized histories, with
adaptive reduction over observed slots rather than a fixed depth — means a multi-season unit does not
simply hold five copies of each single-season metric. In the innovative pool the point is stronger
still: **the generated features already consume the history** (D.2.4), so a multi-season generated
candidate is a single column that reduces over the observed slots.

### G.8 The classical arm's structural retention — a result the shared pool cannot show

Because the classical pool is organised by block, it supports a comparison the other two arms cannot:
**how differently the selector treats hand-engineered historical constructions across objectives.**
[`tables/T12_classical_block_retention.csv`](tables/T12_classical_block_retention.csv).

| objective | block | candidates | selected | retention |
|---|---|---:|---:|---:|
| **classification_A** | raw professional | 462 | 223 | 48.3% |
| | **professional development** | 156 | **24** | **15.4%** |
| | other current context | 86 | 41 | 47.7% |
| | engineered current | 78 | 58 | 74.4% |
| | economic development | 24 | 22 | 91.7% |
| | **other historical** | 24 | **2** | **8.3%** |
| | **economic information** | 16 | **16** | **100.0%** |
| **classification_B** | raw professional | 462 | 250 | 54.1% |
| | **professional development** | 156 | **11** | **7.1%** |
| | other current context | 86 | 44 | 51.2% |
| | engineered current | 78 | 63 | 80.8% |
| | economic development | 24 | 21 | 87.5% |
| | other historical | 24 | 5 | 20.8% |
| | **economic information** | 16 | **16** | **100.0%** |
| **market_value** | raw input | 564 | 217 | 38.5% |
| | **B professional development** | 146 | **123** | **84.2%** |
| | single-season engineered | 116 | 63 | 54.3% |
| | A economic development | 20 | 19 | 95.0% |
| | E playing-time development | 20 | 19 | 95.0% |
| | C league-level development | 12 | 11 | 91.7% |
| **destination_performance** | raw | 580 | 459 | 79.1% |
| | historical | 250 | 195 | 78.0% |
| | engineered | 168 | 137 | 81.5% |

**The strongest single finding available from the classical arm is a reversal.** The *same family* of
hand-engineered historical professional constructions — performance against peak, against previous
season, against prior mean, and slope — is retained at:

| objective | professional development retention |
|---|---:|
| classification_B | **7.1%** |
| classification_A | **15.4%** |
| destination performance | 78.0% |
| **market value** | **84.2%** |

> **Historical professional trajectories barely associate with career class, and strongly associate
> with market value.**

This is professionally coherent and is a genuinely publishable observation: a market valuation
responds to *form and direction of travel*, whereas the career-class label is defined substantially by
terminal achievement, which a trajectory measured before the cutoff does not anticipate. The
engineered-current block behaves oppositely — 74.4% and 80.8% for classification, 54.3% for market
value — so the two objectives are not simply "easy" and "hard": **they want different kinds of
feature.**

**Economic information is retained at 100% in both classification objectives** (16 of 16, twice), and
economic development at 87.5%–91.7%. Economic variables are the most reliably retained block anywhere
in the classical arm.

**Destination performance is uniformly permissive** — 78%–82% across all three blocks — which is a
property of its threshold and target structure (ten targets, `any` rule) rather than of its features;
see C.5 and the compounding-permissiveness argument.

### G.9 The strongest defensible findings

Ordered by how well the preserved evidence supports them.

1. **Two selection methods on an identical pool agree on 57.2% of decisions (Jaccard 0.449).**
   Verified identical pools, independent decisions, same counting unit. *The strongest and cleanest
   result in the study.* (G.6)
2. **Aggregate retention does not distinguish the three approaches** — 54.3%, 57.1%, 58.2%. Any
   comparison must be compositional. (G.2)
3. **Both selectors retain contextual features over professional ones** (70.9%/61.2% against
   55.0%/52.5%), and **destination performance is the sole objective that reverses it** under both.
   (G.4)
4. **Hand-engineered historical professional trajectories are retained at 7.1%–15.4% for career class
   and 84.2% for market value** — the same construction family, a twelve-fold difference. (G.8)
5. **The two selectors disagree about machine-generated features in opposite directions** — the LLM
   prefers them (+11.4 points), the statistics prefer the originals (−4.5) — and the effect is
   confined to the generated layer. (G.5)
6. **The disagreement is systematic, not random**: the LLM is permissive on career-context categories
   (playing time 98.1%, competition and club context 100%, age 97.8%) and restrictive on structural
   and peripheral ones (position and identity 0%, physical 10.9%, discipline 18.9%), while the two
   converge on the core professional families (passing, chance creation, finishing, duels all within
   6 points). (G.4.1)
7. **MALMAS's duplication is 97.8% internal** (395 of 404 removals generated-against-generated, 0
   original-against-original) — a direct measure of redundancy within multi-agent generation, and an
   independent confirmation that the classical construction carried no near-duplicates. (D.5.3)
8. **Neither the classical nor the hybrid pool contains the other in any of the 32 units**
   (Jaccard 0.428), so classical-versus-hybrid is a comparison of designs, not of a superset against
   a subset. (F.4)
9. **Goalkeeper retention is highest in every arm and is substantially a small-sample artefact** —
   40.5% of goalkeeper candidates pass the relevance screen under permuted labels, against 6.6% for
   outfield. (G.3, F.8)
10. **MALMAS acceptance does not rise monotonically with target count** — the completed grid gives a
    0.188–0.767 range within destination performance alone, correcting a claim made at 25 of 32
    cells. (D.5.1)

### G.10 What can be learned about each method's behaviour

**Classical feature engineering** produces a pool whose blocks the selector treats very differently
per objective (G.8). Its chief virtue in this comparison is *legibility*: because every candidate has
an authored block, group and formula, a retention result can be read as a professional statement. Its
chief cost is that the historical layer is large and, for two of four objectives, almost entirely
discarded.

**MALMAS** generates at a near-constant volume and cost per objective (1,073–1,156 candidates,
$1.19–$1.24) and differs between objectives only in how much survives. Its output is heavily weighted
toward band-style discretisations and composites, it duplicates itself far more than it duplicates
human work, and its acceptance rule — `gain > 0` with no noise rejection — admits features on margins
as thin as +0.00027. **Its features are retained by the statistical selector at a rate close to the
approved originals' (51.5% against 56.0%), which is a real and non-trivial outcome for a mechanism
that cost under five dollars.**

**LLM SELECT** is self-consistent (within-feature SD 0.035 across five repetitions; Score agrees with
itself at 0.946) but its ranking component is not (0.637, degrading with candidate count), which is
why Rank is used only as a bounded promotion signal. It judges professional plausibility from
descriptions, and the category pattern in G.4.1 shows it does so coherently: it keeps what a scout
would name and drops what reads as structural. **It also appears to reward well-written descriptions,
which the generated layer supplies and the vendor-labelled originals do not** (G.5).

**The hybrid arm** is the pivot that makes any of this attributable, and it is also the arm with the
best-evidenced validation — the only one able to re-run its complete approved procedure inside every
permutation rather than approximating it (F.6.2), and the one whose measurements reproduce the
classical arm's **bit-identically** on 1,668 and 5,520 shared rows (F.6.1).

### G.11 What this section does not establish

- **No predictive comparison.** No model has been trained; retention is not accuracy, and a feature
  rejected by both selectors is not thereby shown to be useless.
- **No claim that one pool is better.** The classical and innovative pools are not nested (F.4).
- **No claim that agreement would be higher or lower under a different threshold.** The LLM rule was
  approved at 0.35 against a recommendation of 0.40 (E.5.3); a stricter LLM rule would mechanically
  reduce `llm_only` and raise agreement. The 57.2% figure is specific to the approved configurations
  of both arms.
- **No resolution of the description-quality confound** in G.5.
- **Nothing about Test performance.** The innovative and hybrid arms are **Development-only**; 74,445
  Test rows of 372,761 carry no generated-feature value (section A.7 and H.3.4).
---

## H — Decisions, limitations and reproducibility

### H.1 Corrections made while writing this record

The brief requires that inconsistencies found during documentation be **verified against the
authoritative artefacts, documented, and corrected in the documentation** — not resolved by changing
the research outputs. Four were found. **No research output, selected vector, dataset or approved
configuration was modified.**

| # | what the earlier record said | what the authoritative evidence shows | action |
|---|---|---|---|
| **C1** | MALMAS is *"an anonymous ACL 2026 submission, OpenReview `GQmJkf1fVl`, with a contact address at USTC"* (`MALMAS_TECHNICAL_REVIEW.md` §7.1, written 2026-12-19) | The paper is **published**: Dong, Zheng, Han, Chen, Ruan, Xu, Chen and Chen, ACL 2026, Anthology **`2026.acl-long.503`**; preprint arXiv **2604.20261**. The ACL entry lists code at `github.com/fxdong24/MALMAS`, while the pinned manifest used `github.com/MINE-USTC/MALMAS` | **Corrected in D.1.1.** The original record was accurate on the date it was written and is left unmodified; the paper must cite the published version |
| **C2** | *"Acceptance rate rises sharply with target count — 39.2% at one target, 47.4% at three, 76.7% at ten"* (`METHODOLOGY_RECORD.md` §5, written at **25 of 32** cells complete) | The 76.7% was the one dp cell then finished (`DEF/multi`), which proves to be **the maximum of eight**. The completed eight span **0.188–0.767** and are **not ordered by target count** (GK/single, 6 targets, 0.524 > MID/single, 10 targets, 0.195). The dp objective rate is **45.7%, below market value's 47.4%** | **Corrected in D.5.1.** The underlying mechanism — gain is the mean across targets — remains a real property of the acceptance rule, but the monotone claim does not survive the full grid |
| **C3** | — (not previously stated) | A raw name intersection of the classical and hybrid pools **understates** the overlap in multi-season units, because the two arms name the cutoff season differently (bare name plus named constructions, against a `_s1` suffix). On raw names the shared count is 1,426; normalised it is **2,224**, and classification's apparent Jaccard rises from 0.001 to 0.351 | **Documented in F.4.1.** Both figures are preserved in `T07_pool_nesting.csv`. Any future pool comparison must normalise the slot marker first |
| **C4** | — (a reading hazard, not a record defect) | `reg/REG_*.csv` in the classification arm is the registry of **the final dataset's columns**; its `role == 'candidate'` rows are the **838 selected columns**, not the candidate pool. The candidate pool is in `decide/relevance.csv` (**1,692 rows**). Counting registry rows as candidates understates cA+cB candidates as 838 instead of 1,692 | **Documented here and guarded in `scripts/a04_nesting.py`.** Every table in this record draws classification dimensions from `decide/dims.csv` and `decide/relevance.csv` |

All quantitative tables in this document were regenerated from the authoritative artefacts by the
scripts in [`scripts/`](scripts/) rather than transcribed, and the classical totals reconcile
independently three ways: `dims.csv` + `SELECTION_SUMMARY.csv` give **3,568 → 2,039**; the block
decomposition in `T12` gives **3,568 → 2,039**; and the completion audit in `T01` gives the same.

### H.2 Consolidated register of material methodological decisions

Every decision below was approved before use. **Decisions marked ▲ change which features the method
accepts and must be reported as such in the paper rather than presented as neutral.**

#### Research design

| # | decision | justification | evidence |
|---|---|---|---|
| D1 | Three objectives, with **Classification A and B kept separate** | they differ in outcome window, not merely in labelling; merging would confound the window with the target | A.2–A.3 |
| D2 | **Position-specific units** (GK, DEF, MID, FWD) | the professional metric set is not common across positions; goalkeeping metrics are undefined for outfielders | A.5 |
| D3 | **Two history settings kept separate** | single and multi are disjoint row sets, not nested samples | A.6, B.6 |
| D4 | One **shared feature vector per unit** across its targets | the alternative is a per-target vector, which forecloses multi-task estimation and multiplies the selection burden | C.7, E.4.5 |
| D5 | **Three approaches compared**, with hybrid as the pivot | without the hybrid arm no difference is attributable to generation rather than selection | F.1 |
| D6 | **Development-only selection** in all arms | Test must not inform feature choice | F.6.4, G.11 |

#### Classical feature engineering

| # | decision | justification | evidence |
|---|---|---|---|
| D7 | **Seven measured exclusions** from the raw base | each rejected on a recorded measurement, not on judgement | B.1 |
| D8 | ▲ Four construction families **rejected** | negative empirical results, preserved | B.2 |
| D9 | The **Kendall's-τ duplication correction** | two constructions were near-duplicates of existing inputs | B.2 |
| D10 | ▲ **`mean` substituted for the MV change template** in destination performance | the window mean beat the cutoff on **36 of 36 pairs**, partial +0.35 | B.5 |
| D11 | ▲ **17 approved / 17 excluded** dp constructions | each with a recorded reason | B.5 |
| D12 | **Adaptive reduction** over observed slots, not a fixed depth | lets differently sized histories share one vector | A.6, D.2.6 (M8) |

#### Classical statistical selection

| # | decision | justification | evidence |
|---|---|---|---|
| D13 | ▲ Classification: **2-of-3** at η² 0.0085 / \|ρ\| 0.085 / \|δ\| 0.12495 | a uniform **15% relaxation** of the literature benchmarks; the permutation ratio falls monotonically as the rungs relax (5.35 / **4.23** / 3.33 / 2.23) | C.4, F.6.2 |
| D14 | ▲ Market value: **0.050**, `any` horizon | calibrated on the observed distribution; the curvature test justifies carrying η alongside ρ | C.5 |
| D15 | ▲ Destination performance: **0.100**, `any` target | retained rather than recalibrated; the compounding-permissiveness argument | C.5 |
| D16 | **Three objectives need not share one method** | different target types — unordered classes, a continuous ratio, multi-output performance | C.1 |
| D17 | **Redundancy at \|r\| ≥ 0.90**, five-step retention | step 4 is an ordering device and **explicitly not a significance claim** | C.9 |
| D18 | Categorical: **ordinal → integer code; unordered → screened as one variable, pooled below 10 players, one-hot after survival** | keeps ordinal information on the numeric path and prevents one-hot width inflating the pool | C.8, F.3.2 |
| D19 | **Restricted player-block permutation** as the null | preserves class multiset, within-player pattern and cluster sizes | C.10, F.6.2 |

#### MALMAS

| # | decision | justification | evidence |
|---|---|---|---|
| D20 | **Upstream runs unmodified**; an adapter of six substituted functions | fidelity to the published method rather than a framework inspired by it | D.2.1 |
| D21 | ▲ **Configuration B** as the evaluation baseline (static + slot 1) | Configuration A costs **4.2x–6.1x** per fit; ~481 h against 82.6 h over the grid | D.2.3 |
| D22 | **Latest-season originals, not every historical slot,** enter the pool | the raw slots were generation source material but were never in the baseline any gain was measured against; the generated features already consume the history | D.2.4 |
| D23 | ▲ **200 trees**, not 500 | preserves **83%** of acceptance decisions at ρ = +0.776 for a 3.32x speed-up; **17% of decisions change** | D.4.2 |
| D24 | **5 player-grouped folds**, not 3 | at 3 folds the gain correlation is **−0.744** — the signal inverts | D.4.1 |
| D25 | ▲ **3 rounds**, not 4 | 3 yields **49 of 60** distinct features against 35 at two rounds; round 4 buys ~11 more at **3.1x–6.0x** the price on larger cells | D.4.3 |
| D26 | ▲ **At most 10 candidates per agent-round, no minimum**, agent's own order | agents do **not** write their strongest ideas first (14 of 81 persisted features came after position 10, median gain +0.01015 against +0.00606); resolved by asking agents to self-select rather than by reordering | D.4.4 |
| D27 | ▲ **10,000-row evaluation sample, `market_value/*/multi` only** | halving again saves 10 points more while halving players represented; the ten-target dp cells are **not** sampled | D.4.5 |
| D28 | **`effort=low`** | output tokens are 81% of spend | D.4.6 |
| D29 | **`gain > 0`, no noise-based rejection** | standing constraint, revisited when thin margins emerged and upheld | D.2.2, D.6.3 |
| D30 | **Target-conditioned group means never enter the agent namespace** | upstream injects one — target leakage by construction; avoided **structurally**, not by filtering | D.2.5 (M6) |
| D31 | Duplicate removal by **affine equivalence**, not correlation | a correlation-only pass discarded **22 professionally distinct features** | D.5.3 |

#### LLM SELECT

| # | decision | justification | evidence |
|---|---|---|---|
| D32 | **LLM-Seq excluded** | it is a wrapper; performance information would destroy the comparison. **Cost was not the reason** (~6.8 h, ~$0.81) | E.1.1 |
| D33 | **Features described, not merely named** | the original's names are self-describing; ours are vendor labels and agent identifiers | E.3.1 (A1) |
| D34 | **Rankings returned as indices** | exact lookup, ~half the output tokens | E.4.1 (A2) |
| D35 | **No temperature sent** | Haiku 5.5 rejects it with a 400; the paper's greedy decoding **cannot be reproduced**, and the consequence was measured | E.4.1 (A3), E.4.4 |
| D36 | **5 repetitions** | measured within-feature SD 0.0349 — not deterministic, not pure noise | E.4.4 |
| D37 | **Rank may only promote, never veto** | as a veto Rank reproducibly rejects only **9 of 765**; its self-agreement (0.637) barely exceeds its agreement with Score (0.676) | E.5.2 |
| D38 | ▲ **Rule: mean Score ≥ 0.35 OR top-15 in ≥ 4 of 5** | the analysis **recommended 0.40** (anchored on the pool mean 0.389); **0.35 was approved** to preserve feature diversity. Both are recorded | E.5.3 |
| D39 | **`m ≥ 4`** | the smallest majority a 3-2 bimodal split cannot pass; keeps 8 attacking metrics out of `cA/DEF/single` | E.5.4 |
| D40 | **Three-stage repair** for incomplete rankings, never an append | a byte-identical retry carries no information about the failure; the repair asks the model to place the omitted feature **on merit** | E.4.3 |
| D41 | **Target statistics, gains and downstream performance withheld**, with two guards | the selector must be data-free for the comparison to measure a difference in kind | E.3.2 |

#### Hybrid

| # | decision | justification | evidence |
|---|---|---|---|
| D42 | **Frozen classical selectors imported and called**, not reimplemented | removes implementation drift as an explanation for any difference | F.3.1 |
| D43 | **Nothing added, removed, reordered or recalibrated** | the arm isolates the pool, so the procedure must be held exactly fixed | F.1 |
| D44 | ▲ **Taxonomy rebuilt from definitions**, provenance outranked by definition text | `gtax` cannot read a generated feature and mislabelled **1,165 rows**; provenance is sometimes wrong | F.5 |
| D45 | **30 June cutoff convention** for the two classification objectives | an approximation of at most six months against spans to twenty-five years; an exact league-calendar join would have been a new stage | F.3.2 |
| D46 | **Negative elapsed times set to missing** | a transfer after the cutoff is not negative time | F.3.2 |

### H.3 Limitations

#### H.3.1 Data and availability

1. **Missingness and historical availability.** Pool fill rate is 97.5%–99.8%; 289 of 3,857 candidates
   exceed 5% missing, 122 exceed 20%, 48 exceed 50% and 5 exceed 80%. Coverage below 50% parks a
   candidate with a recorded reason rather than dropping it silently.
2. **Historical depth is uneven.** Coverage of the raw base stops at 2024 for parts of the panel, and
   a multi-season unit's effective depth varies by player. The adaptive-reduction design accommodates
   this but does not remove it.
3. **`club_tier` is retrospective.** The tier window can contain the predicted season. It is carried
   unchanged from the shared enriched layer, is **not repaired**, and every feature derived from it
   inherits the defect. This is a known retrospective variable and must be declared.
4. **`height` differs between the classical and hybrid pools** — complete in one, 96.1% complete in the
   other. The source of the completion lies upstream and was not traced.
5. **One vendor fault is carried**: `Back passes received as GK per 90` is 93.0% exact zero, which is
   why its decile grouping collapses and it is retained in `mv/GK/single` on the correlation ratio
   alone, with an explicit stability caveat in the selection log.

#### H.3.2 Sample size

6. **Goalkeepers are the binding constraint.** Populations run from 110 rows (`cA/GK/single`). Under
   permuted labels **40.5% of goalkeeper candidates still pass the relevance screen** against 6.6% for
   outfield, and the observed-to-null ratio is **1.87 against 17.41**. Goalkeeper retention is high in
   every arm (G.3) and is substantially a small-sample artefact.
7. **The LLM SELECT sample-size floor is tight**: a minimum of **3.9 observations per selected
   feature** at the approved 0.35, with **8 units below 10**, against 4.8 and 6 units at the
   recommended 0.40. This transfers downstream as a regularisation requirement.

#### H.3.3 Design and inference

8. **Repeated observations.** Players contribute 1.62–3.33 rows in the multi cells. This is handled by
   player-grouped folds in MALMAS and by player-block permutation in the classification null, but any
   unadjusted statistic over these rows treats correlated observations as independent.
9. **Multi-target selection.** A shared vector retained on an `any`-target rule means a feature may be
   carried for a single target. The dp threshold argument in C.5 addresses this explicitly, but the
   consequence remains: **relevance to the vector is not relevance to each target.**
10. **Candidate-pool composition differs between arms** and the classical and hybrid pools are not
    nested in any of the 32 units (F.4). Classical-versus-hybrid is a comparison of designs.
11. **The LLM selector may reward description quality.** Generated features arrive with purposeful
    LLM-authored interpretations; approved originals arrive as vendor labels. This confound is
    consistent with the +11.4-point generated-feature preference in G.5 and **cannot be separated from
    genuine feature quality without downstream evaluation.**
12. **Population-dependent generated features.** Some generated constructions involve
    population-relative quantities and are specific to the development population of their own cell.
    The 5 confirmed cases in `cB/MID/multi` must take their pooled statistics from Development, never
    from Test.
13. **LLM scoring and ranking limitations.** Greedy decoding is unreproducible (D35); Rank is
    unreliable as a ranking (0.637, degrading with candidate count) and can omit indices while
    enumerating; the threshold is anchored but not determined by the data, since the score
    distribution has no elbow.
14. **MALMAS acceptance margins can be very thin** (+0.00027) and no noise-based rejection is applied.
15. **The memory ablation cannot be reproduced** from the published MALMAS code: `main_demo/ablations.py`
    is documented in the README but absent from the repository at the pinned commit.
16. **MALMAS provenance is not always self-consistent** (`log1p_short_pass_failure` records
    `source_columns: age` while computing from a passing metric), which is why the taxonomy prefers
    definition text.
17. **The rebuilt taxonomy is a reading of definitions, not a registry.** It agrees with `gtax` on all
    1,725 rows where `gtax` applies, but the generated layer's category assignment rests on
    interpretation. The evidence basis for every feature is recorded so it can be re-judged.

#### H.3.4 Development / Test materialisation status

> **This is the limitation most likely to be misread, and the brief requires it stated plainly:
> Development-only matrices are not Test-ready datasets.**

18. **Feature definition and selection are complete for all 32 units of all three approaches
    (96 of 96 cells).** Final vectors, computed datasets and aligned targets are preserved and
    identifiable for every one.
19. **The classical arm's datasets carry both splits.** The innovative and hybrid arms are
    **Development-only in all four objectives.**

| objective | source rows | development | test |
|---|---:|---:|---:|
| classification_A | 8,404 | 6,856 | 1,548 |
| classification_B | 9,712 | 7,887 | 1,825 |
| destination_performance | 92,902 | 74,082 | 18,820 |
| market_value | 261,743 | 209,491 | 52,252 |

> **74,445 Test rows of 372,761 carry no generated-feature value.**

20. **What remains is materialisation, not selection.** Test values are obtained by running the frozen
    feature definitions with **development-fitted transformations**, with population-dependent
    constructions taking their statistics from the Development frame. No feature is re-chosen, no
    threshold re-evaluated and no model trained. Until that step is run, **the innovative and hybrid
    arms cannot be evaluated downstream.**

#### H.3.5 What this stage does not establish

21. **No predictive claim of any kind.** No downstream model has been trained. Retention, statistical
    relevance and LLM-assessed usefulness are **not** evidence of predictive contribution, and a
    feature rejected by both selectors is not thereby shown to be useless.

### H.4 Reproducibility

#### H.4.1 Authoritative sources, by objective

| objective | specification | selection methodology | authoritative dimensions | selected vectors and data |
|---|---|---|---|---|
| classification A and B | `career_classification/AUTHORITATIVE_FINAL_SPECIFICATION.md`, `eda_single_season/SPEC_SINGLE_SEASON.md`, `historical/SPEC_HISTORICAL.md` | `feature_selection/final/METHODOLOGY.md` | `feature_selection/final/decide/dims.csv`, `decide/relevance.csv` | `feature_selection/final/data/`, `reg/REG_*.csv` |
| market value | `market_value/OBJECTIVE.md`, `market_value/final/SPEC_FINAL.md` | `market_value/final/selection/METHODOLOGY.md`, `THRESHOLD_SENSITIVITY.md`, `SENSITIVITY_FULL.md` | `selection/selected/SELECTION_SUMMARY.csv`, `SELECTION_LOG.txt` | `selection/selected/data/`, `registry/SELREG_mv_*.csv` |
| destination performance | `destination_performance/README.md`, `final/SPEC_FINAL_MULTI.md`, `final/decisions/CONSTRUCTION_DECISIONS.csv` | `destination_performance/selection/METHODOLOGY.md` | `selection/selected/SELECTION_SUMMARY.csv` | `selection/selected/*_selected.txt`, `selection/data/` |
| shared raw layer | `stage_01_data_construction/STAGE_01_REPORT.md`, `scripts/s05_classification_a.py`, `s08_classification_b.py` | — | — | — |

#### H.4.2 MALMAS

| | |
|---|---|
| source manifest, digests, licence position | `stage_03_advanced/reference/MALMAS_SOURCE_MANIFEST.md` |
| configuration selection, pilots, corrections | `stage_03_advanced/METHODOLOGY_RECORD.md` |
| deviations M1–M10, T1–T5 | `stage_03_advanced/implementation/IMPLEMENTATION_NOTES.md` §3.1 |
| technical review and licence | `stage_03_advanced/MALMAS_TECHNICAL_REVIEW.md` §7.1 |
| production registry, per-cell runs | `stage_03_advanced/outputs/REGISTRY.csv`, `outputs/malmas/<code>/<unit>/` |
| pinned commit | `241c40578e659a3cc9100ec733e750db45dfc2ed` (2026-04-23) |

Each cell preserves its configuration, per-round checkpoints, append-only `api_calls.jsonl`, **every
candidate whether accepted or not**, the executable module for each feature, and `COMPLETE.json` with
a per-artefact SHA-256. **Do not modify `runs/` or `outputs/malmas/`.**

#### H.4.3 LLM SELECT

| | |
|---|---|
| methodology and execution | `stage_03_advanced/LLM_SELECT_METHODOLOGY.md` |
| the sensitivity grid and the rule | `stage_03_advanced/LLM_SELECT_SENSITIVITY_ANALYSIS.md` (§8 recommendation, §11 outcome) |
| results and final selection | `stage_03_advanced/LLM_SELECT_RESULTS_ANALYSIS.md`, `FINAL_SELECTION_REPORT.md` |
| pool audit, dp preparation | `stage_03_advanced/LLM_SELECT_POOL_AUDIT.md`, `DP_LLM_SELECT_PREPARATION.md` |
| pool construction (authoritative) | `outputs/selection/llm_select/candidate_summary.csv`, `candidate_summary_dp.csv` |
| per-unit stability | `outputs/selection/llm_select/LLM_SELECT_SUMMARY.csv`, `_dp.csv` |
| final vectors and data | `outputs/selection/llm_select/final/<code>/<unit>/`, `data/<code>/<unit>/` |

Reproduction sequence (offline mode makes no API call and cannot spend):

```
python -X utf8 -I -W ignore build_candidate_datasets.py
python -X utf8 -I -W ignore build_descriptions.py
python -X utf8 -I -W ignore llm_select_run.py --mode offline
python -X utf8 -I -W ignore llm_select_run.py --mode pilot --then-full
python -X utf8 -I -W ignore llm_select_aggregate.py
```

#### H.4.4 Hybrid

| | |
|---|---|
| methodology, validation, limitations | `hybrid/docs/HYBRID_METHODOLOGY_AND_LIMITATIONS.md` |
| results | `hybrid/docs/HYBRID_SELECTION_RESULTS.md`, `DP_HYBRID_SELECTION_RESULTS.md` |
| representations | `hybrid/docs/CATEGORICAL_DATETIME_TREATMENT.md` |
| Development/Test position and the materialisation procedure | `hybrid/docs/DEV_TEST_AND_VALIDATION.md` §1 |
| approved plan | `hybrid/docs/HYBRID_SELECTION_PLAN.md` |
| pooled results | `hybrid/out/HYBRID_SUMMARY.csv`, `HYBRID_SELECTED_FEATURES.csv`, `HYBRID_RELEVANCE.csv`, `HYBRID_REDUNDANCY.csv` |
| taxonomy | `hybrid/out/TAXONOMY_v2_assignments.csv`, `TAXONOMY_dp_assignments.csv`, `CATEGORY_DETAIL_v2.csv` |
| validation | `hybrid/out/VALIDATION_*`, `AUDIT_summary_vs_artefacts.csv` |
| preservation | `hybrid/out/HYBRID_FREEZE_MANIFEST.json` (360/360, 239 checksums) |
| implementation | `hybrid/impl/hprep.py`, `hrun.py`, `hmain.py`, `hvalidate.py`, `hnull_complete.py`, `hmv_repro.py`, `htaxon.py`, `hcat2.py`, `haudit.py`, `hfreeze.py`, and the dp series `hdp_select.py`, `hdp_repro.py`, `hdp_selreport.py`, `hdp_validate.py` |

**Standing hazard:** `s04_select.py` executes its whole pipeline at import time. **Never import it** —
doing so overwrites the classical destination-performance arm's own evidence and data. Call
`gsel.select` directly.

#### H.4.5 This document

| | |
|---|---|
| document parts | `feature_engineering_research/parts/` |
| generated tables | `feature_engineering_research/tables/T01`–`T12` |
| generator scripts | `feature_engineering_research/scripts/a01_audit.py`, `a02_malmas.py`, `a03_compare.py`, `a04_nesting.py`, `a05_taxonomy.py`, `a06_classical_blocks.py`, `a07_appendices.py` |
| **verification** | `scripts/a08_verify.py` — re-checks 67 headline quantities against the tables and the tables against each other. **67 checks, 67 passed, 0 failed** |
| table and appendix index, with provenance | `feature_engineering_research/TABLES_AND_APPENDICES.md` |
| appendices and inventories | `feature_engineering_research/appendices/` |

Every script is standalone, resolves its own paths from its location, and reads only the authoritative
artefacts. Run with `python -X utf8 -I -W ignore <script>`; because `-I` isolates `sys.path`, each
entry point inserts its own directory.

#### H.4.6 Environment and credentials

Python invoked as `python -X utf8 -I -W ignore`. The MALMAS and LLM SELECT runs read their key from
**`MALMAS_ANTHROPIC_API_KEY`** or a hidden prompt, pass it explicitly to one client, scrub it from
`os.environ` once read so no child process inherits it, override `__repr__`, and record only a
non-reversible SHA-256 fingerprint. **`ANTHROPIC_API_KEY` is never read, written or set**, so the
development environment's own authentication and billing are untouched. The key appears in no source
file, configuration, log, manifest or artefact.
