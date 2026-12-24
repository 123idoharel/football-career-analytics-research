# Award datasets — global recognition lists only

These are the **three global recognition lists** used by the approved evaluation framework
(`PROFESSIONAL_LEVEL_INDEX_METHODOLOGY.md` §9.6), and nothing else. Per-league awards,
Teams of the Season and Champions League awards were part of an earlier collection and are
**not used by this research**; they have been removed from this package and remain in the
operational project at `awards_and_extra_data_collection/files/`.

**Their only role is a supplementary sanity check after both indices are frozen.** They are
not an input, a target, a weight or a selection criterion, and §9.6's build gate
(`award`, `tots`, `ballon`, `yashin`, `fifpro`, `golden`) blocks the column names from
entering any feature table.

## The datasets

| file | rows | grain | contents | matched to a `Wyscout_id` |
|---|---|---|---|---|
| `05_european_golden_shoe.csv` | 111 | season | top-10 standings, goals, points, league factor | 106 |
| `06_ballon_dor.csv` | 348 | award year | Ballon d'Or top 30 **and** Yashin Trophy, separated by the `Award` column | 320 |
| `10_fifpro_world_11.csv` | 122 | award year | FIFPRO Men's World 11 | 117 |

## Supporting files, each filtered to these three datasets

| file | rows | why it is needed |
|---|---|---|
| `07_missing_information.csv` | 24 | every known gap in these three sources, with its reason |
| `12_completeness_matrix.csv` | 47 | expected vs sourced vs matched counts, per award × season |
| `13_players_without_wyscout_id.csv` | 30 | the 30 `NOT_FOUND` rows, each with evidence of absence |
| `15_absence_evidence.csv` | 15 | per-player proof that a missing player is genuinely absent from Combined Data, not merely unmatched |

## The data-integrity rule

**The external source decides who belongs in the dataset; Wyscout availability never changes
an award result or a ranking position.** Where a documented winner is absent from Combined
Data the row is retained with a blank `Wyscout_id` and `Wyscout_match = NOT_FOUND`. Rank 2 is
never promoted into rank 1. Every row carries its source name, source URL and source type, and
every matched row carries the name/club/season/date-of-birth evidence behind the match.

`Wyscout_id` is the same identifier as `Wyscout id` in Combined Data, so the identification
rule of `DATA_CONSTRUCTION.md` §4 — including the identity exceptions — applies before joining.

## Known limitations

- **Golden Shoe:** complete for all 11 seasons; 2018/19 has 11 rows because six players tied on
  44 points. **2019/20–2024/25 are provisional** — 54 rows come from archived snapshots rather
  than the final ESM publication.
- **Ballon d'Or:** 10 of 12 editions (2020 cancelled, 2026 pending). **2015 is not comparable**
  — the joint FIFA Ballon d'Or, a 23-man shortlist, vote percentages instead of points.
  `Position` is populated only from 2022; `Votes` is empty throughout. The evaluation period
  changes from calendar year to season at the 2022 edition.
- **Yashin Trophy** (inside `06`): all 12 award years represented; created 2019, 2020 ceremony
  cancelled, 2026 pending; six winners with points, all with verified Wyscout IDs.
- **FIFPRO World 11:** complete for all held editions, 2015–2025 × 11 players. The 2026 edition
  had not been announced. `Award_Year` is preserved rather than converted: the award is
  calendar-year based for 2015–2021 and season-based from 2022, recorded in `Evaluation_Period`
  and `Maps_To_Season` (blank for calendar-year editions). The XI is 1 GK + 3 DF + 3 MF + 3 FW
  **plus the highest-voted remaining outfielder**, so the positional split varies by edition.

**Coverage is thin by construction** — a few hundred player-seasons concentrated in tier 1.
§9.6 states what may and may not be concluded from them.
