# Row-structure illustrations — the raw input as a player actually receives it

Four real observations drawn from the **development** population of `classification_A`, MID, anonymised: the canonical key, the display name and the club names are replaced by tokens. Competition, season and all measured values are shown as they are.

The professional block is shown through **four named metrics of the 71**; the remaining 67 follow the identical naming and slot pattern and nothing else about them differs. The full list is in `APPROVED_METRIC_SETS.md`, the full field inventory in `FIELDS_MID_*.csv`.

`ENRICH` marks a field that does not exist in Stage 1 today and is part of the proposed additive layer. Everything else is read from the frozen datasets unchanged.

---

## 1 — Single-season setting, one observed season (`depth = 1`)

`classification_A / MID_single.parquet`, 681 rows × 193 columns. The whole vector describes one season. **There is no history block of any kind**, and the proposed historical-transfer enrichment is excluded from this setting by decision.

| block | column | value |
|---|---|---|
| identity *(withheld)* | `pid` · `obs_id` · `player_name` | `PLAYER-1` · `OBS-1` · *(withheld)* |
| **9 structure** | `slot_rs1` *(= `cutoff_season`, the observed season)* | **2015** |
| | `depth` · `n_obs_seasons` · `span_years` · `n_gap_years` | 1 · 1 · 0.00 · 0.00 *(constant in this setting)* |
| | `slot_rs2..rs5` · `g1..g4` · `rs_s2..s5` | **all null — 0 non-null rows in the entire dataset** |
| **2 demographic** | `age` · `height` · `weight` · `foot` | 24.00 · 185.00 · 75.00 · right |
| | `birth_country` · `passport_country` | Spain · ['Spain', 'Equatorial Guinea'] |
| **3 exposure** | `minutes` · `matches` *(ROLE correction)* | 1210 · 24.00 |
| **4 positional** | `pos` *(key, constant in cell)* | MID |
| | `pos_primary` · `pos_list` — **ENRICH** | DMF · DMF, LCMF, LDMF |
| **5 context** | `tier` · `tier_best` · `n_comps` | 1.00 · 1.00 · 1 |
| | `comp` · `club` *(reference keys)* | Premier League · Club A |
| **6 market value** | `mv_start_eur` · `mv_end_eur` | 8 000 000 · 8 000 000 |
| **7 injury** — **ENRICH** | `inj_count` · `inj_days_out` · `inj_games_missed` · `inj_max_days` | 0 · 0 · 0 · 0 |
| **8 transfer** | — | **excluded from the single-season setting** |
| **1 professional** *(4 of the 71)* | `Passes per 90` | 32.80 |
|  | `Accurate passes, %` | 82.77 |
|  | `Progressive passes per 90` | 7.14 |
|  | `xA per 90` | 0.07 |
| | `avail_Passes per 90` | True |
| | *…the other 67 metrics and their 67 availability indicators, same pattern* | |
| target *(withheld)* | `final_class` · `split` | *(withheld)* · development |

---

## 2 — Multi-season setting, two observed seasons (`depth = 2`)

`classification_A / MID_multi.parquet`. **`s1` is the most recent slot, `s5` the oldest.** At this depth slots `s3`…`s5` do not exist and every column of theirs is null — that absence is structural, is marked by `obs_s{k}`, and is never imputed.

### Static — one value for the whole observation

| column | value |
|---|---|
| `pid` · `obs_id` *(withheld)* | `PLAYER-2` · `OBS-2` |
| `height` · `weight` · `foot` | 185.00 · 75.00 · right |
| `birth_country` · `passport_country` | Spain · ['Spain', 'Equatorial Guinea'] |
| `pos` *(key, constant in cell)* | MID |
| `depth` · `n_obs_seasons` | 2 · 2 |
| `span_years` · `n_gap_years` | 1.00 · 0.00 |
| calendar gaps | `g1` = 1.00 · `g2` = — · `g3` = — · `g4` = — |
| `final_class` · `split` *(withheld)* | *(withheld)* · development |

### Season-specific — one value per slot

| block | column | **s1** | **s2** |
|---|---|---|---|
| **9 structure** | `slot_rs{k}` *(the calendar season this slot holds)* | **2016** | **2015** |
|  | `rs_s{k}` *(research-season ordinal)* | 2.00 | 1.00 |
|  | `obs_s{k}` | 2.00 | 1.00 |
|  | `n_rows_s{k}` *(spells that built the slot)* | 1 | 1 |
| **2 demographic** | `age_s{k}` | 25.00 | 24.00 |
| **3 exposure** | `minutes_s{k}` | 1904 | 1210 |
|  | `matches_s{k}` | 22.00 | 24.00 |
| **4 positional** *(ENRICH)* | `pos_primary_s{k}` | LCMF | DMF |
|  | `pos_list_s{k}` | LCMF, RCMF, DMF | DMF, LCMF, LDMF |
| **5 context** | `tier_s{k}` | 1.00 | 1.00 |
|  | `tier_best_s{k}` | 1.00 | 1.00 |
|  | `n_comps_s{k}` | 1 | 1 |
|  | `comp_s{k}` *(reference key)* | Premier League | Premier League |
|  | `club_s{k}` *(reference key)* | Club A | Club A |
| **6 market value** | `mv_start_eur_s{k}` | 8 000 000 | 8 000 000 |
|  | `mv_end_eur_s{k}` | 9 000 000 | 8 000 000 |
| **7 injury** *(ENRICH)* | `inj_count_s{k}` | 1 | 0 |
|  | `inj_days_out_s{k}` | 105 | 0 |
|  | `inj_games_missed_s{k}` | 6 | 0 |
|  | `inj_max_days_s{k}` | 105 | 0 |
| **8 transfer** *(ENRICH, multi only)* | `tm_identity_present_s{k}` | 1 | 1 |
|  | `tm_prior_paid_sale_s{k}` | 1 | 1 |
|  | `tm_prior_paid_transfer_count_s{k}` | 2 | 2 |
|  | `tm_prior_max_fee_eur_s{k}` | 6 000 000 | 6 000 000 |
|  | `tm_prior_max_fee_date_s{k}` | 2015-07-01 | 2015-07-01 |
|  | `tm_prior_last_paid_fee_eur_s{k}` | 6 000 000 | 6 000 000 |
|  | `tm_prior_last_paid_date_s{k}` | 2015-07-01 | 2015-07-01 |
|  | `tm_prior_move_count_s{k}` | 3 | 3 |
| **1 professional** | `Passes per 90_s{k}` *(4 of the 71)* | 41.22 | 32.80 |
|  | `Accurate passes, %_s{k}` | 82.68 | 82.77 |
|  | `Progressive passes per 90_s{k}` | 8.74 | 7.14 |
|  | `xA per 90_s{k}` | 0.02 | 0.07 |
|  | `avail_Passes per 90_s{k}` | True | True |
| | *…the other 67 metrics and their 67 availability indicators, same pattern* |  |  |

**Slots s3…s5 are present as columns and are entirely null.** `obs_s{k}` marks the absence, `avail_{metric}_s{k}` is a different flag and is never merged with it, and nothing is imputed. A feature must therefore be an available-slot reduction, never a fixed five-slot expression.

---

## 3 — Multi-season setting, three observed seasons (`depth = 3`)

`classification_A / MID_multi.parquet`. **`s1` is the most recent slot, `s5` the oldest.** At this depth slots `s4`…`s5` do not exist and every column of theirs is null — that absence is structural, is marked by `obs_s{k}`, and is never imputed.

### Static — one value for the whole observation

| column | value |
|---|---|
| `pid` · `obs_id` *(withheld)* | `PLAYER-3` · `OBS-3` |
| `height` · `weight` · `foot` | 185.00 · 75.00 · right |
| `birth_country` · `passport_country` | Spain · ['Spain', 'Equatorial Guinea'] |
| `pos` *(key, constant in cell)* | MID |
| `depth` · `n_obs_seasons` | 3 · 3 |
| `span_years` · `n_gap_years` | 2.00 · 0.00 |
| calendar gaps | `g1` = 1.00 · `g2` = 1.00 · `g3` = — · `g4` = — |
| `final_class` · `split` *(withheld)* | *(withheld)* · development |

### Season-specific — one value per slot

| block | column | **s1** | **s2** | **s3** |
|---|---|---|---|---|
| **9 structure** | `slot_rs{k}` *(the calendar season this slot holds)* | **2017** | **2016** | **2015** |
|  | `rs_s{k}` *(research-season ordinal)* | 3.00 | 2.00 | 1.00 |
|  | `obs_s{k}` | 3.00 | 2.00 | 1.00 |
|  | `n_rows_s{k}` *(spells that built the slot)* | 1 | 1 | 1.00 |
| **2 demographic** | `age_s{k}` | 26.00 | 25.00 | 24.00 |
| **3 exposure** | `minutes_s{k}` | 1678 | 1904 | 1210 |
|  | `matches_s{k}` | 21.00 | 22.00 | 24.00 |
| **4 positional** *(ENRICH)* | `pos_primary_s{k}` | DMF | LCMF | DMF |
|  | `pos_list_s{k}` | DMF, LCMF, RCMF | LCMF, RCMF, DMF | DMF, LCMF, LDMF |
| **5 context** | `tier_s{k}` | 1.00 | 1.00 | 1.00 |
|  | `tier_best_s{k}` | 1.00 | 1.00 | 1.00 |
|  | `n_comps_s{k}` | 1 | 1 | 1.00 |
|  | `comp_s{k}` *(reference key)* | Premier League | Premier League | Premier League |
|  | `club_s{k}` *(reference key)* | Club A | Club A | Club A |
| **6 market value** | `mv_start_eur_s{k}` | 9 000 000 | 8 000 000 | 8 000 000 |
|  | `mv_end_eur_s{k}` | 8 000 000 | 9 000 000 | 8 000 000 |
| **7 injury** *(ENRICH)* | `inj_count_s{k}` | 3 | 1 | 0 |
|  | `inj_days_out_s{k}` | 167 | 105 | 0 |
|  | `inj_games_missed_s{k}` | 17 | 6 | 0 |
|  | `inj_max_days_s{k}` | 98 | 105 | 0 |
| **8 transfer** *(ENRICH, multi only)* | `tm_identity_present_s{k}` | 1 | 1 | 1 |
|  | `tm_prior_paid_sale_s{k}` | 1 | 1 | 1 |
|  | `tm_prior_paid_transfer_count_s{k}` | 2 | 2 | 2 |
|  | `tm_prior_max_fee_eur_s{k}` | 6 000 000 | 6 000 000 | 6 000 000 |
|  | `tm_prior_max_fee_date_s{k}` | 2015-07-01 | 2015-07-01 | 2015-07-01 |
|  | `tm_prior_last_paid_fee_eur_s{k}` | 6 000 000 | 6 000 000 | 6 000 000 |
|  | `tm_prior_last_paid_date_s{k}` | 2015-07-01 | 2015-07-01 | 2015-07-01 |
|  | `tm_prior_move_count_s{k}` | 3 | 3 | 3 |
| **1 professional** | `Passes per 90_s{k}` *(4 of the 71)* | 38.83 | 41.22 | 32.80 |
|  | `Accurate passes, %_s{k}` | 83.70 | 82.68 | 82.77 |
|  | `Progressive passes per 90_s{k}` | 6.54 | 8.74 | 7.14 |
|  | `xA per 90_s{k}` | 0.02 | 0.02 | 0.07 |
|  | `avail_Passes per 90_s{k}` | True | True | True |
| | *…the other 67 metrics and their 67 availability indicators, same pattern* |  |  |  |

**Slots s4…s5 are present as columns and are entirely null.** `obs_s{k}` marks the absence, `avail_{metric}_s{k}` is a different flag and is never merged with it, and nothing is imputed. A feature must therefore be an available-slot reduction, never a fixed five-slot expression.

---

## 5 — Multi-season setting, five observed seasons (`depth = 5`)

`classification_A / MID_multi.parquet`. **`s1` is the most recent slot, `s5` the oldest.** At depth 5 every slot is filled.

### Static — one value for the whole observation

| column | value |
|---|---|
| `pid` · `obs_id` *(withheld)* | `PLAYER-5` · `OBS-5` |
| `height` · `weight` · `foot` | 170.00 · 68.00 · right |
| `birth_country` · `passport_country` | Netherlands · ['Netherlands'] |
| `pos` *(key, constant in cell)* | MID |
| `depth` · `n_obs_seasons` | 5 · 5 |
| `span_years` · `n_gap_years` | 6.00 · 2.00 |
| calendar gaps | `g1` = 2.00 · `g2` = 1.00 · `g3` = 2.00 · `g4` = 1.00 |
| `final_class` · `split` *(withheld)* | *(withheld)* · development |

### Season-specific — one value per slot

| block | column | **s1** | **s2** | **s3** | **s4** | **s5** |
|---|---|---|---|---|---|---|
| **9 structure** | `slot_rs{k}` *(the calendar season this slot holds)* | **2021** | **2019** | **2018** | **2016** | **2015** |
|  | `rs_s{k}` *(research-season ordinal)* | 5.00 | 4.00 | 3.00 | 2.00 | 1.00 |
|  | `obs_s{k}` | 5.00 | 4.00 | 3.00 | 2.00 | 1.00 |
|  | `n_rows_s{k}` *(spells that built the slot)* | 1 | 1 | 1.00 | 1.00 | 1.00 |
| **2 demographic** | `age_s{k}` | 31.00 | 29.00 | 28.00 | 26.00 | 25.00 |
| **3 exposure** | `minutes_s{k}` | 2910 | 1065 | 2834 | 1082 | 1612 |
|  | `matches_s{k}` | 34.00 | 18.00 | 33.00 | 16.00 | 22.00 |
| **4 positional** *(ENRICH)* | `pos_primary_s{k}` | LDMF | RCB | DMF | RCMF3 | LDMF |
|  | `pos_list_s{k}` | LDMF, RDMF, DMF | RCB, LDMF, DMF | DMF, RDMF | RCMF3 | LDMF, LCMF, RDMF |
| **5 context** | `tier_s{k}` | 2.00 | 2.00 | 2.00 | 1.00 | 1.00 |
|  | `tier_best_s{k}` | 2.00 | 2.00 | 2.00 | 1.00 | 1.00 |
|  | `n_comps_s{k}` | 1 | 1 | 1.00 | 1.00 | 1.00 |
|  | `comp_s{k}` *(reference key)* | Eredivisie | Eredivisie | Eredivisie | Premier League | Premier League |
|  | `club_s{k}` *(reference key)* | Club B | Club B | Club C | Club D | Club D |
| **6 market value** | `mv_start_eur_s{k}` | 2 000 000 | 5 500 000 | 6 500 000 | 11 000 000 | 10 000 000 |
|  | `mv_end_eur_s{k}` | 2 500 000 | 2 400 000 | 5 500 000 | 10 000 000 | 11 000 000 |
| **7 injury** *(ENRICH)* | `inj_count_s{k}` | 2 | 0 | 0 | 1 | 1 |
|  | `inj_days_out_s{k}` | 9 | 0 | 0 | 13 | 67 |
|  | `inj_games_missed_s{k}` | 2 | 0 | 0 | 2 | 14 |
|  | `inj_max_days_s{k}` | 5 | 0 | 0 | 13 | 67 |
| **8 transfer** *(ENRICH, multi only)* | `tm_identity_present_s{k}` | 1 | 1 | 1 | 1 | 1 |
|  | `tm_prior_paid_sale_s{k}` | 1 | 1 | 1 | 1 | 1 |
|  | `tm_prior_paid_transfer_count_s{k}` | 1 | 1 | 1 | 1 | 1 |
|  | `tm_prior_max_fee_eur_s{k}` | 15 000 000 | 15 000 000 | 15 000 000 | 15 000 000 | 15 000 000 |
|  | `tm_prior_max_fee_date_s{k}` | 2015-07-15 | 2015-07-15 | 2015-07-15 | 2015-07-15 | 2015-07-15 |
|  | `tm_prior_last_paid_fee_eur_s{k}` | 15 000 000 | 15 000 000 | 15 000 000 | 15 000 000 | 15 000 000 |
|  | `tm_prior_last_paid_date_s{k}` | 2015-07-15 | 2015-07-15 | 2015-07-15 | 2015-07-15 | 2015-07-15 |
|  | `tm_prior_move_count_s{k}` | 11 | 11 | 9 | 6 | 6 |
| **1 professional** | `Passes per 90_s{k}` *(4 of the 71)* | 65.57 | 68.11 | 69.45 | 49.82 | 42.77 |
|  | `Accurate passes, %_s{k}` | 88.58 | 89.70 | 89.25 | 89.15 | 85.12 |
|  | `Progressive passes per 90_s{k}` | 8.91 | 11.24 | 12.26 | 7.57 | 8.43 |
|  | `xA per 90_s{k}` | 0.05 | 0.05 | 0.06 | 0.02 | 0.04 |
|  | `avail_Passes per 90_s{k}` | True | True | True | True | True |
| | *…the other 67 metrics and their 67 availability indicators, same pattern* |  |  |  |  |  |

---

## What the four illustrations establish

1. **Static information appears once**: `height`, `weight`, `foot`, `birth_country`, `passport_country`, and `pos` as the cell key. `age` is **not** static — it is carried per slot.
2. **Every other category is season-specific and is attached to its slot by the `_s{k}` suffix**, with `slot_rs{k}` naming the calendar season that slot holds. The association between a metric value, a market value, a tier, a club and a season is therefore explicit in the column name, not inferred.
3. **`s1` is always the most recent slot**, so the same column position means "most recent" at every depth. The oldest observed season sits at `s{depth}`.
4. **Depth is exact.** `n_obs_seasons == depth` on every classification row, so the three depth blocks are individually rectangular; raggedness exists only *between* blocks.
5. **Calendar gaps are visible, not smoothed.** `g{k}` gives the calendar years between slot *k* and slot *k+1*, and `span_years` and `n_gap_years` summarise them. Adjacent slots are adjacent in the research-season index, not necessarily in the calendar.
6. **The single-season vector contains no history at all** — verified: `slot_rs2..rs5`, `g1..g4` and `rs_s2..s5` have **0 non-null values across all 681 rows**, and `depth`, `n_obs_seasons`, `span_years`, `n_gap_years` are constant.

*Generated by `evidence/p05_row_structures.py`. Clubs anonymised; all measured values are as stored.*
