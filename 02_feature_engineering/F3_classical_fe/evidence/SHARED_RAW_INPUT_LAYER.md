# Classical Feature Engineering — the shared raw input layer

**Read this, then go to the layer. Nothing here is a copy; the layer is the source of truth.**

> ## [`../stage_01_data_construction/enriched/README.md`](../stage_01_data_construction/enriched/README.md)

The classical branch consumes **exactly the same 32 datasets and the same input specification** as
the advanced branch, for all three objectives. There is no branch-specific dataset and no
branch-specific input list, so the two methodologies cannot drift.

```
stage_01_data_construction/enriched/
+-- INPUT_SPECIFICATION.json     <- take inputs from here, NEVER from df.columns
+-- FIELD_ROLE_REGISTRY.csv
+-- data/<objective>/<POS>_<setting>.parquet
```

Objectives: `classification_A`, `classification_B`, `market_value`, `destination_performance`.
Positions: GK, DEF, MID, FWD. Settings: `single`, `multi`.

## The binding rules

1. **Only `predictive_inputs` may be a direct model input.** `cell['prohibited']` must never reach
   a model.
2. **Never fit, select or tune on `split == 'test'`.**
3. The approved **metric sets** (GK 21 / DEF 71 / MID 71 / FWD 68) are fixed.
4. The **single-season setting carries no career history**.
5. **Structural absence is distinguishable** from a missing value.
6. `height` and `foot` are valid on only **0.89-0.92** of the market-value and
   destination-performance populations, and **the missingness is monotone in tier** - never impute
   it naively; `0` means missing, not a measurement.
7. **Post-transfer information is prohibited** - every `_d` *outcome* column (`minutes_d`,
   `matches_d`, `n_comps_d`, `tier_best_d`, `pos_primary_d`, `age_d`, `multi_club_season_d`,
   `pos_destination_season`), `dst_*`, `y_*`, the future valuations `mv_t{1,2,3}_eur` and the 18
   defective `ctx_*` columns. **`tier_d` and `club_tier_d` are NOT in this set** - they are the
   known destination environment, fixed at the transfer cutoff, and since v3.1 they are direct
   candidate inputs (see below).
9. **League and club identity is reference information only**, on both sides and in every
   historical slot: `comp`, `club`, `comp_s`, `club_s`, `comp_d`, `club_d`, `club_key_*`,
   `club_family_*`, `comp_*_raw`, `comp_s1..s5`, `club_s1..s5`. Build features from them; never
   pass them as an input.

8. **Club Tier is RETROSPECTIVE.** `club_tier` is averaged over a window centred on the observed
   season, **including the subsequent season**, so it describes a club's competitive standing
   rather than forecasting it. It is a legitimate contextual input under the approved design, but
   **it is not a point-in-time forecast input** — if a model is framed as predicting forward from
   season S, that framing needs a temporal review first. See
   [`../club_tier/CLUB_TIER_METHODOLOGY.md`](../club_tier/CLUB_TIER_METHODOLOGY.md) §3 and §8.

## Candidate input counts (v3.1)

classification_A, classification_B and market_value:

| position | single | depth 2 | depth 3 | depth 5 |
|---|---:|---:|---:|---:|
| GK | 33 | 76 | 113 | 187 |
| DEF | 84 | 178 | 266 | 442 |
| MID | 84 | 178 | 266 | 442 |
| FWD | 81 | 172 | 257 | 427 |

destination_performance — **the same plus 2**, being the known destination environment `tier_d` and
`club_tier_d` (row-level, so +2 at every depth):

| position | single | depth 2 | depth 3 | depth 5 |
|---|---:|---:|---:|---:|
| GK | 35 | 78 | 115 | 189 |
| DEF | 86 | 180 | 268 | 444 |
| MID | 86 | 180 | 268 | 444 |
| FWD | 83 | 174 | 259 | 429 |

**577 validation checks, 0 failed.** Against v2 each count is **+1 per observed season** (Club
Tier) and, on destination only, **+2** for the destination environment.

## The known destination environment (v3.1)

For destination-performance, `tier_d` and `club_tier_d` are **direct raw candidate inputs in both
settings**, treated equivalently to the source-side `tier` and `club_tier`. They are fixed at the
transfer cutoff — the division and the club are known the day the move happens — which is what
distinguishes them from the destination outcome columns in rule 7. **Whether they earn a place is a
feature-engineering and feature-selection decision**, not a layer decision.

> `club_tier_d` inherits Club Tier's retrospective limitation and, on the destination season,
> in its sharpest form: that season sits inside the averaging window. `tier_d` is unaffected.

## Club Tier (added in v3)

The club's competitive level **1–4 within its competition-season**, complementing the 1–8 League
Tier. One value per observed season, plus one destination value on transfer observations:

| field | setting | role |
|---|---|---|
| `club_tier` | single | `predictive_input` |
| `club_tier_s1..s5` | multi | `predictive_input` (one per occupied historical season) |
| `club_tier_d` | destination | `destination_environment` — **never an input**, like `tier_d` |

Nullable `Int8`, values in `{1,2,3,4}`. **Missing where the resource has no tier — never imputed**,
so rule 5 applies: a null is structural, not a zero. Coverage is **0.9980** of the 1,242,142
occupied club references, and **0.9937** of observations have every occupied reference tiered
(both classification objectives are complete on every row).

Source and full methodology:
[`../club_tier/CLUB_TIER_METHODOLOGY.md`](../club_tier/CLUB_TIER_METHODOLOGY.md).
Two strata are weaker and are identifiable in the standalone resource via `strength_measure`
(not carried into the datasets): 272 cells ranked on a thin valuation and 275 ranked on goals
scored.

The career-classification documents in `career_classification/` remain authoritative for that
objective's raw-information reasoning; this layer is where its data now lives.
