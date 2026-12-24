# Shared Enriched Raw Infrastructure — the single authoritative entry point

**All three research objectives. Both feature-engineering methodologies read these same files.**

Built and validated 2026-12-19. **v3.1 — Club Tier integrated; the known destination environment registered as candidate inputs.
521 → 577 validation checks, 0 failed.**
No EDA, feature construction, feature selection, imputation, normalization or model training has
been performed.

```
enriched/
├── README.md                    ← you are here
├── INPUT_SPECIFICATION.json     ← take inputs from here, NEVER from df.columns  (v3.1)
├── FIELD_ROLE_REGISTRY.csv      ← every column of every cell, with its role (15,768 rows, 0 unclassified)
├── DATASET_INVENTORY.csv        ← the 32 datasets with counts and sha256
├── VALIDATION.txt               ← all 577 checks
├── data/<objective>/<POS>_<setting>.parquet      ← the 32 datasets
├── manifests/   MANIFEST.json, validation_results.csv,
│                league_scope_corrections_applied.csv,
│                club_tier_attachment.csv, club_tier_coverage.csv,
│                club_tier_complete_rows.csv
├── logs/        e01_build.log, e04_club_tier.log
└── scripts/     e01_build.py → e04_club_tier.py → e03_specification.py → e02_validate.py
```

---

## How to load — both branches, identically

```python
import json, pandas as pd
from pathlib import Path

ROOT = Path('research/academic_research/full_research/feature_engineering'
            '/stage_01_data_construction/enriched')
spec = json.load(open(ROOT / 'INPUT_SPECIFICATION.json', encoding='utf-8'))

cell = spec['cells']['destination_performance/MID/single']
d    = pd.read_parquet(ROOT / cell['path'].replace('enriched/', ''))

X   = d[cell['predictive_inputs']]   # 83 columns — the ONLY direct model inputs
y   = d[cell['targets']]             # 10 destination targets
raw = d[cell['raw_information']]     # build features from these; not inputs as they stand
dev = d[d.split == 'development']    # NEVER fit or select on d[d.split == 'test']
```

For the multi setting, `predictive_inputs` is the depth-5 list;
`predictive_inputs_by_depth['2'|'3'|'5']` gives the list for a given depth.

> **Never select inputs with `df.columns`.** The schema also holds availability indicators,
> structured sources, reference keys, structural metadata, outcome-period columns and the excluded
> fields. `cell['prohibited']` lists what must never reach a model; validation asserts that no
> prohibited column appears in any `predictive_inputs` list, across all 32 cells.

---

## The five information classes

| class | key in the spec | may be a model input | what it holds |
|---|---|:--:|---|
| **1 · direct raw candidate inputs** | `predictive_inputs` | **YES — only this** | the approved professional metrics and non-professional raw fields |
| **2 · raw information for feature engineering** | `raw_information` | no — but build features from it | `passport_country`, `pos_list`; `comp`, `club`; the transfer-linkage block; the authoritative source and destination environment |
| **3 · supporting information** | `supporting` | no | `tier_best`, `n_comps`, `pos_primary` on GK, `avail_*` indicators, depth/slot metadata, `pid`/`wy`/`tm_id`/`obs_id` |

`club_tier` and `club_tier_s1..s5` are class 1. Since v3.1 `club_tier_d` and `tier_d` are class 1
too, for destination-performance only; the rest of the destination environment stays class 2.
| **4 · prediction targets** | `targets`, `target_metadata` | no | the class label; `y_1..y_3`; the 6/10 destination targets |
| **5 · prohibited** | `prohibited` | **NEVER** | outcome-period columns, future valuations, withheld and excluded fields |

---

## The 32 datasets

| objective | rows | development | test | datasets | targets per row |
|---|---:|---:|---:|---:|---|
| classification_A | 8 404 | 6 856 | 1 548 | 8 | 1 (`final_class`) |
| classification_B | 9 712 | 7 887 | 1 825 | 8 | 1 (`final_class`) |
| market_value | 261 743 | 209 491 | 52 252 | 8 | 3 (`y_1`, `y_2`, `y_3`) |
| destination_performance | 92 902 | 74 082 | 18 820 | 8 | 6 GK / 10 outfield |
| **total** | **372 761** | **298 316** | **74 445** | **32** | |

Per-cell counts, players and sha256 are in `DATASET_INVENTORY.csv`.

## Raw candidate input counts

```
single = metrics + 12 non-metric + pos_primary (DEF/MID/FWD only) [+ 2 destination-only]
multi  = 2 static (height, foot) + depth × (metrics + 10 slotted + pos_primary + 6 transfer)
                                                                  [+ 2 destination-only]
```

classification_A, classification_B, market_value:

| position | metrics | single | depth 2 | depth 3 | depth 5 |
|---|---:|---:|---:|---:|---:|
| GK | 21 | **33** | 76 | 113 | 187 |
| DEF | 71 | **84** | 178 | 266 | 442 |
| MID | 71 | **84** | 178 | 266 | 442 |
| FWD | 68 | **81** | 172 | 257 | 427 |

destination_performance — the same **plus 2** at every depth, being the known destination
environment `tier_d` and `club_tier_d` (row-level, not per slot):

| position | single | depth 2 | depth 3 | depth 5 |
|---|---:|---:|---:|---:|
| GK | **35** | 78 | 115 | 189 |
| DEF | **86** | 180 | 268 | 444 |
| MID | **86** | 180 | 268 | 444 |
| FWD | **83** | 174 | 259 | 429 |

The twelve non-metric inputs: `age`, `height`, `foot`, `minutes`, `matches`, `tier`, **`club_tier`**,
the two economic values, and `inj_count`, `inj_days_out`, `inj_max_days`. Per multi slot the ten
slotted fields are the same list without `height` and `foot`, which are carried once as static
attributes.

Total candidates across the 32 cells: **7,136** (v2: 7,024 → v3: 7,120 → v3.1: 7,136).

## The known destination environment (v3.1)

For destination-performance only, **`tier_d` and `club_tier_d` are direct raw candidate inputs in
both settings and at every depth**, treated equivalently to the source-side `tier` and `club_tier`.
They are fixed at the transfer cutoff — the division moved into and the destination club's standing
are known on the day of the move — which is precisely what separates them from the destination
*outcome* columns. Whether they are selected is a feature-engineering and feature-selection
decision.

Unchanged and asserted by validation:

- **Every destination outcome column stays prohibited**: `minutes_d`, `matches_d`, `n_comps_d`,
  `tier_best_d`, `pos_primary_d`, `age_d`, `multi_club_season_d`, `pos_destination_season`,
  `dst_*`, `y_*`.
- **League and club identity remains reference information only** on both sides and in every
  historical slot: `comp`, `club`, `comp_s`, `club_s`, `comp_d`, `club_d`, `club_key_*`,
  `club_family_*`, `comp_*_raw`, `comp_s1..s5`, `club_s1..s5` — 272 registry rows, none an input.

> **`club_tier_d` inherits Club Tier's retrospective limitation, in its sharpest form.** The window
> is centred on the destination season, so **that season is inside it**. Using `club_tier_d` to
> predict performance in that same season draws on information from it. `tier_d` is unaffected — a
> division is known on the day of the move. Documented, not resolved:
> [`../../club_tier/CLUB_TIER_METHODOLOGY.md`](../../club_tier/CLUB_TIER_METHODOLOGY.md) §8.

## The two economic inputs, per objective

| objective | season-start value | end-of-period value |
|---|---|---|
| classification_A / _B | `mv_start_eur` | `mv_end_eur` |
| market_value | `mv_season_start_eur` | `mv_season_end_eur` |
| destination_performance | `mv_season_start_eur` | **`mv_pre_transfer_eur`** on the cutoff-side season; `mv_season_end_eur_s{k}` for k ≥ 2 |

`mv_season_end_eur` is `s03_valuations.mv_end_eur` — the authoritative season-end valuation, which
is also the exact baseline the approved market-value target is computed from (verified identical to
`mv_anchor_eur` on 1.000000 and complete on 1.0000). `mv_season_start_eur` is that table's
season-start value, falling back to the player-season panel where it is absent;
`mv_season_start_source` records which supplied each value. The older `mv_anchor_eur`,
`mv_start_eur_anchor`, `mv_end_eur` and `mv_start_eur` are retained as supporting duplicates and are
**not** candidate inputs, so no economic quantity enters twice.

---

## What the enrichment added

| | single | multi |
|---|---|---|
| both settings | `pos_primary`, `pos_list`, `inj_count`, `inj_days_out`, `inj_max_days`, `mv_season_start_eur`, `mv_season_end_eur`, `mv_season_start_source` | the same per slot |
| multi only | — | six `tm_prior_*` per occupied slot |
| destination only | `comp_s_raw`, `tier_s_raw`, `comp_d_raw`, `tier_d_raw`, `league_scope_corrected` | the same |
| **v3 — Club Tier** | `club_tier`, plus `club_tier_d` on destination | `club_tier_s1..s5`, plus `club_tier_d` on destination |

Resolution rule, unchanged from the approved classification layer: every enrichment field is read
from the **single in-scope spell with the most minutes** of that player-season, so fee/date pairs
stay coherent and no field is maximised across spells. On a structurally absent slot every added
field is NULL, and that is distinguishable from a genuine missing value.

## Temporal guarantees

- **Classification and market value** — the prediction cutoff *is* the season end, so a
  season-window aggregate cannot reach past it.
- **Destination performance** — the cutoff is `transfer_cutoff`, which can fall inside the source
  season. Therefore:
  - injuries are recomputed over the **cutoff-clipped window**
    `[season_start_s, min(season_end_s, transfer_cutoff)]`. A spell spanning the cutoff contributes
    only its days before it — "days out so far", which is knowable; its `until` date is never
    consulted. Verified: the stored values reproduce that window exactly (1.000000 on all four
    positions) and **no spell starting after the cutoff contributes any days**.
  - a valuation whose own resolution date postdates the cutoff is **NULL** (15,583 slot-values),
    which is why `mv_pre_transfer_eur` is the approved end-of-period input there.
  - a slot whose transfer-history cutoff postdates the row cutoff has its six `tm_prior_*` fields
    **NULL** (2,386 slot-observations).
- No guard is applied to the market-value season-end valuation: the cutoff is that season's end and
  the valuation is the approved season-based baseline. Guarding it on a valuation *date* would
  reintroduce the valuation-date methodology that was ruled out.

## League scope

Both the source and the destination competition lie inside the approved **131-league universe** on
**1.0000** of rows in all eight destination cells. 48 descriptor labelling errors were corrected by
taking the competition and tier from that club's in-universe spell in that season; the originals are
preserved in `comp_s_raw` / `tier_s_raw` / `comp_d_raw` / `tier_d_raw` with the
`league_scope_corrected` flag, and every applied correction is listed in
`manifests/league_scope_corrections_applied.csv`. **No observation was excluded.** Historical
professional performance was already restricted — all 266,348 occupied slots resolve to a
131-league panel season.

## Preserved exactly

Populations · prediction targets (byte-identical) · player-grouped splits (identical assignment,
0 players in both splits) · the approved positional metric sets (GK 21 · DEF 71 · MID 71 · FWD 68,
EXACT in all 16 objective × position pairs) · history settings and the fixed five-slot schema.

The 16 classification datasets were **relocated unchanged** from
`enriched_v1_career_classification`. **Since v3 their file sha256 no longer matches
`manifests/MANIFEST_v1.json`, because Club Tier is added on top.** The guarantee is therefore
asserted on *content*: every v1 column holds its v1 values on every row, and the only added columns
are `club_tier*` — 16 checks in group V1. The frozen Stage 1 datasets in `../data/` are untouched
and remain the raw assembly source.

## Club Tier (v3)

The club's competitive level **1–4 within its competition-season**, complementing the 1–8 League
Tier. Exactly one per observed season, plus one destination value on transfer observations:

| field | where | role |
|---|---|---|
| `club_tier` | single (all four objectives) | `predictive_input` |
| `club_tier_s1..s5` | multi, one per occupied historical season | `predictive_input` |
| `club_tier_d` | destination, both settings | `predictive_input` (v3.1) — beside `tier_d` |

**104 columns across the 32 datasets.** Nullable `Int8`, values in `{1,2,3,4}`.

- **Missing where the resource has no tier — never imputed.** A null is structural, exactly as for
  every other added field.
- **Coverage: 1,239,692 of 1,242,142 occupied club references = 0.9980.** By objective:
  classification A and B **1.0000** on both settings, market value 0.9980 / 0.9984,
  destination 0.9919 / 0.9977.
- **Complete-row coverage: 370,398 of 372,761 observations = 0.9937** have *every* occupied club
  reference on the row tiered. Both classification objectives are complete on every observation;
  destination/single is the lowest at 0.9840 because it requires both transfer clubs.
- **It is RETROSPECTIVE** — averaged over a window centred on the observed season, including the
  subsequent season. It describes competitive standing and is approved on that basis; it is **not a
  point-in-time forecast input** without a temporal review.

Standalone resource and full methodology, including reliability checks, ranking boundaries and
fallback procedures: [`../../club_tier/CLUB_TIER_METHODOLOGY.md`](../../club_tier/CLUB_TIER_METHODOLOGY.md).
No audit column from that resource (`club_strength_pct`, `strength_measure`, `squad_value_eur`,
`gd_per_match`, `gs_per_match`, `country`) was carried into the datasets, and no alternative tier
feature exists — asserted by validation.

## Reproduce

```bash
# from the repository root
python -X utf8 -I .../enriched/scripts/e01_build.py          # build (reads 1,290 source files)
python -X utf8 -I .../enriched/scripts/e04_club_tier.py      # attach Club Tier (idempotent)
python -X utf8 -I .../enriched/scripts/e03_specification.py  # spec + role registry
python -X utf8 -I .../enriched/scripts/e02_validate.py       # 577 checks
```

`e04` rebuilds its own columns on a re-run and re-verifies every file before and after writing
(rows, the full pre-existing column list and order, a hash of all pre-existing values, the split
distribution and the target distribution).

`manifests/MANIFEST.json` carries a sha256 for every output and for the frozen source it came from.

## Authoritative documents

- `../../SHARED_RAW_INFRASTRUCTURE_SPECIFICATION.md` — the approved specification
- `../../DESTINATION_TRANSFER_STRUCTURE.md` — the destination structure with real rows
- `../../stage_02_classical/career_classification/AUTHORITATIVE_FINAL_SPECIFICATION.md` — the
  classification raw information base
