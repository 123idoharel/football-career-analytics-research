# Career Classification — Final Raw Input Specification

> ## ⚠ SUPPORTING DOCUMENT — superseded by [`AUTHORITATIVE_FINAL_SPECIFICATION.md`](AUTHORITATIVE_FINAL_SPECIFICATION.md)
>
> That document is the authoritative final specification. It carries the approved field list, the
> verified candidate counts (single GK 32 · DEF 83 · MID 83 · FWD 80; depth 5 GK 182 · DEF 437 ·
> MID 437 · FWD 422), the completed enrichment and the 147-check validation. The **built datasets**
> live at `stage_01_data_construction/enriched_v1_career_classification/data/`, and the candidate
> input lists at that directory's `INPUT_SPECIFICATION_v1.json`.
>
> This document is kept for its reasoning about the two settings, the slot structure and the
> resolved raw-data details. Its **field counts and inventory tables are out of date**: they predate
> the quality review's exclusions (`weight`, `birth_country`, `inj_games_missed`,
> `tm_prior_paid_sale`, `tm_identity_present`) and the reclassification of `passport_country`,
> `pos_list`, `tier_best` and `n_comps`.

**Stage 2, classical branch. Versions A and B, four positional groups, two history settings.**
**Status: specification only. No EDA, no feature derivation, no statistical selection, no model
training. No frozen Stage 1 dataset was modified. All new files are inside this directory.**

This document supersedes `RAW_INFORMATION_BASE_AND_PRINCIPLES.md` wherever the two differ. Three
positions stated there are **overturned** by decision and are corrected here: the single-season
setting now carries **no** historical transfer information; the "free versus undisclosed" claim is
withdrawn as unsupported by the source; and the transfer consolidation no longer takes a maximum
across fields.

> **The non-performance field list below is itself revised by `RAW_INPUT_QUALITY_REVIEW.md`, which
> is authoritative for which non-performance fields are retained.** Measured there and pending
> approval: **`inj_games_missed` is excluded** (its value is computed from the resolved end of the
> injury, which the cutoff does not know — 8.27% of its non-zero rows are affected);
> **`birth_country` is excluded** (it is the first element of `passport_country` on 1.0000 of rows);
> **`tm_prior_paid_sale` is demoted** (exactly redundant with `paid_count > 0`);
> **`tm_identity_present` is not a feature** (join, validation and provenance only);
> **`passport_country` and `pos_list` become structured sources**, not raw categorical columns;
> **`tier_best` and `n_comps` become structural metadata**; and `height` / `weight` carry `0` as a
> missing placeholder, so valid coverage — not non-null coverage — is the number for them. The
> professional metric sets and the single-season no-history rule are unchanged.

| companion file | what it holds |
|---|---|
| `specification/FIELDS_<POS>_<setting>.csv` | the complete machine-readable field inventory — 8 files, one per cell |
| `specification/FIELDS_ALL.csv` | all eight, concatenated |
| `specification/APPROVED_METRIC_SETS.md` | the approved metric sets, verbatim |
| `specification/ROW_STRUCTURE_EXAMPLES.md` | **anonymised real rows at depths 1, 2, 3 and 5** |
| `evidence/PART6_VERIFICATIONS.txt` | the Part 6 verifications, as run |
| `evidence/p0*.py` | every probe, read-only, re-runnable |

---

## Part 1 — The two settings, as rules

### 1.1 Single-season: the first qualifying research season, and nothing before it

**The single-season vector describes one season.** It carries no cumulative career history, no
previous-season statistics, no prior club-movement count, no historical transfer fee, and no other
quantity describing the player's career before that season.

The player's first qualifying research season is **not** the first season of his actual career. The
experimental input nonetheless contains nothing earlier.

> **The cumulative `tm_prior_*` fields are excluded from the single-season setting.** This reverses the
> recommendation in `RAW_INFORMATION_BASE_AND_PRINCIPLES.md` §2.8, which argued for admitting them on
> cutoff-legality and precedent. The decision is taken on the *meaning* of the setting, not on
> legality, and it is the stronger position: a single-season representation that silently carried a
> median five prior club moves would not be a single-season representation.

Permitted, all describing that season: professional performance · player metadata and demographics ·
playing exposure · positional information · competitive and club context · market value at the start
and end of the season · injuries and availability.

**MEASURED HERE — the Stage 1 structure already enforces this.** In `classification_A / MID_single`
(681 rows), `slot_rs2..rs5`, `g1..g4` and `rs_s2..s5` have **0 non-null values**, and `depth`,
`n_obs_seasons`, `span_years`, `n_gap_years`, `rs_s1` and `obs_s1` are each **constant**. Only
`slot_rs1` (the season, 6 distinct values) and `n_rows` vary. Keeping `tm_prior_*` out is the only
action needed; nothing else in the single-season vector reaches backwards.

### 1.2 Multi-season: the same seasonal categories, once per observed slot

The multi-season vector carries **the same seasonal categories, per slot, up to five slots**, plus the
approved historical transfer block under correct temporal alignment.

| | |
|---|---|
| slot order | **`s1` is the most recent observed season, `s5` the oldest.** The same column position means "most recent" at every depth |
| season identity | `slot_rs{k}` is the calendar season that slot *k* holds. **MEASURED HERE: `slot_rs1 == cutoff_season` on every row of every classification dataset** |
| research-season index | `rs_s{k}` is the research-season ordinal; adjacent slots are adjacent in the index, not necessarily in the calendar |
| calendar gaps | `g{k}` = calendar years between slot *k* and slot *k+1*; `span_years` and `n_gap_years` summarise them |
| depth | **MEASURED HERE: `n_obs_seasons == depth` on every classification row.** Depth 2 fills s1–s2, depth 3 fills s1–s3, depth 5 fills s1–s5. Slots beyond the depth are present as columns and entirely null |
| the absence | marked by `obs_s{k}`. `avail_{metric}_s{k}` is a **different** flag and is never merged with it. Nothing is imputed |

**No historical summaries, averages, trends, changes, consistency measures or composite indicators are
constructed here.** The historical information stays at its original seasonal granularity. Every
reduction is a feature-engineering decision for the next stage.

---

## Part 2 — The complete raw input inventory

### 2.1 Totals per cell

**MEASURED HERE**, built from the actual frozen schemas plus the proposed enrichment. Full listings in
`specification/FIELDS_<POS>_<setting>.csv`.

**Single-season**

| category | GK | DEF | MID | FWD |
|---|---:|---:|---:|---:|
| 1 professional performance | 21 | 71 | 71 | 68 |
| 2 demographic and physical | 6 | 6 | 6 | 6 |
| 3 playing exposure | 2 | 2 | 2 | 2 |
| 4 positional information | 3 | 3 | 3 | 3 |
| 5 competitive and club context | 5 | 5 | 5 | 5 |
| 6 market value | 2 | 2 | 2 | 2 |
| 7 injuries and availability | 25 | 75 | 75 | 72 |
| 8 historical transfer | **0 — excluded** | 0 | 0 | 0 |
| 9 historical structure | 27 | 27 | 27 | 27 |
| **total columns** | **99** | **199** | **199** | **193** |
| of which **raw candidate inputs** | **61** | **161** | **161** | **155** |
| of which **reference keys** | 3 | 3 | 3 | 3 |
| of which **structural** | 27 | 27 | 27 | 27 |
| of which **withheld** (identifier / target / split / validation) | 8 | 8 | 8 | 8 |

**Multi-season**

| category | GK | DEF | MID | FWD |
|---|---:|---:|---:|---:|
| 1 professional performance | 105 | 355 | 355 | 340 |
| 2 demographic and physical | 10 | 10 | 10 | 10 |
| 3 playing exposure | 10 | 10 | 10 | 10 |
| 4 positional information | 11 | 11 | 11 | 11 |
| 5 competitive and club context | 25 | 25 | 25 | 25 |
| 6 market value | 10 | 10 | 10 | 10 |
| 7 injuries and availability | 125 | 375 | 375 | 360 |
| 8 historical transfer | 40 | 40 | 40 | 40 |
| 9 historical structure | 35 | 35 | 35 | 35 |
| **total columns** | **379** | **879** | **879** | **849** |
| of which **raw candidate inputs** | **325** | **825** | **825** | **795** |
| of which **reference keys** | 11 | 11 | 11 | 11 |
| of which **structural** | 35 | 35 | 35 | 35 |
| of which **withheld** | 8 | 8 | 8 | 8 |

Status of each column: **STAGE1** 650 per single cell / 2,626 per multi cell · **ROLE** (metadata
correction only) 4 / 20 · **ENRICH** 6 / 70.

### 2.2 Category 1 — Professional performance

**Unchanged and preserved exactly.** Source: Wyscout, via Combined Data → `s01` → `s09` → the
datasets. Type `float`; units are per-90 counts, percentages, metres or rates according to the name.
Status **STAGE1** — present today.

Naming: single-season `<metric>` (one column); multi-season `<metric>_s1` … `<metric>_s5`. Every metric
also carries `avail_<metric>` / `avail_<metric>_s{k}` (category 7).

#### GK — 21

1. `Save rate, %` | 2. `Prevented goals per 90` | 3. `Conceded goals per 90`
4. `xG against per 90` | 5. `clean_sheet_rate` | 6. `Shots against per 90`
7. `Exits per 90` | 8. `Back passes received as GK per 90` | 9. `Passes per 90`
10. `Accurate passes, %` | 11. `Accurate short / medium passes, %` | 12. `Long passes per 90`
13. `Accurate long passes, %` | 14. `Forward passes per 90` | 15. `Accurate vertical passes, %`
16. `Average long pass length, m` | 17. `Successful defensive actions per 90` | 18. `Aerial duels per 90`
19. `Aerial duels won, %` | 20. `Short / medium passes per 90` | 21. `Vertical passes per 90`

> `Back passes received as GK per 90` carries the §7.5 data-integrity flag — 93.0% exact zero, a vendor
> fault with a provider query recorded as a prerequisite. It is retained as approved.

#### DEF — 71

1. `Goals per 90` | 2. `Non-penalty goals per 90` | 3. `Head goals per 90`
4. `xG per 90` | 5. `Shots per 90` | 6. `Shots on target, %`
7. `Goal conversion, %` | 8. `Touches in box per 90` | 9. `xA per 90`
10. `Assists per 90` | 11. `Key passes per 90` | 12. `Shot assists per 90`
13. `Second assists per 90` | 14. `Third assists per 90` | 15. `Smart passes per 90`
16. `Accurate smart passes, %` | 17. `Through passes per 90` | 18. `Accurate through passes, %`
19. `Deep completions per 90` | 20. `Passes to penalty area per 90` | 21. `Accurate passes to penalty area, %`
22. `Crosses per 90` | 23. `Accurate crosses, %` | 24. `Crosses from left flank per 90`
25. `Accurate crosses from left flank, %` | 26. `Crosses from right flank per 90` | 27. `Accurate crosses from right flank, %`
28. `Crosses to goalie box per 90` | 29. `Deep completed crosses per 90` | 30. `Passes per 90`
31. `Accurate passes, %` | 32. `Short / medium passes per 90` | 33. `Accurate short / medium passes, %`
34. `Long passes per 90` | 35. `Accurate long passes, %` | 36. `Forward passes per 90`
37. `Accurate forward passes, %` | 38. `Back passes per 90` | 39. `Accurate back passes, %`
40. `Vertical passes per 90` | 41. `Accurate vertical passes, %` | 42. `Average pass length, m`
43. `Average long pass length, m` | 44. `Received passes per 90` | 45. `Received long passes per 90`
46. `Progressive passes per 90` | 47. `Accurate progressive passes, %` | 48. `Passes to final third per 90`
49. `Accurate passes to final third, %` | 50. `Progressive runs per 90` | 51. `Accelerations per 90`
52. `Dribbles per 90` | 53. `Successful dribbles, %` | 54. `PAdj Interceptions`
55. `PAdj Sliding tackles` | 56. `Duels won, %` | 57. `Defensive duels per 90`
58. `Defensive duels won, %` | 59. `Offensive duels per 90` | 60. `Offensive duels won, %`
61. `Aerial duels per 90` | 62. `Aerial duels won, %` | 63. `Fouls per 90`
64. `Fouls suffered per 90` | 65. `Successful attacking actions per 90` | 66. `Interceptions per 90`
67. `Sliding tackles per 90` | 68. `Shots blocked per 90` | 69. `Successful defensive actions per 90`
70. `Yellow cards per 90` | 71. `Duels per 90`

#### MID — 71

**Identical in membership to the DEF set**, by approval. Reproduced so the specification is complete.

1. `Goals per 90` | 2. `Non-penalty goals per 90` | 3. `Head goals per 90`
4. `xG per 90` | 5. `Shots per 90` | 6. `Shots on target, %`
7. `Goal conversion, %` | 8. `Touches in box per 90` | 9. `xA per 90`
10. `Assists per 90` | 11. `Key passes per 90` | 12. `Shot assists per 90`
13. `Second assists per 90` | 14. `Third assists per 90` | 15. `Smart passes per 90`
16. `Accurate smart passes, %` | 17. `Through passes per 90` | 18. `Accurate through passes, %`
19. `Deep completions per 90` | 20. `Passes to penalty area per 90` | 21. `Accurate passes to penalty area, %`
22. `Crosses per 90` | 23. `Accurate crosses, %` | 24. `Crosses from left flank per 90`
25. `Accurate crosses from left flank, %` | 26. `Crosses from right flank per 90` | 27. `Accurate crosses from right flank, %`
28. `Crosses to goalie box per 90` | 29. `Deep completed crosses per 90` | 30. `Passes per 90`
31. `Accurate passes, %` | 32. `Short / medium passes per 90` | 33. `Accurate short / medium passes, %`
34. `Long passes per 90` | 35. `Accurate long passes, %` | 36. `Forward passes per 90`
37. `Accurate forward passes, %` | 38. `Back passes per 90` | 39. `Accurate back passes, %`
40. `Vertical passes per 90` | 41. `Accurate vertical passes, %` | 42. `Average pass length, m`
43. `Average long pass length, m` | 44. `Received passes per 90` | 45. `Received long passes per 90`
46. `Progressive passes per 90` | 47. `Accurate progressive passes, %` | 48. `Passes to final third per 90`
49. `Accurate passes to final third, %` | 50. `Progressive runs per 90` | 51. `Accelerations per 90`
52. `Dribbles per 90` | 53. `Successful dribbles, %` | 54. `PAdj Interceptions`
55. `PAdj Sliding tackles` | 56. `Duels won, %` | 57. `Defensive duels per 90`
58. `Defensive duels won, %` | 59. `Offensive duels per 90` | 60. `Offensive duels won, %`
61. `Aerial duels per 90` | 62. `Aerial duels won, %` | 63. `Fouls per 90`
64. `Fouls suffered per 90` | 65. `Successful attacking actions per 90` | 66. `Interceptions per 90`
67. `Sliding tackles per 90` | 68. `Shots blocked per 90` | 69. `Successful defensive actions per 90`
70. `Yellow cards per 90` | 71. `Duels per 90`

#### FWD — 68

1. `Goals per 90` | 2. `Non-penalty goals per 90` | 3. `Head goals per 90`
4. `xG per 90` | 5. `Shots per 90` | 6. `Shots on target, %`
7. `Goal conversion, %` | 8. `Touches in box per 90` | 9. `xA per 90`
10. `Assists per 90` | 11. `Key passes per 90` | 12. `Shot assists per 90`
13. `Second assists per 90` | 14. `Third assists per 90` | 15. `Smart passes per 90`
16. `Accurate smart passes, %` | 17. `Through passes per 90` | 18. `Accurate through passes, %`
19. `Deep completions per 90` | 20. `Passes to penalty area per 90` | 21. `Accurate passes to penalty area, %`
22. `Crosses per 90` | 23. `Accurate crosses, %` | 24. `Crosses from left flank per 90`
25. `Accurate crosses from left flank, %` | 26. `Crosses from right flank per 90` | 27. `Accurate crosses from right flank, %`
28. `Crosses to goalie box per 90` | 29. `Deep completed crosses per 90` | 30. `Passes per 90`
31. `Accurate passes, %` | 32. `Short / medium passes per 90` | 33. `Accurate short / medium passes, %`
34. `Long passes per 90` | 35. `Accurate long passes, %` | 36. `Forward passes per 90`
37. `Accurate forward passes, %` | 38. `Back passes per 90` | 39. `Accurate back passes, %`
40. `Vertical passes per 90` | 41. `Accurate vertical passes, %` | 42. `Average pass length, m`
43. `Average long pass length, m` | 44. `Received passes per 90` | 45. `Received long passes per 90`
46. `Progressive passes per 90` | 47. `Accurate progressive passes, %` | 48. `Passes to final third per 90`
49. `Accurate passes to final third, %` | 50. `Progressive runs per 90` | 51. `Accelerations per 90`
52. `Dribbles per 90` | 53. `Successful dribbles, %` | 54. `PAdj Interceptions`
55. `PAdj Sliding tackles` | 56. `Duels won, %` | 57. `Defensive duels per 90`
58. `Defensive duels won, %` | 59. `Offensive duels per 90` | 60. `Offensive duels won, %`
61. `Aerial duels per 90` | 62. `Aerial duels won, %` | 63. `Fouls per 90`
64. `Fouls suffered per 90` | 65. `Successful attacking actions per 90` | 66. `Penalty conversion, %`
67. `Duels per 90` | 68. `Penalties taken`

> `Penalty conversion, %` is valid on **27.9%** of forward-seasons because 72.1% of forwards took no
> penalty. It enters as the ratio **plus** its availability indicator **plus** `Penalties taken` as an
> input in its own right, so "takes penalties at all" and "converts them" are two readable facts.

### 2.3 Categories 2–9 — every non-metric field

Identical for all four positional groups. **ST** is the status: `STAGE1` present today · `ROLE`
present, needs the metadata correction of Part 4 · `ENRICH` requires the additive layer.
**Kind**: `input` raw candidate · `key` contextual reference · `struct` structural metadata.

| # | source column | research column — single | research column — multi | meaning | units | dtype | kind | ST |
|---|---|---|---|---|---|---|---|---|
| **2** | `Birthday` | `age` | `age_s1..s5` | age in completed years at the season reference date | years | int | input | STAGE1 |
| | `Height` | `height` | `height` *(static)* | listed height | cm | float | input | STAGE1 |
| | `Weight` | `weight` | `weight` *(static)* | listed weight | kg | float | input | STAGE1 |
| | `Foot` | `foot` | `foot` *(static)* | preferred foot | right/left/both | category | input | STAGE1 |
| | `Birth country` | `birth_country` | `birth_country` *(static)* | country of birth | — | category | input | STAGE1 |
| | `Passport country` | `passport_country` | `passport_country` *(static)* | passport country or countries | — | category | input | STAGE1 |
| **3** | `Minutes played` | `minutes` | `minutes_s1..s5` | minutes played that season, summed over the in-scope spells | minutes | float | input | **ROLE** |
| | `Matches played` | `matches` | `matches_s1..s5` | appearances that season, summed over the in-scope spells | matches | float | input | **ROLE** |
| **4** | Stage 1 | `pos` | `pos` | coarse positional group; **constant within a cell** | GK/DEF/MID/FWD | category | key | STAGE1 |
| | Wyscout `Primary position`, via `s01` | `pos_primary` | `pos_primary_s1..s5` | primary position code that season — 27 codes | GK, RCB, LCB, RB, LB, RWB, LWB, DMF, RCMF, LCMF, AMF, RW, LW, CF … | category | input | **ENRICH** |
| | Wyscout `Position`, via `s01` | `pos_list` | `pos_list_s1..s5` | every position occupied that season, e.g. `LCB, RDMF` | — | category | input | **ENRICH** |
| **5** | frozen tier split | `tier` | `tier_s1..s5` | competitive tier of that season | 1 = Top Five, 2 = Tier 2 | int | input | STAGE1 |
| | Stage 1 | `tier_best` | `tier_best_s1..s5` | best tier reached in that season | 1 / 2 | int | input | STAGE1 |
| | Stage 1 | `n_comps` | `n_comps_s1..s5` | in-scope competitions contributing to that season | count | int | input | STAGE1 |
| | Combined Data file name | `comp` | `comp_s1..s5` | competition identity, one of the eight approved leagues | — | category | **key** | **ROLE** |
| | Combined Data `Team` | `club` | `club_s1..s5` | club identity that season | — | category | **key** | **ROLE** |
| **6** | `mv_start_eur` | `mv_start_eur` | `mv_start_eur_s1..s5` | Transfermarkt valuation resolved in that season's start window | EUR | float | input | STAGE1 |
| | `mv_end_eur` | `mv_end_eur` | `mv_end_eur_s1..s5` | Transfermarkt valuation resolved in that season's end window — the approved representation | EUR | float | input | STAGE1 |
| **7** | Stage 1 | `avail_<metric>` | `avail_<metric>_s1..s5` | whether that metric is a valid number in that season | 0/1 | bool | input | STAGE1 |
| | `inj_count` | `inj_count` | `inj_count_s1..s5` | dated injury records overlapping that season | count | int | input | **ENRICH** |
| | `inj_days_out` | `inj_days_out` | `inj_days_out_s1..s5` | union of injury intervals — unique days inside that season with ≥1 injury | days | int | input | **ENRICH** |
| | `inj_games_missed` | `inj_games_missed` | `inj_games_missed_s1..s5` | source `games_missed`, pro-rated by season overlap | matches | int | input | **ENRICH** |
| | `inj_max_days` | `inj_max_days` | `inj_max_days_s1..s5` | largest single injury-record overlap with that season | days | int | input | **ENRICH** |
| **8** | `tm_prior_paid_sale` | **excluded** | `tm_prior_paid_sale_s1..s5` | ≥1 prior permanent transfer with a documented positive fee, as at that season's cutoff | 0/1 | int | input | **ENRICH** |
| | `tm_prior_paid_transfer_count` | **excluded** | `tm_prior_paid_transfer_count_s1..s5` | how many such transfers | count | int | input | **ENRICH** |
| | `tm_prior_max_fee_eur` | **excluded** | `tm_prior_max_fee_eur_s1..s5` | highest documented fee among them | EUR | float | input | **ENRICH** |
| | `tm_prior_max_fee_date` | **excluded** | `tm_prior_max_fee_date_s1..s5` | date of that maximum — **paired with the fee above** | date | date | input | **ENRICH** |
| | `tm_prior_last_paid_fee_eur` | **excluded** | `tm_prior_last_paid_fee_eur_s1..s5` | fee of the **most recent** such transfer — **never replaced by the maximum** | EUR | float | input | **ENRICH** |
| | `tm_prior_last_paid_date` | **excluded** | `tm_prior_last_paid_date_s1..s5` | date of that most recent paid transfer — **paired with the fee above** | date | date | input | **ENRICH** |
| | `tm_prior_move_count` | **excluded** | `tm_prior_move_count_s1..s5` | all documented club movement events: paid, free, undisclosed, loan, loan return | count | int | input | **ENRICH** |
| | derived at the join | **excluded** | `tm_identity_present_s1..s5` | whether the player carries a Transfermarkt identity; without one every `tm_prior_*` reads 0 and cannot be told apart from a documented zero | 0/1 | bool | input | **ENRICH** |
| **9** | Stage 1 | `slot_rs1` *(= `cutoff_season`)*; `slot_rs2..rs5` **all null** | `slot_rs1..rs5` | calendar season of that slot | year | int | struct | STAGE1 |
| | Stage 1 | `rs_s1` *(constant)*; `rs_s2..s5` **all null** | `rs_s1..s5` | research-season ordinal of that slot | index | float | struct | STAGE1 |
| | Stage 1 | `obs_s1` *(constant)* | `obs_s1..s5` | slot occupancy / ordinal | index | float | struct | STAGE1 |
| | Stage 1 | `n_rows` | `n_rows_s1..s5` | in-scope spells that built that slot | count | int | struct | STAGE1 |
| | Stage 1 | `g1..g4` **all null** | `g1..g4` | calendar years between slot *k* and *k+1* | years | float | struct | STAGE1 |
| | Stage 1 | `n_obs_seasons` *(= 1)* | `n_obs_seasons` *(= depth)* | observed qualifying seasons | count | int | struct | STAGE1 |
| | Stage 1 | `span_years` *(= 0)* | `span_years` | calendar years oldest → newest slot | years | float | struct | STAGE1 |
| | Stage 1 | `n_gap_years` *(= 0)* | `n_gap_years` | calendar years skipped inside the window | years | float | struct | STAGE1 |
| | Stage 1 | `depth` / `depth_name` / `depth_i` *(= 1)* | `depth` / `depth_name` / `depth_i` | the input depth | — | int | struct | STAGE1 |

### 2.4 Withheld — not raw feature candidates

Eight columns per cell. Identified separately and never read as inputs.

| column | role | note |
|---|---|---|
| `pid` | identifier | canonical player key: `TM<tm_id>`, else `WY<wyscout_id>` |
| `obs_id` | identifier | observation key |
| `player_name` | identifier | display name |
| `setting` | identifier | `single` / `multi` |
| `cutoff_season` | identifier | **duplicates `slot_rs1` exactly on every row** |
| `final_class` | **prediction target** | Superstar / Elite / Regular |
| `split` | eligibility | development / test — **read it, never re-derive it; the two versions share one split group** |
| `pos_dominant_share` | validation | share of minutes in the assigned positional group |

`classification_B` additionally carries `version`, `route`, `n_qual_seasons`, `window_first`,
`window_last`, `window_len` — all label provenance, all withheld.

---

## Part 3 — Row structures

The four worked illustrations — **real anonymised observations at depths 1, 2, 3 and 5**, every
non-metric field shown in full, four named metrics standing for the 71 — are in
**`specification/ROW_STRUCTURE_EXAMPLES.md`**. What they establish:

1. **Static information appears once**: `height`, `weight`, `foot`, `birth_country`,
   `passport_country`, and `pos` as the cell key. **`age` is not static** — it is carried per slot.
2. **Every other category is season-specific**, attached to its slot by the `_s{k}` suffix, with
   `slot_rs{k}` naming the calendar season that slot holds. The association between a metric value, a
   valuation, a tier, a club and a season is explicit in the column name, never inferred.
3. **`s1` is always the most recent slot.**
4. **Depth is exact**, so the three depth blocks are individually rectangular; raggedness exists only
   *between* blocks.
5. **Calendar gaps are visible, not smoothed** — the depth-5 example carries `g1 = 2`, `g3 = 2`,
   `span_years = 6`, `n_gap_years = 2` across seasons 2015, 2016, 2018, 2019, 2021.
6. **The single-season vector contains no history at all**, verified column by column.

The depth-5 example also shows the transfer block behaving as intended: `tm_prior_move_count_s{k}`
rising 6 → 6 → 9 → 11 → 11 across the slots while the fee and its date stay fixed at
€ 15 000 000 / 2015-07-15 — a player who kept moving, but never again for a documented fee.

---

## Part 4 — Metadata corrections

Three corrections to the frozen Stage 1 **metadata**. **No dataset is rebuilt**; all three change role
classifications in `STAGE_01_COLUMN_REGISTRY.csv` and the derived `STAGE_01_INPUT_SPECIFICATION.json`.

### 4.1 Exposure — eligibility use and predictive use are different things

**MEASURED HERE.** Unslotted `minutes` and `matches` are classified `population_eligibility`
("exposure at the observation") and withheld — in `classification_A|*|single`,
`classification_B|*|single`, `destination_performance|*|single` and both market-value settings.
Slotted `minutes_s{k}` / `matches_s{k}` are already `predictive_input`.

The screen *uses* exposure to decide who enters the population. That does not make the same historical
exposure unusable as information about the player. §11 of the approved framework lists the Opportunity
family — minutes, appearances, minutes per appearance, share at the best tier — as available in the
single-season setting, and under the registry as frozen none of it is buildable there.

**Correction:** `minutes` and `matches` become `predictive_input` in every setting, with the
justification rewritten to say the column is both the eligibility quantity and a legitimate predictive
input, and that the screen is recorded separately.

**No future exposure is thereby exposed.** In classification every slot is a qualifying season at or
before the cutoff by construction; there is no destination side and no post-cutoff season anywhere in
the vector. The correction admits **historical** exposure only. *(The equivalent correction for the
destination family must be made with the destination-side rule in view — that is outside this branch's
remit, and the correction should be made once in the shared registry so the branches stay consistent.)*

### 4.2 Competitive context — `comp` and `club` as reference keys

**MEASURED HERE.** `comp` (8 competitions) and `club` (137–200 distinct per cell) are classified
`identifier` and withheld. `tier`, `tier_best` and `n_comps` are available. Season is available via
`slot_rs{k}`.

**Correction:** reclassify `comp_s{k}` and `club_s{k}` as **contextual reference keys** — readable
during feature construction, with **no commitment to encoding them in the final feature vector**. A
distinct role name such as `context_reference_key` expresses this better than either `identifier` or
`predictive_input`. The working preference remains tier-based and characteristic-based context over
direct identity encoding; the encoding decision is not taken here.

### 4.3 Sub-position

**Correction:** `pos_primary_s{k}` and `pos_list_s{k}` added as `predictive_input`. The coarse `pos`
remains a key — it is constant within a cell by construction. §6.3.2 of the approved framework
explicitly contemplates position entering a representation as a feature, requiring only that it be the
positional information as at the cutoff, which `pos_primary` for slot *k* is.

---

## Part 5 — Shared construction principles across the settings

The intended approach is **one feature methodology with two scopes**, not two methodologies.

**Stage A — the single-season foundation, built first.** Features describing a player in one observed
season: professional performance and ability; relationships *between* professional metrics;
economic status and within-season change (`mv_start_eur` → `mv_end_eur`); demographic and competitive
context; playing exposure and positional characteristics.

**Stage B — the extension.** The same definitions applied per slot in the multi-season setting, plus
the history families that only exist there: historical performance, development, stability and trend,
and economic or competitive progression.

**What "shared" means, precisely.**

| shared | not shared |
|---|---|
| the family definitions and their professional reasoning | anything fitted |
| the per-season formula for a quantity that exists in both settings | the development population each cell screens on |
| the aggregation rules, declared minima and naming scheme | the screening statistics |
| the transformation decisions | the stability selection and its output |
| the treatment of availability and genuine missingness | the feature budget (§10.6: per cell) |

**This does not require the final statistically selected feature lists to be identical**, and §12.1
guarantees they will not be: selection runs once per cell, on that cell's own development population.
The coherence requirement is on the *definitions*, so that a feature meaning "progressive passing
volume relative to total passing" means the same thing in both settings and in both versions.

One consequence to plan for: a single-season feature is, by construction, the `min_slots_required = 1`
case of its multi-season counterpart evaluated at `s1`. Writing the single-season definitions first and
the slot reductions second keeps that relationship exact rather than approximate.

---

## Part 6 — Raw-data details resolved

Verified for this document; full output in `evidence/PART6_VERIFICATIONS.txt`.

### 6.1 A successful join is not documented completeness

**The earlier report's "coverage 1.0000" was join coverage, and it was stated too strongly.** The
transfer fields are a Transfermarkt enrichment, and **0 means "nothing documented", never null**. A row
with no Transfermarkt identity still joins and still reads 0.

**MEASURED HERE**, on the 47,539 in-scope spells:

| | |
|---|---|
| spells that joined a source row | **47,539 / 47,539** |
| spells with **no Transfermarkt identity** | **362 (0.76%)** |
| of those, `tm_prior_move_count == 0` | **362 of 362 (100%)** |
| of the rest, `tm_prior_move_count == 0` | 376 of 47,177 (0.80%) |

At the classification cells the picture is better still: **99.89–99.95%** of slot-1 observations carry
a Transfermarkt identity.

**So two different zeros exist**, and `tm_identity_present_s{k}` separates them exactly: a documented
"no movement" (0.80% of identified players) versus "no history was available to document" (0.76% of
spells). The indicator is part of the enrichment for this reason. Beyond it, **the depth of what
Transfermarkt documents for a given identified player is not measurable from inside this data** and no
claim about it is made.

### 6.2 Free transfers and undisclosed fees cannot be distinguished — claim withdrawn

The earlier report presented `move_count > 0 and paid_count == 0` as "free or undisclosed". **That
claim is withdrawn.** The source carries no column that splits this bucket. It mixes a genuine free
transfer, an undisclosed fee, a loan, a loan return, a youth move, and a transfer whose fee
Transfermarkt never recorded.

**What the two counts genuinely separate**, MEASURED HERE over 47,539 spells:

| state | test | share |
|---|---|---:|
| no documented movement of any kind | `move_count == 0` | 0.0155 |
| **movement with no documented positive fee** | `move_count > 0 and paid_count == 0` | 0.3829 |
| at least one documented positive fee | `paid_count > 0` | 0.6016 |

The middle state must be named for what it is — **"movement with no documented positive fee"** — in the
feature register, in any derived feature's description, and in the paper.

### 6.3 Fee and date pairs are preserved

**MEASURED HERE, and the concern was well founded.** Among the 28,601 spells with at least one
documented paid transfer, **`last_paid_fee` < `max_fee` on 4,548 of them — 15.90%**. Replacing the most
recent fee by the maximum would corrupt one paid row in six.

**The consolidation rule, corrected:** take **all seven transfer fields from the single spell with the
latest `transfer_history_cutoff`** within the player-season, tie-broken by minutes then by source row
order. One spell, one coherent record; `max_fee` stays with `max_fee_date` and `last_paid_fee` stays
with `last_paid_date`. **No field is ever maximised across spells.**

Supporting measurements: 1,274 of 46,264 player-seasons (2.75%) are built from more than one in-scope
spell; **0 of them carry different `transfer_history_cutoff` values**, and exactly **1** shows any
disagreement between its spells — which the minutes tie-break resolves deterministically.
*(The maximum-based rule proposed in the earlier report is withdrawn.)*

### 6.4 `transfer_history_cutoff` and the prediction cutoff

**MEASURED HERE**, over all 88 in-scope league-season files, every one resolved by rule:

| | |
|---|---|
| `transfer_history_cutoff − season_start` | **exactly 62 days** — min, median and max all 62 |
| cutoff strictly before that season's end | **88 of 88** |
| rows whose `last_paid_date` exceeds their own cutoff | **0** |
| rows whose `max_fee_date` exceeds their own cutoff | **0** |

A classification prediction cutoff is the **end of the input window** — the end of the slot-depth
season. So for every slot *k*:

```
slot-k transfer cutoff = slot-k season_start + 62 days
                       < slot-k season_end
                      <= end of the input window
                       = the prediction cutoff
```

**No post-cutoff transfer can enter at any depth.**

**The lag, recorded rather than repaired.** Because the cutoff falls 62 days into the season, a transfer
completed *during* a season is not in that season's record; it first appears in the next season's. For
slot `s1` — the most recent — the player's latest move may therefore be invisible. The representation
**lags, it never leads**, which is the safe direction. It is a property of the source and is stated, not
patched.

### 6.5 The injury fields respect the season-end cutoff

The four fields are defined on injury records **overlapping** the season, with `inj_days_out` the union
of intervals clipped to days **inside** the season. The testable consequence is that no field may exceed
its season's length. **MEASURED HERE** over 47,539 spells (season length 365–366 days):

| check | result |
|---|---|
| `inj_days_out` > season length | **0** |
| `inj_max_days` > season length | **0** |
| `inj_max_days` > `inj_days_out` | **0** |
| nulls in any of the four fields | **0** |
| `inj_games_missed` > the player's own appearances | 5,238 (11.0%) — **expected**: it counts fixtures missed, not fixtures played, and is not a cutoff violation |

**Verdict:** every injury field is bounded inside its own season window, which ends at or before the
prediction cutoff at every depth. No injury field reads a date after the season it is attached to.

### 6.6 Historical exposure without future exposure

In classification, slots `s1..s_depth` are qualifying seasons at or before the cutoff by construction,
and the vector contains no post-cutoff season and no destination side. Admitting `minutes` and
`matches` as predictive inputs (4.1) therefore exposes **historical** exposure only. The destination
family's version of this correction is a separate question with a destination-side rule attached, and is
not settled here.

### 6.7 League and club remain reference keys

Per 4.2: readable during construction, with **no commitment to direct encoding** in the final vector.
No normalization, percentile feature or contextual-adjustment formula is committed to here.

### 6.8 Nothing derived

**No transfer recency, no derived indicator, no injury composite and no other new feature is
constructed in this specification.** Dates are carried as dates. The one exception is
`tm_identity_present`, which is not a feature about the player but a statement about the record, and
without which the two kinds of zero in 6.1 are indistinguishable.

---

## Part 7 — What is being asked for approval

| # | item | effect |
|---|---|---|
| **1** | **The single-season rule** — no career history of any kind; `tm_prior_*` excluded | reverses `RAW_INFORMATION_BASE_AND_PRINCIPLES.md` §2.8 |
| **2** | **The multi-season transfer block** — 7 fields + `tm_identity_present`, per slot, consolidated from the single latest-cutoff spell | 40 new columns per multi cell |
| **3** | **The injury block** — 4 fields per slot, both settings | 4 new columns per single cell, 20 per multi |
| **4** | **The sub-position block** — `pos_primary`, `pos_list` per slot, both settings | 2 / 10 new columns |
| **5** | **Metadata correction 4.1** — exposure becomes a predictive input in every setting | no new column |
| **6** | **Metadata correction 4.2** — `comp` / `club` become contextual reference keys | no new column |
| **7** | **The field inventory of Part 2 and the row structures of Part 3** as the agreed raw base | — |

**How the enrichment is built, once approved.** An **additive** Stage 1 layer: new columns only, no
existing value altered, no row added or removed, no population changed. Its own script, log and
fingerprint; the four Stage 1 validation suites re-run; a new check that no `tm_prior_*` or injury date
exceeds its own slot's cutoff; and confirmation that all 32 datasets' row counts and every pre-existing
column value are byte-identical. **The same layer, under identical input rules, is made available to
`stage_03_advanced/`.**

## Part 8 — Next stage

On approval, classical feature engineering begins **with the single-season setting**: EDA on the
approved raw variables above, investigation of the relationships between them, and a scientifically
justified set of current-season features. The multi-season extension follows once the single-season
construction principles are established.

Still deliberately open, per the previous round: **candidate-pool size, statistical screening
thresholds and the final selection methodology**, for the coordinated investigation with the hybrid
branch — including the recorded incompatibility that **5 of 16 cells have development populations below
the 500-row screening minimum** (A single GK 110, A single FWD 398, A multi GK 330, B single GK 211,
B multi GK 319).

---

**No EDA was begun, no feature was derived, no statistical selection was performed, no frozen Stage 1
dataset was modified, and no model was trained. Presented for approval.**
