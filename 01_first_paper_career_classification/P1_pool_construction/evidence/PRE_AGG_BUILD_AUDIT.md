# PRE-AGG build audit

Generated 2026-10-06 18:16 by `scripts/build_pre_agg.py`.

**16 position x horizon PRE CSV files, one per final candidate-pool file.**
**No normalization was applied. No model was trained.**

## The normalization contract

```
football performance / statistical value  (natural name)  ->  MAY be normalized
market-value observation                                ->  MAY be normalized
structure / metadata / exposure / context / target      ->  may NOT be normalized
```

Every football statistic is carried exactly once under its natural name, and all of them are
normalization-eligible -- including those used only as a denominator or event weight.
There is no immutable copy of any football statistic in PRE.

## Grain inside every PRE file

```
player (wyscout_id) x competition (league) x calendar season (season_start_year)
  + research_season_index
```

## The 16 canonical files

| PRE file | Rows | Cols | Players | RS | Normalizable | Fixed | sha1 |
|---|---:|---:|---:|---|---:|---:|---|
| `RS1_GK_PRE.csv` | 135 | 39 | 135 | 1 | 17 | 22 | `4fab0c8d352d086e` |
| `RS1_DEF_PRE.csv` | 801 | 44 | 795 | 1 | 23 | 21 | `53786cea2631e978` |
| `RS1_MID_PRE.csv` | 690 | 46 | 681 | 1 | 25 | 21 | `051d5e2593b68d65` |
| `RS1_FWD_PRE.csv` | 494 | 44 | 490 | 1 | 23 | 21 | `a48b77c7033411ad` |
| `RS1_2_GK_PRE.csv` | 270 | 39 | 135 | 1,2 | 17 | 22 | `22316abb2f96c159` |
| `RS1_2_DEF_PRE.csv` | 1620 | 44 | 804 | 1,2 | 23 | 21 | `e5b1d53bb26c09bd` |
| `RS1_2_MID_PRE.csv` | 1339 | 46 | 664 | 1,2 | 25 | 21 | `dcaa2fcb6748e5e1` |
| `RS1_2_FWD_PRE.csv` | 1011 | 44 | 498 | 1,2 | 23 | 21 | `f3a3e74c9e1b49a1` |
| `RS1_3_GK_PRE.csv` | 405 | 39 | 135 | 1,2,3 | 17 | 22 | `96aaa9f28d55f120` |
| `RS1_3_DEF_PRE.csv` | 2421 | 44 | 801 | 1,2,3 | 23 | 21 | `a0c32c2b3bb30672` |
| `RS1_3_MID_PRE.csv` | 1996 | 46 | 658 | 1,2,3 | 25 | 21 | `74489ea63e8082dd` |
| `RS1_3_FWD_PRE.csv` | 1545 | 44 | 507 | 1,2,3 | 23 | 21 | `53d62f402f0bede0` |
| `RS1_5_GK_PRE.csv` | 675 | 39 | 135 | 1,2,3,4,5 | 17 | 22 | `cdc0c43ac44ad3b1` |
| `RS1_5_DEF_PRE.csv` | 4100 | 44 | 812 | 1,2,3,4,5 | 23 | 21 | `2a739f2978465a4c` |
| `RS1_5_MID_PRE.csv` | 3313 | 46 | 655 | 1,2,3,4,5 | 25 | 21 | `d2fb55b498a3e560` |
| `RS1_5_FWD_PRE.csv` | 2534 | 44 | 499 | 1,2,3,4,5 | 23 | 21 | `1f08cc08daec3fbd` |

## Column roles across the 16 files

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

## Aggregation manifest

`AGGREGATION_MANIFEST.csv` has **559 rows** = every MODEL_FEATURE slot of the 16 POOL files, each naming its PRE file and PRE source fields. **395** have `normalizable_source = True`.

## Build log

```
  frozen pools read from the specification: GK 12 · DEF 21 · MID 23 · FWD 21
====================================================================================================
STEP 1  LOAD THE 8-COMPETITION UNIVERSE
====================================================================================================
  universe rows: 47572  columns: 146
  tier mapping verified against tiers/league_tiers.csv; the resulting `tier` value is
  frozen into every PRE row, so PRE -> POOL needs no tier artefact.

====================================================================================================
STEP 2  QUALIFYING ROW SUBSTRATE, FROZEN COHORTS, FROZEN TARGET
====================================================================================================
  Q1 population and target verified: {'N': 2101, 'Superstar': 74, 'Elite': 374, 'Regular': 1653}
  final_class and pos_career_label are frozen into PRE as non-feature metadata, so the
  downstream converter needs no label artefact.
  qualifying rows (>= 450 min, Q1 population): 16544
  grain uniqueness (player, league, season) : UNIQUE (max group size 1)
  player-Research-Seasons spanning >1 league: 175 of 16369 (1.07%)
  RS1    cohorts {'GK': 135, 'DEF': 795, 'MID': 681, 'FWD': 490}   ties 0  -> matches the canonical POOL exactly
  RS1_2  cohorts {'GK': 135, 'DEF': 804, 'MID': 664, 'FWD': 498}   ties 0  -> matches the canonical POOL exactly
  RS1_3  cohorts {'GK': 135, 'DEF': 801, 'MID': 658, 'FWD': 507}   ties 0  -> matches the canonical POOL exactly
  RS1_5  cohorts {'GK': 135, 'DEF': 812, 'MID': 655, 'FWD': 499}   ties 0  -> matches the canonical POOL exactly

  per-position PRE football statistics (all normalization-eligible):
    GK   15 football statistics = 12 pool metrics + 3 partners not in the pool ['Shots against per 90', 'Short / medium passes per 90', 'Aerial duels per 90']
    DEF  21 football statistics = 21 pool metrics + 0 partners not in the pool
    MID  23 football statistics = 23 pool metrics + 0 partners not in the pool
    FWD  21 football statistics = 21 pool metrics + 0 partners not in the pool

====================================================================================================
STEP 3  WRITE THE 16 CANONICAL POSITION x HORIZON PRE CSV FILES
====================================================================================================
  RS1_GK_PRE.csv     rows    135  cols  39  players  135  RS 1
  RS1_DEF_PRE.csv    rows    801  cols  44  players  795  RS 1
  RS1_MID_PRE.csv    rows    690  cols  46  players  681  RS 1
  RS1_FWD_PRE.csv    rows    494  cols  44  players  490  RS 1
  RS1_2_GK_PRE.csv   rows    270  cols  39  players  135  RS 1,2
  RS1_2_DEF_PRE.csv  rows   1620  cols  44  players  804  RS 1,2
  RS1_2_MID_PRE.csv  rows   1339  cols  46  players  664  RS 1,2
  RS1_2_FWD_PRE.csv  rows   1011  cols  44  players  498  RS 1,2
  RS1_3_GK_PRE.csv   rows    405  cols  39  players  135  RS 1,2,3
  RS1_3_DEF_PRE.csv  rows   2421  cols  44  players  801  RS 1,2,3
  RS1_3_MID_PRE.csv  rows   1996  cols  46  players  658  RS 1,2,3
  RS1_3_FWD_PRE.csv  rows   1545  cols  44  players  507  RS 1,2,3
  RS1_5_GK_PRE.csv   rows    675  cols  39  players  135  RS 1,2,3,4,5
  RS1_5_DEF_PRE.csv  rows   4100  cols  44  players  812  RS 1,2,3,4,5
  RS1_5_MID_PRE.csv  rows   3313  cols  46  players  655  RS 1,2,3,4,5
  RS1_5_FWD_PRE.csv  rows   2534  cols  44  players  499  RS 1,2,3,4,5

  PRE_AGG_SCHEMA.csv       : 692 rows (one per PRE file x column)
  AGGREGATION_MANIFEST.csv : 559 rows (one per PRE file x final feature)
  normalizable column instances : 352 of 692
```