# Shared Raw Information Infrastructure — Consolidated Specification

**All three research objectives. Status: APPROVED, BUILT AND VALIDATED — 2026-12-19.**
**370 validation checks, 0 failed.** All eight decisions of Part 5 were approved and applied; the
realised build is recorded in **[Part 6](#part-6--implementation-record)**.
Entry point: [`stage_01_data_construction/enriched/README.md`](stage_01_data_construction/enriched/README.md).

This is the authoritative consolidated specification. It supersedes
`SHARED_RAW_INFRASTRUCTURE_ASSESSMENT.md` and `SHARED_RAW_INFRASTRUCTURE_PROPOSAL.md`, which remain
as supporting documentation. Every figure is measured read-only against the frozen Stage 1 datasets
and the built classification enriched layer. No population, target, split, history setting or metric
set has been altered; no exclusion has been applied.

**Companions** — [`DESTINATION_TRANSFER_STRUCTURE.md`](DESTINATION_TRANSFER_STRUCTURE.md) (structure
with real rows) · `shared_assessment/CENSUS.txt`, `census_by_cell.csv` · `LEAGUE_SCOPE_AUDIT.txt`, `league_scope_corrections.csv` ·
`career_classification/evidence/BROAD_POPULATION_REVIEW.txt` · generators
`shared_assessment/q01_destination_structure.py` .. `q06_league_scope_audit.py`

---

## Part 1 — The five resolved issues

### 1.1 Market value — one authoritative season-end and season-start valuation

**The disagreement is traced to its source.** The two columns are two resolutions of the same concept
from two different tables. **MEASURED** on the 10 genuinely-different MID development rows:

| | matches |
|---|---:|
| `mv_anchor_eur` == `s03_valuations.mv_end_eur` | **1.0000** |
| dataset `mv_end_eur` == `s02_player_seasons.mv_end_eur` | **1.0000** |

Neither is corrupt. `s03_valuations` is the **dedicated valuation resolution** — it is what the
approved target is computed from, and it carries the provenance (`mv_end_date`, `val_comp`,
`val_comp_in_scope`, `season_end`) needed to audit the resolution. `s02_player_seasons.mv_end_eur`
is a spell-record carry-over in the player-season panel, with no valuation provenance.

**Per-slot coverage, `s03_valuations` versus the panel path currently in the files (MID):**

| slot | occupied | **end**: s03 | end: panel | **start**: s03 | start: panel | start: union | agreement where both |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 49 067 | **1.0000** | 0.9980 | 0.9189 | 0.9185 | **0.9193** | 0.9993 |
| 2 | 49 067 | **0.9072** | 0.9047 | 0.7967 | 0.8442 | **0.8447** | 0.9987 |
| 3 | 37 723 | **0.8802** | 0.8772 | 0.7593 | 0.8135 | **0.8141** | 0.9983 |
| 4 | 28 152 | **0.8556** | 0.8523 | 0.7321 | 0.7937 | **0.7941** | 0.9979 |
| 5 | 20 251 | **0.8346** | 0.8307 | 0.7170 | 0.7831 | **0.7835** | 0.9969 |

End values agree on **167,246 of 167,270** pooled slot-observations (0.9999).

**PROPOSED RESOLUTION.** Exactly **two** economic candidate inputs per season, resolved by one rule
applied identically in `single` and in every `multi` slot, with season-based names:

| name | source | why |
|---|---|---|
| **`mv_season_end_eur`** | `s03_valuations.mv_end_eur` | authoritative; complete (1.0000) on the cutoff season and ≥ the panel on every deeper slot; the exact baseline the approved target is measured from |
| **`mv_season_start_eur`** | `coalesce(s03_valuations.mv_start_eur, panel.mv_start_eur)` | the union is the maximum available at every depth; s03 alone loses 5–7 pp on historical slots, and the two agree on 0.9969–0.9993 where both exist. A companion `mv_season_start_source` records which supplied each value |

**No duplicate predictive inputs.** `mv_anchor_eur`, `mv_start_eur_anchor`, `mv_end_eur`,
`mv_start_eur` and the slotted `mv_end_eur_s{k}` / `mv_start_eur_s{k}` are all retained in the data
and demoted to `supporting_context`. Exactly one end value and one start value per season enters any
candidate list, in both settings.

**No change to the approved targets.** `y_1`, `y_2`, `y_3` continue to be the values already in the
frozen files, computed as `log(mv_t{H}_eur) − log(mv_anchor_eur)` from `s03_valuations`.
`mv_season_end_eur` on the anchor season is byte-identical to `mv_anchor_eur`, so the target's
baseline and the candidate input are the same number under one name — the duplication is removed
without touching the target definition.

### 1.2 Destination context — the `_d` descriptors are authoritative, and `ctx_*` is defective

**I had this backwards, and the correction matters.** I previously treated `ctx_*` as a harmless
renaming. It is not: it mis-resolves the destination competition.

The disagreeing rows are club-name collisions across countries — `club_d` **Arsenal** with
`comp_d` Premier League but `ctx_dst_competition` *Argentina LPF*; **Barcelona** / La Liga but
*Ecuador Liga Pro*; **Everton** / Premier League but *Chilean Primera División*; **Nacional** /
Primeira Liga but *Uruguay Primera División*.

**DECISIVE TEST** — for every disagreeing row, compare both candidates against *the player's own
destination-season record* in `s02_player_seasons` (a player-specific join, no name matching):

| position | disagreeing rows | `comp_d` matches the player's record | `ctx_dst_competition` matches | `tier_d` matches | `ctx_dst_tier` matches |
|---|---:|---:|---:|---:|---:|
| GK | 5 (0.0043) | **1.0000** | **0.0000** | **1.0000** | **0.0000** |
| DEF | 48 (0.0083) | **0.9583** | **0.0000** | **0.9583** | **0.0000** |
| MID | 42 (0.0092) | **1.0000** | **0.0000** | **1.0000** | **0.0000** |
| FWD | 43 (0.0095) | **0.9070** | **0.0000** | **0.9302** | **0.0000** |

`ctx_dst_competition` and `ctx_dst_tier` are wrong on **every single** disagreeing row.
`ctx_dst_club == club_d` on 1.0000, so the club name is right and only the competition attached to
it is wrong — consistent with a name-keyed join.

**PROPOSED RESOLUTION.** The destination league, club and tier are classified as
**`destination_environment` — raw information available for feature engineering**, explicitly *not*
excluded for ending in `_d`:

| field | known at the cutoff | basis |
|---|---|---|
| `club_d`, `club_key_d`, `club_family_d`, `club_level_d` | yes | the club being transferred to |
| `comp_d`, `tier_d`, `fmt_d` | yes | the competition that club contests in the destination season |
| `season_d`, `season_start_d`, `season_end_d`, `win_start_d`, `win_end_d`, `tm_arrival_date_d` | yes | calendar of the destination season and the arrival date |

The 18 `ctx_*` columns are **excluded as a defective duplicate**, not merely as a redundant one.
Tier change, contextual relationships and every other derived quantity are constructed in
destination-specific feature engineering, from the authoritative `_d` fields.

**Remaining outcome-period `_d` fields stay withheld** because they depend on what happened after the
move, not on where the player went: `minutes_d`, `matches_d`, `minutes_scope_d`, `matches_scope_d`,
`n_comps_d`, `tier_best_d`, `any_in_scope_d`, `in_scope_d`, `in_scope_repr_d`, `in_scope_true_d`,
`pos_primary_d`, `age_d`, `wy_d`, `multi_club_season_d`, the `_ord*_d` provenance,
`pos_destination_season`, `dst_minutes`, `dst_matches`.

### 1.3 Temporal validity of the new enrichment — a real leak found, with its fix

The approved enrichment resolves injury, economic and transfer information from the **source season
window**. For destination performance the prediction cutoff is the transfer, which can fall *inside*
that window — so a season-window aggregate reaches past the cutoff. **MEASURED against the 204,825
dated records in `injuries.csv`, on development rows:**

| position | dev rows | in-season injury records | **spanning the cutoff** (start before, end after) | rows affected | **starting after the cutoff** | rows affected |
|---|---:|---:|---:|---:|---:|---:|
| GK | 1 150 | 128 | 7 | 7 (0.0061) | 4 | 3 (0.0026) |
| DEF | 5 807 | 1 058 | 30 | 30 (0.0052) | 51 | 32 (0.0055) |
| MID | 4 546 | 775 | 26 | 26 (0.0057) | 12 | 12 (0.0026) |
| FWD | 4 507 | 713 | 16 | 16 (0.0036) | 21 | 17 (0.0038) |

**The leak is real** — roughly 0.6–1.1% of destination rows would carry injury information dated
after the transfer. Small, but it is exactly the kind of defect that invalidates a result quietly.

**PROPOSED FIX — a cutoff-clipped resolution window for destination performance.** Instead of the
season window `[season_start_s, season_end_s]`, the enrichment resolves over
`[season_start_s, min(season_end_s, transfer_cutoff)]`:

- an injury **starting after** the cutoff is excluded entirely;
- an injury **spanning** the cutoff contributes only its days before the cutoff — which is "days out
  so far", legitimately knowable at the cutoff, whereas its `until` date is not;
- `inj_max_days` becomes "longest absence so far" rather than a value that reads the resolved end.

This is the correct definition rather than a workaround: it never consults a field that resolves
after the prediction moment. The same clipped window governs the economic and transfer blocks, as
one uniform rule.

**A uniform per-row temporal guard, applied to every slotted field in every objective.** Where a
field's own resolution date exceeds that row's prediction cutoff, the field is written NULL for that
row rather than dropped for every row. Already measured:

| block | objective | affected |
|---|---|---|
| historical transfer | market_value | 10 of 608 035 occupied slots (0.002%) |
| historical transfer | destination_performance | 1 894 of 212 443 occupied slots (0.80–1.01%) |
| injury | destination_performance | 0.6–1.1% of rows (above) |
| `mv_season_start_eur` | destination_performance | 0.26% (12 of 4 546 MID) — window closes after the cutoff |
| `mv_season_end_eur` on the source season | destination_performance | 5.73–9.83% of rows — **superseded**: `mv_pre_transfer_eur` is the approved input |

The build reports the realised count for every field and cell, and validation asserts that no
retained value post-dates its row's cutoff.

**The other objectives are unaffected.** For classification and market value the prediction cutoff
*is* the season end, so a season-window aggregate cannot reach past it — verified: the market-value
transfer block is clean at 0.002%, and the classification layer's 147 checks passed with 0 failures.

### 1.4 League population — 134 versus 131, resolved: 48 corrections, 0 exclusions

> **This section supersedes the "131 + three source-side-only labels" treatment proposed earlier.**
> On investigation the extra labels are not a second population to flag — they are descriptor
> labelling errors, and correcting them brings every row inside the approved universe.
> Full audit: `shared_assessment/LEAGUE_SCOPE_AUDIT.txt` · per-row record:
> `league_scope_corrections.csv` · generator: `q06_league_scope_audit.py`.

**The requirement:** both the source and the destination competition must belong to the approved
131-league universe.

**There are four offending labels, not three.** The fourth appears only in the multi setting, which
is why the earlier single-file survey missed it:

| label | rows | sides | source file |
|---|---:|---|---|
| Argentina Copa de la Liga | 30 | `comp_s`, `comp_d` | `Argentina Copa de la Liga 2024.csv` |
| Campeonato de Portugal | 10 | `comp_s` | `Campeonato de Portugal 21-22.csv` |
| Colombian Torneo BetPlay | 7 | `comp_s` | `Colombian Torneo BetPlay 2021.csv` |
| **English National League North South** | 1 | `comp_s` | `English National League North South 20-21.csv` |

None appears in `s01_spells` or `s02_player_seasons` — both hold exactly **131** competitions. Each
traces to a file that is on disk and in the season-window map but **was not admitted to the approved
universe**. They reach the datasets only through the `_s` / `_d` season **descriptor** block, which
was assembled from a wider file collection than the 131-league panel. `tier` is NULL on every one of
these rows (1.0000), because an out-of-universe label has no tier mapping.

**The authoritative test is the club-season, not the player's representative spell.** A player may
hold several spells in one season, so his representative spell can sit in another country and would
mislead — testing that way wrongly suggested Liga MX and Serie A as "corrections" for Argentine
rows. The correct question is whether **the club named on that side of the transfer contested an
in-universe competition in that season**.

| position | setting | side | violations | **correctable** | **exclude** |
|---|---|---|---:|---:|---:|
| GK | multi | source | 2 | 2 | 0 |
| GK | multi | dest | 1 | 1 | 0 |
| DEF | single | source | 4 | 4 | 0 |
| DEF | multi | source | 15 | 15 | 0 |
| DEF | multi | dest | 3 | 3 | 0 |
| MID | single | source | 2 | 2 | 0 |
| MID | multi | source | 11 | 11 | 0 |
| FWD | single | source | 2 | 2 | 0 |
| FWD | multi | source | 8 | 8 | 0 |
| **all** | | | **48** | **48 (1.0000)** | **0** |

**For every one of the 48 rows the same club has an in-universe spell in the same season.** Each is
therefore a **verified labelling error**: the descriptor selected a secondary-competition file for a
club-season whose club also contested the approved league that season. The resulting relabelling is
geographically coherent, which is itself corroboration:

| label in the dataset | authoritative club competition | rows |
|---|---|---:|
| Argentina Copa de la Liga | **Argentina LPF** | 30 |
| Campeonato de Portugal | Portuguese Liga 3 | 8 |
| Campeonato de Portugal | Portuguese Segunda Liga | 2 |
| Colombian Torneo BetPlay | **Colombian Primera A** | 7 |
| English National League North South | **League Two** | 1 |

The clubs themselves confirm it — Harrogate Town → League Two, Defensa y Justicia and Newell's Old
Boys → Argentina LPF, Sporting Braga II → Portuguese Liga 3, Trofense → Portuguese Segunda Liga.

**Independent corroboration from the existing flags.** `in_scope_s` is False on exactly the rows
whose `comp_s` is outside the universe — the same 44 — and **`any_in_scope_s` is False on zero
rows**, meaning every observation already has at least one in-universe spell in its source season.
No player is actually outside the approved universe; only the chosen descriptor label was.

**Historical professional performance is already restricted, and needs no filtering.** Every
occupied historical slot resolves to a 131-league panel season — **266,348 of 266,348**, zero
missing, across all four positions and all five slots. The metrics are taken from `s02`, which is
131-restricted by construction.

| | GK | DEF | MID | FWD | total |
|---|---:|---:|---:|---:|---:|
| occupied slots (depths 1–5) | 15 601 | 100 519 | 78 483 | 71 745 | **266 348** |
| in universe | 15 601 | 100 519 | 78 483 | 71 745 | **266 348** |

**Resulting population — unchanged, because nothing is excluded:**

| position | setting | rows | development | test | corrections | exclusions | rows after |
|---|---|---:|---:|---:|---:|---:|---:|
| GK | single | 1 416 | 1 150 | 266 | 0 | 0 | 1 416 |
| GK | multi | 4 364 | 3 461 | 903 | 3 | 0 | 4 364 |
| DEF | single | 7 274 | 5 807 | 1 467 | 4 | 0 | 7 274 |
| DEF | multi | 27 337 | 21 763 | 5 574 | 18 | 0 | 27 337 |
| MID | single | 5 730 | 4 546 | 1 184 | 2 | 0 | 5 730 |
| MID | multi | 21 312 | 17 006 | 4 306 | 11 | 0 | 21 312 |
| FWD | single | 5 671 | 4 507 | 1 164 | 2 | 0 | 5 671 |
| FWD | multi | 19 798 | 15 842 | 3 956 | 8 | 0 | 19 798 |
| **all** | | **92 902** | **74 082** | **18 820** | **48** | **0** | **92 902** |

The 48 corrections fall 35 in development and 13 in test. **No observation is removed**, so the
population, the player-grouped split assignments, the targets, the history settings and every other
approved eligibility rule are preserved exactly.

**Verification after correction — all 8 cells, both sides:**

| position | setting | source in universe | destination in universe |
|---|---|---:|---:|
| GK / DEF / MID / FWD | single and multi | **1.0000** | **1.0000** |

**Every remaining transfer satisfies the common league-scope requirement on both sides.**

**Proposed rule for the build:** where a descriptor competition falls outside the universe, take the
competition and tier from that club's in-universe spell in that season; record the original label in
`comp_s_raw` / `comp_d_raw` and set a `league_scope_corrected` flag so the correction is auditable.
Validation asserts that after correction `comp_s ∈ U` and `comp_d ∈ U` on 1.0000 of rows in all 8
cells, and that the row count and split assignment of every cell are unchanged.

### 1.4a Why the raw count read 134 — for the record

**MEASURED, before correction:**

| | distinct competitions |
|---|---:|
| `s01_spells` / `s02_player_seasons` universe | **131** |
| destination `comp_s` (source side) | **134** |
| destination `comp_d` (destination side) | 131 in the single files, **132** counting multi |
| market_value `comp` | **131** |

My earlier statement that *"every destination-side competition is inside the 131"* was drawn from
the single files alone; the multi files carry `Argentina Copa de la Liga` on four `comp_d` rows as
well. Corrected above.

The "134" was a count of **descriptor labels**, not of populations. It arose because the `_s` / `_d`
descriptor block was assembled from a wider file collection than the 131-league panel, so four
secondary-competition labels leaked into it on 48 rows out of 92,902. After the §1.4 correction the
count is **131 on both sides**, and the approved universe is intact with no second population to
flag. The `in_scope_s` flag is retained as the audit trail of which rows were corrected.

### 1.5 Input specification — five mutually exclusive classes

Every column in all 32 cells carries exactly one role. Only the first class may be a model input.

| class | roles | may be a model input | what it is |
|---|---|:--:|---|
| **1 · direct raw candidate inputs** | `predictive_input` | **YES — only this** | the approved raw inputs of §3 |
| **2 · additional raw information for feature engineering** | `structured_source`, `context_reference_key`, `transfer_linkage`, `destination_environment`, `source_environment` | no — **but freely usable to construct features** | `passport_country`, `pos_list`; `comp`, `club`; the transfer-linkage block; the authoritative destination and source environment |
| **3 · supporting information** | `supporting_context`, `supporting_availability`, `structural_metadata`, `join_provenance_only` | no | `tier_best`, `n_comps`, `pos_primary` on GK; the `avail_*` indicators; depth/slot metadata; `pid`, `wy`, `tm_id`, `obs_id` |
| **4 · prediction targets** | `target`, `target_availability` | no | the class label; `y_1..y_3`; the 6/10 destination targets |
| **5 · prohibited outcome-period information** | `outcome_period`, `withheld`, `excluded` | **NEVER** | the destination outcome block; `player_name`; `weight`, `birth_country`, `inj_games_missed`, `tm_prior_paid_sale`, `tm_identity_present`, `contract_expires`, `on_loan`, the 18 `ctx_*` |

Classes 1–4 are published identically to both methodologies through one
`INPUT_SPECIFICATION.json` and one `FIELD_ROLE_REGISTRY.csv`. **Both branches read the same files
and therefore have access to exactly the same approved information** — there is no branch-specific
list, and the advanced branch's document is reduced to a pointer so the two cannot drift.

---

## Part 2 — Exact dataset contents

### 2.1 Observation definitions and prediction cutoffs

| objective | one row is | prediction cutoff |
|---|---|---|
| classification_A / _B | one player-season in the eight-competition population, labelled by that version's career-outcome definition | the research season's end |
| market_value | one player **anchor season** with a resolved season-end valuation and ≥1 future season-end valuation | the anchor season's end |
| destination_performance | one observed **club-to-club transfer**: a source player-season paired with the destination player-season that follows | **`transfer_cutoff`** |

`multi` carries up to five historical seasons in a fixed five-slot schema, newest first, with
**`_s1` always the cutoff-side season** — verified 1.0000 in both broader objectives. Depth is exact
(`n_obs_seasons == depth`); slots beyond the depth are structurally absent and distinguishable from a
genuine missing value.

### 2.2 Professional metrics — preserved exactly

| position | approved | classification_A | classification_B | market_value | destination_performance |
|---|---:|---|---|---|---|
| GK | **21** | EXACT | EXACT | EXACT | EXACT |
| DEF | **71** | EXACT | EXACT | EXACT | EXACT |
| MID | **71** | EXACT | EXACT | EXACT | EXACT |
| FWD | **68** | EXACT | EXACT | EXACT | EXACT |

Every destination target is drawn from the approved set — verified for all four positions. No
objective carries metrics beyond the approved sets.

### 2.3 Non-professional raw fields by category, and their class

| category | field | classification | market value | destination |
|---|---|---|---|---|
| demographic / physical | `age` | 1 | 1 | 1 (source) |
| | `height`, `foot` | 1 | 1 *(condition)* | 1 *(condition)* |
| | `weight`, `birth_country` | 5 | 5 | 5 |
| | `passport_country` | 2 | 2 | 2 |
| exposure | `minutes`, `matches` | 1 | 1 | 1 (source season) |
| positional | `pos_primary` | 1 (DEF/MID/FWD), 3 on GK | same | same (`pos_primary_s`) |
| | `pos_list` | 2 | 2 | 2 |
| competitive / club | `tier` | 1 | 1 | 1 (source) |
| | `comp`, `club` | 2 | 2 | 2 (`comp_s`, `club_s`) |
| | `tier_best`, `n_comps` | 3 | 3 | 3 |
| **economic — end** | | `mv_end_eur` | **`mv_season_end_eur`** | **`mv_pre_transfer_eur`** |
| **economic — start** | | `mv_start_eur` | **`mv_season_start_eur`** | **`mv_season_start_eur`** |
| injuries | `inj_count`, `inj_days_out`, `inj_max_days` | 1 | 1 *(to add)* | 1 *(to add, cutoff-clipped)* |
| | `inj_games_missed` | 5 | 5 | 5 |
| historical transfer | six `tm_prior_*` | 1, multi only | 1, multi only *(to add)* | 1, multi only *(to add, guarded)* |
| | `tm_prior_paid_sale` | 5 | 5 | 5 |
| destination environment | `club_d`, `comp_d`, `tier_d`, `club_level_d`, `fmt_d`, calendar | — | — | **2** |
| transfer linkage | `transfer_cutoff`, `gap`, `cross_calendar`, `is_return`, `transfer_evidence`, `ev_*`, … | — | — | **2** |
| identity | `pid`, `wy`, `tm_id`, `obs_id` | 3 | 3 | 3 |
| contract snapshots | `contract_expires`, `on_loan` | 5 | 5 | 5 |

### 2.4 Historical information retained per occupied slot (multi only)

The full metric set with availability flags, plus `age`, `minutes`, `matches`, `tier`,
`mv_season_start_eur`, `mv_season_end_eur`, `inj_count`, `inj_days_out`, `inj_max_days`,
`pos_primary`, and the six `tm_prior_*` fields. `height` and `foot` are carried **once**, from
slot 1. **The single-season setting carries no career history in any family** — no `tm_prior_*`
column exists in any single-season file, and none is added.

### 2.5 Prediction targets

| objective | targets | definition |
|---|---|---|
| classification_A / _B | 1 | the career-outcome class under that version's definition |
| market_value | 3 | `y_H = log(mv_t{H}_eur) − log(mv_anchor_eur)`, H = 1, 2, 3 — log growth of the **season-end** valuation. Unchanged. |
| destination_performance | **6 (GK) / 10 (each outfield group)** | the observed destination-season value of the named metric, on the same scale as its source-side counterpart |

### 2.6 Updated counts — all objectives

The economic resolution of §1.1 keeps **exactly two** economic inputs per season in every objective,
so **the approved counts are unchanged**:

```
single = metrics + 11 non-metric + pos_primary (DEF/MID/FWD only)
multi  = 2 static (height, foot) + depth × (metrics + 9 slotted + pos_primary + 6 transfer)
```

| position | metrics | single | depth 2 | depth 3 | depth 5 |
|---|---:|---:|---:|---:|---:|
| GK | 21 | **32** | 74 | 110 | 182 |
| DEF | 71 | **83** | 176 | 263 | 437 |
| MID | 71 | **83** | 176 | 263 | 437 |
| FWD | 68 | **80** | 170 | 254 | 422 |

**Identical in all four families.** Destination performance adds **no** contextual inputs: its
destination environment and transfer linkage are class 2, available for feature construction but not
designated as approved predictive inputs.

**Complete schema versus candidate count** (all 32 cells in `census_by_cell.csv`):

| objective | pos | setting | rows | development | schema columns | **candidate inputs** | targets |
|---|---|---|---:|---:|---:|---:|---:|
| classification_A | MID | single | 681 | 553 | 198 | 83 | 1 |
| classification_A | MID | multi | 1 977 | 1 604 | 864 | 437 | 1 |
| classification_B | MID | single | 1 156 | 938 | 189 | 83 | 1 |
| market_value | MID | single | 17 239 | 13 815 | 197 | 83 | 3 |
| market_value | MID | multi | 61 194 | 49 067 | 819 | 437 | 3 |
| destination_performance | MID | single | 5 730 | 4 546 | 322 | 83 | 10 |
| destination_performance | MID | multi | 21 312 | 17 006 | 940 | 437 | 10 |

**Destination block totals** (MID; the full table is in `DESTINATION_TRANSFER_STRUCTURE.md`):
source pre-transfer 163 / 771 · source environment 35 · **destination environment 17** ·
**transfer linkage 40** · structure 8 / 18 · targets 10 + 10 · **outcome-period 21** ·
`ctx_*` excluded 18 — totalling 322 and 940.

### 2.7 Representative rows

Real development rows for both settings, every block labelled with its class, are in
[`DESTINATION_TRANSFER_STRUCTURE.md`](DESTINATION_TRANSFER_STRUCTURE.md) §5, and in
`career_classification/specification/FINAL_ROW_STRUCTURES.md` for classification at depths 1–5.

---

## Part 3 — Quality findings carried forward

### 3.1 Verified sound

Approved metric sets EXACT in all 16 family × position pairs · targets ⊆ approved set, all
positions · **player-grouped splits: 0 players in both splits, all 8 family × setting
combinations** · `slot_s1` is the cutoff-side season 1.0000 · newest-first 1.0000 · depth exactness
and structural absence hold on every row · exposure valid 1.0000 with 0 implausible combinations ·
`obs_id` unique in all 8 destination cells.

### 3.2 The coverage finding that does not generalize

Classification covers 8 competitions in tiers 1–2 with `height` valid on 1.0000. **MEASURED** on the
broader populations (`0` is the missing placeholder):

| tier | MV height | MV weight | MV foot | DEST height | DEST weight | DEST foot |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 0.9951 | 0.9875 | 0.9978 | 0.9918 | 0.9877 | 0.9939 |
| 4 | 0.9690 | 0.9480 | 0.9834 | 0.9748 | 0.9586 | 0.9849 |
| 6 | 0.8872 | 0.8232 | 0.9194 | 0.9095 | 0.8613 | 0.9404 |
| 8 | **0.7434** | **0.5726** | **0.7592** | **0.7205** | **0.5554** | 0.7602 |
| **all** | **0.8882** | **0.8172** | **0.9165** | **0.8963** | **0.8281** | **0.9169** |

**Retain `height` and `foot` as candidate inputs on both broader objectives under an explicit
condition:** the missingness is monotone in tier and therefore confounded with a predictor, so it
must not be naively imputed, and `0` must be read as missing. `weight` stays excluded everywhere —
its contemporaneity defect is a property of the source (height varies across seasons in 4.06% of
6,385 multi-season players and weight in 3.73%; adult height cannot change, so both are source
revision), reinforced by 0.5726 coverage in tier 8. `birth_country` equals the first element of
`passport_country` on **0.9996–1.0000** of the broader populations.

### 3.3 Schema facts recorded, not changed

**In `single`, the player-season block is unsuffixed and the `_s` block is the season descriptor** —
`minutes`/`minutes_s` agree on 0.9993, `age`/`age_s` on 0.9998, `tier`/`tier_s` on 1.0000. A naive
"everything ending in `_s`" rule selects the wrong one. In `multi` the panel block is `_s1.._s5` with
no unsuffixed block. Recorded in the field-role registry so neither branch can pick wrongly.
`dst_minutes` and `minutes_d` are duplicates (0.9998), both outcome-period, both withheld.

### 3.4 Completeness, and the one flagged gap

Enrichment feasibility is confirmed on the full population: all **1,290** source files referenced by
`s01`, covering 131 competitions and tiers 1–8, carry all nine enrichment columns and have a
season-window row; the transfer cutoff falls **59–62 days** after season start and strictly before
season end on **1,290 of 1,290**.

**Flagged, deliberately not built:** percentile or peer-relative features need a reference population
broader than the objective's own rows, and `data/_core/s09_u8_rs_panel.parquet` covers only the eight
competitions. A 131-competition equivalent would have to be built. The decision to construct
percentile features has not been taken, and building the reference first would prejudge it.

---

## Part 4 — Shared organization

```
stage_01_data_construction/
├── data/                                   ← FROZEN. Unchanged. The raw assembly source
└── enriched/                               ← THE SINGLE AUTHORITATIVE ENTRY POINT
    ├── README.md                           ← access instructions for both methodologies
    ├── INPUT_SPECIFICATION.json            ← the five classes, all 32 cells
    ├── FIELD_ROLE_REGISTRY.csv             ← every column of every cell, with its role
    ├── MANIFEST.json                       ← rows, columns, sha256, frozen-source sha256, version
    ├── VALIDATION.txt                      ← one report covering all four families
    ├── data/<objective>/<POS>_<setting>.parquet        ← 32 datasets
    │     classification_A, classification_B            ← MOVED unchanged, sha256 verified
    │     market_value, destination_performance         ← to build
    ├── logs/
    └── scripts/e01_build.py  e02_validate.py  e03_specification.py
```

```python
spec = json.load(open(ENRICHED / 'INPUT_SPECIFICATION.json', encoding='utf-8'))
cell = spec['cells']['destination_performance/MID/single']
d    = pd.read_parquet(ENRICHED / 'data' / 'destination_performance' / 'MID_single.parquet')
X    = d[cell['predictive_inputs']]        # 83 — class 1, the ONLY direct model inputs
raw  = d[cell['raw_information']]          # class 2 — build features from these
y    = d[cell['targets']]                  # class 4
# class 5 is listed in cell['prohibited'] so a build can assert it never enters X
```

`df.columns` must never be used to select inputs. Both methodologies read these same files.

**Preserved unchanged:** the frozen Stage 1 artifacts, the approved populations, all prediction
targets, the player-grouped splits, and the approved metric sets. The 16 classification datasets are
preserved by relocation with sha256 verification, never regenerated.

---

## Part 5 — Work proposed on approval, and decisions outstanding

*All eight decisions below were APPROVED and are applied. Part 6 records the result.*

1. Create `enriched/`; relocate the 16 classification datasets unchanged, verifying each sha256.
2. Extend `e01_build.py` to market value and destination performance: add `pos_primary` (market
   value only), `pos_list`, the three injury fields, and — multi only — the six `tm_prior_*` per
   occupied slot; publish `mv_season_end_eur` and `mv_season_start_eur` per §1.1 with their
   provenance flag; resolve destination injuries over the **cutoff-clipped** window of §1.3; apply
   the uniform per-row temporal guard and report its realised count per field and cell. Apply the
   **48 league-scope label corrections** of §1.4, preserving the original labels in `comp_s_raw` /
   `comp_d_raw` with a `league_scope_corrected` flag.
3. Emit one `FIELD_ROLE_REGISTRY.csv` and one `INPUT_SPECIFICATION.json` carrying the five classes.
4. Extend `e02_validate.py` to all four families: byte-identity of every pre-existing column, the
   counts of §2.6, **no retained value post-dating its row's cutoff**, structural-absence
   distinguishability, no row loss, splits unchanged, metric sets exact, and a direct assertion that
   **no `_d` outcome column, `dst_*`, `y_*` or `ctx_*` column reaches any candidate list**; and
   that **`comp_s` and `comp_d` are inside the 131-league universe on 1.0000 of rows in all 8
   destination cells**, with every cell's row count and split assignment unchanged.
5. Write `enriched/README.md` as the single entry point and reduce the advanced branch's document to
   a pointer.

**Scope held:** no engineered features, no EDA, no statistical feature selection, no imputation or
encoding method, no percentile reference, no model training.

### Decisions outstanding

| # | decision |
|---|---|
| 1 | `mv_season_end_eur` from `s03_valuations` and `mv_season_start_eur` as the coalesced union with a provenance flag — **and the season-based renaming** |
| 2 | Classifying the authoritative `_d` environment fields as class 2 raw information, and excluding the 18 `ctx_*` columns as **defective** |
| 3 | The cutoff-clipped injury window for destination performance, and the uniform per-row temporal guard in preference to blanket exclusions |
| 4 | The **48 league-scope label corrections** of §1.4 (0 exclusions), taking competition and tier from the club's in-universe spell, with `comp_s_raw` / `comp_d_raw` and a `league_scope_corrected` flag preserved |
| 5 | The five-class input specification of §1.5, published identically to both methodologies |
| 6 | Retaining `height` and `foot` on the broader objectives under the no-naive-imputation condition |
| 7 | The `enriched/` structure, dropping `_v1` from the path and versioning inside the manifest |
| 8 | Leaving the broad-population percentile reference unbuilt |

---

## Part 6 — Implementation record

Approved and built **2026-12-19**. `stage_01_data_construction/enriched/` is the single
authoritative entry point for all three objectives and both methodologies.

### 6.1 What was built

| | |
|---|---|
| datasets | **32** — 4 objectives × 4 positions × 2 history settings |
| rows | **372 761** (development 298 316 · test 74 445) |
| on disk | 201.7 MB |
| field-role registry | 15 664 column-cell rows, **0 unclassified** |
| candidate input entries | 7 024 across the 32 cells, **0 prohibited columns reachable** |
| validation | **370 checks, 0 failed** |

Pipeline: `e01_build.py` → `e03_specification.py` → `e02_validate.py`, each re-runnable from the
repository root. `manifests/MANIFEST.json` carries a sha256 for every output and for the frozen
source it came from.

### 6.2 The 48 league-scope corrections, applied

Applied exactly as approved, by taking the competition **and** tier from that club's in-universe
spell in that season, so competition, tier and the surrounding descriptor are mutually consistent.
Distribution: GK multi 3 · DEF single 4 · DEF multi 18 · MID single 2 · MID multi 11 · FWD single 2
· FWD multi 8 = **48**. **0 exclusions**; every population is unchanged.

**Provenance preserved:** `comp_s_raw`, `tier_s_raw`, `comp_d_raw`, `tier_d_raw` hold the original
labels on every row, and `league_scope_corrected` marks the corrected ones. Every applied correction
is itemised in `manifests/league_scope_corrections_applied.csv`.

**Verified after correction:** `comp_s` and `comp_d` lie inside the approved 131-league universe on
**1.0000** of rows in all eight destination cells. The underlying professional metrics and the
destination targets for the affected observations come from `s02_player_seasons`, which is
131-restricted at source — all **266 348** occupied historical slots resolve to a 131-league panel
season, and the destination targets likewise.

### 6.3 The enrichment, as realised

| | added |
|---|---|
| both settings, all objectives | `pos_primary`, `pos_list`, `inj_count`, `inj_days_out`, `inj_max_days`, `mv_season_start_eur`, `mv_season_end_eur`, `mv_season_start_source` |
| multi only | the same per occupied slot, plus six `tm_prior_*` per slot |
| destination only | `comp_s_raw`, `tier_s_raw`, `comp_d_raw`, `tier_d_raw`, `league_scope_corrected` |

Column growth: market value **+8** single / **+70** multi; destination **+13** single / **+75**
multi. The 16 classification datasets were **relocated unchanged**, sha256 verified identical to
`MANIFEST_v1.json` both before and after the copy, and never rebuilt.

Build measurements: 629 633 / 629 633 injury-spell joins (1.0000) · 589 542 player-seasons over
1 290 source files · 39 309 (6.67%) multi-spell player-seasons resolved by the approved
most-minutes rule.

### 6.4 Temporal guards, as realised

| guard | scope | slot-values nulled |
|---|---|---:|
| transfer history postdating the row cutoff | destination | **2 386** |
| valuation resolving after the row cutoff | destination | **15 583** |
| injuries recomputed over the cutoff-clipped window | destination | all rows |

The injury recomputation **reproduces the stored values exactly (1.000000) on all four positions**,
and **no spell starting after the cutoff contributes any days** on any row. The clip bites on
0.28–0.48% of rows relative to the full season window.

**A measurement correction.** The source `inj_*` columns use **overlap** membership — a spell
beginning before the season but continuing into it does count. Measured reproduction on the full
season window: overlap 0.9952–0.9997 versus start-date 0.9782–0.9867. The clipped recomputation
therefore uses overlap, which keeps it consistent with the approved classification layer; an
earlier start-date validation check was wrong and was replaced, not the build.

**No guard is applied to the market-value season-end valuation.** There the prediction cutoff *is*
that season's end and the valuation is the approved season-based baseline. Guarding it on a
valuation *date* was tried, nulled 56 398 values, and was reverted: it would have reintroduced
precisely the valuation-date methodology that was ruled out.

### 6.5 Market value, resolved

`mv_season_end_eur == mv_anchor_eur` on **1.000000** and is **complete (1.0000 non-null)** in all
four positions — the authoritative season-end valuation is exactly the baseline the approved target
is computed from, so the targets are untouched. `mv_season_start_eur` is the valuation table's
season-start value coalesced with the player-season panel, with `mv_season_start_source` recording
which supplied each value. The older `mv_anchor_eur`, `mv_start_eur_anchor`, `mv_end_eur` and
`mv_start_eur` are retained as supporting duplicates and are **not** candidate inputs, so no
economic quantity enters twice.

The raw future valuations `mv_t1_eur`, `mv_t2_eur`, `mv_t3_eur` are classified **outcome-period
(prohibited)**, not supporting: they are post-cutoff information.

### 6.6 Counts, verified identical in all four objectives

| position | metrics | single | depth 2 | depth 3 | depth 5 |
|---|---:|---:|---:|---:|---:|
| GK | 21 | **32** | 74 | 110 | **182** |
| DEF | 71 | **83** | 176 | 263 | **437** |
| MID | 71 | **83** | 176 | 263 | **437** |
| FWD | 68 | **80** | 170 | 254 | **422** |

Each of the 32 cells is asserted against these numbers in validation group V8.

### 6.7 Validation groups

| group | checks | failed | what it establishes |
|---|---:|---:|---|
| V1 | 112 | 0 | integrity — rows preserved, every frozen column retained with unchanged values excepting the deliberately corrected set, classification sha256 identical to v1 |
| V2 | 72 | 0 | populations, split assignments and targets preserved; 0 cross-split players |
| V3 | 32 | 0 | the approved positional metric sets are EXACT |
| V4 | 47 | 0 | league scope — source and destination in-universe on 1.0000 |
| V5 | 2 | 0 | historical professional performance restricted to the 131 |
| V6 | 40 | 0 | enrichment coverage and structural-absence distinguishability |
| V7 | 32 | 0 | temporal validity — the clipped window, the guards, the valuation identity |
| V8 | 33 | 0 | no prohibited column reaches a candidate list; candidate counts exact |
| **total** | **370** | **0** | |

Full output in `enriched/VALIDATION.txt`; per-check rows in
`manifests/validation_results.csv`.

### 6.8 Scope held

No engineered feature, no EDA, no statistical feature selection, no imputation or encoding method,
no percentile reference and no model training was produced. The broad-population percentile
reference remains deliberately unbuilt (decision 8), since it requires a reference population
broader than any objective's rows and that choice has not been taken.
