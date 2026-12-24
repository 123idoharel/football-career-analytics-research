# Shared Raw Information Infrastructure — Final Assessment for Approval

> **SUPERSEDED by [`SHARED_RAW_INFRASTRUCTURE_SPECIFICATION.md`](SHARED_RAW_INFRASTRUCTURE_SPECIFICATION.md)** — the consolidated specification.
> Corrected there: the `ctx_*` block is **defective**, not merely redundant (it is wrong on
> every disagreeing row); the market-value economic pair is resolved to a single
> authoritative season-end and season-start valuation; the destination injury enrichment
> needs a cutoff-clipped window; and "134 competitions" is explained. Measurements below
> remain valid and are carried forward.


**All three research objectives. Status: PROPOSAL — nothing has been implemented.**

Every figure below is measured read-only against the frozen Stage 1 datasets and the built
classification enriched layer. No population, target, split, history setting or metric set has been
altered, and no exclusion has been applied.

**Companion documents**
- [`DESTINATION_TRANSFER_STRUCTURE.md`](DESTINATION_TRANSFER_STRUCTURE.md) — the existing
  transfer-observation structure with representative rows for both settings
- `shared_assessment/CENSUS.txt`, `census_by_cell.csv` — the 32-cell column census
- `stage_02_classical/career_classification/evidence/BROAD_POPULATION_REVIEW.txt` — the
  broader-population coverage review
- Generators: `shared_assessment/q01_destination_structure.py`, `q02_census.py`

---

## Part 0 — Two corrections to my previous proposal

Both of the points raised were right, and both changed the specification.

**1. The market-value methodology is already season-based; I mischaracterised it.** I wrote that
"the prediction cutoff is the anchor, not a season end." Reading `scripts/s04_mv_observations.py`
line 45, `mv_anchor_eur` is literally `s03_valuations.mv_end_eur` **renamed** — it *is* the
season-end valuation of the anchor season. Line 75 defines the target as
`y_H = log(mv_t{H}_eur) − log(mv_anchor_eur)`, where `mv_t{H}_eur` is the same season-end valuation
H seasons later. The methodology is pure season-to-season growth of the season-end value.
`mv_anchor_date` is provenance, not a cutoff. **No valuation-date methodology is introduced
anywhere**, and my proposal to treat the anchor as a different temporal basis is withdrawn.

**2. The 12 context variables are withdrawn as predictive inputs**, and on measurement they should
never have been proposed as *fields* either: they are a renamed or arithmetic restatement of raw
columns that already exist. The underlying raw information is preserved; tier change and every other
contextual relationship is left to destination-specific feature engineering.

---

## Part 1 — Exact dataset contents

### 1.1 Observation definitions

| objective | one row is | prediction cutoff |
|---|---|---|
| classification_A | one player-season in the eight-competition population, labelled by the Version A career-outcome definition | the research season's end |
| classification_B | the same, under the Version B definition | the research season's end |
| market_value | one player **anchor season** carrying a resolved season-end valuation and at least one future season-end valuation | the anchor season's end |
| destination_performance | one observed **club-to-club transfer**: a source player-season paired with the destination player-season that follows it | `transfer_cutoff` |

In `single`, the row is that one season. In `multi`, the row additionally carries up to five
historical seasons in a fixed five-slot schema, `_s1.._s5`, newest first, where **`_s1` is always the
cutoff-side season** — verified `slot_s1 == season` (market value) and `slot_s1 == season_s`
(destination) on **1.0000**, with `slot_s1 ≥ slot_s2` on 1.0000. Depth is exact: `n_obs_seasons ==
depth` on every row, and slots beyond the depth are structurally absent (NULL), distinguishable from
a genuine missing value.

### 1.2 Professional metrics — preserved exactly, in all four families

| position | approved | classification_A | classification_B | market_value | destination_performance |
|---|---:|---|---|---|---|
| GK | **21** | EXACT | EXACT | EXACT | EXACT |
| DEF | **71** | EXACT | EXACT | EXACT | EXACT |
| MID | **71** | EXACT | EXACT | EXACT | EXACT |
| FWD | **68** | EXACT | EXACT | EXACT | EXACT |

Each metric is accompanied by an `avail_<metric>` indicator, which remains **supporting
information**, not an automatic predictive feature.

### 1.3 Non-professional raw fields, by information category

Identical categories in all four objectives. The only cells that differ are the two economic ones.

| category | fields | classification | market value | destination |
|---|---|---|---|---|
| demographic / physical | `age` | candidate | candidate | candidate (`age`, source side) |
| | `height`, `foot` | candidate | candidate **with condition** | candidate **with condition** |
| | `weight`, `birth_country` | excluded | excluded | excluded |
| | `passport_country` | structured source | structured source | structured source |
| playing exposure | `minutes`, `matches` | candidate | candidate | candidate (source season) |
| positional | `pos_primary` | candidate (DEF/MID/FWD), supporting on GK | same | same (`pos_primary_s`) |
| | `pos_list` | structured source | structured source | structured source |
| competitive / club | `tier` | candidate | candidate | candidate (`tier`, source) |
| | `comp`, `club` | reference key | reference key | reference key |
| | `tier_best`, `n_comps` | supporting context | supporting context | supporting context |
| **economic** | season start | `mv_start_eur` | **`mv_start_eur_anchor`** | `mv_start_eur` |
| | season end / pre-transfer | `mv_end_eur` | **`mv_anchor_eur`** | **`mv_pre_transfer_eur`** |
| injuries | `inj_count`, `inj_days_out`, `inj_max_days` | candidate | candidate *(to add)* | candidate *(to add)* |
| | `inj_games_missed` | excluded | excluded | excluded |
| historical transfer | six `tm_prior_*` | candidate, **multi only** | candidate, multi only *(to add)* | candidate, multi only *(to add)* |
| | `tm_prior_paid_sale` | excluded | excluded | excluded |
| identity / provenance | `pid`, `wy`, `tm_id`, `obs_id` | join only | join only | join only |
| contract snapshots | `contract_expires`, `on_loan` | excluded | excluded | excluded |

### 1.4 Historical information retained at each depth

Per occupied slot `k`, in `multi` only: the full metric set with its availability flags, plus
`age`, `minutes`, `matches`, `tier`, `mv_start_eur`, `mv_end_eur`, `inj_count`, `inj_days_out`,
`inj_max_days`, `pos_primary`, and the six `tm_prior_*` transfer fields. `height` and `foot` are
carried **once**, as static attributes, from slot 1.

**The single-season setting carries no career history at all** — no `tm_prior_*` column exists in
any single-season file in any family, and none would be added.

### 1.5 Prediction targets

| objective | targets | definition |
|---|---|---|
| classification_A / _B | 1 | the career-outcome class under that version's definition |
| market_value | 3 | `y_H = log(mv_t{H}_eur) − log(mv_anchor_eur)` for H = 1, 2, 3 — the log growth of the **season-end** valuation, H seasons after the anchor season. A target season ending at or before the anchor season is rejected. |
| destination_performance | **6 (GK) / 10 (each outfield group)** | the observed **destination-season value** of the named metric, on the same per-90 or percentage scale as its source-side counterpart |

**Every destination target is drawn from the approved metric set** — verified `targets ⊆ approved`
for all four positions. No objective carries metrics beyond the approved sets. The full target lists
with measured coverage are in `DESTINATION_TRANSFER_STRUCTURE.md` §3.

### 1.6 Column counts — complete schema versus raw candidate inputs

**Proposed candidate inputs, identical in all four families:**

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

**All three objectives converge on the same candidate counts.** This is the intended outcome of a
common raw information foundation, and it happens without forcing identical schemas: each objective
reaches the same count because it carries the same eleven non-metric categories, with only the two
economic fields differing in which column supplies them.

The complete schema is much wider than the candidate set, which is why inputs must be taken from the
specification and never from `df.columns`:

| objective | pos | setting | rows | development | **schema columns** | **candidate inputs** | targets |
|---|---|---|---:|---:|---:|---:|---:|
| classification_A | MID | single | 681 | 553 | 198 | 83 | 1 |
| classification_A | MID | multi | 1 977 | 1 604 | 864 | 437 | 1 |
| market_value | MID | single | 17 239 | 13 815 | 197 | 83 | 3 |
| market_value | MID | multi | 61 194 | 49 067 | 819 | 437 | 3 |
| destination_performance | MID | single | 5 730 | 4 546 | 322 | 83 | 10 |
| destination_performance | MID | multi | 21 312 | 17 006 | 940 | 437 | 10 |

All 32 cells are in `shared_assessment/census_by_cell.csv`. Classification rows are counted from the
built enriched layer; the other two from the frozen layer, since their enrichment is not yet built.

### 1.7 Representative rows

Real development rows for `single` and `multi`, every block labelled with its role, are in
[`DESTINATION_TRANSFER_STRUCTURE.md`](DESTINATION_TRANSFER_STRUCTURE.md) §5 for destination
performance, and in
`stage_02_classical/career_classification/specification/FINAL_ROW_STRUCTURES.md` for classification
at depths 1, 2, 3 and 5.

---

## Part 2 — Objective-specific requirements

### 2.1 Career classification — preserved without reconstruction

The built layer at `enriched_v1_career_classification/` (16 datasets, 18,116 observations, 147
validation checks / 0 failed) is **not rebuilt and not methodologically changed**. Its eight parquet
files per version are *relocated* into the shared root with their sha256 verified against
`MANIFEST_v1.json`. Nothing else about it moves.

### 2.2 Market value — the discrepancy resolved

**Resolution: `mv_anchor_eur` and `mv_end_eur` are the same quantity — the season-end valuation of
the anchor season — resolved through two different paths.** `mv_anchor_eur` comes from
`s03_valuations` (the path the target is defined from); `mv_end_eur` comes from the player-season
panel through `s10.block()`. **MEASURED** on development rows:

| position | they differ on | of those, `mv_end_eur` is NULL | genuinely different values | median relative gap |
|---|---:|---:|---:|---:|
| GK | 24 (0.0060) | 22 (92%) | 2 | 0.333 |
| DEF | 152 (0.0093) | 141 (93%) | 11 | 0.375 |
| MID | 103 (0.0075) | 93 (90%) | 10 | 0.450 |
| FWD | 136 (0.0111) | 114 (84%) | 22 | 0.200 |

**84–93% of the discrepancy is `mv_end_eur` being missing where `mv_anchor_eur` has a value.** Only
2–22 rows per cell carry two genuinely different numbers.

**Proposed resolution, which changes no methodology:** `mv_anchor_eur` is the **approved
end-of-season market value** — it is complete (non-null 1.0000 by construction) and it is the exact
baseline the approved season-based target is measured from. `mv_start_eur_anchor` is the approved
**beginning-of-season** value from the same resolution path. The panel-path `mv_end_eur` and
`mv_start_eur` become **supporting duplicates**, retained and documented.

To remove the naming trap — the word "anchor" reads as a valuation date when the quantity is a
season end — I propose publishing **season-named aliases** in the enriched layer,
`mv_season_end_eur` and `mv_season_start_eur`, carrying the identical values with the original
columns preserved beside them. This is a labelling change only; say the word if you would rather
keep the original names alone.

The two start-value columns are interchangeable: coverage 0.6776–0.7543 versus 0.6775–0.7543, equal
on **0.9928–0.9967** where both are present, with exclusive sets of 0.0004–0.0025.

> **A correction to my own earlier report.** I previously said these two start fields "differ on
> 25–33% of rows." That was a measurement error: I compared with `~(a == b)`, which counts
> NULL-versus-NULL as a difference. They agree.

Both the beginning-of-season and end-of-season values are preserved, and the three future
season-based targets `y_1`, `y_2`, `y_3` are untouched.

### 2.3 Destination performance — what exists, and what enrichment is genuinely necessary

The full structure, with representative rows, is in
[`DESTINATION_TRANSFER_STRUCTURE.md`](DESTINATION_TRANSFER_STRUCTURE.md). Every column classifies
into exactly one block, with zero unclassified:

| block | what it holds | MID single | MID multi | role |
|---|---|---:|---:|---|
| **SOURCE (pre-transfer)** | the approved raw player information, in the classification shape | 163 | 771 | candidate inputs + supporting |
| **SOURCE ENVIRONMENT** (`*_s`) | source season descriptor: `season_s`, `comp_s`, `club_s`, `tier_s`, `club_level_s`, `fmt_s`, window dates | 35 | 35 | raw information |
| **DESTINATION ENVIRONMENT** | destination league, club and tier: `comp_d`, `club_d`, `club_key_d`, `club_family_d`, `club_level_d`, `tier_d`, `fmt_d`, `season_d`, window dates, `tm_arrival_date_d` | 17 | 17 | raw information |
| **TRANSFER LINKAGE** | `transfer_cutoff`, `gap`, `start_gap_days`, `same_period`, `cross_calendar`, `arrival_dated`, `within_season_datable`, `is_return`, `same_club_family`, `internal_club_move`, `transfer_evidence`, `ev_in/out/pair`, ordering provenance | 40 | 40 | raw information |
| STRUCTURE | depth, slot and span metadata | 8 | 18 | structural |
| **TARGET** | 10 targets + 10 availability flags | 20 | 20 | target |
| **OUTCOME** | `dst_minutes`, `dst_matches`, `minutes_d`, `matches_d`, `n_comps_d`, `tier_best_d`, `pos_primary_d`, `pos_destination_season`, `multi_club_season_d`, scope flags | 21 | 21 | **withheld** |
| DERIVED DUPLICATE | the 18 `ctx_*` columns | 18 | 18 | **excluded** |
| | | **322** | **940** | |

**No destination-side enrichment is necessary.** The destination league, club and tier already
exist, mirroring the source side field for field. The `ctx_*` block restates them — measured
agreement on MID single development rows: `ctx_dst_club == club_d` **1.0000**,
`ctx_dst_club_level == club_level_d` 1.0000, `ctx_same_club_family` 1.0000, `ctx_is_return` 1.0000,
`ctx_mv_pre_transfer_eur` 1.0000, `ctx_dst_tier == tier_d` 0.9908, `ctx_dst_competition == comp_d`
0.9905, `ctx_tier_change == tier_d − tier_s` 0.9844, `ctx_within_season == same_period` 1.0000.
Those columns are therefore **excluded as derived duplicates**, and tier change, contextual
relationships and every other derived quantity are left to destination-specific feature
engineering.

The enrichment that **is** necessary is the same player-side enrichment the other objectives need,
on the source side only: `pos_list`, the three injury fields, and — multi only — the six
`tm_prior_*` fields per occupied slot. `pos_primary` already exists as `pos_primary_s`.

**Post-transfer performance is inaccessible as a predictive input.** The 21 outcome-period columns,
the 10 targets and the 18 `ctx_*` duplicates are all outside the candidate set, and the proposed
validation asserts directly that no `_d` column, no `dst_*` column, no `y_*` column and no `ctx_*`
column appears in any candidate list in any cell.

---

## Part 3 — Raw information quality, completeness and temporal correctness

### 3.1 Verified sound, independently per objective

| check | result |
|---|---|
| approved metric sets preserved | **EXACT in all 4 families × 4 positions** |
| targets drawn from the approved metric set | **true for all 4 positions** |
| player-grouped splits — any player in both development and test | **0**, in all 8 family × setting combinations |
| `_s1` is the cutoff-side season | **1.0000**, market value and destination |
| slots newest-first | **1.0000** |
| depth exactness and structural absence | holds on every row |
| exposure validity (`minutes > 0`, `matches > 0`, `minutes ≤ 120 × matches`) | 1.0000 / 1.0000 / 0 violations, all cells |
| `obs_id` unique per row (destination) | yes, all 8 cells |

### 3.2 The one finding that does not generalize from classification

Classification covers 8 competitions in tiers 1–2, where `height` is valid on 1.0000 of every cell.
Market value covers 131 competitions and destination 134, across tiers 1–8. **MEASURED valid
coverage** (`0` is the missing placeholder, not a height):

| tier | MV `height` | MV `weight` | MV `foot` | DEST `height` | DEST `weight` | DEST `foot` |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 0.9951 | 0.9875 | 0.9978 | 0.9918 | 0.9877 | 0.9939 |
| 4 | 0.9690 | 0.9480 | 0.9834 | 0.9748 | 0.9586 | 0.9849 |
| 6 | 0.8872 | 0.8232 | 0.9194 | 0.9095 | 0.8613 | 0.9404 |
| 8 | **0.7434** | **0.5726** | **0.7592** | **0.7205** | **0.5554** | 0.7602 |
| **all** | **0.8882** | **0.8172** | **0.9165** | **0.8963** | **0.8281** | **0.9169** |

**Proposed difference, for approval: retain `height` and `foot` as candidate inputs on both broader
objectives, under an explicit handling condition** — the missingness is monotone in tier and
therefore confounded with a predictor, so it must not be naively imputed, and `0` must be read as
missing rather than as a value. I recommend retaining rather than excluding because 0.89–0.92
coverage is workable and the attributes are genuinely informative; the condition, not the exclusion,
is what protects the analysis.

`weight` stays excluded everywhere. Its contemporaneity defect is a property of the source, not of
the population: across 6,385 players observed in three or more seasons, `height` varies in 4.06% of
cases and `weight` in 3.73% — adult height cannot change, so the variation is source revision in
both. The broader population adds a second reason at 0.5726 valid coverage in tier 8.

`birth_country` equals the first element of `passport_country` on **0.9996–1.0000** of the broader
populations (exactly 1.0000 on classification), so the redundancy exclusion holds — stated as
≥0.9996 rather than 1.0000.

### 3.3 The one temporal defect, and its guard

**MEASURED**: on destination performance, the source season ends **after** `transfer_cutoff` on
**5.73–9.83%** of rows — the within-season transfers. On those rows `mv_source_season_end_eur` and
the unsuffixed `mv_end_eur` are valuations resolved after the move, and a value is present on ~70%
of them. This is a live leak, not a theoretical one.

`mv_pre_transfer_eur` carries no such defect: its lag is non-negative on every non-null row, so it
is dated at or before the cutoff by construction. Coverage 0.846–0.954, median lag 35 days before
the cutoff. **It is therefore the approved economic input for destination performance**, and
`mv_end_eur` / `mv_source_season_end_eur` are demoted to supporting.

The same within-season cases affect the historical transfer block. **MEASURED** conservatively, using
the latest transfer cutoff of each calendar season:

| objective | occupied slots tested | slot cutoff after the prediction cutoff |
|---|---:|---:|
| market_value | 608 035 | **10 (0.002%)** |
| destination_performance | 212 443 | **1 894 (0.80–1.01%)** |

**Proposed: a per-row guard, not a blanket exclusion.** Where a slot's own
`transfer_history_cutoff` exceeds that row's prediction cutoff, the six transfer fields for that
slot are written NULL. The 99.1% of rows that are valid keep the information. `mv_start_eur` on the
destination side needs the same guard: the source season start precedes the cutoff on **1.0000** of
rows, but its resolution window closes after the cutoff on **0.26%** (12 of 4,546 MID rows).

### 3.4 Schema inconsistencies to record, not to change

**In `single`, the player-season block is unsuffixed while the `_s` block is the season
descriptor.** `minutes` (the panel value) and `minutes_s` (the descriptor value) agree on 0.9993,
`age`/`age_s` on 0.9998, `tier`/`tier_s` on 1.0000. A naive "take everything ending in `_s`" rule
would select the descriptor rather than the player data. In `multi` the panel block is `_s1.._s5`
and there is no unsuffixed block. This is recorded in the field-role registry so neither branch can
pick the wrong one; the data itself is not changed.

**`dst_minutes` and `minutes_d` are duplicates** (agreement 0.9998), both outcome-period, both
withheld.

### 3.5 Completeness — can feature engineering proceed without retrieving raw data again?

| category | classification | market value | destination |
|---|:--:|:--:|:--:|
| professional performance | built | present | present |
| demographic and physical | built | present | present |
| playing exposure | built | present | present (source) |
| positional | built | **to add** | partly — `pos_list` **to add** |
| competitive and club context | built | present | present, both sides |
| market value | built | present | present (`mv_pre_transfer`) |
| injuries | built | **to add** | **to add** |
| historical transfer (multi) | built | **to add** | **to add** |
| transfer linkage | n/a | n/a | present |
| historical structure | built | present | present |

**Enrichment feasibility — MEASURED and clear.** All **1,290** source files referenced by `s01`,
covering all 131 competitions and tiers 1–8, carry all nine enrichment columns, and all 1,290 have a
season-window row. The transfer cutoff falls **59–62 days** after season start and strictly before
season end on **1,290 of 1,290**.

> **A correction to my own earlier report.** I stated the cutoff lag was "exactly 62 days on all 88
> files." That was true of the eight-league subset; across all 1,290 files it is 59–62 days. The
> ordering guarantee holds everywhere, so no approved conclusion changes.

**One gap flagged rather than filled.** Any percentile or peer-relative feature needs a reference
population broader than the objective's own rows, and `data/_core/s09_u8_rs_panel.parquet` covers
only the eight competitions. A 131-competition equivalent would have to be built. I am **not**
proposing to build it now: the decision to construct percentile features has not been taken, and
building the reference first would prejudge it. If that decision is later taken, this is the one
piece of raw infrastructure still missing.

---

## Part 4 — Shared organization

```
stage_01_data_construction/
├── data/                                   ← FROZEN. Unchanged. Still the raw assembly source
│   ├── classification_A/  classification_B/  market_value/  destination_performance/
│   └── _core/
│
└── enriched/                               ← THE SINGLE AUTHORITATIVE ENTRY POINT
    ├── README.md                           ← access instructions for both methodologies
    ├── INPUT_SPECIFICATION.json            ← candidate lists, all 32 cells
    ├── FIELD_ROLE_REGISTRY.csv             ← every column of every cell, with its role
    ├── MANIFEST.json                       ← rows, columns, sha256, and the frozen source sha256
    ├── VALIDATION.txt                      ← one report covering all four families
    ├── data/
    │   ├── classification_A/<POS>_<setting>.parquet      ← MOVED unchanged, sha256 verified
    │   ├── classification_B/<POS>_<setting>.parquet      ← MOVED unchanged, sha256 verified
    │   ├── market_value/<POS>_<setting>.parquet          ← to build
    │   └── destination_performance/<POS>_<setting>.parquet ← to build
    ├── logs/
    └── scripts/e01_build.py  e02_validate.py  e03_specification.py
```

**32 datasets: 4 objectives × 4 positions × 2 settings.** Naming is identical to the frozen layer,
so a path translates by swapping `data/` for `enriched/data/`. All 16 existing classification
datasets are preserved by relocation, never regenerated.

**Access, identical for the classical and advanced branches:**

```python
spec = json.load(open(ENRICHED / 'INPUT_SPECIFICATION.json', encoding='utf-8'))
cell = spec['cells']['destination_performance/MID/single']
d    = pd.read_parquet(ENRICHED / 'data' / 'destination_performance' / 'MID_single.parquet')
X    = d[cell['predictive_inputs']]     # 83 columns — the ONLY direct model inputs
y    = d[cell['targets']]               # 10 destination targets
```

`df.columns` must never be used to select inputs: it also contains availability flags, structured
sources, reference keys, structural metadata, outcome-period columns and the excluded fields. The
advanced branch's existing pointer document is reduced to a pointer at this README, so the two
branches cannot drift.

**Role vocabulary** — the seven approved roles, plus three that the destination objective requires:

| role | may be a model input |
|---|:--:|
| `predictive_input` | **yes — the only one** |
| `structured_source` · `context_reference_key` · `supporting_context` · `supporting_availability` · `structural_metadata` · `join_provenance_only` · `excluded` · `withheld` | no |
| **`transfer_linkage`** *(new)* — joins and temporally separates the two records | no |
| **`destination_environment`** *(new)* — destination league, club, tier; known at the cutoff | no, **raw information for feature construction** |
| **`outcome_period`** *(new)* — describes the destination season itself | **never** |

The two new raw-information roles are deliberately not `predictive_input`: they preserve the
underlying information while leaving every derived contextual feature to destination-specific
feature engineering.

**Preserved unchanged:** the frozen Stage 1 artifacts, the approved populations, all prediction
targets, the player-grouped splits (0 cross-split players, verified in all 8 combinations), and the
approved metric sets (verified EXACT in all 16 family × position pairs).

**On the version suffix.** I propose dropping `_v1` from the directory name and recording the
version inside `MANIFEST.json`. A version in the path forces every consumer to edit paths when it
increments, which is the fragmentation this reorganization is meant to remove.

---

## Part 5 — Remaining enrichment, and what needs approval

### 5.1 The work proposed on approval

1. Create `enriched/`; **relocate** the 16 classification datasets unchanged and verify each sha256
   against `MANIFEST_v1.json`.
2. Extend `e01_build.py` to market value and destination performance: add `pos_list`, the three
   injury fields and — multi only — the six `tm_prior_*` fields per occupied slot, using the same
   single-highest-minutes-spell resolution rule, with the per-row transfer-cutoff guard of §3.3.
   Add `pos_primary` for market value; destination already has it.
3. Emit one `FIELD_ROLE_REGISTRY.csv` and one `INPUT_SPECIFICATION.json` covering all 32 cells,
   with the season-named market-value aliases if §2.2 is approved.
4. Extend `e02_validate.py` to all four families: byte-identity of every pre-existing column, the
   candidate counts of §1.6, cutoff compliance per objective, structural-absence
   distinguishability, no row loss, splits unchanged, metric sets exact, and — for destination — a
   direct assertion that **no `_d`, `dst_*`, `y_*` or `ctx_*` column reaches any candidate list**.
5. Write `enriched/README.md` as the single entry point and reduce the advanced branch's pointer to
   it.

### 5.2 Scope held

No engineered features, no EDA, no statistical feature selection, no imputation or encoding method,
no percentile reference, no model training. The populations, targets, splits, history settings and
metric sets are untouched.

### 5.3 Decisions awaiting approval

| # | decision |
|---|---|
| 1 | The `enriched/` structure and naming of Part 4, including dropping `_v1` from the path |
| 2 | The three new roles — `transfer_linkage`, `destination_environment`, `outcome_period` |
| 3 | The candidate input lists and counts of §1.6, identical across all four families |
| 4 | **Market value:** `mv_anchor_eur` as the approved end-of-season value and `mv_start_eur_anchor` as the beginning-of-season value, with the panel-path duplicates demoted — and whether to publish the season-named aliases |
| 5 | **Destination:** `mv_pre_transfer_eur` as the approved economic input, with `mv_end_eur` / `mv_source_season_end_eur` demoted for the within-season defect |
| 6 | The exclusion of the 18 `ctx_*` columns as derived duplicates |
| 7 | **Retaining `height` and `foot` on both broader objectives under the no-naive-imputation condition**, rather than excluding them at 0.89–0.92 coverage |
| 8 | The per-row transfer-cutoff guard, in preference to a blanket exclusion |
| 9 | Leaving the broad-population percentile reference unbuilt for now |
