# Shared Raw Information Infrastructure — Proposal for Approval

> **SUPERSEDED by [`SHARED_RAW_INFRASTRUCTURE_SPECIFICATION.md`](SHARED_RAW_INFRASTRUCTURE_SPECIFICATION.md).**
> Two positions in this document were corrected there: the market-value methodology is already
> season-based (the "anchor" IS the season-end valuation), and the 12 destination-context variables
> are withdrawn — they restate raw columns that already exist. The coverage, temporal and
> feasibility measurements below remain valid and are carried forward.

**Scope: all three research objectives — career classification (approved and built), market value,
destination performance.**

**Status: PROPOSAL. Nothing has been implemented.** The measurements below are read-only. The
completed classification enrichment and the frozen Stage 1 artifacts are untouched. No exclusion has
been applied; each is proposed with its justification.

Evidence: `stage_02_classical/career_classification/evidence/BROAD_POPULATION_REVIEW.txt` ·
`broad_population_coverage_by_tier.csv` · `p12_broad_population_review.py`.

---

## Part 1 — Why the classification findings cannot simply be carried over

The classification population is **8 competitions in tiers 1–2**. The other two objectives span
**131 and 134 competitions across tiers 1–8**, and are 10–30× larger.

| objective | setting | development rows | players | competitions | tiers |
|---|---|---:|---:|---:|---|
| classification_A | single / multi | 1 714 / 5 142 | 1 714 / 1 873 | 8 | 1–2 |
| classification_B | single / multi | 3 036 / 4 851 | 3 036 / 2 423 | 8 | 1–2 |
| **market_value** | single / multi | **46 477 / 163 014** | 46 477 / 54 074 | **131** | **1–8** |
| **destination_performance** | single / multi | **16 010 / 58 072** | 15 832 / 34 259 | **134** | **1–8** |

**The single most important finding: the physical attributes' coverage collapses with tier.** On
classification, `height` was valid on **1.0000** of every development cell. It is not on the broader
population.

| tier | *market value* n | height > 0 | weight > 0 | foot | *destination* n | height > 0 | weight > 0 | foot |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1 833 | 0.9951 | 0.9875 | 0.9978 | 489 | 0.9918 | 0.9877 | 0.9939 |
| 2 | 2 744 | 0.9869 | 0.9800 | 0.9964 | 854 | 0.9930 | 0.9813 | 0.9953 |
| 3 | 3 421 | 0.9828 | 0.9740 | 0.9889 | 1 106 | 0.9882 | 0.9801 | 0.9928 |
| 4 | 6 975 | 0.9690 | 0.9480 | 0.9834 | 1 981 | 0.9748 | 0.9586 | 0.9849 |
| 5 | 6 516 | 0.8593 | 0.7793 | 0.9133 | 1 904 | 0.9118 | 0.8367 | 0.9270 |
| 6 | 11 644 | 0.8872 | 0.8232 | 0.9194 | 3 857 | 0.9095 | 0.8613 | 0.9404 |
| 7 | 9 037 | 0.8296 | 0.7090 | 0.8704 | 3 293 | 0.8886 | 0.7999 | 0.9053 |
| 8 | 4 307 | **0.7434** | **0.5726** | **0.7592** | 2 519 | **0.7205** | **0.5554** | 0.7602 |
| **all** | 46 477 | **0.8882** | **0.8172** | **0.9165** | 16 010 | **0.8963** | **0.8281** | 0.9169 |

**The missingness is monotone in tier and therefore confounded with a predictor.** Naive imputation
would inject a tier signal into a physical attribute. This is a handling constraint, not a reason to
drop the field, but it must be stated before any imputation decision.

**The nationality redundancy holds, but not exactly.** `birth_country` equals the first element of
`passport_country` on **0.9996–1.0000** of rows (classification: exactly 1.0000). Still effectively
redundant; the claim must be stated as ≥0.9996, not 1.0000.

---

## Part 2 — Applying the approved principles, objective by objective

| approved principle | classification | market value | destination performance |
|---|---|---|---|
| **single-season carries no cumulative pre-season history** | enforced — no `tm_prior_*` column exists | **compatible; currently satisfied** (no `tm_prior_*` column exists today) → keep it that way | **compatible; currently satisfied** → keep it that way |
| **retain season-start and season-end market value where valid** | `mv_start_eur` + `mv_end_eur` | **differs — see 3.1.** `mv_end_eur` *is* the anchor; `mv_start_eur_anchor` is the correct partner | **differs — see 3.2.** `mv_end_eur` is invalid on the within-season subset; `mv_pre_transfer_eur` is the correct input |
| **pre-transfer information vs prediction-time context** | n/a | n/a | **the governing distinction — see 3.2** |
| **four-way role distinction** (candidate input / structured source / reference key / supporting metadata) | implemented in `FIELD_ROLE_REGISTRY_v1.csv` | **proposed, same role vocabulary** | **proposed, same role vocabulary, plus two new roles** |
| **slot `s1` is the cutoff-side season, newest first** | verified | **verified: `slot_s1 == season` on 1.0000** | **verified: `slot_s1 == season_s` on 1.0000, `slot_s1 ≥ slot_s2` on 1.0000** |

The slot convention is already identical across all three objectives, so the common foundation is
structurally coherent without any change.

---

## Part 3 — Objective-specific differences, each with its justification

These are the differences I propose. **Each has a concrete temporal or methodological reason; none
is a re-opening of an approved decision.**

### 3.1 Market value — `mv_end_eur` is the anchor under a second name

**MEASURED.** The market-value prediction cutoff is the **anchor**, not a season end.

| | GK | DEF | MID | FWD |
|---|---:|---:|---:|---:|
| `mv_anchor_eur` non-null | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| **`mv_end_eur == mv_anchor_eur`** | **0.9940** | **0.9907** | **0.9925** | **0.9889** |
| `mv_end_eur` non-null | 0.9945 | 0.9914 | 0.9933 | 0.9907 |
| `mv_start_eur` non-null | 0.7541 | 0.6776 | 0.6903 | 0.6810 |
| `mv_start_eur_anchor` non-null | 0.7543 | 0.6775 | 0.6897 | 0.6796 |

`mv_anchor_date − season_end` (MID): min −273 · p05 −72 · **median −14** · p95 +37 · max +224 days.

**Proposal.** `mv_anchor_eur` is the canonical economic input (complete, and the baseline the target
is measured from). **`mv_end_eur` is demoted to supporting** — it is the same number on ~99% of rows
and would enter a candidate list twice, exactly like `tm_prior_paid_sale` did. **`mv_start_eur_anchor`
is the approved "season start" value for this objective**, because it is the start-of-window partner
of the anchor itself rather than of a nominal season.

**This satisfies the principle rather than departing from it**: both a start and an end value are
retained; the end value is simply named `mv_anchor_eur` here. Coverage of the start value is
**0.68–0.75**, so any within-window economic change is defined on roughly seven rows in ten — the
figure to plan against.

### 3.2 Destination performance — three distinct information classes

**MEASURED.** The prediction cutoff is `transfer_cutoff`, which sits a median of **+1 day** after the
source season end — but **not always**.

| position | setting | dev rows | source season **ends after** the cutoff | `cross_calendar` | `mv_pre_transfer` non-null | `mv_source_season_end` non-null |
|---|---|---:|---:|---:|---:|---:|
| GK | single | 1 150 | 67 (0.0583) | 0.0461 | 0.8643 | 0.7226 |
| GK | multi | 3 461 | 273 (0.0789) | 0.0679 | 0.9500 | 0.8362 |
| DEF | single | 5 807 | 333 (0.0573) | 0.0637 | 0.8462 | 0.7265 |
| DEF | multi | 21 763 | 1 794 (0.0824) | 0.0753 | 0.9457 | 0.8442 |
| MID | single | 4 546 | 271 (0.0596) | 0.0629 | 0.8583 | 0.7246 |
| MID | multi | 17 006 | 1 588 (0.0934) | 0.0788 | 0.9537 | 0.8496 |
| FWD | single | 4 507 | 305 (0.0677) | 0.0677 | 0.8498 | 0.7191 |
| FWD | multi | 15 842 | 1 558 (0.0983) | 0.0886 | 0.9509 | 0.8481 |

**On 5.7–9.8% of rows the source season ends after the prediction cutoff** — the within-season
transfers. On those rows `mv_end_eur` / `mv_source_season_end_eur` is a valuation resolved **after**
the cutoff. It is present on 70% of them, so this is a live leak, not a theoretical one.

**Proposal — the three classes, which is what the brief asks for:**

| class | fields | role |
|---|---|---|
| **pre-transfer player information** | the professional metrics `_s1..s5`, `age_s`, `minutes_s`, `matches_s`, `pos_primary_s`, `tier_s`, `height`, `foot`, the injury block, the transfer block | **candidate input** |
| **destination context known at prediction time** | `ctx_dst_tier`, `ctx_dst_tier_best`, `ctx_dst_club_level`, `ctx_dst_season_format`, `ctx_src_tier`, `ctx_tier_change`, `ctx_cross_calendar`, `ctx_same_club_family`, `ctx_within_season`, `ctx_is_return`, `ctx_age_at_transfer`, `ctx_mv_pre_transfer_eur` — **all non-null on 1.0000** | **candidate input** |
| | `ctx_dst_club`, `ctx_dst_competition`, `ctx_src_competition` | **reference key** (same treatment as `club` / `comp`) |
| **outcome-period information** | every `_d`-suffixed column (`minutes_d`, `matches_d`, `comp_d`, `tier_d`, `club_d`, `pos_primary_d`, `season_*_d`, …), `dst_minutes`, `dst_matches`, every `y_*` | **WITHHELD — never an input** |

**`mv_pre_transfer_eur` becomes the canonical economic input** (non-null 0.846–0.954, median lag 35
days *before* the cutoff). **`mv_end_eur` and `mv_source_season_end_eur` are demoted to supporting**,
because they are not temporally valid on the within-season subset. This is the strictly correct
reading of "retain season-end market value **wherever temporally valid**".

### 3.3 Destination performance — the transfer block needs a per-row guard

**MEASURED**, conservatively (the latest transfer cutoff of each calendar season against the
objective's cutoff):

| objective | occupied slots tested | slot transfer cutoff **after** the prediction cutoff |
|---|---:|---:|
| market_value | 608 035 | **10 (0.002%)** |
| destination_performance | 212 443 | **1 894 (0.80–1.01% per position)** |

For market value the transfer block is effectively clean. For destination, ~0.9% of occupied slots
would carry a transfer snapshot taken after the move — again the within-season cases.

**Proposal: a per-row guard, not a blanket exclusion.** Where a slot's own
`transfer_history_cutoff` exceeds that row's `transfer_cutoff`, the six transfer fields for that
slot are written **NULL** rather than dropped for everyone. The 99.1% of rows that are valid keep
the information. The same guard runs for market value and will null those 10 slots.

### 3.4 Exposure means different things — a documentation difference, not a field difference

Market value inherits the **450-minute** eligibility floor (`min(minutes) = 450` in every cell).
Destination performance does **not**: `min(minutes_s)` is **1–3 minutes**. `minutes` is valid on
1.0000 of rows everywhere with zero implausible combinations, so the field is retained identically —
but its distribution and meaning differ, and that must be recorded so a feature defined on it is not
assumed comparable across objectives.

### 3.5 `pos_primary` is constant on GK in every objective

Destination: `pos_primary_s` non-null 0.9982–0.9993, with **1 distinct value on GK** and 19–21
elsewhere. The classification treatment carries over unchanged — **candidate input on DEF/MID/FWD,
supporting context on GK**.

---

## Part 4 — Proposed exclusions, per objective

Nothing here is applied. `weight` and `birth_country` would remain **present in the infrastructure**
and merely outside the candidate set, exactly as the brief contemplates.

| field | classification | market value | destination | reason |
|---|---|---|---|---|
| `weight` | excluded (approved) | **propose exclude** | **propose exclude** | The contemporaneity finding is a property of the **source**, not of the population: the series tracks revision, not body mass. The broader population adds a second reason — valid on only **0.8172 / 0.8281**, and **0.5726 / 0.5554 at tier 8** |
| `birth_country` | excluded (approved) | **propose exclude** | **propose exclude** | Equals the first passport on **0.9996–1.0000**. Independently re-measured on both populations |
| `inj_games_missed` | excluded (approved) | **propose exclude** | **propose exclude** | Reads the resolved end of the injury. Population-independent — it is a defect in the field's definition |
| `tm_prior_paid_sale` | excluded (approved) | **propose exclude** | **propose exclude** | Redundant with `paid_transfer_count > 0` |
| `tm_identity_present` | excluded (approved) | **propose exclude** | **propose exclude** | Provenance only |
| `contract_expires`, `on_loan` | excluded (approved) | **propose exclude** | **propose exclude** | A 2026 export-time snapshot |
| `height` | **retained** (1.0000) | **propose RETAIN with a handling condition** | **propose RETAIN with a handling condition** | 0.8882 / 0.8963 overall is usable and the attribute is genuinely predictive. **Condition: the missingness is monotone in tier and must not be naively imputed**; `0` must be read as missing |
| `foot` | retained | **propose RETAIN with the same condition** | **propose RETAIN with the same condition** | 0.9165 / 0.9169 overall, 0.7592 / 0.7602 at tier 8 |
| `mv_end_eur` | retained | **propose DEMOTE to supporting** | **propose DEMOTE to supporting** | MV: identical to `mv_anchor_eur` on ~99%. DEST: not temporally valid on 5.7–9.8% of rows |
| all `_d` columns, `dst_minutes`, `dst_matches`, `y_*` | n/a | n/a | **propose WITHHELD** | The outcome period |

**I am not proposing any change to an approved classification decision.** The only re-measurement
that touched one — the `birth_country` redundancy — confirmed it at ≥0.9996 on both new populations.

---

## Part 5 — Proposed directory structure

One dedicated location inside Stage 1, by objective → position → setting, no duplicated datasets, a
single authoritative specification per objective and one entry point for both branches.

```
stage_01_data_construction/
├── data/                                   ← FROZEN. Unchanged. Still the raw assembly source
│   ├── classification_A/  classification_B/  market_value/  destination_performance/
│   └── _core/
│
└── enriched/                               ← NEW shared root; the ONLY thing either branch reads
    ├── README.md                           ← single entry point: paths, rules, how to load
    ├── INPUT_SPECIFICATION.json            ← candidate lists for ALL objectives and cells
    ├── FIELD_ROLE_REGISTRY.csv             ← every column of every cell, with its role
    ├── data/
    │   ├── classification_A/<POS>_<setting>.parquet      ← MOVED, not rebuilt (sha256 preserved)
    │   ├── classification_B/<POS>_<setting>.parquet      ← MOVED, not rebuilt
    │   ├── market_value/<POS>_<setting>.parquet          ← to build
    │   └── destination_performance/<POS>_<setting>.parquet ← to build
    ├── manifests/MANIFEST.json             ← rows, cols, sha256, and the frozen source sha256
    ├── validation/VALIDATION.txt           ← one suite covering all four families
    ├── logs/
    └── scripts/e01_build.py  e02_validate.py  e03_specification.py
```

**32 datasets, 4 objectives × 4 positions × 2 settings.** Identical naming to the frozen layer, so a
path translates by swapping `data/` for `enriched/data/`.

**On preserving the completed classification work.** `enriched_v1_career_classification/` is
**relocated** into `enriched/`, not rebuilt: the eight parquet files move unchanged and I would
verify each sha256 against `MANIFEST_v1.json` after the move. The build script is extended to cover
the two new objectives rather than replaced. No classification dataset is regenerated.

**On the version suffix.** I propose dropping `_v1` from the directory name and recording the
version inside `MANIFEST.json` instead. A version in the path forces every consumer to change when
it increments, which is the fragmentation the brief asks to avoid.

---

## Part 6 — Proposed schemas and candidate input lists

### 6.1 The role vocabulary, unchanged plus two

The approved seven roles carry over verbatim. Destination performance needs two more because it has
two information classes the other objectives do not:

| role | new? | meaning |
|---|:--:|---|
| `predictive_input` | | the only role that may be a direct model input |
| `structured_source` | | raw information that must be parsed first |
| `context_reference_key` | | readable during construction, no commitment to encoding |
| `supporting_context` · `supporting_availability` · `structural_metadata` · `withheld` · `join_provenance_only` · `excluded` | | as approved |
| **`destination_context`** | **new** | destination information **known at the prediction cutoff** — a candidate input, tagged so it is never confused with the outcome period |
| **`outcome_period`** | **new** | describes the destination season itself. Never an input, under any circumstances |

### 6.2 Market value — proposed candidate inputs

**Single** = metrics + 12: `age`, `height`, `foot`, `minutes`, `matches`, `pos_primary`, `tier`,
`mv_anchor_eur`, `mv_start_eur_anchor`, `inj_count`, `inj_days_out`, `inj_max_days`.
GK + 11 (no positional input).

**Per multi slot** = metrics + 16: the 9 slotted non-metric fields (`age`, `minutes`, `matches`,
`tier`, `mv_end_eur_s{k}`, `mv_start_eur_s{k}`, `inj_count`, `inj_days_out`, `inj_max_days`) +
`pos_primary` + the 6 transfer fields. GK + 15. Static once: `height`, `foot`.
*(Inside the multi slot block the per-season `mv_end_eur_s{k}` is retained — there it is a historical
season value, not a duplicate of the anchor.)*

| position | single | depth 2 | depth 3 | depth 5 |
|---|---:|---:|---:|---:|
| GK | 32 | 74 | 110 | 182 |
| DEF | 83 | 176 | 263 | 437 |
| MID | 83 | 176 | 263 | 437 |
| FWD | 80 | 170 | 254 | 422 |

**Identical to the approved classification counts**, which is the intended outcome: market value
carries two economic fields (`mv_anchor_eur`, `mv_start_eur_anchor`) where classification carried
two (`mv_end_eur`, `mv_start_eur`), and everything else matches field for field.

### 6.3 Destination performance — proposed candidate inputs

**Pre-transfer player block, single** = metrics + 12: `age_s`, `height`, `foot`, `minutes_s`,
`matches_s`, `pos_primary_s`, `tier_s`, `mv_pre_transfer_eur`, `mv_start_eur`, `inj_count`,
`inj_days_out`, `inj_max_days`. GK + 11.

**Destination context block** (both settings, 12): `ctx_dst_tier`, `ctx_dst_tier_best`,
`ctx_dst_club_level`, `ctx_dst_season_format`, `ctx_src_tier`, `ctx_tier_change`,
`ctx_cross_calendar`, `ctx_same_club_family`, `ctx_within_season`, `ctx_is_return`,
`ctx_age_at_transfer`, `ctx_mv_pre_transfer_lag_days`.

**Per multi slot** = metrics + 16, as market value.

| position | single | depth 2 | depth 3 | depth 5 |
|---|---:|---:|---:|---:|
| GK | 44 | 86 | 122 | 194 |
| DEF | 95 | 188 | 275 | 449 |
| MID | 95 | 188 | 275 | 449 |
| FWD | 92 | 182 | 266 | 434 |

= the classification shape **+ 12 destination-context inputs**. Every count in 6.2 and 6.3 would be
verified against the built files before I report completion, as was done for classification.

**`mv_start_eur` on the destination side — MEASURED and safe, with one small guard.** The source
season start is before the transfer cutoff on **1.0000** of rows in all four cells. Its resolution
window closes after the cutoff on only **0.26%** (12 of 4,546 MID rows), with a value present on 58%
of those. The same per-row guard as 3.3 covers it.

### 6.4 Enrichment required

| objective | columns to add | present today |
|---|---|---|
| classification A/B | — | **done** |
| market_value | `pos_primary`, `pos_list`, `inj_count`, `inj_days_out`, `inj_max_days` (both settings); 6 transfer fields (multi only) | **none of the six** |
| destination_performance | `pos_list`, `inj_count`, `inj_days_out`, `inj_max_days` (source side, both settings); 6 transfer fields (multi only) | `pos_primary_s` only |

**Feasibility — MEASURED and clear.** All **1,290** source files referenced by `s01`, covering all
**131** competitions and tiers 1–8, carry **all nine** enrichment columns, and all 1,290 have a
season-window row. The transfer cutoff is **59–62 days** after season start and is strictly before
season end on **1,290 of 1,290**.

> **A correction to my own earlier report.** I stated the cutoff lag was "exactly 62 days on all 88
> files". That was true of the eight-league subset. Across all 1,290 files it is **59–62 days**. The
> ordering guarantee — cutoff strictly before season end — holds everywhere, so no approved
> classification conclusion changes.

---

## Part 7 — Completeness check

**Does the proposed infrastructure contain everything the feature-engineering stage will need, so
neither methodology has to retrieve, reconstruct or enrich raw data later?** Against the approved
raw categories:

| category | classification | market value | destination |
|---|:--:|:--:|:--:|
| professional performance | ✓ built | ✓ present | ✓ present |
| demographic and physical | ✓ built | ✓ present | ✓ present |
| playing exposure | ✓ built | ✓ present | ✓ present (source side) |
| positional | ✓ built | **to add** | partly — `pos_list` **to add** |
| competitive and club context | ✓ built | ✓ present | ✓ present + `ctx_*` |
| market value | ✓ built | ✓ present (anchor) | ✓ present (`mv_pre_transfer`) |
| injuries | ✓ built | **to add** | **to add** |
| historical transfer (multi) | ✓ built | **to add** | **to add** |
| historical structure | ✓ built | ✓ present | ✓ present |

**One gap I want to flag rather than silently fill.** Any **peer-relative or percentile** feature
needs a reference population broader than the objective's own rows. `data/_core/s09_u8_rs_panel.parquet`
covers only the eight competitions, so it cannot serve market value or destination performance.
A 131-competition equivalent would have to be built. **I am not proposing to build it now** — the
decision to construct percentile features has not been taken, and building the reference before the
decision would prejudge it. I am flagging that if that decision is later taken, this is the one
piece of raw infrastructure still missing.

---

## Part 8 — What I propose to do on approval

1. Create `enriched/`, **relocate** the eight classification parquet files unchanged, and verify
   each sha256 against `MANIFEST_v1.json`.
2. Extend `e01_build.py` to the two new objectives, applying the same single-highest-minutes-spell
   resolution rule and the per-row transfer-cutoff guard of 3.3.
3. Emit one `FIELD_ROLE_REGISTRY.csv` and one `INPUT_SPECIFICATION.json` covering all 32 cells.
4. Extend `e02_validate.py` to all four families: integrity against the frozen layer, byte-identity
   of pre-existing columns, the candidate counts of 6.2–6.3, cutoff compliance per objective,
   structural-absence distinguishability, no row loss, and — for destination — that **no `_d`
   column, `dst_*` column or `y_*` column appears in any candidate list**.
5. Write one `enriched/README.md` as the single entry point, and reduce
   `stage_03_advanced/CAREER_CLASSIFICATION_INPUT_LAYER.md` to a pointer at it.

**Awaiting approval on:** the structure in Part 5, the role vocabulary in 6.1, the candidate lists
in 6.2–6.3, the exclusions in Part 4, the four objective-specific differences in Part 3, and the
decision to leave the broad-population percentile reference unbuilt for now.
