# Career Classification — Final Raw Input Quality and Coverage Review

**Every non-performance raw field in `RAW_INPUT_SPECIFICATION.md`, measured on the development
split. The approved professional metric sets are unchanged. The single-season no-history rule
stands.**

**Status: review and recommendation only. No field exclusion was implemented, no frozen dataset was
modified, no target-association EDA, feature construction, imputation, normalization or statistical
selection was performed.**

Evidence: `evidence/QUALITY_COVERAGE_REVIEW.txt` (full output) · `evidence/quality_coverage_detail.csv`
(per cell, per slot) · `evidence/p08_quality_stage1_fields.py`,
`p09_quality_enrichment_and_injury_audit.py`, `p10_quality_reconsidered_fields.py`.

---

## Part 0 — What the review changed

Six findings change the specification. Four remove or demote a field; two are hygiene conditions on
fields that stay.

| # | finding | consequence |
|---|---|---|
| 1 | **`inj_games_missed` reads the resolved end of the injury.** Both its numerator and its denominator are whole-spell properties. On **8.27%** of player-seasons where it is non-zero, a contributing injury had not ended at the season end | **EXCLUDE.** The other three injury fields are clipped to the season and are safe |
| 2 | **`birth_country` is the first element of `passport_country` on 1.0000 of rows**, in every cell | **EXCLUDE `birth_country`** as redundant; keep the first-nationality information, which `passport_country` already carries |
| 3 | **`weight` is not a per-season measurement.** It varies across seasons at the same rate as `height` (3.7% vs 4.1% of multi-season players) and with the same age pattern — and adult height cannot change | **KEEP, demoted to a static attribute** with the reliability caveat recorded; do not read it as within-career change |
| 4 | **`pos_list` has 3,255 distinct values** and `pos_primary` is its first element on 1.0000 of rows. On the GK cells it is **constant** | **KEEP as a structured source**, not as a raw categorical input. `pos_primary` is the raw input |
| 5 | **`height` and `weight` use `0` as the missing placeholder, with zero nulls** (2.22% / 3.13% of spells) | Valid coverage, not non-null coverage, is the number. The placeholder must be read as missing |
| 6 | **`tier_best` and `n_comps` are constant on the GK cells** and move on under 1.5% of rows elsewhere | **DEMOTE to structural metadata** |

Plus the two instructed changes, both confirmed by measurement: **`tm_identity_present` is not a
predictive feature** (it is 0.9976–1.0000 on the development cells, so there is nothing in it
anyway), and **the availability indicators are not automatically feature candidates** — **60 to 64
of the 68–71 flags are constant on their own cell**, and on both GK cells **20 of 21 are constant
and none varies by as much as 1%**.

---

## Part 1 — The deliverable table

Coverage and valid coverage are the **development split**, pooled across cells; where a cell
differs materially the range is given. "Valid" excludes the placeholder zero, the unparseable value
and the structurally absent slot.

### 1.1 Demographic and physical

| Field | Coverage | Valid coverage | Reliability concerns | Recommendation | Justification |
|---|---|---|---|---|---|
| `age` | 1.0000 | 1.0000 | integer years, 16–19 distinct values per cell; range 16–36, no implausible value | **RETAIN — input** | Complete, contemporaneous by construction (computed at the season reference date), and professionally central |
| `height` | 1.0000 non-null | **0.9778** at spell level (`==0` on 2.22%); **1.0000** on every development cell | `0` is the missing placeholder, not a height. Varies across seasons for 4.06% of multi-season players although adult height cannot change — those are source revisions, max spread 15 cm | **RETAIN — input, static** | A stable physical property; one value per player is the right representation. The development cells happen to carry no placeholder at all |
| `weight` | 1.0000 non-null | **0.9687** at spell level (`==0` on 3.13%); **0.9905–0.9982** per development cell | Same placeholder. **Not a per-season measurement**: it varies for 3.73% of multi-season players — *less often than height* — and with the same age pattern (7.2% of players seen at ≤19, 3.1% of those always ≥20). The series tracks source revision, not body mass | **RETAIN — input, static, caveat recorded** | Range 53–103 kg, BMI 17–30 on every row, no implausible value. Professionally relevant as a build descriptor. But it must be used as *one static attribute*, never as within-career change |
| `foot` | 1.0000 | 1.0000 | three levels, but `both` is **2–10 rows per cell** (0.2–1.4%) and **absent entirely on GK** | **RETAIN — input** | Complete, genuinely static, professionally meaningful. The `both` level is too thin to stand alone and should be grouped at construction time |
| `birth_country` | 1.0000 | 1.0000 | **Identical to the first element of `passport_country` on 1.0000 of rows in all 8 cells.** 29–80 distinct values per cell. Stored with Python quote characters | **EXCLUDE — redundant** | It is not approximately redundant, it is exactly recoverable. Keeping both doubles a high-cardinality categorical for no information |
| `passport_country` | 1.0000 | **0.5452–0.7545** parse to a single nationality; the rest are multi-passport lists | Stored as the **string of a Python list**, e.g. `"['Angola', 'Portugal']"`. 44–261 distinct raw strings per cell (A/GK: 44 over 110 rows); 36–107 distinct nationalities once parsed | **RETAIN — structured source, not a raw categorical** | It carries the only nationality information, including dual nationality. In its stored form it is unusable as a category; it must be parsed before any use, and parsing is a construction step for the next stage |

### 1.2 Playing exposure

| Field | Coverage | Valid coverage | Reliability concerns | Recommendation | Justification |
|---|---|---|---|---|---|
| `minutes` | 1.0000 | **1.0000** (`>0` on every row and every occupied slot, both settings, both versions) | None found. `minutes > 120 × matches`: **0**. Range 450–4,728, median 1,896 | **RETAIN — input** | Complete at every slot. The 450-minute floor is the eligibility screen, which is why the minimum is exactly 450 |
| `matches` | 1.0000 | **1.0000** | None found. `matches == 0` with `minutes > 0`: **0**. Range 5–49 | **RETAIN — input** | Same |

### 1.3 Positional

| Field | Coverage | Valid coverage | Reliability concerns | Recommendation | Justification |
|---|---|---|---|---|---|
| `pos` | 1.0000 | — | **Constant within every cell** by construction | **RETAIN — key only** | Already the cell definition |
| `pos_primary` | 1.0000 | 1.0000 | 27 codes overall; **1 on GK** (constant), 11 on DEF, 10 on MID, 5 on FWD | **RETAIN — input on DEF/MID/FWD; no information on GK** | Genuine sub-role information at usable cardinality. On GK it should be dropped rather than carried as a constant |
| `pos_list` | 1.0000 | 1.0000 | **3,255 distinct values** over 46,264 player-seasons; 155–399 per cell. `pos_primary` is its first element on **1.0000** of rows. `pos_list == pos_primary` on 36.2% (adds nothing there). **Constant on GK** | **RETAIN — structured source, not a raw categorical** | 63.8% of player-seasons list more than one position, so there is real versatility information — but only after parsing into derived quantities. As a 3,255-level category it cannot enter any model |

### 1.4 Competitive and club context

| Field | Coverage | Valid coverage | Reliability concerns | Recommendation | Justification |
|---|---|---|---|---|---|
| `tier` | 1.0000 | 1.0000 | 2 levels in every cell | **RETAIN — input** | Complete and the approved representation of competitive context |
| `tier_best` | 1.0000 | 1.0000 | **`== tier` on 1.0000 of GK rows** and 0.9950–0.9983 elsewhere; in multi it differs on **0.37% / 0.34%** of occupied slots | **DEMOTE — structural metadata** | It describes the rare two-competition player-season, not the player. Near-zero variance |
| `n_comps` | 1.0000 | 1.0000 | **`== 1` on 1.0000 of GK rows**, 0.9855–0.9957 elsewhere | **DEMOTE — structural metadata** | Same |
| `comp` | 1.0000 | 1.0000 | 8 levels, as approved | **RETAIN — contextual reference key** | Per the standing decision: readable during construction, no commitment to encoding |
| `club` | 1.0000 | 1.0000 | **92–215 distinct clubs per cell**, against as few as 110 development rows (A/GK: 92 clubs, 110 rows) | **RETAIN — contextual reference key** | Cannot be a direct categorical input at any cell size here. Useful for deriving club-level context |

### 1.5 Market value

| Field | Coverage | Valid coverage | Reliability concerns | Recommendation | Justification |
|---|---|---|---|---|---|
| `mv_start_eur` | **single 0.8951–0.9727; multi s1 0.9937–1.0000, s5 0.9057–0.9592** | same (no zeros: `mv == 0` is **0** everywhere) | Null means "no valuation resolved in that window", never "worth zero". **Coverage is systematically lower in the single-season setting** (0.906–0.915 pooled) than at multi slot 1 (0.985–0.988), because the single-season observation is an earlier, younger season | **RETAIN — input** | The only economic signal available. Missingness is informative and genuine, not a defect |
| `mv_end_eur` | **single 0.9246–0.9716; multi 0.8866–1.0000 by slot** | same | Same. Slightly better covered than `mv_start` in the single setting, slightly worse at multi slot 1 | **RETAIN — input; the approved primary representation** | As approved |
| both present | **0.8492–0.9364** per single cell | — | A within-season change can be formed on only ~85% of DEF/MID/FWD rows and ~92–94% of GK rows | **RETAIN — note the joint rate** | Recorded so the next stage plans the change feature against the joint coverage, not the marginal |

### 1.6 Injuries and availability

| Field | Coverage | Valid coverage | Reliability concerns | Recommendation | Justification |
|---|---|---|---|---|---|
| `inj_count` | 1.0000, no nulls | **0.4273–0.4799** of rows carry ≥1 documented injury; the other ~52–63% are a documented zero | A zero means "nothing documented for this player-season", not "no injury". Only **1.55%** of all-zero rows belong to a player with no Transfermarkt identity, so the great majority of zeros are genuine zeros for an identified player. **Membership is decided by the injury start date — cutoff-safe** | **RETAIN — input** | Complete, bounded, contemporaneous |
| `inj_days_out` | 1.0000 | same | Union of intervals **clipped to days inside the season**; `> season length`: **0**. Cutoff-safe: an unresolved injury contributes only its observed days | **RETAIN — input** | The soundest of the four |
| `inj_max_days` | 1.0000 | same | Largest single-record **clipped** overlap; `> inj_days_out`: **0** | **RETAIN — input** | Same reasoning |
| `inj_games_missed` | 1.0000 | same | **FAILS the cutoff test — see Part 2** | **EXCLUDE** | Its value depends on when the injury eventually ended and how many fixtures it eventually cost, neither of which is known at the prediction cutoff |
| `avail_<metric>` × 21/71/71/68 | 1.0000 | — | **60–64 of them are constant on their own development cell.** On A/GK and B/GK, **20 of 21 are constant and none varies by ≥1%** | **RETAIN — supporting information, not automatic feature candidates** | Exactly as instructed. They are needed for interpretation and missingness handling; only the handful that genuinely vary could ever be candidates, and that is a selection question |

### 1.7 Historical transfer (multi-season only)

| Field | Coverage | Valid coverage | Reliability concerns | Recommendation | Justification |
|---|---|---|---|---|---|
| `tm_prior_move_count` | **join 1.0000** at every occupied slot | **documented (`>0`) 0.9920–1.0000** per cell and slot | A zero conflates "no movement documented" with "no history available". At the development cells the second case is ≤0.24% | **RETAIN — input** | Near-complete and genuinely cumulative; rises correctly across slots |
| `tm_prior_paid_transfer_count` | 1.0000 | **`>0` on 0.5094–0.8028**, declining monotonically s1→s5 | Correct behaviour for a cumulative-to-date count | **RETAIN — input** | The monotone decline across slots is the expected signature |
| `tm_prior_paid_sale` | 1.0000 | identical to `paid_count > 0` **in every cell** | **Exactly redundant** with `paid_count > 0` | **DEMOTE — redundant flag** | Keep one of the three equivalent expressions; the count is strictly more informative |
| `tm_prior_last_paid_fee_eur` | 1.0000 | **`>0` on 0.5094–0.8028 — identical to the paid indicator in every cell** | Zero means "no documented positive fee", which is the single bucket named in the specification | **RETAIN — input** | The most recent fee, correctly paired with its own date |
| `tm_prior_last_paid_date` | 1.0000 | same | Paired with the fee above by the consolidation rule | **RETAIN — input** | — |
| `tm_prior_max_fee_eur` | 1.0000 | same | Differs from the last fee on **15.90%** of paid spells, which is why the two must not be merged | **RETAIN — input** | — |
| `tm_prior_max_fee_date` | 1.0000 | same | Paired with the max fee | **RETAIN — input** | — |
| `tm_identity_present` | 1.0000 | **0.9976–1.0000 on the development cells** | Near-constant | **EXCLUDE as a feature — join, validation and provenance only** | As instructed, and the measurement agrees: with ≤0.24% variation there is nothing in it. The two kinds of zero remain documented in prose rather than encoded |

---

## Part 2 — `inj_games_missed`: the source calculation, confirmed unsafe

This is the Part 4 verification, and it fails.

**The documented rule** (`SOURCES_MERGE_PLAN.md` §4.4):

```
prorated_games   = games_missed × overlap_days / full_injury_days
full_injury_days = (until - from) + 1
inj_games_missed = round( Σ over groups of max(prorated_games within group) )
```

**Why it is unsafe.** `games_missed` is a **whole-injury total** — the source's own documentation says
so — and `full_injury_days` is computed from `until`, the date the injury *eventually* ended. For an
injury still unresolved at the season end, both quantities are determined after the prediction
cutoff. The pro-rating rescales a post-cutoff total into the season; it does not remove the
post-cutoff information. The clipped `overlap_days` is observable; the other two terms are not.

**MEASURED, on the 202,596 dated injury records:**

| | |
|---|---|
| records overlapping an in-scope league-season | 43,348 |
| of those, the injury **ends after that season end** | **1,898 (4.38%)** |
| among them — median full injury length | 156 days |
| — median days of it inside the season | 75 days |
| — median source `games_missed` for the whole spell | 15 games |
| player-seasons with `inj_games_missed > 0` | 22,059 |
| of those, **≥1 contributing record ends after the season end** | **1,825 (8.27%)** |
| share of all in-scope player-seasons so affected | 3.94% |
| classification_A single development: contaminated rows | 56 of 736 non-zero (7.61%) |
| classification_B single development: contaminated rows | 95 of 1,326 non-zero (7.16%) |

So on roughly one in thirteen of the rows where the field is non-zero, its value was computed from
a 156-day injury of which only 75 days had happened, using a 15-game total that was not yet known.

**The other three fields pass, and for a reason that is structural rather than incidental:**

| field | why it is safe |
|---|---|
| `inj_count` | counts records **overlapping** the season. A record overlaps as soon as it has begun, so membership is decided by `from` alone |
| `inj_days_out` | the union of intervals **clipped to days inside the season** — an unresolved injury contributes only its observed days |
| `inj_max_days` | the largest single-record **clipped** overlap, never the full original duration |

All three are bounded by the season length by construction, which is what the earlier Part 6.5 check
measured. **That check was necessary but not sufficient**: a bounded value can still be computed from
unbounded information, which is exactly what `inj_games_missed` does. The bound held for it too, and
it is still unsafe.

**Recommendation: exclude `inj_games_missed`.** The information loss is small — `inj_days_out` and
`inj_max_days` describe the same absence in observable units. A cutoff-safe replacement (fixtures
the player's own club played while he was recorded unavailable) is constructible from the fixture
record, but constructing it is feature engineering and is not proposed here.

---

## Part 3 — The three fields flagged for reconsideration

### 3.1 `birth_country` — exclude

**MEASURED: `birth_country` equals the first element of the parsed `passport_country` list on
1.0000 of development rows, in all eight cells.** The source orders the passport list with the
country of birth first. The redundancy is exact, not approximate.

| cell | n | birth distinct | passport raw distinct | passport parsed distinct | `birth == first passport` |
|---|---:|---:|---:|---:|---:|
| A/GK | 110 | 29 | 44 | 36 | **1.0000** |
| A/DEF | 653 | 56 | 173 | 89 | **1.0000** |
| A/MID | 553 | 64 | 170 | 88 | **1.0000** |
| A/FWD | 398 | 60 | 145 | 80 | **1.0000** |
| B/GK | 211 | 40 | 71 | 49 | **1.0000** |
| B/DEF | 1,154 | 72 | 261 | 107 | **1.0000** |
| B/MID | 938 | 80 | 248 | 103 | **1.0000** |
| B/FWD | 733 | 77 | 231 | 106 | **1.0000** |

Carrying both would duplicate a categorical with up to 80 levels against 110 development rows.
**Exclude `birth_country`; retain the nationality information through `passport_country`,** whose
first element is the same value.

### 3.2 `weight` — retain, demoted and caveated

The question was whether the values describe the player at the time or reflect a later export
snapshot. **Measured answer: neither cleanly — it is one value per player, revised occasionally.**

Excluding the placeholder zeros, among 6,385 players observed in three or more distinct seasons:

| | constant across all his seasons | varies | spread when it varies (median / p95 / max) |
|---|---:|---:|---:|
| `Height` | **0.9594** | 0.0406 | 2 / 8 / **15 cm** |
| `Weight` | **0.9627** | 0.0373 | 4 / 12 / 23 kg |

**The decisive comparison: `height` varies *more often* than `weight` (4.06% vs 3.73%), and adult
height cannot change at all.** Whatever process produces height variation — source revision, a
corrected record, a re-scrape — produces weight variation at the same rate. The age pattern
matches too: height varies for 7.38% of players seen at age ≤19 and 3.46% of those always ≥20;
weight, 7.17% and 3.11%. A genuine annual weight measurement would move for nearly every player.

Real weight is professionally relevant, the values are plausible (53–103 kg, BMI 17–30 on every
row, zero implausible records), and coverage on the development cells is 99.05–99.82%. So:

- **Retain `weight` as a static attribute**, alongside `height` and `foot`.
- **Do not read its cross-season variation as change.** No weight trend, weight trajectory or
  weight-change feature may be built from it, in either setting.
- **Treat `0` as missing**, not as a weight.

### 3.3 `pos_list` — retain as a structured source, not as a raw input

**MEASURED, on 46,264 in-scope player-seasons:**

| | |
|---|---|
| distinct `pos_list` values | **3,255** |
| distinct `pos_primary` values | 27 |
| `pos_primary` == first element of `pos_list` | **1.0000** |
| positions listed: exactly 1 / exactly 2 / 3 or more | 0.3610 / 0.2794 / 0.3586 |
| `pos_list` identical to `pos_primary` (adds nothing) | 0.3619 |
| distinct values on the development cells | GK **1** · DEF 155–241 · MID **289–399** · FWD 137–190 |

Two things are true at once. There **is** real information here: 63.9% of player-seasons list more
than one position, which is genuine versatility, and `pos_primary` cannot express it. And the field
**cannot be a raw categorical input**: 399 levels against 938 development rows in B/MID, and a
single constant level on both GK cells.

**Recommendation: retain `pos_list` in the specification as a structured source** — available for
feature construction, counted among the raw information, but not itself a candidate column — and
let `pos_primary` be the raw positional input on DEF, MID and FWD. On GK both are constant and
neither should be carried as an input.

### 3.4 The remaining fields examined with the same care

**`height`** — retain. The 4.06% cross-season variation is pure source noise, but height is a
genuinely static property, so one value per player is the correct representation and the noise does
not propagate into a spurious trend. Range 163–203 cm, zero implausible records. Treat `0` as
missing (2.22% of spells; **0 on every development cell**).

**`foot`** — retain. Complete, static, professionally meaningful. The concern is that `both` holds
**2 to 10 rows per cell** (0.2–1.4%) and does not occur at all on GK, so it should be grouped at
construction time rather than entering as its own level.

**`age`** — retain without reservation. Complete, integer years, 16–19 distinct values per cell,
range 16–36, no implausible value, and contemporaneous by construction.

**`minutes` / `matches`** — retain without reservation. **Valid on every row at every occupied
slot** in both settings and both versions, with zero implausible combinations.

**`tier`** — retain. **`tier_best` and `n_comps`** — demote. Both exist to describe a player-season
spanning two in-scope competitions, which is 0.4–1.5% of rows and **0% of GK rows**. They describe
how the row was assembled, not the player.

**`comp` and `club`** — retain as contextual reference keys, per the standing decision. `club` has
92–215 distinct values per cell, which settles that it can never be a direct categorical input at
these cell sizes; its value is as a key for deriving club-level context later.

**`mv_start_eur` / `mv_end_eur`** — retain. The one finding worth carrying forward is that
**market-value coverage is systematically worse in the single-season setting** (0.8951–0.9727) than
at multi slot 1 (0.9937–1.0000), because a first qualifying season is an earlier and younger season
than the most recent season of a five-year window. Since the single-season setting is where
engineering begins, this is the binding constraint on economic features: the within-season change
needs both endpoints, and both are present on only **0.8492–0.8625** of DEF/MID/FWD rows.

---

## Part 4 — The exact final raw input set

Changes from `RAW_INPUT_SPECIFICATION.md` are marked. Professional metric sets unchanged.

### 4.1 Single-season — raw candidate inputs

| block | fields | per cell |
|---|---|---|
| 1 professional performance | the approved set, verbatim | GK 21 · DEF 71 · MID 71 · FWD 68 |
| 2 demographic and physical | `age`, `height`, `weight`, `foot` — **`birth_country` removed**, **`passport_country` reclassified to structured source** | **4** (was 6) |
| 3 playing exposure | `minutes`, `matches` | 2 |
| 4 positional | `pos_primary` — **DEF/MID/FWD only; constant on GK**. **`pos_list` reclassified to structured source** | **1** (0 on GK; was 2) |
| 5 competitive context | `tier` — **`tier_best` and `n_comps` demoted to structural** | **1** (was 3) |
| 6 market value | `mv_start_eur`, `mv_end_eur` | 2 |
| 7 injuries | `inj_count`, `inj_days_out`, `inj_max_days` — **`inj_games_missed` removed** | **3** (was 4) |
| 8 historical transfer | — excluded from this setting | 0 |

**Raw candidate inputs per single-season cell: GK 33 · DEF 84 · MID 84 · FWD 81.**
(= metrics + 13 non-metric inputs; GK + 12, having no positional input.)
*(Availability indicators are held separately as supporting information: 21/71/71/68 per cell.)*

### 4.2 Multi-season — raw candidate inputs

Everything above per occupied slot `s1..s5`, with the static fields once, plus:

| block | fields | per cell |
|---|---|---|
| 8 historical transfer, per slot | `tm_prior_move_count`, `tm_prior_paid_transfer_count`, `tm_prior_max_fee_eur`, `tm_prior_max_fee_date`, `tm_prior_last_paid_fee_eur`, `tm_prior_last_paid_date` — **`tm_prior_paid_sale` demoted as exactly redundant**, **`tm_identity_present` excluded as a feature** | **6 × 5 = 30** (was 40) |

Static once: `height`, `weight`, `foot`. Slotted: `age`, `minutes`, `matches`, `tier`,
`mv_start_eur`, `mv_end_eur`, `pos_primary`, `inj_count`, `inj_days_out`, `inj_max_days`, plus the
six transfer fields and the professional metrics.

**Raw candidate inputs per multi-season cell: GK 183 · DEF 438 · MID 438 · FWD 423.**
(= 3 static + 5 × (metrics + 16 slotted non-metric inputs); GK 5 × (21 + 15), having no positional
input.)

### 4.3 Held separately — not raw feature candidates

| class | fields |
|---|---|
| **structured sources** (parse before use; counted as raw information, not as columns) | `passport_country`, `pos_list` |
| **supporting information** | `avail_<metric>` × 21/71/71/68 per slot |
| **contextual reference keys** | `pos`, `comp`, `club` |
| **structural metadata** | `tier_best`, `n_comps`, `slot_rs{k}`, `rs_s{k}`, `obs_s{k}`, `n_rows{_s k}`, `g1..g4`, `depth`, `depth_name`, `depth_i`, `n_obs_seasons`, `span_years`, `n_gap_years` |
| **join / validation / provenance only** | `tm_id`, `tm_identity_present`, `wy` |
| **withheld** | `pid`, `obs_id`, `player_name`, `setting`, `cutoff_season`, `final_class`, `split`, `pos_dominant_share` (+ B's label provenance) |
| **excluded** | `birth_country`, `inj_games_missed`, `tm_prior_paid_sale`, `contract_expires`, `on_loan` |

---

## Part 5 — Conditions attached to the retained fields

These are recorded as binding on the next stage, not implemented now.

1. **`0` is missing for `height` and `weight`**, never a value. It does not occur on the development
   cells for height and occurs on 0.18–0.95% for weight.
2. **No weight-change, weight-trend or weight-trajectory feature**, in either setting. The series
   does not measure change.
3. **`passport_country` must be parsed** from its list-string form before any use, and `pos_list`
   likewise. Neither may enter a model in its stored form.
4. **An injury zero means "nothing documented"**, not "no injury", in every description of every
   derived feature and in the paper.
5. **A `tm_prior_*` zero means "nothing documented"**, with the ≤0.24% no-identity case recorded in
   prose rather than encoded.
6. **A market-value null means "no valuation resolved in that window"**, never zero. Economic
   features are planned against the joint coverage (0.849–0.936), not the marginal.
7. **GK carries no positional input** and no `tier_best` / `n_comps`: all are constant there.
8. **Availability indicators are supporting information.** Any proposal to promote one to a feature
   must show it varies on that cell — on the GK cells none does.

---

## Part 6 — What this does not touch

The approved professional metric sets are **unchanged**: GK 21 · DEF 71 · MID 71 · FWD 68, every
name as approved. The single-season rule is **unchanged**: no cumulative career history, no
previous-season statistics, no prior club-movement count, no historical transfer fee.

No target-association EDA, feature construction, imputation, normalization, percentile feature,
contextual adjustment or statistical selection was performed. No field exclusion was implemented.
No frozen Stage 1 dataset was modified.

**Open for the coordinated selection-methodology investigation**, unchanged: candidate-pool size,
screening thresholds, and the 500-observation minimum that 5 of 16 cells cannot meet.

---

**Presented for approval.** On approval the excluded fields come out of
`RAW_INPUT_SPECIFICATION.md` and the generated inventory, the enrichment layer is built to the
reduced set, and classical feature engineering begins with the single-season setting.
