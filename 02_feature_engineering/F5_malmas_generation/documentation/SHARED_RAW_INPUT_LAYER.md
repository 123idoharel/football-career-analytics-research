# Advanced Feature Engineering — the shared raw input layer

**Read this, then go to the layer. Nothing here is a copy; the layer is the source of truth.**

> ## ▶ [`../stage_01_data_construction/enriched/README.md`](../stage_01_data_construction/enriched/README.md)

The advanced branch consumes **exactly the same 32 datasets and the same input specification** as the
classical branch, for all three objectives. There is no branch-specific dataset and no
branch-specific input list, so the two methodologies cannot drift.

```
stage_01_data_construction/enriched/
├── INPUT_SPECIFICATION.json     ← take inputs from here, NEVER from df.columns
├── FIELD_ROLE_REGISTRY.csv
└── data/<objective>/<POS>_<setting>.parquet
```

Objectives: `classification_A`, `classification_B`, `market_value`, `destination_performance`.
Positions: GK, DEF, MID, FWD. Settings: `single`, `multi`.

## The binding rules

1. **Only `predictive_inputs` may be a direct model input.** The schema also carries availability
   indicators, structured sources, reference keys, structural metadata, outcome-period columns and
   excluded fields. `cell['prohibited']` must never reach a model.
2. **Never fit, select or tune on `split == 'test'`.**
3. The approved **metric sets** (GK 21 · DEF 71 · MID 71 · FWD 68) are fixed.
4. The **single-season setting carries no career history** — no `tm_prior_*` column exists there.
5. **Structural absence is distinguishable** from a missing value: beyond a row's depth every
   slotted field is NULL by construction.
6. `height` and `foot` are valid on only **0.89–0.92** of the market-value and
   destination-performance populations, and **the missingness is monotone in tier** — it must not
   be naively imputed, and `0` means missing, not a measurement.
7. **Post-transfer information is prohibited.** Every `_d` outcome column, `dst_*`, `y_*`, the
   future valuations `mv_t{1,2,3}_eur` and the 18 defective `ctx_*` columns sit outside every
   candidate list.

## Candidate input counts

| position | single | depth 2 | depth 3 | depth 5 |
|---|---:|---:|---:|---:|
| GK | 32 | 74 | 110 | 182 |
| DEF | 83 | 176 | 263 | 437 |
| MID | 83 | 176 | 263 | 437 |
| FWD | 80 | 170 | 254 | 422 |

Identical in all four objectives. 370 validation checks, 0 failed.

## Verified from this branch — not taken from the documentation

`inspection/x19_verify_shared_layer.py` → `inspection/out/x19_cell_verification.csv`:
**800 checks, 0 failed** over all 32 cells. Every file exists and its **SHA-256 matches
`DATASET_INVENTORY.csv`**; row count, schema width, development and test counts and player count agree
with both the inventory and the specification; **0 players appear in both splits** in any cell; every
column named in every class is present in the parquet; the five classes **cover each schema with nothing
unclassified and no overlap**; the depth lists nest strictly 2 ⊂ 3 ⊂ 5; and **no target, target-metadata
or prohibited column appears in any candidate list in any cell.**

Temporal guards, measured independently (`x23`, `x24`, `x26`, `x27`): **0 post-cutoff values** among
**457,590** date-valued market-value inputs and **44,362** destination `tm_prior_*` dates; **0 late
non-null valuations** in all 8 destination cells; `mv_season_end_eur == mv_anchor_eur` at **1.000000**
and null on **0 rows** in all 8 market-value cells.

**Re-verified at v3.1** (`x29_verify_v31.py` → `x29_cell_verification_v31.csv`): the same **800 checks,
0 failed**, with every population, split, player count and target list **unchanged**. Club Tier census
(`x30_club_tier_verify.py`): **104 `club_tier*` columns**, all class 1, all `Int8` in **{1,2,3,4}**,
coverage 0.9971–1.0000 by objective, **0 audit columns** from the Club Tier resource present in any
dataset, and the candidate total summing to **7,136** exactly as the shared README states.

## Two further rules — one shared, one this branch's

The shared layer is the source of truth for what *exists*. Neither rule changes the data, the classes or
any target definition.

1. **League and club identity is not readable at all** — not as a model input and not as a grouping key
   during construction. The shared specification places `comp`, `club`, `comp_s`, `comp_d`, `club_s`,
   `club_d`, `club_key_*`, `club_family_*`, `comp_*_raw`, `comp_s1..s5`, `club_s1..s5` and
   `mv_anchor_comp` in classes 2 and 3, freely usable for feature construction; **the classical branch
   may use them and this one does not.** Competitive context runs on `tier`, `tier_s`,
   `tier_best`, the squad-level fields, the non-identifying relationship booleans, and — as direct
   candidate inputs — **`club_tier` / `club_tier_s1..s5` (v3)** plus **`tier_d` and `club_tier_d`
   on destination-performance (v3.1)**.
   Plan §5.2. **This is the only asymmetry between the branches.**
   *Club Tier is competitive context, not identity: it names no club and no league, it is an
   ordinal 1–4 position within a competition-season, and it is therefore readable by this branch on
   exactly the same terms as `tier`.*
2. **Six class-3 columns are withheld by name — APPROVED, and binding on BOTH methodologies.**
   `mv_source_season_end_eur` and `mv_source_season_end_date` (non-null on **every** row whose valuation
   date postdates the transfer cutoff: 13.6%–20.1% per destination cell), the market-value anchor family,
   `mv_anchor_comp`, and class 4 in full. Plan §3.9. *"The exclusion of post-cutoff information and
   target-construction fields must be consistently respected by both methodologies."* **Class 3 is not a
   safe-to-read set** — that is the lesson, not just these six names. The classical session mirrors this
   in its own guard.

## What is NOT a direct model input, and must be constructed

**CORRECTED in v3.1.** The earlier statement — *"no destination-side column is a `predictive_input`
in any of the 8 destination cells"* — **no longer holds, and is withdrawn.** Two destination-side
columns are now direct raw candidate inputs, in both settings and at every depth:

| field | what it is |
|---|---|
| `tier_d` | the League Tier (1–8) of the division moved into |
| `club_tier_d` | the Club Tier (1–4) of the destination club within that division |

Both describe the **known destination environment**: they are fixed at the transfer cutoff, which
is exactly what separates them from the destination *outcome*. They are treated equivalently to the
source-side `tier` and `club_tier`, and **whether they are selected is a feature-engineering and
feature-selection decision, not a layer decision**. Destination candidate counts are therefore
**+2** against the other three objectives (GK 35 / 189, DEF and MID 86 / 444, FWD 83 / 429 at
single / depth-5).

**Everything else on the destination side remains prohibited**, and this is asserted: `minutes_d`,
`matches_d`, `n_comps_d`, `tier_best_d`, `pos_primary_d`, `age_d`, `multi_club_season_d`,
`pos_destination_season`, `dst_*` and every `y_*`. **League and club identity stays reference
information only** on both sides and in every historical slot — `comp_d`, `club_d`, `club_key_d`,
`club_family_d` are not inputs, so the branch asymmetry in rule 1 above is untouched.

Still true: **there is no `tier_change` column at all**, the 18 `ctx_*` columns being prohibited as
a *defective* duplicate. The signed tier step — now constructible from `tier`/`tier_d` and
`club_tier`/`club_tier_d` directly — is still something MALMAS must generate. Plan §3.7.1 and §5.1
record the original position; §3.7.1's consequence for the destination comparison now follows from
inputs the layer supplies rather than from a feature that had to be derived from class-2 columns.

> **Temporal caveat, and it is sharper here than on the source side.** `club_tier_d` is
> retrospective: it is averaged over a window centred on the destination season, so **the
> destination season itself is inside that window**. Using it as an input to a model predicting
> performance *in* that season draws on information from it. `tier_d` is not affected — a division
> is known on the day of the move. This is documented, not resolved; see
> [`../club_tier/CLUB_TIER_METHODOLOGY.md`](../club_tier/CLUB_TIER_METHODOLOGY.md) §8.
>
> **The methodology asks for a separate temporal review at integration. This branch has done it:
> plan §3.10.** Measured there: the published resource records **no per-cell window provenance**, so
> row-level exposure is not attributable; `club_tier(S) == club_tier(S+1)` on only **0.6356** of 17,471
> adjacent pairs (mean \|difference\| 0.4995 on a 1–4 scale), so the subsequent season carries **real**
> signal; and `club_tier_d` equals the source-side value on only **0.267–0.302** of rows, mean
> \|difference\| **1.04–1.11**, so it is not a near-copy. **The limitation is preserved and documented,
> not resolved; no independent club-ranking methodology is introduced.** The plan makes the exposure
> auditable instead — per candidate, per run manifest and as a pilot measurement.

## Pending from the classical session — not investigated or solved here

1. ~~**The finalised Club Tier specification**~~ — **DELIVERED AND INTEGRATED (v3, 2026-12-19). The
   gate on all 32 MALMAS runs is lifted.** A historical club tier (1–4, standing within a league)
   now complements the 1–8 League Tier across all 131 competitions, for all objectives, historical
   seasons and both sides of a transfer: `club_tier` (single) and `club_tier_s1..s5` (multi) as
   `predictive_input`, and — **as corrected in v3.1** — `club_tier_d` as a `predictive_input` too,
   beside `tier_d`, for destination-performance in both settings.
   Candidate counts rise by **+1 per observed season** (GK 33/187, DEF and MID 84/442, FWD 81/427 at
   single/depth-5), **plus 2 for destination-performance only** (GK 35/189, DEF and MID 86/444,
   FWD 83/429); **577 validation checks, 0 failed**.
   Nullable `Int8` in `{1,2,3,4}`, **missing where unavailable and never imputed** — 0.9980 of the
   1,242,142 occupied club references carry one, and 0.9937 of observations are complete.
   Methodology: [`../club_tier/CLUB_TIER_METHODOLOGY.md`](../club_tier/CLUB_TIER_METHODOLOGY.md).
   **One standing caveat for MALMAS:** Club Tier is **retrospective** — averaged over a window
   centred on the season, including the subsequent season (§3, §8 there). It is approved as a
   contextual descriptor of standing; any run that frames itself as forecasting forward from
   season S needs a temporal review of this field first.
2. **The `club_level_*` / `level_*` definitions.** They are **not** competitive standing within a league —
   measured over all 8 destination cells they are categorical squad designations (`first`, `reserve`,
   `third`, `U23`, `youth`; first team on 96.5%–99.6% of rows; `level_* == club_level_*` on 1.000000). An
   earlier description of them in the plan is withdrawn as wrong. They remain readable because they name
   no club, but **no schema description can be written for them until they are defined** (plan §5.3).

---

`CAREER_CLASSIFICATION_INPUT_LAYER.md` in this directory is the earlier classification-only
pointer, superseded by this one.
