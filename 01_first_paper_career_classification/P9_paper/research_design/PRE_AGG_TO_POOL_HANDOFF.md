# PRE-AGG → POOL handoff

### The complete contract for reconstructing the 16 candidate-pool files from the PRE substrate

| | |
|---|---|
| Purpose | The complete standalone manual for the PRE-AGG layer. A researcher who receives the 16 PRE files, this document and the supplied converter can reproduce the exact POOL structure, or a normalized version of it, without any other project file. |
| Date | 2026-10-06 |
| PRE architecture | **16 files: one per position × horizon**, aligned one-to-one with the 16 final POOL files |
| PRE files | `data/pre_agg/{RS1,RS1_2,RS1_3,RS1_5}_{GK,DEF,MID,FWD}_PRE.csv` — canonical **CSV** |
| PRE grain inside each file | `player × competition × calendar season` (+ `research_season_index`); a player keeps multiple rows |
| The external package | **18 files**: this document, `build_pool_from_pre_agg.py`, and the 16 PRE CSVs. Nothing else is required — no contract CSV, no requirements file, no project directory. |
| Converter | `build_pool_from_pre_agg.py` — standalone; its only file read is the PRE CSV you point it at |
| Environment | Python 3.8+, `pandas`, `numpy`. Nothing else. |
| Normalization applied here | **NONE.** PRE holds the original historical values. |
| Normalization method | **Intentionally OPEN.** Not chosen, not prescribed. |

---

# THE CONTRACT, IN ONE PARAGRAPH

> A normalization researcher may alter the values of any football performance/statistical column and the market-value columns in the existing PRE files. No structural change to the PRE is allowed. Once normalization is complete, the exact same fixed PRE→POOL aggregation used for the canonical RAW data is applied to the normalized values, producing a POOL with exactly the same rows, columns, feature definitions and target structure.

```
FOOTBALL PERFORMANCE / STATISTICAL VALUE   (every football-statistic column)  ->  may be normalized
MARKET VALUE   (mv_start_eur, mv_end_eur)                      ->  may be normalized

STRUCTURE / METADATA / EXPOSURE / CONTEXT / TARGET /
NON-NORMALIZED COMMON DATA                                     ->  may NOT be normalized
```

There is no third category. In particular, a football statistic is **not** frozen merely because the aggregation later uses it as a denominator, an event volume or a weight. Every football value consumed by the aggregation is normalization-eligible, and the aggregation uses whatever values the PRE file contains.

---

# THE HANDOFF PACKAGE — WHAT YOU RECEIVED

You received **18 files** in one folder. This section is the complete inventory: it names every file, says which stage uses it, and says what you do with it. Nothing else is needed, and no part of this document depends on a file you were not given.

```
PRE_HANDOFF/
|
|-- PRE_AGG_TO_POOL_HANDOFF.md        <- this document  (Stage A and Stage B)
|-- build_pool_from_pre_agg.py        <- the PRE -> POOL converter  (Stage B)
|
`-- data/pre_agg/                      <- the 16 canonical PRE CSVs  (Stage A and Stage B)
    |-- RS1_GK_PRE.csv      RS1_2_GK_PRE.csv    RS1_3_GK_PRE.csv    RS1_5_GK_PRE.csv
    |-- RS1_DEF_PRE.csv     RS1_2_DEF_PRE.csv   RS1_3_DEF_PRE.csv   RS1_5_DEF_PRE.csv
    |-- RS1_MID_PRE.csv     RS1_2_MID_PRE.csv   RS1_3_MID_PRE.csv   RS1_5_MID_PRE.csv
    `-- RS1_FWD_PRE.csv     RS1_2_FWD_PRE.csv   RS1_3_FWD_PRE.csv   RS1_5_FWD_PRE.csv
```

| File | Used in | What it contains | What you do with it |
|---|---|---|---|
| **the 16 PRE CSVs** in `data/pre_agg/` | **Stage A and Stage B** | The pre-aggregation observations, one file per position × horizon, at the grain `player × competition × calendar season` (+ `research_season_index`). Each file carries the football-statistic values, the two market-value observations, the structural/context fields, and the frozen target `final_class`. Described file by file in III.1. | **Stage A:** edit the permitted values in place (III.3a lists exactly which). **Stage B:** feed each file to the converter. |
| **`PRE_AGG_TO_POOL_HANDOFF.md`** | **Stage A and Stage B** | This document — the complete and only contract. Population, Research-Season clock, horizons, target, Tier, the structure of each PRE file, the literal list of what may and may not be normalized, every aggregation family per metric, every percentage partner, every event weight, every trend, every common feature, the literal 16 final POOL schemas, the converter CLI, and the float convention. | Read PART 0 for orientation, then PARTS I–IV before normalizing. PART V and PART VI are the aggregation contract. |
| **`build_pool_from_pre_agg.py`** | **Stage B** | The fixed aggregation, as a standalone script. Its only file read is the PRE CSV you point it at. Requires Python 3.8+, `pandas`, `numpy`. | Run it on each normalized PRE file to produce that file's POOL. |

### `COMBINED DATA` — separate, and Stage A only

`COMBINED DATA` (the full season-by-season player statistics for the wider population, well beyond the 2,101 study players) is **not part of this package**. It already exists separately on your machine. It is available for **Stage A only**, and only if your chosen normalization method needs reference or comparison distributions — for example the distribution of a metric across all players in the same league, calendar season and position.

**Stage B never reads it.** The converter opens exactly one file: the PRE CSV given to it.

### What is deliberately NOT in the package

```
PRE_AGG_SCHEMA.csv           an internal QA contract in the originating repository.
AGGREGATION_MANIFEST.csv     Everything in them that you need is written out in full in
                             this document: the normalization permissions (III.3a, III.5),
                             the aggregation family of every metric (III.3b), the partner
                             and weight maps (III.4), the trends (V, Step G) and the 16
                             final schemas (PART VI). You do not need either CSV.

requirements.txt             not shipped; the requirements are stated in this document
                             (Python 3.8+, pandas, numpy) and in `--help`.

the label / target artefact  not needed: `final_class` is frozen inside every PRE file.
population-audit outputs     not needed at any stage.
awards and extra data        not needed at any stage.
the golden RAW POOL files    not needed; the converter does not compare against them.
Tier / season / position     not needed: `tier`, `season_start_year` and `pos_row_coarse`
  mapping files              are frozen in every PRE row.
the PRE builder and every    not needed; they belong to the stage that produced PRE.
  other project script
```

The dependency audit in PART VIII states this formally and lists every file the converter actually opens.

---

# PART 0 — START HERE

This document assumes **no knowledge of the project that produced the PRE files**. Everything needed is here. If you are an AI assistant who has been handed this package and nothing else, this section is your orientation; the fifteen questions below are answered definitively in the sections named, and you should not have to infer any of them.

| # | Question | Answer in short | Where it is settled |
|---:|---|---|---|
| 1 | What is the research task? | Predict a footballer's career outcome class — `Regular` / `Elite` / `Superstar` — from **early-career** data only. The target is already frozen. Your job is **Stage A (normalization) and Stage B (running the supplied aggregation)**, not modelling. | PART I, PART II |
| 2 | What are the 16 PRE files? | The pre-aggregation substrate: one file per **position × observation horizon**, holding the season-by-season observations of exactly the players in that POOL cohort. Each one maps one-to-one onto a final candidate-pool file. | III.1 |
| 3 | What may I normalize? | The **values** of the football-statistic columns listed literally per position, plus `mv_start_eur` and `mv_end_eur`. Nothing else. | **III.3a** (the literal list) |
| 4 | What must I leave untouched? | The structural columns, listed literally with their purposes: identity, clock, competition, Tier, position, exposure, profile, transfer and injury state, and the target `final_class`. | **III.5** (the literal list) |
| 5 | May I change rows, columns, files or schema? | **No.** Same filenames, same rows in the same order, same columns in the same order. Normalization changes values, never table topology. The missingness mask is preserved: a missing value stays missing. | IV.1, IV.4 |
| 6 | What is `COMBINED DATA` for? | **Stage A only**, and only if your method needs reference or comparison distributions over the wider population. It is not part of this package and Stage B never reads it. | THE HANDOFF PACKAGE, IV.3 |
| 7 | Which normalization method should I use? | **Deliberately open — not chosen, not prescribed.** No axis is mandated: `league × position × season` is not required, and neither is z-scoring, percentiling, ratio-to-mean or any era adjustment. The professional metrics and the market value may use different methods. | IV.3 |
| 8 | When does normalization happen? | **Before aggregation.** Stage A rewrites values inside the PRE files; Stage B then applies the unchanged aggregation to whatever values the files contain. Never normalize a POOL file after aggregation — the percentage and event-weighted families must see the normalized inputs. | PART X |
| 9 | How does a normalized PRE become its POOL? | Research-Season consolidation, then horizon aggregation, then the audit block, then the target — nine ordered steps, with the exact arithmetic of each family. Or just run the supplied converter, which is the reference implementation of exactly those steps. | PART V |
| 10 | How is every final feature built? | Professional levels by family (III.3a, III.3b); professional trends with source, formula, horizons and null rule (Step G); every other feature with source, rule, rounding, horizons and null rule (V.0). | V.0, III.3a, Step G |
| 11 | What is each percentage's partner? | Ten percentage metrics, each rebuilt from a numerator and a denominator supplied by a named partner statistic. The complete map is literal. Percentages are **never** arithmetic-averaged. | **III.4a** |
| 12 | How is every trend calculated? | Form A: `last observed Research Season - mean(all earlier observed Research Seasons)`. 17 professional trends, none at RS1, null if any horizon value is missing, no rounding. | **Step G** |
| 13 | How do I run the converter? | `python build_pool_from_pre_agg.py ALL <out_dir> <pre_dir>`. Python 3.8+, `pandas`, `numpy`. `--help` documents everything. | "How to run the converter", PART V preamble |
| 14 | What output should I get? | 16 CSVs named `<POSITION>_<HORIZON>_RAW.csv`, with the literal column order, row count and feature count enumerated per file — **559 MODEL_FEATURE slots in total**. | **PART VI**, Step K |
| 15 | What about `final_class`? | It is the **frozen target**, carried inside PRE so that no label file is needed. It is never normalized, never a predictor, and must never enter the construction of any feature or audit column. It is copied into the POOL **last**, after the whole X vector exists — that ordering is the leakage-independence guarantee. | III.4g, Step J |

**Two things that are easy to get wrong, and both break byte-identity:**

```
1. Every read of a PRE CSV must pass  float_precision='round_trip'.
   The pandas default float parser is not correctly rounded, so a value written by
   to_csv can read back as a different double. See the note below the CLI section.

2. Apply a rounding only where V.0, Step G or PART V explicitly names one.
   Every other feature is written unrounded.
```

**Out of scope for this handoff, deliberately:** feature selection, ANOVA, correlation pruning, resampling, model fitting, tuning and interpretation. Do not start them as part of this task.

---

# REQUIRED INPUTS FOR THE SECOND RESEARCHER

The work has two stages with **different** input requirements.

## Stage A — normalization

| Requirement | Needed for | Where it comes from | Included in PRE? | Must the researcher supply it? |
|---|---|---|:-:|---|
| The 16 PRE CSV files | the values to be normalized | this handoff package | — | no, supplied here |
| `COMBINED DATA` | **reference/comparison populations only** — e.g. the distribution of a metric across all players in the same league, calendar season and position, or any other reference the chosen method needs | the original project data directory | no | **yes, if the chosen method needs reference distributions** |
| the normalization methodology | the researcher's own choice | the researcher | — | yes |

`COMBINED DATA` is a **Stage-A convenience, not a pipeline dependency**. It is read only to build whatever reference population the researcher decides on. Nothing in Stage B reads it.

> **No contract CSV is required.** Which columns may be normalized is written out literally in **III.3a** (every eligible football statistic, per position, plus the two market-value fields) and **III.5** (every fixed column). Do not infer eligibility from column naming, and do not look for a schema file — the lists in this document are the contract.

## Stage B — PRE → POOL aggregation

| Requirement | Needed for | Where it comes from | Included in PRE? | Must the researcher supply it? |
|---|---|---|:-:|---|
| the 16 normalized PRE CSV files | everything | Stage A output | — | yes (their own output) |
| `build_pool_from_pre_agg.py` | the fixed aggregation | this handoff package | — | no |
| league → Tier mapping | `tier1_minutes_share_horizon`, `tier_direction_horizon` | **already frozen in every PRE row as `tier`** | **YES** | **no — no external Tier file is required** |
| coarse position mapping | `pos_horizon` re-verification, `pos_dominant_share` | **already frozen in every PRE row as `pos_row_coarse`** | **YES** | no |
| Research-Season index | horizon membership, every trend | **already frozen in every PRE row as `research_season_index`** | **YES** | no |
| available minutes per league-season | `minutes_share_horizon` and friends | **already frozen per PRE row as `league_season_available_minutes`** | **YES** | no |
| the frozen target `final_class` | the POOL target column | **already frozen in every PRE row** | **YES** | **no — no label artefact is required** |
| career-wide audit position | `pos_label_mismatch` | **already frozen in every PRE row as `pos_career_label`** | **YES** | no |
| the frozen pools, trend sets, common block and aggregation formulas | the POOL schema and arithmetic | methodological constants written into the converter **and** enumerated in PART V and PART VI of this document | — | no |

**Stage B requires no original data directory and no previously generated artefact:**

```
COMBINED DATA                      NOT required
awards_and_extra_data_collection   NOT required
Q1 / population label artefact     NOT required
golden RAW POOL files              NOT required
tier / season / position mappings  NOT required (carried in PRE)
any other research-workspace file  NOT required
```

The production converter opens **exactly one file: the PRE CSV it is given.** See the dependency audit in PART VIII.

## Python requirements

```
Python 3.8 or newer
pandas
numpy
```

Nothing else. There is **no `requirements.txt` in this package** and none is needed: the two libraries above are the whole dependency set. You do **not** need the original project environment, any project module, any configuration file or any environment variable. No version pins are required for correctness; the arithmetic is plain IEEE-754 double arithmetic in a documented order. `python build_pool_from_pre_agg.py --help` repeats this.

```
pip install pandas numpy
```

## How to run the converter

```
# one PRE file (PRE_DIR is taken from the path you give)
python build_pool_from_pre_agg.py data/pre_agg/RS1_3_FWD_PRE.csv  pool_out/

# one PRE file by bare name, saying where the PRE files live
python build_pool_from_pre_agg.py RS1_3_FWD_PRE.csv  pool_out/  data/pre_agg/

# all sixteen
python build_pool_from_pre_agg.py ALL  pool_out/  data/pre_agg/

# full usage, accepted file names, output naming, examples
python build_pool_from_pre_agg.py --help
```

Each input produces one output in `OUT_DIR`, named `<POSITION>_<HORIZON>_RAW.csv` — so `RS1_3_FWD_PRE.csv` produces `FWD_RS1_3_RAW.csv`. `OUT_DIR` is created if it does not exist. **Single-file mode needs only that one PRE file**; the other fifteen are never read. The script may be run from any working directory, including one outside the project it came from.

## One implementation requirement for whoever writes the normalized PRE

PRE CSVs store doubles in shortest-round-trip form. **pandas' default C float parser in `read_csv` is fast but not correctly rounded**, so a value written by `to_csv` can read back as a different double. Every read of a PRE file — ours and yours — must therefore pass:

```
pd.read_csv(path, encoding='utf-8-sig', float_precision='round_trip')
```

and every write must use `encoding='utf-8-sig'`, `lineterminator='\n'`, `index=False` and the default float format. Without this the aggregation is not bit-reproducible. This is the single most easily missed detail in the whole handoff.

---

# PART I — The frozen league, population and target decision

Everything in this part is **frozen**. The PRE layer does not touch it.

## I.1 Competition Universe

Eight competitions, two tiers, study period **2015/16 – 2025/26**.

**Tier 1 — the Top Five**

```
Premier League
La Liga
Serie A
Bundesliga
Ligue 1
```

**Tier 2**

```
Eredivisie
Primeira Liga
Championship
```

**The input universe is all eight competitions; the outcome universe is the Top Five only.**

Tier is used by exactly two final features:

```
tier1_minutes_share_horizon  = sum(minutes in Tier-1 rows) / sum(minutes)   over the horizon
tier_direction_horizon       = +1 if the main Tier went 2 -> 1 between the first and last
                                  horizon Research Season
                               -1 if it went 1 -> 2
                                0 otherwise
```

`tier1_minutes_share_horizon` takes a value strictly inside (0, 1) when a single Research Season spans both tiers. The main Tier of a Research Season is the Tier of its highest-minutes row.

> **No external Tier mapping file is required during PRE → POOL.** The frozen Tier of every row is already carried in the PRE column `tier`, and the converter uses that value. The definition above is documented so the dataset is auditable, not because a lookup must be supplied.

## I.2 Qualifying Research Season

```
≥ 450 league minutes
in a senior first-team competition
inside the approved 8-competition Competition Universe
```

Reserve, B, academy and youth football are excluded.

## I.3 Eligibility

```
≥ 6 qualifying Research Seasons inside the Competition Universe
```

## I.4 The Research-Season clock

`RS1` is the player's **first qualifying season inside the Competition Universe**. `RS2` is his next qualifying season, and so on. The index is the **dense rank of the qualifying calendar year**, so:

* Research Seasons are **consecutive in the research index**;
* they are **not necessarily consecutive in calendar time**. A player who drops below 450 minutes, or out of the universe entirely, for a season simply has no Research Season that year, and his next qualifying season becomes the next index. Calendar gaps are therefore real and are **never filled or inferred**.

This is why PRE carries `season_start_year` **explicitly** alongside `research_season_index`, and why the final files carry one `rsN_calendar_year` audit column per observed Research Season rather than deriving the year as `rs1 + k`.

**Known limitation, unchanged.** The corpus begins in 2015/16, so for the players whose RS1 is 2015 the clock starts at the first season **observable in the corpus**, not necessarily at the true first qualifying universe season. This left-truncation is documented and is not corrected. The feature is named `age_at_first_observed_rs` for exactly this reason.

## I.5 Observation horizons

```
RS1        research season 1 only
RS1-2      research seasons 1 and 2
RS1-3      research seasons 1 to 3
RS1-5      research seasons 1 to 5
```

## I.6 Target window

```
Target window = Research Seasons 6-10,
                or Research Season 6 -> last available season when fewer than ten exist
```

Five target seasons are **not** required; short windows are retained and the right-censoring is documented as a limitation rather than removed by discarding young players. The window is **disjoint from every input horizon by construction**: inputs end at RS5 at the latest, the target begins at RS6. The target domestic universe is the **Top Five only**.

## I.7 Outcome definitions — the complete frozen `Q1` criteria

Class priority is strict: **Superstar → Elite among non-Superstars → Regular.** Every criterion is evaluated **strictly inside the target window**.

```
Superstar  >= 1 Primary criterion  OR  >= 2 counted Secondary criteria
Elite      NOT Superstar AND ( DIRECT ACHIEVEMENT
                             OR ESTABLISHED_HIGH_LEVEL_PLAYER
                             OR REPEATED_POSITIONAL_PERFORMANCE_WITH_SUPPORT )
Regular    eligible AND NOT Superstar AND NOT Elite
```

### Superstar — Primary (any one is sufficient)

| Criterion | Definition |
|---|---|
| `BDOR_OR_YASHIN_WIN` | Ballon d'Or winner; goalkeeper: Yashin Trophy winner |
| `FIFPRO_XI` | FIFPRO World 11 selection |
| `T5_TOTS_2X` | Top-Five league Team of the Season in ≥ 2 target seasons |
| `UCL_TOTS_2X` | Champions League Team of the Season in ≥ 2 target seasons |
| `POTS_T5_OR_UCL` | Top-Five league Player of the Season, or UCL Player of the Season |
| `UCL_SCORE_LEADER_2X` | MID/FWD: UCL top scorer in ≥ 2 target seasons |
| `GOLDEN_SHOE` | MID/FWD: European Golden Shoe winner |

### Superstar — Secondary (any two *counted* are sufficient)

| Criterion | Definition |
|---|---|
| `TOTS_ANY` | ≥ 1 Top-Five or UCL Team of the Season |
| `MAJOR_AWARD_RANK` | Ballon d'Or Top 5; GK: Yashin Trophy Top 3 |
| `MV_STANDING` | market value Top 10 worldwide **or** Top 3 worldwide within position |
| `GA_HIGH_PRODUCTION` | MID/FWD: G+A ≥ 30 in one Top-Five target season **or** ≥ 25 in ≥ 2 |
| `T5_SCORE_LEADER_2X` | MID/FWD: Top-Five scoring leader in ≥ 2 target seasons |
| `T5_ASSIST_LEADER_2X` | MID/FWD: Top-Five assist leader in ≥ 2 target seasons |
| `CS_TOP2_TWICE` | GK/DEF: club top 2 in its Top-Five league for clean sheets, player ≥ 80% of available league minutes, in ≥ 2 target seasons |

**Nested-evidence suppression — exactly three cases**, so one achievement is never counted twice as independent evidence:

| Suppression | Why it is containment |
|---|---|
| `T5_TOTS_2X` or `UCL_TOTS_2X` ⟹ `TOTS_ANY` not counted | "two selections" contains "one selection" |
| Ballon d'Or **winner** ⟹ Ballon d'Or Top 5 not counted | the winner is a member of the Top 5 |
| Yashin **winner** ⟹ Yashin Top 3 not counted | the winner is a member of the Top 3 |

Deliberately **not** suppressed: TOTS + Ballon d'Or ranking, and TOTS + Yashin ranking — different electorates, different candidate pools, genuinely independent evidence.

### Elite — route 1: `DIRECT ACHIEVEMENT` (any one of seven, no participation condition)

| # | Criterion | Definition |
|---|---|---|
| 1 | `TOTS_ANY` | ≥ 1 Top-Five or UCL Team of the Season |
| 2 | `BDOR_YASHIN_LIST` | Ballon d'Or list; GK: Yashin Trophy list |
| 3 | `GA_ELITE` | MID/FWD: G+A ≥ 15 in ≥ 2 Top-Five target seasons **OR** mean Top-Five target-season G+A ≥ 15 |
| 4 | `SCORE_TOP5_ANY` | MID/FWD: top-5 scorer in a Top-Five league **or** top-5 UCL scorer |
| 5 | `ASSIST_TOP_ANY` | MID/FWD: top-5 assists in a Top-Five league **or** top-2 UCL assists |
| 6 | `MV_ELITE` | best target-season positional world market-value rank ≤ **28** **OR** mean target-season positional market-value percentile ≤ **0.60%** |
| 7 | `CS_ELITE` | GK/DEF: club top 2 in Top-Five clean sheets, player ≥ 80% of minutes, ≥ 2 target seasons |

### Elite — route 2: `ESTABLISHED_HIGH_LEVEL_PLAYER` (either branch is sufficient)

Team success is measured from the **validated real final domestic league standings**, never from squad market value. A successful club is an actual final finish in the **Top 30%**:

```
finish_fraction = final_position / league_size <= 0.30
    -> position <= 6 of 20
    -> position <= 5 of 18
```

**Branch A — strong market standing**

```
>= 2 Top-Five target seasons
AND mean Top-Five target minutes share >= 40%
AND best positional world market-value rank <= 70
```

**Branch B — established at a successful club**

```
>= 2 Top-Five target seasons in which
      the club finished in the actual Top 30% of its league
  AND the player played >= 50% of available league minutes
AND either
      best positional world market-value rank <= 100
  OR  >= 70% of available league minutes in at least two of those successful-club seasons
```

### Elite — route 3: `REPEATED_POSITIONAL_PERFORMANCE_WITH_SUPPORT` (requires all of)

```
>= 2 Top-Five target seasons
AND the relevant position-level performance concept satisfied in >= 2 Top-Five target seasons
AND mean Top-Five target minutes share >= 60%
AND at least one support condition:
      a Top-Five target season with G+A >= 12
  OR  >= 2 Top-Five target seasons at an actual Top-30% club with >= 50% of available minutes
  OR  mean Top-Five target minutes share >= 80%
```

The four position-level performance concepts, built from nine metric forms, each a conjunction of named original Combined Data columns percentile-normalised within `league × season × position` at the **75th percentile**:

| Concept | Form | Columns |
|---|---|---|
| **GK — GOALKEEPING** | GK-1 | `Prevented goals per 90` **AND** `clean_sheet_rate` |
| **DEF — DEFENDER IMPACT** | DEF-A | team clean sheets per match **AND** (`Defensive duels won, %` **OR** `PAdj Interceptions` **OR** `Aerial duels won, %` **OR** `Shots blocked per 90`) |
| | DEF-B | `Assists per 90` **AND** (`Key passes per 90` **OR** `xA per 90`) |
| | DEF-D | `Aerial duels won, %` **AND** `Aerial duels per 90` |
| **MID — MIDFIELD PLAY** | MID-A | `Assists per 90` **AND** (`Key passes per 90` **OR** `xA per 90`) |
| | MID-B | `Progressive passes per 90` **AND** `Accurate passes, %` |
| | MID-C | `Defensive duels won, %` **AND** `PAdj Interceptions` |
| **FWD — ATTACKING OUTPUT** | FWD-A | `Goals per 90` **AND** (`Shots per 90` **OR** `xG per 90`) |
| | FWD-B | `Assists per 90` **AND** (`Key passes per 90` **OR** `xA per 90`) |

A concept is satisfied in a target season if **any one** form for that position is satisfied that season. In a multi-league target season the percentiles come from the league in which the player played the most minutes that season, with the league name as a stable tie-break.

## I.8 Frozen counts

```
N = 2,101

Superstar =    74   (3.52%)
Elite     =   374   (17.80%)
Regular   = 1,653   (78.68%)
```

Class ratio **1 : 5.1 : 22.3**.

> **Provenance, not a dependency.** These labels were originally produced by the project's population/target pipeline (from award, market-value, league-standings and performance sources). That work is finished and frozen. The resulting label is carried inside every PRE file as `final_class`, so **you do not need any label file, population artefact or awards data** to build the POOL.

> **The population, class definitions, league universe, Research-Season clock and target are frozen. The PRE layer concerns only reconstruction and optional transformation of predictor values.**

---

# PART II — What PRE is and why it exists

> **PRE is the last pre-aggregation representation of the predictor data.**

Its purpose is to separate two things that the old single-pass build fused together:

```
WHAT is measured        ->  the metric values, their weights, their context
HOW historical values
may later be normalized ->  a transformation step that happens BEFORE aggregation
```

PRE preserves all row-level context and construction fields, so a researcher can transform eligible values **first** and aggregate **afterwards**. That ordering is the whole point: normalising a horizon aggregate is not the same operation as normalising the season-level observations that feed it.

## II.1 The two branches

**There are 16 PRE files, each aligned one-to-one with one final position × horizon POOL.** A researcher who receives a PRE file knows immediately which horizon, which position and which final POOL it produces, without partitioning anything.

```
RAW branch (this task, already validated)

  RS1_3_FWD_PRE.csv
   -> identity transform  (nothing changes)
   -> fixed aggregation   (build_pool_from_pre_agg.py)
   -> FWD_RS1_3_RAW.csv   (byte-identical to the golden file)
```

```
NORMALIZED branch (future experiment)

  RS1_3_FWD_PRE.csv  (a copy)
   -> researcher-defined normalization of eligible values only
   -> the SAME fixed aggregation   (the same script, unchanged)
   -> FWD_RS1_3_RAW.csv-shaped normalized POOL
```

and analogously for all 16. The converter takes **one** PRE file and never needs the other fifteen.

## II.2 What is allowed to differ between the branches

```
the aggregation logic   does NOT change
the feature definitions do NOT change
the feature order       does NOT change
the population          does NOT change
the position partition  does NOT change
the row count           does NOT change
the target              does NOT change

only allowed PRE numeric values may change
```

---

# PART III — The exact PRE structure

## III.1 Sixteen files, one per final POOL

Each PRE file contains **only** the players whose frozen `pos_horizon` for that horizon is that position, **only** their Research-Season observations inside that horizon, and **only and all** the fields needed to reconstruct that one POOL. The 16 schemas therefore differ in width on purpose — a goalkeeper PRE carries no dribbling metric, a forward PRE carries no save rate.

| PRE file | Position | Horizon | Research Seasons included | Rows | Players | Cols | Normalizable cols | Fixed cols | Corresponding final POOL |
|---|---|---|---|---:|---:|---:|---:|---:|---|
| `RS1_GK_PRE.csv` | GK | RS1 | RS1 | 135 | 135 | 39 | 17 | 22 | `GK_RS1_RAW.csv` |
| `RS1_DEF_PRE.csv` | DEF | RS1 | RS1 | 801 | 795 | 44 | 23 | 21 | `DEF_RS1_RAW.csv` |
| `RS1_MID_PRE.csv` | MID | RS1 | RS1 | 690 | 681 | 46 | 25 | 21 | `MID_RS1_RAW.csv` |
| `RS1_FWD_PRE.csv` | FWD | RS1 | RS1 | 494 | 490 | 44 | 23 | 21 | `FWD_RS1_RAW.csv` |
| `RS1_2_GK_PRE.csv` | GK | RS1-2 | RS1, RS2 | 270 | 135 | 39 | 17 | 22 | `GK_RS1_2_RAW.csv` |
| `RS1_2_DEF_PRE.csv` | DEF | RS1-2 | RS1, RS2 | 1,620 | 804 | 44 | 23 | 21 | `DEF_RS1_2_RAW.csv` |
| `RS1_2_MID_PRE.csv` | MID | RS1-2 | RS1, RS2 | 1,339 | 664 | 46 | 25 | 21 | `MID_RS1_2_RAW.csv` |
| `RS1_2_FWD_PRE.csv` | FWD | RS1-2 | RS1, RS2 | 1,011 | 498 | 44 | 23 | 21 | `FWD_RS1_2_RAW.csv` |
| `RS1_3_GK_PRE.csv` | GK | RS1-3 | RS1, RS2, RS3 | 405 | 135 | 39 | 17 | 22 | `GK_RS1_3_RAW.csv` |
| `RS1_3_DEF_PRE.csv` | DEF | RS1-3 | RS1, RS2, RS3 | 2,421 | 801 | 44 | 23 | 21 | `DEF_RS1_3_RAW.csv` |
| `RS1_3_MID_PRE.csv` | MID | RS1-3 | RS1, RS2, RS3 | 1,996 | 658 | 46 | 25 | 21 | `MID_RS1_3_RAW.csv` |
| `RS1_3_FWD_PRE.csv` | FWD | RS1-3 | RS1, RS2, RS3 | 1,545 | 507 | 44 | 23 | 21 | `FWD_RS1_3_RAW.csv` |
| `RS1_5_GK_PRE.csv` | GK | RS1-5 | RS1, RS2, RS3, RS4, RS5 | 675 | 135 | 39 | 17 | 22 | `GK_RS1_5_RAW.csv` |
| `RS1_5_DEF_PRE.csv` | DEF | RS1-5 | RS1, RS2, RS3, RS4, RS5 | 4,100 | 812 | 44 | 23 | 21 | `DEF_RS1_5_RAW.csv` |
| `RS1_5_MID_PRE.csv` | MID | RS1-5 | RS1, RS2, RS3, RS4, RS5 | 3,313 | 655 | 46 | 25 | 21 | `MID_RS1_5_RAW.csv` |
| `RS1_5_FWD_PRE.csv` | FWD | RS1-5 | RS1, RS2, RS3, RS4, RS5 | 2,534 | 499 | 44 | 23 | 21 | `FWD_RS1_5_RAW.csv` |

**The PRE row grain is**

```
player  x  competition  x  calendar season      (+ research_season_index)
```

One row is one player in one competition in one calendar season. `research_season_index` says which Research Season (1, 2, 3, 4, 5) that row belongs to. **A player may therefore have more than one row inside the same Research Season**: if a player moved mid-season between two competitions of the universe, that single Research Season produced two competition-season rows, and both are kept. This is why the row counts below exceed `players × horizon length`, and it is why PRE is deliberately **not** collapsed to `player × Research Season`. The aggregation handles the collapse itself (PART V, Step A), exposure-weighting the rows rather than averaging them.

**Row counts exceed `players × H`** because a Research Season may contain more than one competition-season row after a mid-season transfer between two universe competitions. Those rows are preserved separately: PRE is deliberately **not** collapsed to `player × Research Season`, and never to one row per player. Grain uniqueness over `(wyscout_id, league, season_start_year)` is asserted at build time (max group size 1).

Cohort sizes equal the canonical POOL cohorts exactly:

| Horizon | GK | DEF | MID | FWD | Total |
|---|---:|---:|---:|---:|---:|
| RS1 | 135 | 795 | 681 | 490 | 2101 |
| RS1-2 | 135 | 804 | 664 | 498 | 2101 |
| RS1-3 | 135 | 801 | 658 | 507 | 2101 |
| RS1-5 | 135 | 812 | 655 | 499 | 2101 |

## III.2 Columns common to all 16 files

**Identifiers**

| Column | Role | Normalizable | Source | Why it exists / what it builds |
|---|---|:-:|---|---|
| `wyscout_id` | `IDENTIFIER` | no | Wyscout id | wyscout_id (audit); all grouping |
| `player` | `IDENTIFIER` | no | Player | player (audit) |
| `pre_row_ordinal` | `IDENTIFIER` | no | (source row order) | (stable row order and provenance only) |

**Time / Research-Season clock**

| Column | Role | Normalizable | Source | Why it exists / what it builds |
|---|---|:-:|---|---|
| `season_tag` | `TIME_INDEX` | no | (Combined Data file-name tag) | rsN_calendar_year (audit) |
| `season_start_year` | `TIME_INDEX` | no | (Combined Data file-name tag) | rsN_calendar_year (audit); age_at_first_observed_rs |
| `research_season_index` | `TIME_INDEX` | no | (dense rank of the qualifying calendar year) | horizon membership; every trend; weakest_season_minutes_share_horizon |

**Competition / Tier**

| Column | Role | Normalizable | Source | Why it exists / what it builds |
|---|---|:-:|---|---|
| `league` | `CONTEXT` | no | (Combined Data file name) | optional normalization grouping (not consumed by PRE -> POOL) |
| `tier` | `CONTEXT` | no | frozen Tier 1 / Tier 2 split | tier1_minutes_share_horizon; tier_direction_horizon |

**Position**

| Column | Role | Normalizable | Source | Why it exists / what it builds |
|---|---|:-:|---|---|
| `primary_position_raw` | `CONTEXT` | no | Primary position | pos_row_coarse |
| `pos_row_coarse` | `CONTEXT` | no | Primary position | pos_horizon (re-verification); pos_dominant_share |
| `pos_horizon` | `AUDIT` | no | (frozen cohort label of this file) | pos_horizon (audit); pos_label_mismatch; the file cohort identity |

**Exposure**

| Column | Role | Normalizable | Source | Why it exists / what it builds |
|---|---|:-:|---|---|
| `minutes_played` | `CONSTRUCTION_ONLY` | no | Minutes played | minutes_share_horizon; minutes_per_appearance_horizon; weakest_season_minutes_share_horizon; minutes_share_trend_horizon; pos_dominant_share; tier1_minutes_share_horizon; every PER90/PADJ and every percentage denominator and event weight |
| `matches_played` | `CONSTRUCTION_ONLY` | no | Matches played | minutes_per_appearance_horizon; clean_sheet_rate denominator |
| `league_season_available_minutes` | `CONSTRUCTION_ONLY` | no | max(Matches played) x 90 per league-season | minutes_share_horizon; weakest_season_minutes_share_horizon; minutes_share_trend_horizon |

**Market value**

| Column | Role | Normalizable | Source | Why it exists / what it builds |
|---|---|:-:|---|---|
| `mv_start_eur` | `ADJUSTABLE_MARKET_VALUE` | YES | mv_start_eur | mv_log_last_horizon; mv_recent_change_horizon; mv_vs_prior_peak_horizon; mv_observed_horizon  (fallback source) |
| `mv_end_eur` | `ADJUSTABLE_MARKET_VALUE` | YES | mv_end_eur | mv_log_last_horizon; mv_recent_change_horizon; mv_vs_prior_peak_horizon; mv_observed_horizon  (primary source) |

**Transfer state**

| Column | Role | Normalizable | Source | Why it exists / what it builds |
|---|---|:-:|---|---|
| `tm_prior_paid_transfer_count` | `CONSTRUCTION_ONLY` | no | tm_prior_paid_transfer_count | prior_paid_transfers_horizon |
| `tm_prior_max_fee_eur` | `CONSTRUCTION_ONLY` | no | tm_prior_max_fee_eur | prior_max_paid_transfer_fee_log_horizon |

**Injury**

| Column | Role | Normalizable | Source | Why it exists / what it builds |
|---|---|:-:|---|---|
| `inj_days_out` | `CONSTRUCTION_ONLY` | no | inj_days_out | inj_days_out_horizon |

**Age / height**

| Column | Role | Normalizable | Source | Why it exists / what it builds |
|---|---|:-:|---|---|
| `birthday` | `CONSTRUCTION_ONLY` | no | Birthday | age_at_first_observed_rs |
| `height_cm_row` | `CONSTRUCTION_ONLY` | no | Height | height_cm |

`acc_clean_sheets` (source `Clean sheets`, role `AUDIT`) appears **only in the four GK files**. It is the raw clean-sheet count, kept for auditability; the converter never reads it.

`final_class` (the frozen target) appears as the **last column** of every PRE file. See III.4g.

## III.3 Position-specific football-statistic content

| Position | Pool features | football-statistic columns | of which PCT | of which AVG | of which PAdj | Total PRE cols |
|---|---:|---:|---:|---:|---:|---:|
| GK | 12 | 15 | 4 | 1 | 0 | 39 |
| DEF | 21 | 21 | 6 | 0 | 2 | 44 |
| MID | 23 | 23 | 5 | 0 | 2 | 46 |
| FWD | 21 | 21 | 5 | 0 | 1 | 44 |

Every one of these columns is a football statistic with role `ADJUSTABLE_PROFESSIONAL_METRIC` and **`normalization_allowed = YES`**: the original season-level Wyscout value under its natural name. There is no implementation prefix and no hidden immutable twin.

**The permission lists in III.3a and III.5 are the contract.** They are literal and complete. Do not infer eligibility from column naming, and do not expect a separate schema file — there is none in this package.

**The equivalent rule a program can apply**, which the converter uses and which agrees with those lists exactly: a PRE column is a football statistic — and therefore normalizable — if and only if it is **not** one of the 24 structural names listed in III.5.

### III.3a Every column whose VALUES may be normalized

This is the **literal, complete and authoritative permission list**, position by position. Every column named here carries

```
normalization_allowed = YES
```

and nothing outside this section plus the two market-value fields below may be changed. The same lists apply to all four horizon files of a position — a position has one PRE column set, and the four horizon files differ only in which Research-Season rows they contain. The `family` column is the metric's frozen aggregation family (PART V, Step A); `aggregated using` names the partner statistic that supplies its denominator or event weight, where it has one.

**GK — 15 football statistics, all with `normalization_allowed = YES`** (12 are GK POOL features; 3 are carried only as aggregation partners)

| # | PRE column | Normalizable | Family | Aggregated using | Role in the POOL |
|---:|---|:-:|---|---|---|
| 1 | `Save rate, %` | **YES** | PERCENTAGE | `Shots against per 90` x minutes_played / 90 | **POOL feature** |
| 2 | `Prevented goals per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 3 | `Conceded goals per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 4 | `xG against per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 5 | `clean_sheet_rate` | **YES** | clean_sheet_rate | `matches_played` (structural) | **POOL feature** |
| 6 | `Passes per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 7 | `Accurate short / medium passes, %` | **YES** | PERCENTAGE | `Short / medium passes per 90` x minutes_played / 90 | **POOL feature** |
| 8 | `Long passes per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 9 | `Average long pass length, m` | **YES** | EVENT-WEIGHTED AVERAGE | `Long passes per 90` x minutes_played / 90 | **POOL feature** |
| 10 | `Accurate long passes, %` | **YES** | PERCENTAGE | `Long passes per 90` x minutes_played / 90 | **POOL feature** |
| 11 | `Exits per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 12 | `Aerial duels won, %` | **YES** | PERCENTAGE | `Aerial duels per 90` x minutes_played / 90 | **POOL feature** |
| 13 | `Shots against per 90` | **YES** | PER90 | `minutes_played` | aggregation partner only |
| 14 | `Short / medium passes per 90` | **YES** | PER90 | `minutes_played` | aggregation partner only |
| 15 | `Aerial duels per 90` | **YES** | PER90 | `minutes_played` | aggregation partner only |

**DEF — 21 football statistics, all with `normalization_allowed = YES`** (21 are DEF POOL features; none is carried only as an aggregation partner)

| # | PRE column | Normalizable | Family | Aggregated using | Role in the POOL |
|---:|---|:-:|---|---|---|
| 1 | `PAdj Interceptions` | **YES** | PAdj | `minutes_played` | **POOL feature** |
| 2 | `PAdj Sliding tackles` | **YES** | PAdj | `minutes_played` | **POOL feature** |
| 3 | `Defensive duels per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 4 | `Defensive duels won, %` | **YES** | PERCENTAGE | `Defensive duels per 90` x minutes_played / 90 | **POOL feature** |
| 5 | `Shots blocked per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 6 | `Aerial duels per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 7 | `Aerial duels won, %` | **YES** | PERCENTAGE | `Aerial duels per 90` x minutes_played / 90 | **POOL feature** |
| 8 | `Passes per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 9 | `Accurate passes, %` | **YES** | PERCENTAGE | `Passes per 90` x minutes_played / 90 | **POOL feature** |
| 10 | `Progressive passes per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 11 | `Accurate progressive passes, %` | **YES** | PERCENTAGE | `Progressive passes per 90` x minutes_played / 90 | **POOL feature** |
| 12 | `Long passes per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 13 | `Accurate long passes, %` | **YES** | PERCENTAGE | `Long passes per 90` x minutes_played / 90 | **POOL feature** |
| 14 | `Progressive runs per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 15 | `Goals per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 16 | `xG per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 17 | `xA per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 18 | `Crosses per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 19 | `Accurate crosses, %` | **YES** | PERCENTAGE | `Crosses per 90` x minutes_played / 90 | **POOL feature** |
| 20 | `Touches in box per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 21 | `Yellow cards per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |

**MID — 23 football statistics, all with `normalization_allowed = YES`** (23 are MID POOL features; none is carried only as an aggregation partner)

| # | PRE column | Normalizable | Family | Aggregated using | Role in the POOL |
|---:|---|:-:|---|---|---|
| 1 | `Passes per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 2 | `Accurate passes, %` | **YES** | PERCENTAGE | `Passes per 90` x minutes_played / 90 | **POOL feature** |
| 3 | `Progressive passes per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 4 | `Long passes per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 5 | `Accurate long passes, %` | **YES** | PERCENTAGE | `Long passes per 90` x minutes_played / 90 | **POOL feature** |
| 6 | `Passes to penalty area per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 7 | `Crosses per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 8 | `xA per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 9 | `Assists per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 10 | `Smart passes per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 11 | `Dribbles per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 12 | `Successful dribbles, %` | **YES** | PERCENTAGE | `Dribbles per 90` x minutes_played / 90 | **POOL feature** |
| 13 | `Progressive runs per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 14 | `xG per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 15 | `Non-penalty goals per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 16 | `Shots per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 17 | `Defensive duels per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 18 | `Defensive duels won, %` | **YES** | PERCENTAGE | `Defensive duels per 90` x minutes_played / 90 | **POOL feature** |
| 19 | `PAdj Interceptions` | **YES** | PAdj | `minutes_played` | **POOL feature** |
| 20 | `PAdj Sliding tackles` | **YES** | PAdj | `minutes_played` | **POOL feature** |
| 21 | `Aerial duels per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 22 | `Aerial duels won, %` | **YES** | PERCENTAGE | `Aerial duels per 90` x minutes_played / 90 | **POOL feature** |
| 23 | `Yellow cards per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |

**FWD — 21 football statistics, all with `normalization_allowed = YES`** (21 are FWD POOL features; none is carried only as an aggregation partner)

| # | PRE column | Normalizable | Family | Aggregated using | Role in the POOL |
|---:|---|:-:|---|---|---|
| 1 | `Non-penalty goals per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 2 | `xG per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 3 | `Shots per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 4 | `Shots on target, %` | **YES** | PERCENTAGE | `Shots per 90` x minutes_played / 90 | **POOL feature** |
| 5 | `Touches in box per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 6 | `Offensive duels per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 7 | `xA per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 8 | `Assists per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 9 | `Passes to penalty area per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 10 | `Crosses per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 11 | `Dribbles per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 12 | `Successful dribbles, %` | **YES** | PERCENTAGE | `Dribbles per 90` x minutes_played / 90 | **POOL feature** |
| 13 | `Progressive runs per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 14 | `Aerial duels per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 15 | `Aerial duels won, %` | **YES** | PERCENTAGE | `Aerial duels per 90` x minutes_played / 90 | **POOL feature** |
| 16 | `Passes per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 17 | `Accurate passes, %` | **YES** | PERCENTAGE | `Passes per 90` x minutes_played / 90 | **POOL feature** |
| 18 | `Defensive duels per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |
| 19 | `Defensive duels won, %` | **YES** | PERCENTAGE | `Defensive duels per 90` x minutes_played / 90 | **POOL feature** |
| 20 | `PAdj Interceptions` | **YES** | PAdj | `minutes_played` | **POOL feature** |
| 21 | `Fouls suffered per 90` | **YES** | PER90 | `minutes_played` | **POOL feature** |

**Plus, in every one of the 16 files, the two market-value fields — also `normalization_allowed = YES`:**

| PRE column | Normalizable | What it is | What it builds |
|---|:-:|---|---|
| `mv_start_eur` | **YES** | the player's market value at the start of that competition-season, in EUR | the fallback source for the Research-Season market value, and through it `mv_log_last_horizon`, `mv_recent_change_horizon`, `mv_vs_prior_peak_horizon`, `mv_observed_horizon` |
| `mv_end_eur` | **YES** | the player's market value at the end of that competition-season, in EUR | the primary source for the same four features |

> The market value may be normalized with a **different** method and a **different** grouping from the football statistics. See the invariance note in PART V, Step D before choosing: a purely multiplicative rescaling cancels in the two MV development features.

**The three GK partner-only statistics.** Three of the 15 GK football statistics are not GK POOL features. They are carried because a GK percentage cannot be aggregated without its event volume:

```
Shots against per 90             supplies the denominator of  Save rate, %
Short / medium passes per 90     supplies the denominator of  Accurate short / medium passes, %
Aerial duels per 90              supplies the denominator of  Aerial duels won, %
```

They are ordinary football statistics and are **fully normalizable** — `normalization_allowed = YES` — exactly like every other statistic in the list. They simply do not appear as columns in `GK_*_RAW.csv`. Normalizing one of them is meaningful and intended: it changes the denominator the corresponding GK percentage is rebuilt from, and therefore changes that percentage in the POOL. There is no immutable copy of them anywhere, and the converter reads the partner out of the very column you may edit.

### III.3b The aggregation family of every football statistic

Every football statistic belongs to exactly one of five frozen families. The family decides how the statistic is consolidated from PRE rows to a Research Season, and then from Research Seasons to the horizon. **The arithmetic of each family is in PART V, Step A and Step C.** You never need to inspect the Python source or any schema file to find a metric's family: the complete assignment is below.

```
PER90                   minutes-weighted mean of a per-90 rate
PAdj                    identical arithmetic to PER90 (possession-adjusted per-90 rate)
PERCENTAGE              numerator / denominator reconstruction via a partner statistic
EVENT-WEIGHTED AVERAGE  mean weighted by the event volume of a partner statistic
clean_sheet_rate        matches-weighted mean of the stored rate  (GK only, one metric)
```

**GK**

```
PER90                    Prevented goals per 90
                         Conceded goals per 90
                         xG against per 90
                         Passes per 90
                         Long passes per 90
                         Exits per 90
                         Shots against per 90
                         Short / medium passes per 90
                         Aerial duels per 90
PAdj                     (none)
PERCENTAGE               Save rate, %
                         Accurate short / medium passes, %
                         Accurate long passes, %
                         Aerial duels won, %
EVENT-WEIGHTED AVERAGE   Average long pass length, m
clean_sheet_rate         clean_sheet_rate
```

**DEF**

```
PER90                    Defensive duels per 90
                         Shots blocked per 90
                         Aerial duels per 90
                         Passes per 90
                         Progressive passes per 90
                         Long passes per 90
                         Progressive runs per 90
                         Goals per 90
                         xG per 90
                         xA per 90
                         Crosses per 90
                         Touches in box per 90
                         Yellow cards per 90
PAdj                     PAdj Interceptions
                         PAdj Sliding tackles
PERCENTAGE               Defensive duels won, %
                         Aerial duels won, %
                         Accurate passes, %
                         Accurate progressive passes, %
                         Accurate long passes, %
                         Accurate crosses, %
EVENT-WEIGHTED AVERAGE   (none)
clean_sheet_rate         (none)
```

**MID**

```
PER90                    Passes per 90
                         Progressive passes per 90
                         Long passes per 90
                         Passes to penalty area per 90
                         Crosses per 90
                         xA per 90
                         Assists per 90
                         Smart passes per 90
                         Dribbles per 90
                         Progressive runs per 90
                         xG per 90
                         Non-penalty goals per 90
                         Shots per 90
                         Defensive duels per 90
                         Aerial duels per 90
                         Yellow cards per 90
PAdj                     PAdj Interceptions
                         PAdj Sliding tackles
PERCENTAGE               Accurate passes, %
                         Accurate long passes, %
                         Successful dribbles, %
                         Defensive duels won, %
                         Aerial duels won, %
EVENT-WEIGHTED AVERAGE   (none)
clean_sheet_rate         (none)
```

**FWD**

```
PER90                    Non-penalty goals per 90
                         xG per 90
                         Shots per 90
                         Touches in box per 90
                         Offensive duels per 90
                         xA per 90
                         Assists per 90
                         Passes to penalty area per 90
                         Crosses per 90
                         Dribbles per 90
                         Progressive runs per 90
                         Aerial duels per 90
                         Passes per 90
                         Defensive duels per 90
                         Fouls suffered per 90
PAdj                     PAdj Interceptions
PERCENTAGE               Shots on target, %
                         Successful dribbles, %
                         Aerial duels won, %
                         Accurate passes, %
                         Defensive duels won, %
EVENT-WEIGHTED AVERAGE   (none)
clean_sheet_rate         (none)
```

Family counts, as a cross-check on the lists above:

| Position | PER90 | PAdj | PERCENTAGE | EVENT-WEIGHTED AVERAGE | clean_sheet_rate | Total |
|---|---:|---:|---:|---:|---:|---:|
| GK | 9 | 0 | 4 | 1 | 1 | 15 |
| DEF | 13 | 2 | 6 | 0 | 0 | 21 |
| MID | 16 | 2 | 5 | 0 | 0 | 23 |
| FWD | 15 | 1 | 5 | 0 | 0 | 21 |

## III.4 Aggregation partners are ordinary normalizable statistics

Some percentages and averages are aggregated using another football statistic as their denominator or event-volume weight. Those partner statistics are **ordinary football-statistic columns and are fully normalization-eligible**. There is no separate immutable alias for them, and the converter has no hidden raw copy: it reads the partner out of the very column the researcher may edit.

### III.4a The complete percentage partner map

A percentage is **never** arithmetic-averaged. It is rebuilt from a numerator and a denominator, and the denominator comes from a partner statistic in the same PRE file. The denominator of one PRE row is always

```
den_row = PARTNER_STATISTIC_row  x  minutes_played_row / 90
```

There are exactly **ten** percentage metrics in the whole study. This is the complete map:

| # | Percentage metric | Partner statistic (the denominator) | Appears in |
|---:|---|---|---|
| 1 | `Save rate, %` | `Shots against per 90` | GK |
| 2 | `Accurate short / medium passes, %` | `Short / medium passes per 90` | GK |
| 3 | `Accurate long passes, %` | `Long passes per 90` | GK, DEF, MID |
| 4 | `Aerial duels won, %` | `Aerial duels per 90` | GK, DEF, MID, FWD |
| 5 | `Accurate passes, %` | `Passes per 90` | DEF, MID, FWD |
| 6 | `Accurate progressive passes, %` | `Progressive passes per 90` | DEF |
| 7 | `Accurate crosses, %` | `Crosses per 90` | DEF |
| 8 | `Defensive duels won, %` | `Defensive duels per 90` | DEF, MID, FWD |
| 9 | `Successful dribbles, %` | `Dribbles per 90` | MID, FWD |
| 10 | `Shots on target, %` | `Shots per 90` | FWD |

Every partner statistic in the right-hand column is itself a normalizable football-statistic column in the same PRE file (III.3a lists them). There is no immutable alias and the converter keeps no hidden raw copy, so a normalized partner genuinely changes the percentage it rebuilds.

Which of those partners is itself also a POOL feature of the same position:

| Partner statistic | Also a POOL feature of | Carried only as a partner in |
|---|---|---|
| `Shots against per 90` | (none) | GK |
| `Short / medium passes per 90` | (none) | GK |
| `Long passes per 90` | GK, DEF, MID | (none) |
| `Aerial duels per 90` | DEF, MID, FWD | GK |
| `Passes per 90` | GK, DEF, MID, FWD | (none) |
| `Progressive passes per 90` | DEF, MID | (none) |
| `Crosses per 90` | DEF, MID, FWD | (none) |
| `Defensive duels per 90` | DEF, MID, FWD | (none) |
| `Dribbles per 90` | MID, FWD | (none) |
| `Shots per 90` | MID, FWD | (none) |

### III.4b The complete event-weight map

Exactly **one** metric in the whole study is an event-weighted average:

| Metric | Weight statistic | Exact weight of one PRE row | Appears in |
|---|---|---|---|
| `Average long pass length, m` | `Long passes per 90` | `Long passes per 90` x `minutes_played` / 90 | GK |

The weight is **long-pass** volume, not total pass volume. This is deliberate and frozen: the mean length of a long pass must be weighted by how many long passes were played. Do not substitute `Passes per 90`.

At horizon level the same metric is weighted by the Research Season's reconstructed long-pass volume — see PART V, Step C, which gives the exact two-stage expression.

### III.4c The rate map

| Metric | Denominator | Exact aggregation | Appears in |
|---|---|---|---|
| `clean_sheet_rate` | `matches_played` (a fixed structural column) | `sum(clean_sheet_rate x matches_played) / sum(matches_played where the rate is non-null)` | GK |

### III.4d Every other football statistic

Everything that is not in III.4a, III.4b or III.4c is a `PER90` or `PAdj` metric and is weighted by `minutes_played` alone — no partner statistic is involved. `PAdj` (possession-adjusted) metrics use the **identical** arithmetic to `PER90`; the distinction is descriptive only.

### III.4e The three GK partner-only statistics

Three statistics are carried **only** because a goalkeeper percentage needs them as a denominator. They are football values, so they are normalizable, but they are not GK POOL features:

```
Shots against per 90             denominator of  Save rate, %
Short / medium passes per 90     denominator of  Accurate short / medium passes, %
Aerial duels per 90              denominator of  Aerial duels won, %
```

## III.4f `clean_sheet_rate` is a normalizable professional metric

`clean_sheet_rate` is a GK POOL feature and has its own editable column `clean_sheet_rate` in the four GK PRE files.

```
canonical (identity) value per PRE row :  Clean sheets / Matches played
aggregation                            :  sum(clean_sheet_rate * matches_played)
                                          / sum(matches_played)
```

The matches-weighted mean reproduces the frozen `sum(Clean sheets) / sum(Matches played)` **bit for bit** at Research-Season level, horizon level and trend level for all 135 goalkeepers at all four horizons -- verified. A researcher may therefore edit the rate directly and the aggregation will honour the edited value.

`acc_clean_sheets` (the raw count) is retained in the GK files as `AUDIT` metadata for auditability only. **The converter never reads it**, so a normalized rate can never be bypassed by a raw copy.

## III.4g The frozen target and audit metadata inside PRE

| Column | Role | Normalizable | MODEL_FEATURE | Purpose |
|---|---|:-:|:-:|---|
| `final_class` | `TARGET` | **no** | **no** | The frozen Q1 label, carried unchanged so Stage B needs no label artefact. Never normalized, never a predictor, never used to build any feature. Copied into the POOL only after the entire X vector exists. |
| `pos_career_label` | `AUDIT` | no | no | The frozen career-wide coarse position, carried so `pos_label_mismatch` needs no population artefact. |
| `pos_horizon` | `AUDIT` | no | no | The file's frozen cohort label. The converter **recomputes** the horizon position from `pos_row_coarse` and `minutes_played` and aborts on disagreement rather than trusting it. |
| `acc_clean_sheets` | `AUDIT` | no | no | Raw clean-sheet count, verification only; not read by the converter. |

`final_class` is constant per player within a file and totals 74 Superstar / 374 Elite / 1,653 Regular across the four cohorts of every horizon -- asserted by the verifier.

## III.5 The structural columns — every column whose VALUES may NOT be normalized

This is the **literal, complete and authoritative list of fixed columns**. Every column named here carries

```
normalization_allowed = NO
```

They may not be rescaled, re-centred, re-expressed, imputed, rounded or recoded. They are the identity, clock, context, exposure and target of each row, and the aggregation reads them as given. Several of them are available as **grouping keys** for your normalization method — league, season, Research-Season index, Tier, row position, minutes — which is a different thing from being transformable.

| # | Column | Role | Normalizable | What it is, and why it is fixed |
|---:|---|---|:-:|---|
| 1 | `wyscout_id` | `IDENTIFIER` | **NO** | The Wyscout player id. Player identity and the grouping key of every aggregation; changing it would change who the row is. |
| 2 | `player` | `IDENTIFIER` | **NO** | The player name, carried for human auditability. Copied to the POOL audit block; never a feature. |
| 3 | `pre_row_ordinal` | `IDENTIFIER` | **NO** | The source row order of this row inside the file. Provenance and a stable, reproducible ordering; it is a bookkeeping index, not a measurement. |
| 4 | `season_tag` | `TIME_INDEX` | **NO** | The calendar-season label of the row, e.g. `2019-2020`. Calendar identity. |
| 5 | `season_start_year` | `TIME_INDEX` | **NO** | The starting calendar year of the row, e.g. `2019`. Builds `rsN_calendar_year` and anchors `age_at_first_observed_rs` at 1 July of the RS1 year. |
| 6 | `research_season_index` | `TIME_INDEX` | **NO** | Which Research Season (1..5) this row belongs to. Defines horizon membership and the ordering of every trend; the whole clock depends on it. |
| 7 | `league` | `CONTEXT` | **NO** | The competition of the row, one of the eight universe competitions. Context, and a legitimate grouping key for normalization. Not consumed by PRE -> POOL. |
| 8 | `tier` | `CONTEXT` | **NO** | The frozen Tier of the competition (1 or 2). Builds `tier1_minutes_share_horizon` and `tier_direction_horizon`. Frozen here precisely so no external Tier file is needed. |
| 9 | `primary_position_raw` | `CONTEXT` | **NO** | The raw Wyscout primary-position text of the row, e.g. `RCB`. The source of `pos_row_coarse`. |
| 10 | `pos_row_coarse` | `CONTEXT` | **NO** | The coarse position of the row (GK / DEF / MID / FWD). Used to recompute and verify the horizon position and to build `pos_dominant_share`. |
| 11 | `pos_horizon` | `AUDIT` | **NO** | The frozen cohort label of the file. It is an audit column: the converter recomputes the horizon position from `pos_row_coarse` and `minutes_played` and aborts on disagreement rather than trusting it. |
| 12 | `pos_career_label` | `AUDIT` | **NO** | The frozen career-wide coarse position, carried so that `pos_label_mismatch` needs no external population artefact. |
| 13 | `acc_clean_sheets` | `AUDIT` | **NO** | The raw clean-sheet count of the row. **GK files only.** Retained for auditability; the converter never reads it, so a normalized `clean_sheet_rate` can never be bypassed by a raw copy. |
| 14 | `minutes_played` | `CONSTRUCTION_ONLY` | **NO** | League minutes played in that competition-season. The exposure weight of the whole study: it weights every PER90/PAdj mean, forms every percentage denominator and every event weight, and builds the participation features. It is exposure, not performance. |
| 15 | `matches_played` | `CONSTRUCTION_ONLY` | **NO** | League appearances in that competition-season. Builds `minutes_per_appearance_horizon` and is the denominator of `clean_sheet_rate`. |
| 16 | `league_season_available_minutes` | `CONSTRUCTION_ONLY` | **NO** | The frozen convention `max(Matches played) x 90` for that league-season, computed over all universe rows. The denominator of `minutes_share_horizon` and its relatives. |
| 17 | `birthday` | `CONSTRUCTION_ONLY` | **NO** | Date of birth. The only source of `age_at_first_observed_rs`. |
| 18 | `height_cm_row` | `CONSTRUCTION_ONLY` | **NO** | Height in cm as recorded on that row. The source of `height_cm`. A physical profile attribute, not a performance measurement. |
| 19 | `inj_days_out` | `CONSTRUCTION_ONLY` | **NO** | Days out injured in that player-season. Builds `inj_days_out_horizon`. |
| 20 | `tm_prior_paid_transfer_count` | `CONSTRUCTION_ONLY` | **NO** | The time-valid cumulative count of prior paid permanent transfers at that season cutoff. Builds `prior_paid_transfers_horizon`. Already a frozen state; no future transfer can enter it. |
| 21 | `tm_prior_max_fee_eur` | `CONSTRUCTION_ONLY` | **NO** | The time-valid running maximum prior paid transfer fee in EUR at the same cutoff. Builds `prior_max_paid_transfer_fee_log_horizon`. 0, never null, when none exists. |
| 22 | `final_class` | `TARGET` | **NO** | The frozen target: `Regular` / `Elite` / `Superstar`. Carried so Stage B needs no label file. **Never normalized, never a predictor, never used to build any feature.** |

`acc_clean_sheets` exists only in the four GK files, so a GK PRE file has **22** fixed columns and a DEF / MID / FWD PRE file has **21**.

### The 24-name structural set

The two market-value columns sit structurally alongside this metadata but are **normalizable** — they are the only non-football columns that are. The 24 structural names, which is the set the converter uses to tell a football statistic from everything else, are therefore the 22 fixed columns above **plus** `mv_start_eur` and `mv_end_eur`:

```
wyscout_id                        player                            pre_row_ordinal
season_tag                        season_start_year                 research_season_index
league                            tier                              primary_position_raw
pos_row_coarse                    pos_horizon                       pos_career_label
acc_clean_sheets                  minutes_played                    matches_played
league_season_available_minutes   birthday                          height_cm_row
inj_days_out                      tm_prior_paid_transfer_count      tm_prior_max_fee_eur
mv_start_eur                      mv_end_eur                        final_class
```

```
any PRE column in the 24-name set, except mv_start_eur / mv_end_eur  ->  FIXED
mv_start_eur, mv_end_eur                                             ->  NORMALIZABLE
any other PRE column                                                 ->  NORMALIZABLE
                                            (it is a football statistic; see III.3a)
```

There is no third category and no exception.

## III.6 What PRE deliberately does NOT contain

```
trend_* / *_trend_horizon           every development feature
minutes_share_horizon and friends   every horizon-level aggregate
mv_log_last_horizon, mv_recent_*    every horizon market-value feature
tier_direction_horizon              every horizon tier feature
pos_dominant_share                  recomputed, not stored
metrics of other positions          a GK PRE has no dribbling, a FWD PRE no save rate
any column-name prefix              retired; PRE uses natural football-statistic names
the other ~100 Combined Data columns that no final feature needs
```

No aggregated feature and no horizon-level value is stored in PRE, so a PRE file cannot degenerate into a copy of its POOL. There are exactly three deliberate exceptions, all documented in III.4g, and none of them is a predictor:

```
final_class        the frozen TARGET, carried so Stage B needs no label file.
                   Never normalized, never a feature. Copied to the POOL LAST.
pos_career_label   AUDIT, carried so pos_label_mismatch needs no population artefact.
pos_horizon        AUDIT, the file cohort label. The converter RECOMPUTES the horizon
                   position from pos_row_coarse and minutes_played and aborts on
                   disagreement rather than trusting it.
```

# PART IV — The normalization contract

## IV.1 The rule

```
MAY change   : the VALUES of any football-statistical column
               the VALUES of mv_start_eur and mv_end_eur

MAY NOT      : add, remove or rename columns
               add or remove rows
               create a different PRE schema or a different set of files
               change player membership
               change horizon membership
               change the position cohort
               change season / league / Research-Season structure
               change metadata, structural or context fields
               change the target
```

After normalization the returned PRE files must have **exactly the same filenames, the same rows in the same order, and the same columns in the same order.** The researcher may work on copies for safety; what comes back has the canonical schema.

## IV.2 Role table

| PRE role | May values change? | May rows change? | Purpose |
|---|:-:|:-:|---|
| `ADJUSTABLE_PROFESSIONAL_METRIC` | **YES** | NO | Every football performance / statistical value, whether it is a final POOL feature, an aggregation partner, or both. |
| `ADJUSTABLE_MARKET_VALUE` | **YES** | NO | The two season-level market-value observations. May use a different method and a different grouping from the professional metrics. |
| `IDENTIFIER` | NO | NO | Who the row is, and the source ordering. |
| `TIME_INDEX` | NO | NO | Calendar season and Research-Season index. Available as a normalization grouping key. |
| `CONTEXT` | NO | NO | Competition, Tier, row-level position. Available as grouping keys. |
| `CONSTRUCTION_ONLY` | NO | NO | Minutes, matches, available minutes, DOB, height, injury state, transfer state. Exposure and profile, not performance. |
| `AUDIT` | NO | NO | `pos_horizon`, `pos_career_label`, `acc_clean_sheets`. |
| `TARGET` | NO | NO | `final_class`. |

Column-instance counts across all 16 files:

| Role | Column instances | normalization_allowed |
|---|---:|---|
| `ADJUSTABLE_MARKET_VALUE` | 32 | TRUE |
| `ADJUSTABLE_PROFESSIONAL_METRIC` | 320 | TRUE |
| `AUDIT` | 36 | FALSE |
| `CONSTRUCTION_ONLY` | 128 | FALSE |
| `CONTEXT` | 64 | FALSE |
| `IDENTIFIER` | 48 | FALSE |
| `TARGET` | 16 | FALSE |
| `TIME_INDEX` | 48 | FALSE |
| **total** | **692** | **352 TRUE** |

Per file:

| PRE file | Normalizable | Fixed | Total |
|---|---:|---:|---:|
| `RS1_GK_PRE.csv` | 17 | 22 | 39 |
| `RS1_DEF_PRE.csv` | 23 | 21 | 44 |
| `RS1_MID_PRE.csv` | 25 | 21 | 46 |
| `RS1_FWD_PRE.csv` | 23 | 21 | 44 |
| `RS1_2_GK_PRE.csv` | 17 | 22 | 39 |
| `RS1_2_DEF_PRE.csv` | 23 | 21 | 44 |
| `RS1_2_MID_PRE.csv` | 25 | 21 | 46 |
| `RS1_2_FWD_PRE.csv` | 23 | 21 | 44 |
| `RS1_3_GK_PRE.csv` | 17 | 22 | 39 |
| `RS1_3_DEF_PRE.csv` | 23 | 21 | 44 |
| `RS1_3_MID_PRE.csv` | 25 | 21 | 46 |
| `RS1_3_FWD_PRE.csv` | 23 | 21 | 44 |
| `RS1_5_GK_PRE.csv` | 17 | 22 | 39 |
| `RS1_5_DEF_PRE.csv` | 23 | 21 | 44 |
| `RS1_5_MID_PRE.csv` | 25 | 21 | 46 |
| `RS1_5_FWD_PRE.csv` | 23 | 21 | 44 |

## IV.3 The method is intentionally OPEN

> Any transformation may be applied to the columns listed in **III.3a** (every football statistic of the position, plus `mv_start_eur` and `mv_end_eur`), using any immutable PRE context fields the researcher considers appropriate, provided the PRE schema, row topology, missingness semantics and immutable fields are preserved.

A researcher may choose any transformation, reference period, grouping strategy, scale or anchor, and may use immutable context such as calendar season, league, position, Tier or Research-Season index. **No axis is mandated** — `league x position x season` is not prescribed, and neither is z-scoring, ratio-to-mean, percentiling, a rolling anchor or any era/league/position mean. The professional metrics and the market value may use different methods and different axes.

`COMBINED DATA` is available at Stage A precisely so that reference distributions over the wider population can be built if the chosen method needs them.

## IV.4 Invariants — true regardless of method

```
filename                  number of rows            number of columns
column names              column order              row order
player identity           player membership         row membership
competition / league      calendar season           research_season_index
horizon membership        position cohort           row-level position / context
minutes                   appearances               available minutes
Tier identity             transfer-history state    injury state
DOB / age source          height source             audit identity
target
```

**Normalization changes values, not table topology.**

**Missingness mask, preserved by default:**

```
observed value  ->  may receive a transformed value
missing value   ->  remains missing
```

If a future researcher wants imputation, that is a **separate methodological intervention** and must be documented as such. It is not normalization.

---

# PART V — The exact PRE → POOL transformation

This part is operational: a researcher can implement the final pool from this section and PART VI alone, and that claim is tested — an implementation written from this document only, with no access to the converter or to any contract CSV, reproduces all 16 POOL files byte-identically. The supplied `build_pool_from_pre_agg.py` is the reference implementation of exactly these rules, and it **reads nothing but the one PRE CSV it is given**.

Where a rounding is stated, it is part of the frozen definition: apply it exactly, and apply it nowhere else. Every feature without a stated rounding is **unrounded**.

## V.0 Index of every non-professional final feature

The professional features are the football statistics of the position (III.3a gives each one's family) and the trends (Step G gives each one's source and rule). Everything else in a POOL file is listed here, once, with its source PRE fields, its exact rule, its rounding, the horizons it exists in, and when it is null. **This table plus III.3a plus Step G plus PART VI is the complete feature contract.**

| Final column | MODEL_FEATURE | Source PRE fields | Rule | Rounding | Horizons | Null when |
|---|:-:|---|---|---|---|---|
| `wyscout_id` | NO | `wyscout_id` | copied through; the row key | none | all | never |
| `player` | NO | `player`, `minutes_played` | the `player` value of the highest-minutes row of the LAST horizon Research Season | none | all | never |
| `pos_horizon` | NO | `pos_row_coarse`, `minutes_played` | the coarse position with the greatest total minutes over the horizon (Step B); verified equal to the file cohort | none | all | never |
| `pos_dominant_share` | NO | `pos_row_coarse`, `minutes_played` | that position's minutes / the player's total horizon minutes | **6 dp** | all | never |
| `pos_label_mismatch` | NO | `pos_horizon`, `pos_career_label` | `int(pos_horizon != pos_career_label)` | none (0/1) | all | never |
| `mv_observed_horizon` | NO | `mv_end_eur`, `mv_start_eur`, `minutes_played` | the count of horizon Research Seasons with an observed market value (Step D) | none (integer) | all | never — 0 when none |
| `rsN_calendar_year` | NO | `season_start_year`, `research_season_index` | the `season_start_year` of the Nth horizon Research Season, read off the actual rows and **never** computed as `rs1 + k` | none (integer) | one column per RS in the horizon | never |
| `age_at_first_observed_rs` | YES | `birthday`, `season_start_year` | `(1 July of the RS1 calendar year - birthday).days / 365.25`; `birthday` from the highest-minutes row of **RS1**, so the value is identical for the same player in all four horizon files | **6 dp** | all | `birthday` is missing or unparseable |
| `height_cm` | YES | `height_cm_row`, `minutes_played` | `height_cm_row` of the highest-minutes row of the Research Season with the greatest total minutes in the horizon | none | all | `height_cm_row` is missing or <= 0 |
| `minutes_share_horizon` | YES | `minutes_played`, `league_season_available_minutes` | `min( sum(minutes_played) / sum(league_season_available_minutes), 1.05 )` over the whole horizon | **6 dp** | all | the available-minutes total is 0 |
| `minutes_per_appearance_horizon` | YES | `minutes_played`, `matches_played` | `sum(minutes_played) / sum(matches_played)` over the whole horizon | **4 dp** | all | the matches total is 0 |
| `weakest_season_minutes_share_horizon` | YES | `minutes_played`, `league_season_available_minutes`, `research_season_index` | per Research Season `clip(sum(minutes)/sum(available), 0, 1.05)`, then the **minimum** over the horizon Research Seasons | **6 dp** | RS1-2, RS1-3, RS1-5 | never in practice |
| `mv_log_last_horizon` | YES | `mv_end_eur`, `mv_start_eur`, `minutes_played`, `research_season_index` | `log(MV of the LAST horizon Research Season)`, where the Research-Season MV is `mv_end_eur` of the highest-minutes row, falling back to `mv_start_eur` of that same row when null or <= 0 | **6 dp** | all | the last Research Season has no usable market value |
| `mv_recent_change_horizon` | YES | `mv_end_eur`, `mv_start_eur`, `minutes_played`, `research_season_index` | `log(MV of last RS) - log(MV of the immediately previous RS)` | none | RS1-2, RS1-3, RS1-5 | either of the two Research Seasons is unobserved |
| `mv_vs_prior_peak_horizon` | YES | `mv_end_eur`, `mv_start_eur`, `minutes_played`, `research_season_index` | `log(MV of last RS) - log(max MV over ALL earlier observed horizon RS)` | none | RS1-3, RS1-5 only — omitted at RS1-2, where it would equal `mv_recent_change_horizon` | the last RS is unobserved, or no earlier RS is observed |
| `prior_paid_transfers_horizon` | YES | `tm_prior_paid_transfer_count`, `minutes_played`, `research_season_index` | the value on the highest-minutes row of the **LAST** horizon Research Season; already a time-valid cumulative count at that season cutoff | none | all | the source value is missing (does not occur; 0 when none) |
| `prior_max_paid_transfer_fee_log_horizon` | YES | `tm_prior_max_fee_eur`, `minutes_played`, `research_season_index` | `log1p(value on the highest-minutes row of the LAST horizon Research Season)`; `log1p` so a fee of 0 maps to 0 | **6 dp** | all | the source value is missing or negative |
| `inj_days_out_horizon` | YES | `inj_days_out`, `minutes_played`, `research_season_index` | per Research Season take `inj_days_out` of the highest-minutes row, then **sum** over the horizon Research Seasons | none | all | never — 0 when none |
| `tier1_minutes_share_horizon` | YES | `minutes_played`, `tier` | `sum(minutes_played where tier == 1) / sum(minutes_played)` over the whole horizon, using the `tier` already frozen in each PRE row | **6 dp** | all | the horizon minutes total is 0 |
| `tier_direction_horizon` | YES | `tier`, `minutes_played`, `research_season_index` | the main Tier (highest-minutes row) of the FIRST horizon Research Season compared with the LAST: `+1` if 2 -> 1, `-1` if 1 -> 2, `0` otherwise | none (literal +1 / 0 / -1) | RS1-2, RS1-3, RS1-5 | never |
| `minutes_share_trend_horizon` | YES | `minutes_played`, `league_season_available_minutes`, `research_season_index` | Form A on the per-Research-Season **unrounded** `clip(sum(minutes)/sum(available), 0, 1.05)` | none | RS1-2, RS1-3, RS1-5 | any horizon Research-Season share is missing |
| `final_class` | NO (TARGET) | `final_class` | copied from the PRE rows of the player, after the whole X vector exists; constant per player | none | all | never — a missing label is a fatal error |

> **No rounding other than the ones named above.** Every professional level feature, every trend, `height_cm`, `mv_recent_change_horizon`, `mv_vs_prior_peak_horizon`, `prior_paid_transfers_horizon` and `inj_days_out_horizon` are written **unrounded**. Adding a rounding where none is specified will break byte-identity.

## Step A — Build `player × Research Season` professional values

Group the PRE rows of a player by `research_season_index` and consolidate each group to one value per metric, using the metric's frozen family.

### PER90 and PAdj

```
value_RS = sum(m * minutes_played) / sum(minutes_played where m is non-null)
```

PAdj (possession-adjusted) metrics use the identical minutes-weighted rule — there is no separate PAdj treatment.

### PERCENTAGE — denominator reconstruction

```
den_row = PARTNER_STATISTIC_row * minutes_played_row / 90
num_RS  = sum( pct_row / 100 * den_row )
den_RS  = sum( den_row  where pct_row is non-null )
value_RS = 100 * num_RS / den_RS            (null if den_RS is 0 or undefined)
```

**Never arithmetic-average percentages.** The partner statistic that supplies the denominator is itself a normalizable column in the same PRE file (see the partner map in III.4), so a normalized partner genuinely changes the result. Keep `num_RS` and `den_RS`: Step C needs them.

### EVENT-WEIGHTED AVERAGE

```
w_row    = WEIGHT_STATISTIC_row * minutes_played_row / 90
value_RS = sum(value_row * w_row) / sum(w_row where value_row is non-null)
```

`Average long pass length, m` is weighted by **long-pass** volume, not by total pass volume: its weight statistic is `Long passes per 90`. This is the frozen correction.

**Also consolidate the weight statistic itself**, minutes-weighted like any PER90 metric, and keep it — Step C needs it to build the horizon-level weight:

```
weight_per90_RS = sum(WEIGHT_STATISTIC_row * minutes_played_row)
                  / sum(minutes_played_row where WEIGHT_STATISTIC_row is non-null)
```

### `clean_sheet_rate` — matches-weighted mean of the stored rate

```
den_row  = matches_played_row
num_RS   = sum( clean_sheet_rate_row * den_row )
den_RS   = sum( den_row  where clean_sheet_rate_row is non-null )
value_RS = num_RS / den_RS                  (null if den_RS is 0 or undefined)
```

**Read the rate from the `clean_sheet_rate` column.** Do **not** rebuild it from `acc_clean_sheets`: that column is audit metadata and is never read, precisely so that a normalized rate cannot be bypassed by a raw count. Keep `num_RS` and `den_RS`: Step C needs them.

Under the identity branch (no normalization) the stored rate is `Clean sheets / Matches played` for that row, and this matches-weighted mean reproduces the frozen `sum(Clean sheets) / sum(Matches played)` bit for bit — verified at Research-Season, horizon and trend level for all 135 goalkeepers at all four horizons.

### Exposure accumulators

```
minutes_played, matches_played, league_season_available_minutes
     ->  plain sum over the rows of the Research Season
```

### Research-Season attributes

`player`, `birthday`, `height_cm_row`, `mv_start_eur`, `mv_end_eur`, `tm_prior_paid_transfer_count`, `tm_prior_max_fee_eur`, `inj_days_out`, `season_start_year` and the main `tier` are taken from the **highest-`minutes_played` row of that Research Season**. Verified: there is **no tie** on maximum minutes in any player-Research-Season anywhere in the universe, so this selection is unambiguous.

Two of those attributes are then read at a specific Research Season, and it matters which:

```
birthday, season_start_year  ->  taken at the FIRST horizon Research Season (RS1)
                                 (age anchor, and rs1_calendar_year)
player (the audit column)    ->  taken at the LAST horizon Research Season
tm_prior_* (transfer state)  ->  taken at the LAST horizon Research Season
tier_main first / last       ->  the first and last horizon Research Seasons
height_cm_row                ->  the Research Season with the greatest season_minutes
```

Also compute per Research Season:

```
season_minutes       = sum(minutes_played)
season_matches       = sum(matches_played)
season_avail_minutes = sum(league_season_available_minutes)
tier1_minutes        = sum(minutes_played where tier == 1)
minutes_share        = clip(season_minutes / season_avail_minutes, 0, 1.05)
```

## Step B — Determine the horizon position

```
for each player:
    sum minutes_played by pos_row_coarse over ALL PRE rows of the horizon
    pos_horizon = the coarse position with the greatest total minutes
    pos_dominant_share = round(that total / the player total, 6)
```

Tie-break, in order: total minutes descending, then minutes in the **last** horizon Research Season descending, then `GK > DEF > MID > FWD`. **Zero ties occur at any horizon.**

The coarse mapping is frozen:

```
GK                                         -> GK
CB LCB RCB LCB3 RCB3 LB RB LB5 RB5 LWB RWB -> DEF
DMF LDMF RDMF CMF LCMF RCMF LCMF3 RCMF3
  RMF LMF AMF LAMF RAMF                    -> MID
LW RW LWF RWF CF SS                        -> FWD
```

**The cohort is already fixed by the PRE file**, so there is nothing to partition: a PRE file contains one position only. This step therefore serves as an independent *verification* — the converter recomputes `pos_horizon` from PRE and aborts if any player does not resolve to the file's position — and it produces `pos_dominant_share`, which is not stored in PRE. **Do not use the career-wide target-side position as a predictor**; it enters only as the audit flag `pos_label_mismatch`, at the final target join.

Cohort counts, identical in PRE and POOL:

| Horizon | GK | DEF | MID | FWD | Total |
|---|---:|---:|---:|---:|---:|
| RS1 | 135 | 795 | 681 | 490 | 2101 |
| RS1-2 | 135 | 804 | 664 | 498 | 2101 |
| RS1-3 | 135 | 801 | 658 | 507 | 2101 |
| RS1-5 | 135 | 812 | 655 | 499 | 2101 |

## Step C — Build the horizon LEVEL features

### Professional level

Aggregate the Step-A Research-Season values across the horizon with the same family rule, now weighted at Research-Season level:

```
PER90 / PAdj : sum(value_RS * season_minutes) / sum(season_minutes where value_RS non-null)
PCT          : 100 * sum(num_RS) / sum(den_RS)
AVG          : weight_RS = weight_per90_RS * season_minutes / 90
                            (weight_per90_RS is the consolidated weight statistic from
                             Step A, NOT the raw per-row value)
               value = sum(value_RS * weight_RS) / sum(weight_RS where value_RS non-null)
clean_sheet_rate : sum(num_RS) / sum(den_RS)
                   i.e. sum(rate_RS * matches_RS) / sum(matches_RS), matches-weighted
```

### Participation

```
minutes_share_horizon          = round(min(sum(minutes_played) /
                                           sum(league_season_available_minutes), 1.05), 6)
minutes_per_appearance_horizon = round(sum(minutes_played) / sum(matches_played), 4)
```

`league_season_available_minutes` is the frozen convention `max(Matches played) × 90` for that league-season, computed over **all** universe rows and **summed across the rows of a Research Season** — so a two-competition season sums two competitions' available minutes. Do not redesign this; the 1.05 clip is part of it.

### Weakest-season participation — multi-season horizons only

```
weakest_season_minutes_share_horizon = round(min over horizon RS of minutes_share, 6)
```

### Injury

```
inj_days_out_horizon = sum over horizon Research Seasons of inj_days_out
```

### Tier exposure

```
tier1_minutes_share_horizon = round(sum(tier1_minutes) / sum(season_minutes), 6)
```

### Age

```
age_at_first_observed_rs = round(( 1 July of rs1_calendar_year - birthday ).days / 365.25, 6)
```

`birthday` from the highest-minutes row of RS1. **Anchored at RS1, therefore identical for the same player in all four horizon files.** Never averaged, never rounded to an integer. Do not redefine RS1 as the true career debut — see the left-truncation note in I.4.

### Height

```
height_cm = height_cm_row of the highest-minutes row of the Research Season with the
            greatest season_minutes inside the horizon;  null if <= 0
```

## Step D — Build the market-value features

Within-Research-Season selection, then horizon construction:

```
per Research Season:
    take mv_end_eur of the highest-minutes row
    if it is null or <= 0, fall back to mv_start_eur of that row
    if that is also null or <= 0, the Research Season has no observed market value
```

```
mv_observed_horizon      = number of horizon Research Seasons with an observed value
mv_log_last_horizon      = round(log(value of the LAST horizon RS), 6)
                           null when the last RS has no observed value

multi-season horizons:
mv_recent_change_horizon = log(MV of last RS) - log(MV of the immediately previous RS)
                           null unless BOTH are observed

RS1-3 and RS1-5 only:
mv_vs_prior_peak_horizon = log(MV of last RS) - log(max MV over all EARLIER observed RS)
                           null when the last RS is unobserved or no earlier RS is observed
```

`mv_vs_prior_peak_horizon` is **omitted at RS1–2**, where it is element-wise identical to `mv_recent_change_horizon` (only one prior Research Season exists). Do **not** recreate the superseded `mv_log_growth` feature.

### A property worth knowing before choosing an MV normalization

`mv_recent_change_horizon` and `mv_vs_prior_peak_horizon` are **differences of logarithms**, so they are **invariant to any transformation that multiplies every market value by the same factor**. The mutability test demonstrates this directly: doubling `mv_end_eur` for a sample of players moved `mv_log_last_horizon` for 37–39 of 40 of them but moved `mv_recent_change_horizon` for only 1–3, because the factor cancels in the difference wherever both Research Seasons use the perturbed column.

The cases that **did** move are the ones where the fallback was live: one of the two Research Seasons had no usable `mv_end_eur` and fell back to `mv_start_eur`, which the test did not perturb, so the factor no longer cancelled. The same logic explains why `mv_log_last_horizon` did not move for every sampled player.

Two consequences for a future researcher:

* a **purely multiplicative** MV normalization (a constant deflator, a single index level) changes only the MV **level** feature, not the two MV **development** features;
* a normalization whose factor **varies across Research Seasons** — which is what an era or inflation adjustment usually is — changes all three. That is the intended behaviour, not a defect, but it should be a deliberate choice rather than a surprise.

Nothing here prescribes a method. It is stated so the consequences of a choice are visible before it is made.

## Step E — Build the transfer-history features

```
prior_paid_transfers_horizon             = tm_prior_paid_transfer_count of the highest-minutes
                                           row of the LAST horizon Research Season
prior_max_paid_transfer_fee_log_horizon  = round(log1p(tm_prior_max_fee_eur of that same row), 6)
```

Both source fields are **already time-valid cumulative states** at that season's `transfer_history_cutoff` (= season start + 2 months): a count and a running maximum over permanent transfers with a positive fee dated at or before the cutoff, 0 (never null) when none exists. **No future transfer information can enter.** PRE preserves this state rather than re-importing `transfers.csv`; that is exactly what the current source representation is.

## Step F — Tier direction — multi-season horizons only

```
1. main tier of the FIRST observed horizon Research Season
     = tier of that Research Season's highest-minutes row
2. main tier of the LAST observed horizon Research Season, the same way
3. encode:
      tier_direction_horizon = +1   if first == 2 and last == 1   (Tier 2 -> Tier 1)
                               -1   if first == 1 and last == 2   (Tier 1 -> Tier 2)
                                0   otherwise                      (stable)
```

The literal encoding is `{+1, 0, -1}`.

## Step G — Professional development

**No professional trend exists at RS1.** For multi-season horizons:

```
trend(x) = value in the last observed Research Season
           - mean( value over the earlier observed Research Seasons )

null if fewer than two Research Seasons, or if ANY horizon Research-Season value is missing
```

The per-Research-Season sequence is the Step-A value, reconstructed the same way: percentages from `100 * num_RS / den_RS`, `clean_sheet_rate` from its two accumulators, everything else the consolidated value.

### The complete professional trend map

There are **17 professional trend columns** across the four positions. For each one: the final POOL column, the PRE statistic its per-Research-Season sequence is built from, how that sequence is built, the horizons in which the column exists, and the missingness rule. Nothing else is needed to reproduce any trend.

**GK — 4 professional trends**

| Final trend column | Source PRE statistic | Per-Research-Season sequence | Exists in horizons | Null when |
|---|---|---|---|---|
| `trend_save_rate` | `Save rate, %` | per RS `100 * num_RS / den_RS` (Step A percentage reconstruction), then Form A | RS1-2, RS1-3, RS1-5 | any horizon Research-Season value is missing |
| `trend_clean_sheet_rate` | `clean_sheet_rate` | per RS `num_RS / den_RS` (matches-weighted rate), then Form A | RS1-2, RS1-3, RS1-5 | any horizon Research-Season value is missing |
| `trend_avg_long_pass_length` | `Average long pass length, m` | per RS the event-volume weighted mean (Step A), then Form A | RS1-2, RS1-3, RS1-5 | any horizon Research-Season value is missing |
| `trend_exits` | `Exits per 90` | per RS the minutes-weighted mean (Step A), then Form A | RS1-2, RS1-3, RS1-5 | any horizon Research-Season value is missing |

**DEF — 5 professional trends**

| Final trend column | Source PRE statistic | Per-Research-Season sequence | Exists in horizons | Null when |
|---|---|---|---|---|
| `trend_padj_interceptions` | `PAdj Interceptions` | per RS the minutes-weighted mean (Step A), then Form A | RS1-2, RS1-3, RS1-5 | any horizon Research-Season value is missing |
| `trend_aerial_won_pct` | `Aerial duels won, %` | per RS `100 * num_RS / den_RS` (Step A percentage reconstruction), then Form A | RS1-2, RS1-3, RS1-5 | any horizon Research-Season value is missing |
| `trend_progressive_passes` | `Progressive passes per 90` | per RS the minutes-weighted mean (Step A), then Form A | RS1-2, RS1-3, RS1-5 | any horizon Research-Season value is missing |
| `trend_xa` | `xA per 90` | per RS the minutes-weighted mean (Step A), then Form A | RS1-2, RS1-3, RS1-5 | any horizon Research-Season value is missing |
| `trend_defensive_duels_won_pct` | `Defensive duels won, %` | per RS `100 * num_RS / den_RS` (Step A percentage reconstruction), then Form A | RS1-2, RS1-3, RS1-5 | any horizon Research-Season value is missing |

**MID — 4 professional trends**

| Final trend column | Source PRE statistic | Per-Research-Season sequence | Exists in horizons | Null when |
|---|---|---|---|---|
| `trend_progressive_passes` | `Progressive passes per 90` | per RS the minutes-weighted mean (Step A), then Form A | RS1-2, RS1-3, RS1-5 | any horizon Research-Season value is missing |
| `trend_xa` | `xA per 90` | per RS the minutes-weighted mean (Step A), then Form A | RS1-2, RS1-3, RS1-5 | any horizon Research-Season value is missing |
| `trend_xg` | `xG per 90` | per RS the minutes-weighted mean (Step A), then Form A | RS1-2, RS1-3, RS1-5 | any horizon Research-Season value is missing |
| `trend_padj_interceptions` | `PAdj Interceptions` | per RS the minutes-weighted mean (Step A), then Form A | RS1-2, RS1-3, RS1-5 | any horizon Research-Season value is missing |

**FWD — 4 professional trends**

| Final trend column | Source PRE statistic | Per-Research-Season sequence | Exists in horizons | Null when |
|---|---|---|---|---|
| `trend_xg` | `xG per 90` | per RS the minutes-weighted mean (Step A), then Form A | RS1-2, RS1-3, RS1-5 | any horizon Research-Season value is missing |
| `trend_touches_in_box` | `Touches in box per 90` | per RS the minutes-weighted mean (Step A), then Form A | RS1-2, RS1-3, RS1-5 | any horizon Research-Season value is missing |
| `trend_xa` | `xA per 90` | per RS the minutes-weighted mean (Step A), then Form A | RS1-2, RS1-3, RS1-5 | any horizon Research-Season value is missing |
| `trend_dribbles` | `Dribbles per 90` | per RS the minutes-weighted mean (Step A), then Form A | RS1-2, RS1-3, RS1-5 | any horizon Research-Season value is missing |

**The Form A formula, identical for all 17:**

```
trend(x) = x(last observed horizon Research Season)
           - mean( x over ALL earlier observed horizon Research Seasons )

null if the horizon has fewer than two Research Seasons   (so: never at RS1)
null if ANY horizon Research-Season value of x is missing  (no partial means)
no rounding is applied
```

`mean` is the plain arithmetic mean of the earlier values — **not** minutes-weighted. At RS1-2 there is exactly one earlier Research Season, so the trend is `last - previous`.

### Two non-professional trends, built the same way

| Final column | Source | Per-Research-Season sequence | Exists in horizons | Null when |
|---|---|---|---|---|
| `minutes_share_trend_horizon` | `minutes_played`, `league_season_available_minutes` | per RS `clip(sum(minutes_played) / sum(league_season_available_minutes), 0, 1.05)` — the **unrounded** share | RS1-2, RS1-3, RS1-5 | any horizon Research-Season share is missing |
| `mv_recent_change_horizon` | `mv_end_eur`, `mv_start_eur` | not Form A — see Step D: `log(MV of last RS) - log(MV of the previous RS)` | RS1-2, RS1-3, RS1-5 | either of the two Research Seasons has no observed market value |

### Trend columns per horizon

| Horizon | GK | DEF | MID | FWD | Includes |
|---|:-:|:-:|:-:|:-:|---|
| RS1 | none | none | none | none | no trend of any kind exists at RS1 |
| RS1-2 | 4 | 5 | 4 | 4 | the professional trends + `minutes_share_trend_horizon` + `mv_recent_change_horizon` |
| RS1-3 | 4 | 5 | 4 | 4 | the professional trends + `minutes_share_trend_horizon` + `mv_recent_change_horizon` + `mv_vs_prior_peak_horizon` |
| RS1-5 | 4 | 5 | 4 | 4 | the professional trends + `minutes_share_trend_horizon` + `mv_recent_change_horizon` + `mv_vs_prior_peak_horizon` |

`mv_vs_prior_peak_horizon` is **omitted at RS1-2** because with only one prior Research Season it is element-wise identical to `mv_recent_change_horizon`. `tier_direction_horizon` is not a trend in the Form-A sense; it is the ordinal comparison in Step F and exists at RS1-2, RS1-3 and RS1-5.

## Step H — Role development

```
minutes_share_trend_horizon = last RS minutes_share - mean(earlier RS minutes_share)
```

Same Form-A construction, multi-season horizons only. Note it uses the **unrounded** per-Research-Season `minutes_share`.

## Step I — Final audit / context columns

```
wyscout_id
player
pos_horizon
pos_dominant_share
pos_label_mismatch        = int(pos_horizon != career-wide target-side position)
mv_observed_horizon
+ rsN_calendar_year  for every Research Season in the horizon
```

All are **`MODEL_FEATURE = FALSE`**. Audit counts per horizon:

```
RS1   = 7       (the base six + rs1_calendar_year)
RS1-2 = 8
RS1-3 = 9
RS1-5 = 11
```

`rsN_calendar_year` is read off the **actual** Research-Season rows, never computed as `rs1 + k`, so calendar gaps survive into the audit block.

## Step J — Join the target LAST

Only after the entire X vector and the audit block are constructed, copy the frozen label that is already in the PRE file:

```
final_class = the final_class value carried on this player's PRE rows
              (constant per player; no external label file is involved)
```

The same applies to the audit flag: `pos_label_mismatch = int(pos_horizon != pos_career_label)`, where `pos_career_label` is also carried in PRE.

Then verify across the population:

```
Superstar     74
Elite        374
Regular    1,653
```

This ordering is the leakage-independence guarantee: no feature, and no audit field, can have been influenced by the label.

---

## Step K — Write the POOL file

```
row order     : ascending wyscout_id
column order  : [audit block]  +  [MODEL_FEATURE block]  +  final_class
                exactly as enumerated per file in PART VI
file name     : <POSITION>_<HORIZON>_RAW.csv     e.g. FWD_RS1_3_RAW.csv
write options : index=False, encoding='utf-8-sig', lineterminator='\n',
                the default float format (shortest round-trip)
```

The write options are part of the contract, not a detail: a different line terminator or float format produces a file that is numerically right but not byte-comparable with the canonical POOL.

---

# PART VI — The literal final POOL specification

This is the **contract for the normalized experiment as well**. Normalization may change values. It may **not** change:

```
column names        feature definitions     feature order
population          position partition      row count            target
```

Below, every one of the 16 target schemas is enumerated literally, in the exact canonical order of the current golden RAW files.

| Horizon | GK | DEF | MID | FWD |
|---|---:|---:|---:|---:|
| RS1 | 21 | 30 | 32 | 30 |
| RS1-2 | 29 | 39 | 40 | 38 |
| RS1-3 | 30 | 40 | 41 | 39 |
| RS1-5 | 30 | 40 | 41 | 39 |

**Total MODEL_FEATURE slots: 559**

## VI.1  GK · RS1

```
file                 : GK_RS1_RAW.csv
position             : GK
horizon              : RS1
rows                 : 135
MODEL_FEATURE count  : 21
audit count          : 7
target column        : final_class
```

**Ordered audit columns (MODEL_FEATURE = FALSE)**

```
 1  wyscout_id
 2  player
 3  pos_horizon
 4  pos_dominant_share
 5  pos_label_mismatch
 6  mv_observed_horizon
 7  rs1_calendar_year
```

**Ordered MODEL_FEATURE columns**

```
 1  age_at_first_observed_rs
 2  height_cm
 3  minutes_share_horizon
 4  minutes_per_appearance_horizon
 5  mv_log_last_horizon
 6  prior_paid_transfers_horizon
 7  prior_max_paid_transfer_fee_log_horizon
 8  inj_days_out_horizon
 9  tier1_minutes_share_horizon
10  Save rate, %
11  Prevented goals per 90
12  Conceded goals per 90
13  xG against per 90
14  clean_sheet_rate
15  Passes per 90
16  Accurate short / medium passes, %
17  Long passes per 90
18  Average long pass length, m
19  Accurate long passes, %
20  Exits per 90
21  Aerial duels won, %
```

Full column order is `[audit] + [MODEL_FEATURE] + [final_class]`.

## VI.2  DEF · RS1

```
file                 : DEF_RS1_RAW.csv
position             : DEF
horizon              : RS1
rows                 : 795
MODEL_FEATURE count  : 30
audit count          : 7
target column        : final_class
```

**Ordered audit columns (MODEL_FEATURE = FALSE)**

```
 1  wyscout_id
 2  player
 3  pos_horizon
 4  pos_dominant_share
 5  pos_label_mismatch
 6  mv_observed_horizon
 7  rs1_calendar_year
```

**Ordered MODEL_FEATURE columns**

```
 1  age_at_first_observed_rs
 2  height_cm
 3  minutes_share_horizon
 4  minutes_per_appearance_horizon
 5  mv_log_last_horizon
 6  prior_paid_transfers_horizon
 7  prior_max_paid_transfer_fee_log_horizon
 8  inj_days_out_horizon
 9  tier1_minutes_share_horizon
10  PAdj Interceptions
11  PAdj Sliding tackles
12  Defensive duels per 90
13  Defensive duels won, %
14  Shots blocked per 90
15  Aerial duels per 90
16  Aerial duels won, %
17  Passes per 90
18  Accurate passes, %
19  Progressive passes per 90
20  Accurate progressive passes, %
21  Long passes per 90
22  Accurate long passes, %
23  Progressive runs per 90
24  Goals per 90
25  xG per 90
26  xA per 90
27  Crosses per 90
28  Accurate crosses, %
29  Touches in box per 90
30  Yellow cards per 90
```

Full column order is `[audit] + [MODEL_FEATURE] + [final_class]`.

## VI.3  MID · RS1

```
file                 : MID_RS1_RAW.csv
position             : MID
horizon              : RS1
rows                 : 681
MODEL_FEATURE count  : 32
audit count          : 7
target column        : final_class
```

**Ordered audit columns (MODEL_FEATURE = FALSE)**

```
 1  wyscout_id
 2  player
 3  pos_horizon
 4  pos_dominant_share
 5  pos_label_mismatch
 6  mv_observed_horizon
 7  rs1_calendar_year
```

**Ordered MODEL_FEATURE columns**

```
 1  age_at_first_observed_rs
 2  height_cm
 3  minutes_share_horizon
 4  minutes_per_appearance_horizon
 5  mv_log_last_horizon
 6  prior_paid_transfers_horizon
 7  prior_max_paid_transfer_fee_log_horizon
 8  inj_days_out_horizon
 9  tier1_minutes_share_horizon
10  Passes per 90
11  Accurate passes, %
12  Progressive passes per 90
13  Long passes per 90
14  Accurate long passes, %
15  Passes to penalty area per 90
16  Crosses per 90
17  xA per 90
18  Assists per 90
19  Smart passes per 90
20  Dribbles per 90
21  Successful dribbles, %
22  Progressive runs per 90
23  xG per 90
24  Non-penalty goals per 90
25  Shots per 90
26  Defensive duels per 90
27  Defensive duels won, %
28  PAdj Interceptions
29  PAdj Sliding tackles
30  Aerial duels per 90
31  Aerial duels won, %
32  Yellow cards per 90
```

Full column order is `[audit] + [MODEL_FEATURE] + [final_class]`.

## VI.4  FWD · RS1

```
file                 : FWD_RS1_RAW.csv
position             : FWD
horizon              : RS1
rows                 : 490
MODEL_FEATURE count  : 30
audit count          : 7
target column        : final_class
```

**Ordered audit columns (MODEL_FEATURE = FALSE)**

```
 1  wyscout_id
 2  player
 3  pos_horizon
 4  pos_dominant_share
 5  pos_label_mismatch
 6  mv_observed_horizon
 7  rs1_calendar_year
```

**Ordered MODEL_FEATURE columns**

```
 1  age_at_first_observed_rs
 2  height_cm
 3  minutes_share_horizon
 4  minutes_per_appearance_horizon
 5  mv_log_last_horizon
 6  prior_paid_transfers_horizon
 7  prior_max_paid_transfer_fee_log_horizon
 8  inj_days_out_horizon
 9  tier1_minutes_share_horizon
10  Non-penalty goals per 90
11  xG per 90
12  Shots per 90
13  Shots on target, %
14  Touches in box per 90
15  Offensive duels per 90
16  xA per 90
17  Assists per 90
18  Passes to penalty area per 90
19  Crosses per 90
20  Dribbles per 90
21  Successful dribbles, %
22  Progressive runs per 90
23  Aerial duels per 90
24  Aerial duels won, %
25  Passes per 90
26  Accurate passes, %
27  Defensive duels per 90
28  Defensive duels won, %
29  PAdj Interceptions
30  Fouls suffered per 90
```

Full column order is `[audit] + [MODEL_FEATURE] + [final_class]`.

## VI.5  GK · RS1-2

```
file                 : GK_RS1_2_RAW.csv
position             : GK
horizon              : RS1-2
rows                 : 135
MODEL_FEATURE count  : 29
audit count          : 8
target column        : final_class
```

**Ordered audit columns (MODEL_FEATURE = FALSE)**

```
 1  wyscout_id
 2  player
 3  pos_horizon
 4  pos_dominant_share
 5  pos_label_mismatch
 6  mv_observed_horizon
 7  rs1_calendar_year
 8  rs2_calendar_year
```

**Ordered MODEL_FEATURE columns**

```
 1  age_at_first_observed_rs
 2  height_cm
 3  minutes_share_horizon
 4  minutes_per_appearance_horizon
 5  weakest_season_minutes_share_horizon
 6  mv_log_last_horizon
 7  prior_paid_transfers_horizon
 8  prior_max_paid_transfer_fee_log_horizon
 9  inj_days_out_horizon
10  tier1_minutes_share_horizon
11  Save rate, %
12  Prevented goals per 90
13  Conceded goals per 90
14  xG against per 90
15  clean_sheet_rate
16  Passes per 90
17  Accurate short / medium passes, %
18  Long passes per 90
19  Average long pass length, m
20  Accurate long passes, %
21  Exits per 90
22  Aerial duels won, %
23  trend_save_rate
24  trend_clean_sheet_rate
25  trend_avg_long_pass_length
26  trend_exits
27  minutes_share_trend_horizon
28  mv_recent_change_horizon
29  tier_direction_horizon
```

Full column order is `[audit] + [MODEL_FEATURE] + [final_class]`.

## VI.6  DEF · RS1-2

```
file                 : DEF_RS1_2_RAW.csv
position             : DEF
horizon              : RS1-2
rows                 : 804
MODEL_FEATURE count  : 39
audit count          : 8
target column        : final_class
```

**Ordered audit columns (MODEL_FEATURE = FALSE)**

```
 1  wyscout_id
 2  player
 3  pos_horizon
 4  pos_dominant_share
 5  pos_label_mismatch
 6  mv_observed_horizon
 7  rs1_calendar_year
 8  rs2_calendar_year
```

**Ordered MODEL_FEATURE columns**

```
 1  age_at_first_observed_rs
 2  height_cm
 3  minutes_share_horizon
 4  minutes_per_appearance_horizon
 5  weakest_season_minutes_share_horizon
 6  mv_log_last_horizon
 7  prior_paid_transfers_horizon
 8  prior_max_paid_transfer_fee_log_horizon
 9  inj_days_out_horizon
10  tier1_minutes_share_horizon
11  PAdj Interceptions
12  PAdj Sliding tackles
13  Defensive duels per 90
14  Defensive duels won, %
15  Shots blocked per 90
16  Aerial duels per 90
17  Aerial duels won, %
18  Passes per 90
19  Accurate passes, %
20  Progressive passes per 90
21  Accurate progressive passes, %
22  Long passes per 90
23  Accurate long passes, %
24  Progressive runs per 90
25  Goals per 90
26  xG per 90
27  xA per 90
28  Crosses per 90
29  Accurate crosses, %
30  Touches in box per 90
31  Yellow cards per 90
32  trend_padj_interceptions
33  trend_aerial_won_pct
34  trend_progressive_passes
35  trend_xa
36  trend_defensive_duels_won_pct
37  minutes_share_trend_horizon
38  mv_recent_change_horizon
39  tier_direction_horizon
```

Full column order is `[audit] + [MODEL_FEATURE] + [final_class]`.

## VI.7  MID · RS1-2

```
file                 : MID_RS1_2_RAW.csv
position             : MID
horizon              : RS1-2
rows                 : 664
MODEL_FEATURE count  : 40
audit count          : 8
target column        : final_class
```

**Ordered audit columns (MODEL_FEATURE = FALSE)**

```
 1  wyscout_id
 2  player
 3  pos_horizon
 4  pos_dominant_share
 5  pos_label_mismatch
 6  mv_observed_horizon
 7  rs1_calendar_year
 8  rs2_calendar_year
```

**Ordered MODEL_FEATURE columns**

```
 1  age_at_first_observed_rs
 2  height_cm
 3  minutes_share_horizon
 4  minutes_per_appearance_horizon
 5  weakest_season_minutes_share_horizon
 6  mv_log_last_horizon
 7  prior_paid_transfers_horizon
 8  prior_max_paid_transfer_fee_log_horizon
 9  inj_days_out_horizon
10  tier1_minutes_share_horizon
11  Passes per 90
12  Accurate passes, %
13  Progressive passes per 90
14  Long passes per 90
15  Accurate long passes, %
16  Passes to penalty area per 90
17  Crosses per 90
18  xA per 90
19  Assists per 90
20  Smart passes per 90
21  Dribbles per 90
22  Successful dribbles, %
23  Progressive runs per 90
24  xG per 90
25  Non-penalty goals per 90
26  Shots per 90
27  Defensive duels per 90
28  Defensive duels won, %
29  PAdj Interceptions
30  PAdj Sliding tackles
31  Aerial duels per 90
32  Aerial duels won, %
33  Yellow cards per 90
34  trend_progressive_passes
35  trend_xa
36  trend_xg
37  trend_padj_interceptions
38  minutes_share_trend_horizon
39  mv_recent_change_horizon
40  tier_direction_horizon
```

Full column order is `[audit] + [MODEL_FEATURE] + [final_class]`.

## VI.8  FWD · RS1-2

```
file                 : FWD_RS1_2_RAW.csv
position             : FWD
horizon              : RS1-2
rows                 : 498
MODEL_FEATURE count  : 38
audit count          : 8
target column        : final_class
```

**Ordered audit columns (MODEL_FEATURE = FALSE)**

```
 1  wyscout_id
 2  player
 3  pos_horizon
 4  pos_dominant_share
 5  pos_label_mismatch
 6  mv_observed_horizon
 7  rs1_calendar_year
 8  rs2_calendar_year
```

**Ordered MODEL_FEATURE columns**

```
 1  age_at_first_observed_rs
 2  height_cm
 3  minutes_share_horizon
 4  minutes_per_appearance_horizon
 5  weakest_season_minutes_share_horizon
 6  mv_log_last_horizon
 7  prior_paid_transfers_horizon
 8  prior_max_paid_transfer_fee_log_horizon
 9  inj_days_out_horizon
10  tier1_minutes_share_horizon
11  Non-penalty goals per 90
12  xG per 90
13  Shots per 90
14  Shots on target, %
15  Touches in box per 90
16  Offensive duels per 90
17  xA per 90
18  Assists per 90
19  Passes to penalty area per 90
20  Crosses per 90
21  Dribbles per 90
22  Successful dribbles, %
23  Progressive runs per 90
24  Aerial duels per 90
25  Aerial duels won, %
26  Passes per 90
27  Accurate passes, %
28  Defensive duels per 90
29  Defensive duels won, %
30  PAdj Interceptions
31  Fouls suffered per 90
32  trend_xg
33  trend_touches_in_box
34  trend_xa
35  trend_dribbles
36  minutes_share_trend_horizon
37  mv_recent_change_horizon
38  tier_direction_horizon
```

Full column order is `[audit] + [MODEL_FEATURE] + [final_class]`.

## VI.9  GK · RS1-3

```
file                 : GK_RS1_3_RAW.csv
position             : GK
horizon              : RS1-3
rows                 : 135
MODEL_FEATURE count  : 30
audit count          : 9
target column        : final_class
```

**Ordered audit columns (MODEL_FEATURE = FALSE)**

```
 1  wyscout_id
 2  player
 3  pos_horizon
 4  pos_dominant_share
 5  pos_label_mismatch
 6  mv_observed_horizon
 7  rs1_calendar_year
 8  rs2_calendar_year
 9  rs3_calendar_year
```

**Ordered MODEL_FEATURE columns**

```
 1  age_at_first_observed_rs
 2  height_cm
 3  minutes_share_horizon
 4  minutes_per_appearance_horizon
 5  weakest_season_minutes_share_horizon
 6  mv_log_last_horizon
 7  prior_paid_transfers_horizon
 8  prior_max_paid_transfer_fee_log_horizon
 9  inj_days_out_horizon
10  tier1_minutes_share_horizon
11  Save rate, %
12  Prevented goals per 90
13  Conceded goals per 90
14  xG against per 90
15  clean_sheet_rate
16  Passes per 90
17  Accurate short / medium passes, %
18  Long passes per 90
19  Average long pass length, m
20  Accurate long passes, %
21  Exits per 90
22  Aerial duels won, %
23  trend_save_rate
24  trend_clean_sheet_rate
25  trend_avg_long_pass_length
26  trend_exits
27  minutes_share_trend_horizon
28  mv_recent_change_horizon
29  mv_vs_prior_peak_horizon
30  tier_direction_horizon
```

Full column order is `[audit] + [MODEL_FEATURE] + [final_class]`.

## VI.10  DEF · RS1-3

```
file                 : DEF_RS1_3_RAW.csv
position             : DEF
horizon              : RS1-3
rows                 : 801
MODEL_FEATURE count  : 40
audit count          : 9
target column        : final_class
```

**Ordered audit columns (MODEL_FEATURE = FALSE)**

```
 1  wyscout_id
 2  player
 3  pos_horizon
 4  pos_dominant_share
 5  pos_label_mismatch
 6  mv_observed_horizon
 7  rs1_calendar_year
 8  rs2_calendar_year
 9  rs3_calendar_year
```

**Ordered MODEL_FEATURE columns**

```
 1  age_at_first_observed_rs
 2  height_cm
 3  minutes_share_horizon
 4  minutes_per_appearance_horizon
 5  weakest_season_minutes_share_horizon
 6  mv_log_last_horizon
 7  prior_paid_transfers_horizon
 8  prior_max_paid_transfer_fee_log_horizon
 9  inj_days_out_horizon
10  tier1_minutes_share_horizon
11  PAdj Interceptions
12  PAdj Sliding tackles
13  Defensive duels per 90
14  Defensive duels won, %
15  Shots blocked per 90
16  Aerial duels per 90
17  Aerial duels won, %
18  Passes per 90
19  Accurate passes, %
20  Progressive passes per 90
21  Accurate progressive passes, %
22  Long passes per 90
23  Accurate long passes, %
24  Progressive runs per 90
25  Goals per 90
26  xG per 90
27  xA per 90
28  Crosses per 90
29  Accurate crosses, %
30  Touches in box per 90
31  Yellow cards per 90
32  trend_padj_interceptions
33  trend_aerial_won_pct
34  trend_progressive_passes
35  trend_xa
36  trend_defensive_duels_won_pct
37  minutes_share_trend_horizon
38  mv_recent_change_horizon
39  mv_vs_prior_peak_horizon
40  tier_direction_horizon
```

Full column order is `[audit] + [MODEL_FEATURE] + [final_class]`.

## VI.11  MID · RS1-3

```
file                 : MID_RS1_3_RAW.csv
position             : MID
horizon              : RS1-3
rows                 : 658
MODEL_FEATURE count  : 41
audit count          : 9
target column        : final_class
```

**Ordered audit columns (MODEL_FEATURE = FALSE)**

```
 1  wyscout_id
 2  player
 3  pos_horizon
 4  pos_dominant_share
 5  pos_label_mismatch
 6  mv_observed_horizon
 7  rs1_calendar_year
 8  rs2_calendar_year
 9  rs3_calendar_year
```

**Ordered MODEL_FEATURE columns**

```
 1  age_at_first_observed_rs
 2  height_cm
 3  minutes_share_horizon
 4  minutes_per_appearance_horizon
 5  weakest_season_minutes_share_horizon
 6  mv_log_last_horizon
 7  prior_paid_transfers_horizon
 8  prior_max_paid_transfer_fee_log_horizon
 9  inj_days_out_horizon
10  tier1_minutes_share_horizon
11  Passes per 90
12  Accurate passes, %
13  Progressive passes per 90
14  Long passes per 90
15  Accurate long passes, %
16  Passes to penalty area per 90
17  Crosses per 90
18  xA per 90
19  Assists per 90
20  Smart passes per 90
21  Dribbles per 90
22  Successful dribbles, %
23  Progressive runs per 90
24  xG per 90
25  Non-penalty goals per 90
26  Shots per 90
27  Defensive duels per 90
28  Defensive duels won, %
29  PAdj Interceptions
30  PAdj Sliding tackles
31  Aerial duels per 90
32  Aerial duels won, %
33  Yellow cards per 90
34  trend_progressive_passes
35  trend_xa
36  trend_xg
37  trend_padj_interceptions
38  minutes_share_trend_horizon
39  mv_recent_change_horizon
40  mv_vs_prior_peak_horizon
41  tier_direction_horizon
```

Full column order is `[audit] + [MODEL_FEATURE] + [final_class]`.

## VI.12  FWD · RS1-3

```
file                 : FWD_RS1_3_RAW.csv
position             : FWD
horizon              : RS1-3
rows                 : 507
MODEL_FEATURE count  : 39
audit count          : 9
target column        : final_class
```

**Ordered audit columns (MODEL_FEATURE = FALSE)**

```
 1  wyscout_id
 2  player
 3  pos_horizon
 4  pos_dominant_share
 5  pos_label_mismatch
 6  mv_observed_horizon
 7  rs1_calendar_year
 8  rs2_calendar_year
 9  rs3_calendar_year
```

**Ordered MODEL_FEATURE columns**

```
 1  age_at_first_observed_rs
 2  height_cm
 3  minutes_share_horizon
 4  minutes_per_appearance_horizon
 5  weakest_season_minutes_share_horizon
 6  mv_log_last_horizon
 7  prior_paid_transfers_horizon
 8  prior_max_paid_transfer_fee_log_horizon
 9  inj_days_out_horizon
10  tier1_minutes_share_horizon
11  Non-penalty goals per 90
12  xG per 90
13  Shots per 90
14  Shots on target, %
15  Touches in box per 90
16  Offensive duels per 90
17  xA per 90
18  Assists per 90
19  Passes to penalty area per 90
20  Crosses per 90
21  Dribbles per 90
22  Successful dribbles, %
23  Progressive runs per 90
24  Aerial duels per 90
25  Aerial duels won, %
26  Passes per 90
27  Accurate passes, %
28  Defensive duels per 90
29  Defensive duels won, %
30  PAdj Interceptions
31  Fouls suffered per 90
32  trend_xg
33  trend_touches_in_box
34  trend_xa
35  trend_dribbles
36  minutes_share_trend_horizon
37  mv_recent_change_horizon
38  mv_vs_prior_peak_horizon
39  tier_direction_horizon
```

Full column order is `[audit] + [MODEL_FEATURE] + [final_class]`.

## VI.13  GK · RS1-5

```
file                 : GK_RS1_5_RAW.csv
position             : GK
horizon              : RS1-5
rows                 : 135
MODEL_FEATURE count  : 30
audit count          : 11
target column        : final_class
```

**Ordered audit columns (MODEL_FEATURE = FALSE)**

```
 1  wyscout_id
 2  player
 3  pos_horizon
 4  pos_dominant_share
 5  pos_label_mismatch
 6  mv_observed_horizon
 7  rs1_calendar_year
 8  rs2_calendar_year
 9  rs3_calendar_year
10  rs4_calendar_year
11  rs5_calendar_year
```

**Ordered MODEL_FEATURE columns**

```
 1  age_at_first_observed_rs
 2  height_cm
 3  minutes_share_horizon
 4  minutes_per_appearance_horizon
 5  weakest_season_minutes_share_horizon
 6  mv_log_last_horizon
 7  prior_paid_transfers_horizon
 8  prior_max_paid_transfer_fee_log_horizon
 9  inj_days_out_horizon
10  tier1_minutes_share_horizon
11  Save rate, %
12  Prevented goals per 90
13  Conceded goals per 90
14  xG against per 90
15  clean_sheet_rate
16  Passes per 90
17  Accurate short / medium passes, %
18  Long passes per 90
19  Average long pass length, m
20  Accurate long passes, %
21  Exits per 90
22  Aerial duels won, %
23  trend_save_rate
24  trend_clean_sheet_rate
25  trend_avg_long_pass_length
26  trend_exits
27  minutes_share_trend_horizon
28  mv_recent_change_horizon
29  mv_vs_prior_peak_horizon
30  tier_direction_horizon
```

Full column order is `[audit] + [MODEL_FEATURE] + [final_class]`.

## VI.14  DEF · RS1-5

```
file                 : DEF_RS1_5_RAW.csv
position             : DEF
horizon              : RS1-5
rows                 : 812
MODEL_FEATURE count  : 40
audit count          : 11
target column        : final_class
```

**Ordered audit columns (MODEL_FEATURE = FALSE)**

```
 1  wyscout_id
 2  player
 3  pos_horizon
 4  pos_dominant_share
 5  pos_label_mismatch
 6  mv_observed_horizon
 7  rs1_calendar_year
 8  rs2_calendar_year
 9  rs3_calendar_year
10  rs4_calendar_year
11  rs5_calendar_year
```

**Ordered MODEL_FEATURE columns**

```
 1  age_at_first_observed_rs
 2  height_cm
 3  minutes_share_horizon
 4  minutes_per_appearance_horizon
 5  weakest_season_minutes_share_horizon
 6  mv_log_last_horizon
 7  prior_paid_transfers_horizon
 8  prior_max_paid_transfer_fee_log_horizon
 9  inj_days_out_horizon
10  tier1_minutes_share_horizon
11  PAdj Interceptions
12  PAdj Sliding tackles
13  Defensive duels per 90
14  Defensive duels won, %
15  Shots blocked per 90
16  Aerial duels per 90
17  Aerial duels won, %
18  Passes per 90
19  Accurate passes, %
20  Progressive passes per 90
21  Accurate progressive passes, %
22  Long passes per 90
23  Accurate long passes, %
24  Progressive runs per 90
25  Goals per 90
26  xG per 90
27  xA per 90
28  Crosses per 90
29  Accurate crosses, %
30  Touches in box per 90
31  Yellow cards per 90
32  trend_padj_interceptions
33  trend_aerial_won_pct
34  trend_progressive_passes
35  trend_xa
36  trend_defensive_duels_won_pct
37  minutes_share_trend_horizon
38  mv_recent_change_horizon
39  mv_vs_prior_peak_horizon
40  tier_direction_horizon
```

Full column order is `[audit] + [MODEL_FEATURE] + [final_class]`.

## VI.15  MID · RS1-5

```
file                 : MID_RS1_5_RAW.csv
position             : MID
horizon              : RS1-5
rows                 : 655
MODEL_FEATURE count  : 41
audit count          : 11
target column        : final_class
```

**Ordered audit columns (MODEL_FEATURE = FALSE)**

```
 1  wyscout_id
 2  player
 3  pos_horizon
 4  pos_dominant_share
 5  pos_label_mismatch
 6  mv_observed_horizon
 7  rs1_calendar_year
 8  rs2_calendar_year
 9  rs3_calendar_year
10  rs4_calendar_year
11  rs5_calendar_year
```

**Ordered MODEL_FEATURE columns**

```
 1  age_at_first_observed_rs
 2  height_cm
 3  minutes_share_horizon
 4  minutes_per_appearance_horizon
 5  weakest_season_minutes_share_horizon
 6  mv_log_last_horizon
 7  prior_paid_transfers_horizon
 8  prior_max_paid_transfer_fee_log_horizon
 9  inj_days_out_horizon
10  tier1_minutes_share_horizon
11  Passes per 90
12  Accurate passes, %
13  Progressive passes per 90
14  Long passes per 90
15  Accurate long passes, %
16  Passes to penalty area per 90
17  Crosses per 90
18  xA per 90
19  Assists per 90
20  Smart passes per 90
21  Dribbles per 90
22  Successful dribbles, %
23  Progressive runs per 90
24  xG per 90
25  Non-penalty goals per 90
26  Shots per 90
27  Defensive duels per 90
28  Defensive duels won, %
29  PAdj Interceptions
30  PAdj Sliding tackles
31  Aerial duels per 90
32  Aerial duels won, %
33  Yellow cards per 90
34  trend_progressive_passes
35  trend_xa
36  trend_xg
37  trend_padj_interceptions
38  minutes_share_trend_horizon
39  mv_recent_change_horizon
40  mv_vs_prior_peak_horizon
41  tier_direction_horizon
```

Full column order is `[audit] + [MODEL_FEATURE] + [final_class]`.

## VI.16  FWD · RS1-5

```
file                 : FWD_RS1_5_RAW.csv
position             : FWD
horizon              : RS1-5
rows                 : 499
MODEL_FEATURE count  : 39
audit count          : 11
target column        : final_class
```

**Ordered audit columns (MODEL_FEATURE = FALSE)**

```
 1  wyscout_id
 2  player
 3  pos_horizon
 4  pos_dominant_share
 5  pos_label_mismatch
 6  mv_observed_horizon
 7  rs1_calendar_year
 8  rs2_calendar_year
 9  rs3_calendar_year
10  rs4_calendar_year
11  rs5_calendar_year
```

**Ordered MODEL_FEATURE columns**

```
 1  age_at_first_observed_rs
 2  height_cm
 3  minutes_share_horizon
 4  minutes_per_appearance_horizon
 5  weakest_season_minutes_share_horizon
 6  mv_log_last_horizon
 7  prior_paid_transfers_horizon
 8  prior_max_paid_transfer_fee_log_horizon
 9  inj_days_out_horizon
10  tier1_minutes_share_horizon
11  Non-penalty goals per 90
12  xG per 90
13  Shots per 90
14  Shots on target, %
15  Touches in box per 90
16  Offensive duels per 90
17  xA per 90
18  Assists per 90
19  Passes to penalty area per 90
20  Crosses per 90
21  Dribbles per 90
22  Successful dribbles, %
23  Progressive runs per 90
24  Aerial duels per 90
25  Aerial duels won, %
26  Passes per 90
27  Accurate passes, %
28  Defensive duels per 90
29  Defensive duels won, %
30  PAdj Interceptions
31  Fouls suffered per 90
32  trend_xg
33  trend_touches_in_box
34  trend_xa
35  trend_dribbles
36  minutes_share_trend_horizon
37  mv_recent_change_horizon
38  mv_vs_prior_peak_horizon
39  tier_direction_horizon
```

Full column order is `[audit] + [MODEL_FEATURE] + [final_class]`.

---

# PART VII — Internal QA artefacts (NOT part of this package)

Two machine-readable contract files exist in the originating repository and are used there to cross-check this document before handoff. **They are deliberately not shipped, and nothing in your work requires them.** They are described here only so that a reference to them elsewhere is not mysterious.

| Internal artefact | What it holds | Where that information lives in THIS document |
|---|---|---|
| `PRE_AGG_SCHEMA.csv` | one row per (PRE file, column) — 692 rows — with `role`, `normalization_allowed`, `model_feature`, `provider`, `source`, `dtype`, `aggregation_family`, `denominator_or_weight`, `final_features`, `notes` | **III.2** (the common columns, with source and purpose), **III.3a** (every normalizable column, with its family and partner), **III.3b** (the family of every statistic), **III.5** (every fixed column, with its purpose), **IV.2** (the role table and the per-file counts) |
| `AGGREGATION_MANIFEST.csv` | one row per (PRE file, final feature) — 559 rows, one per MODEL_FEATURE slot — with the source PRE fields, aggregation stage and family, weight/denominator, the exact formula, and whether the value moves under normalization | **V.0** (every non-professional feature: source, rule, rounding, horizons, null rule), **III.3a / III.3b** (the family of every professional feature), **III.4** (the partner, weight and rate maps), **Step G** (every trend), **PART VI** (the literal 16 schemas) |

The reduction was verified, not assumed: an independent implementation written from **this document and the PRE files only** — with no access to either CSV and no access to the supplied converter — reproduced all 16 POOL files byte-identically. See PART IX.

Of the 559 MODEL_FEATURE slots, **395 move under normalization** (they are built from a football statistic or from a market value) and the remaining 164 are built only from fixed fields — age, height, participation, injury, transfer history, Tier context. You can read that off this document directly: a feature moves if and only if its source fields in V.0, III.3a or Step G include a football statistic or `mv_start_eur` / `mv_end_eur`.

---

# PART VIII — PRE → POOL external dependency audit

Every external input actually opened by the production converter `build_pool_from_pre_agg.py`:

| Path / logical source | Why it is required | Contained in PRE? | Can it be removed? |
|---|---|:-:|---|
| the PRE CSV passed on the command line | it is the entire input | — | no, it **is** the input |

> **No external data source is required by PRE → POOL.** The converter performs exactly one file read: the PRE CSV it is given.

Explicitly:

```
No hidden dependency on golden RAW POOL files.
No hidden dependency on generated population/label artefacts.
No hidden dependency on previous PRE or aggregation outputs.
No hidden dependency on COMBINED DATA or awards_and_extra_data_collection.
No hidden dependency on tier, season or position mapping files.
No hidden dependency on the specification document.
No hidden dependency on PRE_AGG_SCHEMA.csv or AGGREGATION_MANIFEST.csv: the converter
  never opens either, and neither is shipped with this package.
```

Everything else the transformation needs is either a value carried in PRE or a frozen methodological constant written into the converter **and** enumerated in PART V (the formulas) and PART VI (the literal 16 schemas) of this document. The constants are: the four positional pools in canonical order, the common block, the four trend sets, the percentage → partner map, the event-weighted-average weight map, the coarse-position tie-break order, and the Form-A trend definition.

**`awards_and_extra_data_collection` is not required at any stage of the PRE pipeline.** It was used to construct and validate the target originally; now that `final_class` is frozen inside PRE, it is never read again.

**`COMBINED DATA` is required only at Stage A**, and only if the chosen normalization method needs reference distributions. It is not read by Stage B.

---

# PART IX — Validation record

| Check | Result |
|---|---|
| Cohort alignment | each of the 16 PRE files carries exactly the player cohort, Research Seasons and grain of its corresponding golden POOL |
| **Clean-room reconstruction of the REDUCED package** | an isolated directory containing **only the 18 files of this package** — this document, the converter and the 16 PRE CSVs, with no schema CSV, no manifest CSV, no requirements file, no COMBINED DATA, no awards data, no label artefact, no golden pool and no research workspace — produced all 16 POOL files, and they were **16 / 16 byte-identical** to the canonical files. Run from a working directory outside the originating project. |
| **Independent specification test — the decisive one** | a second implementation was written whose only inputs are **this document and one PRE CSV**. It opens neither contract CSV, it does not import or copy the supplied converter, and it is not allowed to hard-code anything the document is supposed to supply: it **parses** the 24-name fixed set out of III.5, the normalizable statistics with their families and partners out of III.3a, the trend map out of Step G, and the audit and MODEL_FEATURE order of all 16 files out of PART VI — recovering 24 structural columns, GK 15 / DEF 21 / MID 23 / FWD 21 statistics, GK 4 / DEF 5 / MID 4 / FWD 4 trends and **559 MODEL_FEATURE slots**. It uses only the standard library (plain dicts, sequential loops, `math.log`), so it shares no code path with the pandas implementation. Result: **16 / 16 byte-identical** to the canonical POOL files, **max numerical difference 0** — and byte-identical to the supplied converter's output on all 16. |
| Identity round-trip | schema, column order, row order, membership, every value, every null location and the target identical; **max numerical difference 0** |
| Single-file independence | one PRE file alone produces its POOL; no other PRE file is read |
| Independent family recomputation | every construction family recomputed from the position-specific PRE by a separate code path |
| Normalization interface, decided from this document alone | seven throwaway normalized PRE copies — a `PER90`, a `PERCENTAGE`, a **partner-only** statistic, a **dual-role** statistic (POOL feature + percentage denominator + event weight), an `EVENT-WEIGHTED AVERAGE`, `clean_sheet_rate` and a market-value field. Which column was eligible in each case was decided by parsing III.3a and III.5, with no schema CSV consulted. Each case was then built **twice** — with the supplied converter and with the document-only implementation — and the two POOL files were **byte-identical in all seven cases**. Each edit propagated into exactly its dependent features and nothing else; filenames, row counts, column counts, column order, cohort, position, the audit block, the non-normalized common features and the target were unchanged throughout, and no cell outside the edited column changed in any PRE file. |
| Document vs internal artefacts | the document, parsed as a contract, was checked against `PRE_AGG_SCHEMA.csv`, `AGGREGATION_MANIFEST.csv` and the converter's own frozen constants: the normalizable and fixed column sets agree file by file for all 16; every aggregation family, percentage denominator, event weight and rate denominator agrees; the trend sets and their order agree at every horizon; the 16 PART VI schemas equal the manifest order and the converter's actual output header; and the converter's `STRUCTURAL_COLUMNS`, `POOLS`, `TRENDS`, `PCT_PARTNER`, `AVG_WEIGHT`, `RATE_DENOMINATOR` and common block equal what this document states. **0 failures.** |
| Contract audit | on all 16 files: every football statistic is normalization-eligible; the only other normalizable columns are `mv_start_eur` and `mv_end_eur`; no immutable football-statistic alias exists; `final_class` is frozen non-normalizable TARGET metadata totalling 74 / 374 / 1,653 |
| Converter self-containment | exactly **one** file read, and no reference to Combined Data, label artefacts, tier files, the specification or golden pools |
| Determinism | PRE built twice and POOL built twice: byte-identical outputs |

Everything above can be reproduced from this package alone:

```
python build_pool_from_pre_agg.py ALL  pool_out/  data/pre_agg/
```

That is the whole of Stage B. The identity case (PRE files unedited) must reproduce the canonical POOL byte-for-byte; that is the baseline your normalized branch is compared against, so it is worth running once before you normalize anything.

---

# PART X — Where this sits in the workflow

```
Stage A  (researcher)

  16 canonical PRE CSVs  +  COMBINED DATA (reference distributions only)
        |
        v
  normalize football-statistic and mv_* values only   (method OPEN)
        |
        v
  16 normalized PRE CSVs   -- same files, same rows, same columns
```

```
Stage B  (fixed, self-contained)

  16 normalized PRE CSVs
        |
        v
  build_pool_from_pre_agg.py      (reads nothing else)
        |
        v
  16 POOL files                   -- same schema as the canonical RAW POOL
```

The identity case of Stage A (no value changes) reproduces the canonical RAW POOL byte-for-byte, which is what makes the normalized branch comparable to it.

**Not started, deliberately:** normalization itself, Experiment 1, Experiment 2, ANOVA, correlation pruning, any model, any resampling, any tuning, SHAP.
