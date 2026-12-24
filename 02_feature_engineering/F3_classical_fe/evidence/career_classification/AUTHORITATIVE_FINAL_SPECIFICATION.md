# Career Classification — Authoritative Final Raw Input Specification

**THE AUTHORITATIVE DOCUMENT for the career-classification raw information base, Versions A and B,
four positional groups, two history settings. Every earlier document in this directory is
supporting material.**

Closed 2026-12-19 · enriched layer **v1 built and validated, 147 checks, 0 failed** · the frozen
Stage 1 datasets are unchanged.

**Final datasets:**
`research/academic_research/full_research/feature_engineering/stage_01_data_construction/enriched_v1_career_classification/data/<family>/<POS>_<setting>.parquet`

**Candidate input lists:** `…/enriched_v1_career_classification/INPUT_SPECIFICATION_v1.json`

| supporting document | what it holds | status |
|---|---|---|
| `PRELIMINARY_METHODOLOGY_INVESTIGATION.md` | how the preliminary study's classical FE actually worked | supporting |
| `RAW_INFORMATION_BASE_AND_PRINCIPLES.md` | the transfer investigation and the inherited principles | supporting, partly superseded |
| `RAW_INPUT_SPECIFICATION.md` | the settings as rules, the full field inventory, the row structures | supporting, revised here |
| `RAW_INPUT_QUALITY_REVIEW.md` | coverage, validity and reliability of every non-performance field | supporting; its verdicts are adopted here |
| **this document** | **the final approved specification** | **AUTHORITATIVE** |

---

## 1 — The preliminary methodology, as investigated

Reconstructed from the executed code and frozen artifacts of `research/academic_research/`, not
from the manuscript. What was **verified implementation**, as distinct from documented proposal:

| | |
|---|---|
| representation | 16 RAW CSVs; eligibility floor `MIN_QUAL = 450` minutes |
| raw metric pools | GK 12 · DEF 21 · MID 23 · FWD 21 (39 distinct names), 559 candidate feature slots |
| feature counts built | GK 21/29/30/30 · DEF 30/39/40/40 · MID 32/40/41/41 · FWD 30/38/39/39 by depth |
| selection | median impute (`keep_empty_features=True`) → ANOVA `F > 0.4` → iterative `abs(r) > 0.90` pruning, sorted on `(−abs(r), idx_a, idx_b)`, ties resolved by empty-concept table → higher F → lexicographic |
| modelling | median impute → [SMOTE] → [StandardScaler for non-tree] → LR / RF / XGB / MLP |

**Superseded or not carried forward.** The RAW-versus-NORMALIZED experiment (E19) returned
*mixed / partial evidence* — mean ΔAUC **−0.0020**, ΔAP **+0.0023**, and **0 of 8** four-way
algorithm sign agreements. Its implemented normalization was a robust z on *coarse position ×
calendar season* with the eight competitions **pooled** and "no league-specific parameters" — which
contradicts the design document's league × position × season axis. **The experiment is not
repeated and no general normalization of professional metrics enters as a separate
representation.**

## 2 — Construction principles inherited

Carried forward as the professional foundation. These are definitions, not fitted quantities.

| family | rule |
|---|---|
| **ACC** accumulated counts | sum across the aggregation scope |
| **PER90 / PAdj** | minutes-weighted mean |
| **AVG** averages | **volume-weighted by the matching denominator** — total-pass volume for a total-pass average, LONG-pass volume for a long-pass average (the §10.3 correction) |
| **PCT** percentages | reconstructed from their own numerator and denominator (`_num::` / `_den::`), never averaged |
| `clean_sheet_rate` | `Clean sheets / Matches played` |
| `minutes_share` | clipped to (0, 1.05) |
| multi-season form | Form A: `last − mean(earlier)` |

**Retained in full:** the RAW representation as the foundation; the single/multi separation;
per-cell independence of selection; availability treated separately from genuine missingness, with
nothing imputed at the raw stage.

## 3 — The final approved raw information base

### 3.1 Professional performance — unchanged, exactly as approved

**GK 21 · DEF 71 · MID 71 · FWD 68.** Every name verbatim in
`specification/APPROVED_METRIC_SETS.md`; DEF and MID are identical in membership. Verified
preserved in all 16 enriched cells.

### 3.2 Non-professional raw candidate inputs

| block | fields | single | multi |
|---|---|:--:|:--:|
| 2 demographic and physical | `age` | slotted | `_s1..s5` |
| | `height`, `foot` | ✓ | **static, once** |
| 3 playing exposure | `minutes`, `matches` | ✓ | `_s1..s5` |
| 4 positional | `pos_primary` — **DEF, MID, FWD only** | ✓ | `_s1..s5` |
| 5 competitive context | `tier` | ✓ | `_s1..s5` |
| 6 market value | `mv_start_eur`, `mv_end_eur` | ✓ | `_s1..s5` |
| 7 injuries | `inj_count`, `inj_days_out`, `inj_max_days` | ✓ | `_s1..s5` |
| 8 historical transfer | `tm_prior_move_count`, `tm_prior_paid_transfer_count`, `tm_prior_max_fee_eur`, `tm_prior_max_fee_date`, `tm_prior_last_paid_fee_eur`, `tm_prior_last_paid_date` | **excluded** | `_s1..s5` |

### 3.3 Retained separately — never a direct model input

| class | fields |
|---|---|
| structured sources (parse before use) | `passport_country`, `pos_list` |
| contextual reference keys | `pos`, `comp`, `club` |
| supporting context | `tier_best`, `n_comps`, and `pos_primary` **on GK** (constant there) |
| supporting availability | `avail_<metric>` × 21/71/71/68 per slot |
| structural metadata | `slot_rs{k}`, `rs_s{k}`, `obs_s{k}`, `slot_s{k}`, `n_rows{_sk}`, `g1..g4`, `depth`, `depth_name`, `depth_i`, `n_obs_seasons`, `span_years`, `n_gap_years` |
| join / provenance only | `wy`, `tm_id` |
| withheld | `pid`, `obs_id`, `player_name`, `setting`, `cutoff_season`, `final_class`, `split`, `pos_dominant_share`, `pos_career` (+ B's label provenance) |

### 3.4 Excluded, with the measured reason

| field | reason |
|---|---|
| `inj_games_missed` | computed from the **resolved end** of the injury: both `games_missed` (a whole-spell total) and `full_injury_days` are fixed only when it ends. **1,898 of 43,348** overlapping records (4.38%) end after their season end, affecting **1,825 of 22,059** non-zero player-seasons (**8.27%**) |
| `birth_country` | **equals the first element of `passport_country` on 1.0000 of rows** in all eight cells. Exact, not approximate |
| `weight` | **not a per-season measurement.** It varies across seasons for 3.73% of multi-season players while `height` — which cannot change — varies for **4.06%**, with the same age pattern. The series tracks source revision |
| `tm_prior_paid_sale` | **identical to `paid_transfer_count > 0` in every cell**; the count is strictly more informative |
| `tm_identity_present` | join, validation and provenance only. **0.9976–1.0000** on the development cells, so near-constant regardless |
| `contract_expires`, `on_loan` | a **2026 export-time snapshot**, not a historical value: `Premier League 15-16` shows contract-expiry years 2024/2025/2026/2027/2028, and `On loan` counts rise monotonically with season |

## 4 — Exact input counts, verified against the implementation

**Approved and confirmed — all 16 match.** Single = the one observed season. Depth *D* = 2 static +
*D* × per-slot.

| position | single | depth 2 | depth 3 | depth 5 |
|---|---:|---:|---:|---:|
| GK | **32** | **74** | **110** | **182** |
| DEF | **83** | **176** | **263** | **437** |
| MID | **83** | **176** | **263** | **437** |
| FWD | **80** | **170** | **254** | **422** |

Single = metrics + 12 (`age`, `height`, `foot`, `minutes`, `matches`, `pos_primary`, `tier`,
`mv_start_eur`, `mv_end_eur`, `inj_count`, `inj_days_out`, `inj_max_days`); GK + 11, having no
positional input. Per multi slot = metrics + 16 (the 9 slotted non-metric fields + `pos_primary` +
the 6 transfer fields); GK + 15.

Row structures: **`specification/FINAL_ROW_STRUCTURES.md`** — real anonymised development rows at
depths 1, 2, 3 and 5, every non-metric field shown with its role. Field inventory:
**`specification/FINAL_FIELDS_*.csv`** and `enriched_v1_career_classification/FIELD_ROLE_REGISTRY_v1.csv`.

## 5 — Coverage and reliability, as measured

On the development split. Full output: `evidence/QUALITY_COVERAGE_REVIEW.txt`.

**Complete and clean — valid on every row at every occupied slot:** `age`, `minutes`, `matches`,
`tier`, `foot`, and the positional fields. Zero implausible records across every screen:
`minutes > 120 × matches` 0 · `matches == 0` with `minutes > 0` 0 · height/weight/BMI/age out of
range 0 · `mv == 0` 0.

**The real constraints to carry into EDA:**

| finding | measurement |
|---|---|
| **Market value is the only materially incomplete block**, and it is worst exactly where work begins | single `mv_start` **0.8951–0.9727**, `mv_end` 0.9246–0.9716; multi slot 1 0.9937–1.0000, slot 5 0.9057–0.9592. **Both endpoints present on only 0.8492–0.8625** of DEF/MID/FWD single rows |
| An injury zero means "nothing documented", not "no injury" | 50.4% of in-scope player-seasons are all-zero; of those only **1.55%** belong to a player with no Transfermarkt identity |
| A `tm_prior_*` zero likewise | documented movement on **0.9920–1.0000** of occupied slots; the no-identity case is ≤0.24% |
| "Movement with no documented positive fee" is **one** bucket | 38.29% of spells. The source cannot split free transfer, undisclosed fee, loan, loan return, youth move or unrecorded fee |
| `height` / `weight` use `0` as the missing placeholder, with zero nulls | 2.22% / 3.13% of spells; on the development cells height never, weight 0.18–0.95% |
| High-cardinality fields cannot be direct inputs | `club` 92–215 distinct per cell (A/GK: 92 clubs, 110 rows) · `pos_list` 3,255 distinct overall, 155–399 per cell · `passport_country` 44–261 raw strings per cell |
| Most availability indicators are constant | **60–64 of the 68–71** per cell; on both GK cells **20 of 21**, with none varying by ≥1%. Those that do vary are the conditional-denominator ratios (`Penalty conversion, %` valid on 27.6%) |
| GK carries no positional and no context variance | `pos_primary`, `pos_list`, `tier_best` and `n_comps` are each **constant** on both GK cells |

## 6 — Enrichment and metadata corrections, completed

### 6.1 The additive layer

**+5 columns per single cell, +55 per multi cell.** `pos_primary`, `pos_list`, `inj_count`,
`inj_days_out`, `inj_max_days` in both settings; the six transfer fields per slot in multi only.
NULL on a structurally absent slot; a documented `0` on an occupied one.

**Resolution rule:** every enrichment field for a player-season comes from the **single in-scope
spell with the most minutes** — Stage 1's own `s09` rule, and consistent with the approved transfer
rule (latest `transfer_history_cutoff`, tie-broken by minutes; **0 of the 1,274 multi-spell
player-seasons carry differing cutoffs**, so the two coincide). One spell, one coherent snapshot:
**each fee stays beside its own date; no field is maximised across spells** — which matters,
because `last_paid_fee < max_fee` on **15.90%** of paid spells.

### 6.2 Metadata corrections applied

| # | correction | effect |
|---|---|---|
| 1 | `minutes` / `matches` → `predictive_input` in **both** settings | the Opportunity family becomes buildable in the single-season setting. In classification every slot is a qualifying season at or before the cutoff, so only **historical** exposure is exposed |
| 2 | `comp` / `club` → `context_reference_key` | readable during construction, **no commitment to encoding** |
| 3 | `pos_primary` → `predictive_input` (DEF/MID/FWD), `supporting_context` (GK) | sub-role enters as a candidate where it varies |

Applied in `FIELD_ROLE_REGISTRY_v1.csv`, **scoped to these 16 cells only**. The destination
family's exposure correction needs a destination-side rule and is a separate decision;
`STAGE_01_COLUMN_REGISTRY.csv` and `STAGE_01_INPUT_SPECIFICATION.json` remain authoritative
elsewhere.

## 7 — Validation

**147 checks, 0 failed** — `enriched_v1_career_classification/validation/VALIDATION_v1.txt`.

| group | what was proved |
|---|---|
| **V1** integrity | all 16 cells: rows, `pid`, `final_class` and `split` preserved; **every pre-existing column byte-identical** to the frozen source, value by value |
| **V2** schema | every approved candidate column present; the metric set preserved exactly; **no `tm_prior_*` column exists in any single-season file**; exactly 30 transfer columns per multi file; no excluded field in any candidate list |
| **V3** counts | all 16 approved counts reproduced from the built files |
| **V4** cutoff | **0** transfer dates after their slot's cutoff; **0** injury-bound violations |
| **V5** structural absence | absent slot → NULL on every added field; occupied slot → always a value. **0 violations either way** |
| **V6** no loss | **18,116** observations, equal to the frozen total; slot-1 positional information resolved on every row |
| **V7** temporal validity | `height` equals the **slot-1 (cutoff season)** panel value on **12,261 of 12,261** multi rows. The test discriminates: slot-1 and slot-5 height differ on 36 depth-5 rows and the dataset carries slot 1 on all of them |

**On §4's physical-attribute question: no temporal-validity issue remains.** Stage 1 takes the
static attributes from `slots[0]` — slot 1, the cutoff season — read from that season's own export
(`s09` line 107: the highest-minutes spell of that research season). No later career observation is
used, and the verification above distinguishes the two possibilities rather than assuming.

## 8 — Remaining limitations for EDA

1. **Market value is the binding incompleteness**, and it is worst in the single-season setting
   where work begins. Any within-season economic feature is defined on ~85% of DEF/MID/FWD rows.
2. **Five of sixteen cells fall below the 500-observation screening minimum**: A single GK **110**,
   A single FWD 398, A multi GK 330, B single GK 211, B multi GK 319. A single GK has **7
   development Superstars**. Recorded, not worked around — it belongs to the coordinated
   selection-methodology investigation with the hybrid branch, together with pool size and
   thresholds.
3. **GK is structurally thin**: 110–330 development rows, no positional variance, no context
   variance, and 20 of 21 availability flags constant.
4. **Peer-standing cells are too small inside the classification datasets** — GK falls below 30 in
   5 of 6 Version A seasons (73/19/16/15/7/5) and 6 of 8 Version B seasons. Any percentile or
   league-relative measure must use the broader population;
   `data/_core/s09_u8_rs_panel.parquet` (23,706 rows, 1,546–2,551 per season, 2015–2025) is the
   natural reference.
5. **The transfer representation lags, it never leads.** The cutoff is `season_start + 62 days` on
   all 88 files, so a transfer completed *during* a season first appears in the next season's
   record. For slot `s1` the player's latest move may be invisible. A property of the source,
   recorded rather than patched.
6. **`Back passes received as GK per 90` is 93.0% exact zero** — a vendor fault with a provider
   query recorded as a prerequisite. Retained as approved.
7. **`Penalty conversion, %` is valid on 27.9% of forward-seasons.** It enters with its
   availability indicator and with `Penalties taken` as an input in its own right.
8. **`weight` is retained in the data but excluded from the candidate set.** If it is ever
   reconsidered, it may be used only as one static attribute — never as within-career change.
9. **`passport_country` and `pos_list` cannot be used as stored.** Both are string-encoded
   structures; parsing them is a construction decision for the next stage.
10. **No encoding, normalization, percentile or contextual-adjustment decision has been taken** for
    any retained field, by instruction.

## 9 — Status

**The final raw datasets are ready.** 16 cells, 18,116 observations, 14,743 development and 3,373
test, targets and splits preserved, enrichment applied and validated, field roles published, and
the same layer available to `stage_03_advanced/` under identical rules via
`enriched_v1_career_classification/README.md`.

No EDA, feature construction, feature selection, imputation, normalization or model training has
been performed. Next: classical feature engineering on the **single-season** setting, Versions A
and B — EDA first, then the common construction principles for current-season professional,
economic, demographic and contextual features, with the historical extension following.
