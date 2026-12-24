# Career Classification — The Raw Candidate Information Base and Inherited Construction Principles

**Stage 2, classical branch. Objective family: career classification (Versions A and B).**
**Status: specification and feasibility verification only. No EDA, no feature derivation, no statistical
selection, no model training. No frozen Stage 1 dataset was modified; no Stage 1 artifact was written
to. All new files are inside this directory.**

Companion document: `PRELIMINARY_METHODOLOGY_INVESTIGATION.md` (how the preliminary study worked).
Evidence produced for this report: `evidence/TRANSFER_ENRICHMENT_FEASIBILITY.txt`,
`evidence/TRANSFER_SEMANTICS.txt`, `evidence/transfer_coverage_by_cell.csv`.

Binding specification: `FEATURE_ENGINEERING_REVIEW.md` (revision 10).

> **PARTLY SUPERSEDED by `RAW_INPUT_SPECIFICATION.md`, which is now authoritative for the raw input
> set.** Three positions here are overturned:
> 1. **§1.1 / §2.8 — the single-season setting now carries NO career history.** The `tm_prior_*` block
>    is excluded from it entirely. The argument made in §2.8 for admitting it was legal but was
>    decided against on the meaning of the setting.
> 2. **§2.7 — the "free transfers and undisclosed fees are distinguishable" claim is WITHDRAWN.** The
>    source carries no column that splits that bucket. The correct name for the middle state is
>    "movement with no documented positive fee".
> 3. **§2.9 — the `max`-across-spells consolidation is WITHDRAWN.** It would replace the most recent
>    fee by the maximum on 15.9% of paid rows. All seven fields are taken from the single spell with
>    the latest `transfer_history_cutoff`, keeping each fee with its own date.
>
> Also qualified: the **"coverage 1.0000"** figures throughout are *join* coverage, not completeness of
> the documented Transfermarkt history — 0.76% of in-scope spells carry no Transfermarkt identity at
> all and read 0 for every `tm_prior_*` field.
>
> Parts 3, 4, 5 and 6 (injury, contract/loan, sub-position, club context, the metadata corrections and
> the inherited construction principles) stand unchanged.

---

## Contents

| part | what it settles |
|---|---|
| **1** | Decisions now recorded as settled (representation, normalization, scope) |
| **2** | The historical transfer investigation, and the enrichment it justifies |
| **3** | Three further source investigations: injury, contract/loan, sub-position |
| **4** | The metadata corrections required |
| **5** | **The complete proposed raw candidate information set** |
| **6** | Principles and mechanisms carried forward from the preliminary study, with formulas |
| **7** | The transition to EDA, and what is deliberately left open |
| **8** | Decisions requiring approval |

**Evidence grades, as in the companion document:** **MEASURED HERE** (computed in this investigation,
read-only), **IMPLEMENTED** (read out of executed code or frozen output), **DOCUMENTED** (stated in an
approved document), **PROPOSED**.

---

## Part 1 — Settled decisions

Recorded here so no later round reopens them.

| # | decision |
|---|---|
| **1.1** | **The RAW representation is the foundation of this research**, as in the preliminary study. |
| **1.2** | **The RAW versus NORMALIZED experiment is not repeated**, and no general normalization of professional metrics is introduced as a separate representation. |
| **1.3** | Competitive-context adjustments, league-relative measures and peer percentiles **may later be investigated as individual feature-construction mechanisms inside the RAW representation**, where professionally and empirically justified. **None is constructed or committed to now.** |
| **1.4** | **Playing minutes and appearances are raw candidate inputs in both settings**, wherever known at the prediction cutoff. The eligibility use and the predictive use of the same historical exposure are different things and were conflated in the frozen registry (Part 4.1). |
| **1.5** | League and club identities **are available for contextual investigation and feature construction**. The working preference is to express competitive context through **tiers and meaningful contextual characteristics** rather than by encoding league or club identity directly in the final feature vector. **The encoding decision is not finalised.** |
| **1.6** | If peer percentiles are later constructed, the reference population is **the broader relevant player population, not only classification-eligible players**, and a time-valid, leakage-safe reference procedure is defined at that point (Part 8.3 states the shape). |
| **1.7** | **No player is excluded for want of historical transfer-fee information.** Absence is represented, never used as a filter. |
| **1.8** | **Any raw information approved here is made equally available to the advanced branch** (`stage_03_advanced/`). The enrichment is written as a shared artifact, not a classical-branch private one. |
| **1.9** | **Candidate-pool size, screening thresholds and the final selection methodology are not fixed at this stage.** |

---

## Part 2 — Historical transfer information

### 2.1 Where the records are

**MEASURED HERE.** The historical transfer information is **already present in Combined Data**
(`Combined Data_2026-09-01/`, 2,044 files, 142 columns). It is a Transfermarkt enrichment carried on
every player-season row. **Seven columns**, documented in `COMBINED_DATA_STRUCTURE.md` §3.2:

| # | column | type | meaning |
|---|---|---|---|
| 135 | `tm_prior_paid_sale` | 0/1 | ≥1 permanent transfer with a positive fee before the cutoff |
| 136 | `tm_prior_paid_transfer_count` | int | how many |
| 137 | `tm_prior_max_fee_eur` | EUR | highest such fee |
| 138 | `tm_prior_max_fee_date` | date / null | date of that maximum (most recent occurrence if tied) |
| 139 | `tm_prior_last_paid_fee_eur` | EUR | fee of the most recent such transfer |
| 140 | `tm_prior_last_paid_date` | date / null | its date |
| 141 | `tm_prior_move_count` | int | **all** genuine club-movement events — paid, free, undisclosed, loan, loan return |

All seven are cut at `transfer_history_cutoff`, defined per league-season file in
`_seasons_dates_mapping/map_season_windows.csv`, and they use **the player's full Transfermarkt history
including pre-2015**.

**MEASURED HERE — Stage 1 did not carry any of them.** `s01_spells.parquet` (128 columns) and
`s02_player_seasons.parquet` (263 columns) retain `tm_id` only. The complete list of Combined Data
player-level columns absent from Stage 1 is: the **seven transfer columns**, the **four injury
columns**, and `sofa_id`.

### 2.2 How the preliminary study used them

**IMPLEMENTED.** Two of the seven, and the mechanism is fully recovered:

- `build_pre_agg.py:379–382` passes `tm_prior_paid_transfer_count` and `tm_prior_max_fee_eur` through
  from the Combined Data row, under role `CONSTRUCTION_ONLY`.
- `build_pre_model_raw_datasets.py:501–506` consolidates a player × Research Season from **the
  highest-minutes spell** of that Research Season.
- `build_pre_model_raw_datasets.py:656–660` takes the horizon value from **the last Research Season in
  the horizon**, with the recorded justification: *"tm_prior_paid_transfer_count and tm_prior_max_fee_eur
  share the same `transfer_history_cutoff` = season_start + 2 months, are 0 (never null) when no
  qualifying transfer exists, and are cumulative running values ordered by that cutoff. No post-cutoff
  transfer can contribute."*

```
prior_paid_transfers_horizon            = tm_prior_paid_transfer_count  at the LAST horizon RS
prior_max_paid_transfer_fee_log_horizon = log1p( tm_prior_max_fee_eur ) at the LAST horizon RS
```

The second was the **fourth most consistently retained feature in the preliminary selection** (kept in
15 of 16 cells); the first was kept in 12 of 16.

### 2.3 Matching to canonical identities — verified exact

**MEASURED HERE.** Stage 1's canonical key is `pid` = `'TM' + tm_id` where a Transfermarkt identity
exists, else `'WY' + wyscout_id` (`s01_source_spells.py:119–120`). `s01_spells.parquet` retains both
`wy` and `src_file`, so the transfer columns join at the **source-row grain** with no name matching, no
fuzzy logic and no identity inference.

| check | result |
|---|---|
| eight-league spells in scope | **47,539**, over **88** files, 13,990 players |
| source rows pulled for those 88 files | 47,572 |
| files missing any requested column | **0 of 88** |
| duplicate `(file, Wyscout id)` source rows in scope | 8 rows over 4 keys — **0 of them disagree** on the transfer columns; resolved `keep='first'`, exactly as `s01` resolves them |
| **spells joined to a source row** | **47,539 / 47,539 = 1.0000** |

### 2.4 Multi-spell seasons

**MEASURED HERE.** 1,274 of 46,264 player-seasons (2.75%) are built from more than one in-scope spell.
**In zero of them do the spells disagree on `tm_prior_paid_transfer_count`**, and the highest-minutes
rule never returns a smaller value than `max` over the spells.

The preliminary study's highest-minutes rule is therefore **empirically harmless on this population**.
It is nonetheless **conceptually wrong for a cumulative running value** — the correct choice is the
spell with the latest `transfer_history_cutoff`, i.e. the most information. **PROPOSED:** consolidate by
`max` over the player-season's spells for the monotone fields (`paid_sale`, `paid_count`, `max_fee`,
`move_count`) and by the latest `transfer_history_cutoff` for the dated fields. It agrees with the
preliminary rule on every row here and is right by construction.

### 2.5 Cutoff alignment — verified safe

**MEASURED HERE**, over all 88 in-scope league-season files:

| | |
|---|---|
| `transfer_history_cutoff − season_start` | **exactly 62 days** — min, median and max all 62 |
| cutoff strictly before that season's end | **88 of 88 files** |

A classification prediction cutoff is **the end of the input window** (end of the RS1 / RS2 / RS3 / RS5
season). The slot-*k* transfer record is as at slot-*k*'s season start + 62 days, which is strictly
earlier than the end of slot *k*, which is at or before the prediction cutoff. **No post-cutoff transfer
can enter at any depth, in either setting.**

**MEASURED HERE — the independent check.** `transfer_history_cutoff − tm_prior_last_paid_date` is
non-negative on **every** observation of every cell: zero rows carry a fee dated after their own cutoff.

**One lag to record, not to repair.** Because the cutoff is season start + 62 days, a transfer completed
*during* a season is not counted in that season's record; it first appears in the next season's. The
representation is therefore conservative — it can under-count recent moves, never over-count them. This
is a property of the source, it is leakage-safe in the direction that matters, and it should be stated
rather than patched.

### 2.6 Coverage — complete

**MEASURED HERE.** A slot is covered when its `(pid, slot season)` carries a consolidated transfer
record. Full table in `evidence/transfer_coverage_by_cell.csv`.

| family | setting | observations | slots required | **slot coverage** |
|---|---|---:|---:|---:|
| classification_A | single | 2,101 | 2,101 | **1.0000** |
| classification_A | multi | 6,303 | 21,010 | **1.0000** |
| classification_B | single | 3,754 | 3,754 | **1.0000** |
| classification_B | multi | 5,958 | 17,110 | **1.0000** |

**Every slot of every observation in all 16 cells is covered.** Coverage is 1.0000 for every position
individually. No player would be excluded, and §1.7 is satisfied trivially rather than by a rule.

### 2.7 Free transfers, undisclosed fees and missing records — all three are distinguishable

This is the part that decides how the information must be represented.

**MEASURED HERE** (`COMBINED_DATA_STRUCTURE.md` §4 confirms the convention): the `tm_prior_*` numeric
fields use **0 to mean "nothing documented", never null**. On the 47,539 in-scope spells,
`tm_prior_paid_transfer_count == 0` on 39.84% — but `tm_prior_move_count > 0` on **98.45%**.

**So a zero fee count is not an absence of career.** The two columns together separate three states that
a single fee column merges:

| state | test | A single | A multi (s1) | B single | B multi (s1) |
|---|---|---:|---:|---:|---:|
| **no documented movement at all** | `move_count == 0` | 0.0038 | 0.0038 | 0.0040 | 0.0032 |
| **moved, never for a documented fee** (free, undisclosed, youth, loan-only) | `move_count > 0 and paid_count == 0` | **0.4512** | 0.2634 | **0.4835** | 0.2915 |
| **at least one documented paid transfer** | `paid_count > 0` | 0.5450 | 0.7328 | 0.5125 | 0.7053 |

The middle row is the large one, and it is exactly the state a fee-only representation would collapse
into "zero". **PROPOSED representation:** carry `tm_prior_move_count` alongside the fee fields, plus an
explicit indicator for the `move_count == 0` state (0.3–0.4% of observations). This is the same
discipline §7.4/§8 of the approved framework already applies to `Penalty conversion, %` — the
responsibility fact and the magnitude fact are two readable things, not one ratio with a hole in it.

**Recency is available and was never used.** **MEASURED HERE**, years from the last documented paid
transfer to that slot's cutoff, among observations that have one: median **1.10** (A single) to **1.91**
(A multi s1), p90 4.17–5.16, max 16.17. The preliminary study carried the *magnitude* of transfer
history but none of its *timing*.

**MEASURED HERE — the magnitudes the cells would receive**, slot 1, Version A:

| setting | position | n | share with a paid sale | median max fee where > 0 |
|---|---|---:|---:|---:|
| single | GK | 135 | 0.593 | € 2.4 m |
| single | DEF | 795 | 0.508 | € 2.8 m |
| single | MID | 681 | 0.549 | € 4.4 m |
| single | FWD | 490 | 0.586 | € 4.0 m |
| multi | GK | 405 | 0.709 | € 3.6 m |
| multi | DEF | 2,417 | 0.696 | € 4.7 m |
| multi | MID | 1,977 | 0.729 | € 7.1 m |
| multi | FWD | 1,504 | 0.804 | € 8.0 m |

Maximum observed fee anywhere in scope: € 222,000,000. Maximum paid-transfer count: 8. Maximum move
count: 31.

### 2.8 The single-season setting — the question the brief raises, quantified

**This is the one genuine conceptual issue in the enrichment, and it must be decided explicitly rather
than absorbed.**

In the single-season setting the professional block holds **one** qualifying season. The transfer record
at that season is **cumulative career-to-date**, reaching back through the player's entire documented
Transfermarkt history including pre-2015.

**MEASURED HERE:**

| | classification_A single | classification_B single |
|---|---:|---:|
| observations | 2,101 | 3,754 |
| median age | 23 | 23 |
| share with ≥1 prior documented club move | **0.9962** | **0.9960** |
| share with ≥1 prior documented **paid** move | 0.5450 | 0.5125 |
| **median prior documented moves** | **5** | **5** |
| p90 / max prior moves | 10 / 24 | 11 / 27 |

A single-season observation therefore arrives carrying, on average, a five-move professional career that
the professional block deliberately does not show.

**The case for admitting it.**
- It is **permitted by the approved cutoff rule**: §6.3.2 requires every value to be as at the cutoff or
  earlier, and this is. The rule restricts *time*, not *source*.
- **Pre-window biographical facts already enter the single-season vector** — `age` is one, and it
  encodes exactly the same kind of career-length information.
- **It is precedented.** The preliminary study's RS1 files carried `prior_paid_transfers_horizon` and
  `prior_max_paid_transfer_fee_log_horizon` on exactly these semantics.
- Withholding it would be a **new, unstated exclusion**, which the brief and §7.1 both forbid.

**The case for caution.** The single-season setting's *character* is "what can be predicted from one
season of professional evidence". A career-length transfer history changes that character in a way the
professional block does not, and a cross-setting comparison could silently become a comparison of how
much pre-window biography each setting carries.

**PROPOSED resolution — admit it, and make it visible rather than silent.**
1. Admit the transfer block in **both** settings, on identical definitions.
2. Record, in the final report and in the feature register, that **in the single-season setting the
   transfer block is the only input reaching before the observed season**, alongside `age`.
3. Report the measured pre-window career it implies (median 5 moves at median age 23) wherever a
   single-season result rests on it, exactly as §6.4 requires every cross-setting statement to carry its
   population caveat.
4. **Do not introduce any additional pre-window career information beyond these seven columns** —
   no prior-season professional statistics, no prior-club sequence, no pre-RS1 competition history.

### 2.9 The proposed enrichment

**PROPOSED. Feasibility verified; nothing built.**

| element | specification |
|---|---|
| **source** | `Combined Data_2026-09-01/`, columns 135–141, for the 88 in-scope league-season files |
| **join** | `(src_file, wy)` against `s01_spells.parquet`; duplicate source keys resolved `keep='first'` as `s01` does |
| **consolidation to player-season** | `max` over the season's in-scope spells for `paid_sale`, `paid_count`, `max_fee`, `last_fee`, `move_count`; the latest-`transfer_history_cutoff` spell for `max_fee_date` and `last_paid_date` |
| **placement** | one block per slot — `tm_prior_*_s{k}`, k = 1..5 in multi; unslotted in single — mirroring how `mv_end_eur` and `tier` are already carried |
| **derived at enrichment time** | none. Dates are carried as dates and as `days_from_{date}_to_cutoff`; every ratio, log and indicator is a feature-construction decision, not an enrichment decision |
| **missingness** | none exists (coverage 1.0000). The `0` convention is preserved and documented; the `move_count == 0` state gets an explicit indicator |
| **registry role** | `predictive_input` in both settings, at every slot |
| **written as** | a Stage 1 **additive** layer with its own script, log and fingerprint — **no existing column altered, no row added or removed, no population changed** — and published to `stage_03_advanced/` on the same terms (§1.8) |
| **verification required before acceptance** | re-run of the four Stage 1 validation suites; a new check that no `tm_prior_*` date exceeds its own slot's cutoff; confirmation that all 32 datasets' row counts and all existing column values are byte-identical |

**Scale:** 7 columns × 1 slot in single, 7 × 5 in multi — **7 new columns per single cell and 35 per
multi cell**, against 82–400 existing predictive inputs. The addition is small.

---

## Part 3 — Three further source investigations

Conducted because §4 asks for "any additional relevant raw information already present in our data
sources". Each is resolved below; only two are recommended.

### 3.1 Injury information — **recommended**

**MEASURED HERE.** Four columns exist in Combined Data (131–134) and were not carried into Stage 1:

| column | meaning |
|---|---|
| `inj_count` | dated injury records overlapping the season |
| `inj_days_out` | **union** of injury intervals — unique days inside the season with ≥1 injury |
| `inj_games_missed` | source `games_missed`, pro-rated by season overlap |
| `inj_max_days` | largest single-record overlap |

They are **season-scoped**: they describe injuries overlapping slot *k*'s season, which ends at or before
the cutoff. Leakage-safe at every depth.

| check | result |
|---|---|
| spell-level join | **47,539 / 47,539 = 1.0000** |
| slot-1 coverage, all four cells | **1.0000** |
| share with `inj_days_out > 0` | 0.455 (single) · 0.584–0.592 (multi) |
| median days where > 0 / p90 | 34–38 / 113–128 |

The preliminary study used `inj_days_out` only, summed over the horizon, and it was the **weakest member
of its common block** (retained in 11 of 16 cells, 68.8%). The other three columns separate *frequency*,
*severity* and *match cost*, which one summed total merges.

**PROPOSED:** carry all four per slot, on the same additive terms as the transfer block. Modest cost
(4 columns single, 20 multi), fully covered, and it restores an input the preliminary study had that
Stage 1 currently lacks.

### 3.2 Contract expiry and loan status — **rejected, on measurement**

**MEASURED HERE, and this is a leak that would have been easy to take.** `Contract expires` and
`On loan` are Wyscout export fields. They are present in `s01_spells.parquet` as `contract_expires` and
`on_loan` but were not promoted to the datasets. Testing whether they are contemporaneous with their
season:

| file | contract-expiry years observed |
|---|---|
| `Premier League 15-16.csv` | 2024 (19) · **2025 (135)** · 2026 (84) · 2027 (31) · 2028 (5) |
| `Premier League 19-20.csv` | 2024 (10) · **2025 (148)** · 2026 (119) · 2027 (71) · 2028 (27) · 2029 (15) · 2030–31 (5) |
| `Premier League 24-25.csv` | 2025 (65) · 2026 (105) · 2027 (123) · 2028 (123) · 2029 (82) · 2030+ (37) |

**A 2015/16 export carrying contract expiry dates in 2024–2028 is an export-time (2026) snapshot, not
the contract in force in 2015/16.** It is future information relative to every classification cutoff.
The same reasoning applies to `On loan`, whose True share rises monotonically with season (9 / 21 / 56
in the three files above) in the pattern of a present-tense flag.

**Both are excluded**, and recorded here so the question is not reopened. Contract information is
genuinely relevant to career trajectory; obtaining a *dated, contemporaneous* contract history would be
a separate source acquisition and is **not proposed**.

### 3.3 Sub-positional information — **recommended**

**MEASURED HERE.** `s01_spells.parquet` carries `pos_primary` (the Wyscout primary position code) and
`pos_list` (the full multi-position list) at the spell grain. On the eight in-scope leagues:

| | |
|---|---|
| distinct `pos_primary` codes | **27** |
| null share | **0.0009** |
| examples | `CF` 7,362 · `GK` 3,566 · `RB` 3,392 · `LB` 3,298 · `RCB` 2,741 · `LCB` 2,645 · `AMF` 2,489 · `LW` 1,931 · `DMF` 1,475 · `RWB` 804 … |
| `pos_list` | e.g. `'LCB, RDMF'` — the player's full positional range that season |

The classification datasets carry only `pos`, the **coarse** group (GK / DEF / MID / FWD), classified
`identifier`. Within DEF that merges centre-backs, full-backs and wing-backs; within MID it merges DMF,
CMF and AMF; within FWD it merges centre-forwards and wingers. These are professionally different roles
with different metric profiles, and the classification cells are *stratified by the coarse group*, so the
sub-role is pure within-cell variation that nothing currently expresses.

§6.3.2 of the approved framework explicitly contemplates position entering a representation **as a
feature**, requiring only that it be the positional information as at the cutoff — which `pos_primary`
for slot *k* is.

**PROPOSED:** carry `pos_primary_s{k}` and `pos_list_s{k}` as raw candidate inputs. Already inside
Stage 1 — no external source, no new join. How to encode them (grouped role, flank, or otherwise) is a
feature-construction question for EDA, not an enrichment question.

### 3.4 Club context — **available, no enrichment needed**

`s06_club_seasons.parquet` (911,079 × 18) carries `pid`, `season`, `club`, `comp`, `tier`, `tier_best`,
`minutes`, `matches`, `n_comps`. It is the natural raw ingredient for a club-level context measure, and
§11 names "club tier" as part of the Context family.

**Two cautions, stated now.** First, its `tier` runs the full 131-competition scale (values up to 7),
while the classification population is tier 1–2 by construction — the scales are not the same thing.
Second, and more important, **it covers seasons outside the approved input window**, so any use must be
restricted to slot seasons at or before the cutoff. A club measure computed from the club's **own
slot-season squad** is legitimate; a measure reaching into the player's unobserved seasons is not.

**No enrichment is proposed.** The layer already exists, `club` and `club_s{k}` already identify the
club, and whether to derive a club-strength measure is an EDA decision under §1.5.

---

## Part 4 — Metadata corrections required

Three corrections to the frozen Stage 1 **metadata**. **None requires a dataset to be rebuilt**; all
three change role classifications in `STAGE_01_COLUMN_REGISTRY.csv` and the derived
`STAGE_01_INPUT_SPECIFICATION.json`.

### 4.1 Exposure: eligibility use and predictive use are different things

**MEASURED HERE.** Unslotted `minutes` and `matches` are classified **`population_eligibility`**
("exposure at the observation") and are therefore withheld — in `classification_A|*|single`,
`classification_B|*|single`, `destination_performance|*|single` and **both** market-value settings.
Slotted `minutes_s{k}` and `matches_s{k}` are `predictive_input` and are available.

The columns are physically present and well-populated (MID single `minutes`: 455–4,406, mean 1,936).

**The conflation.** The 450- or 900-minute screen *uses* exposure to decide who enters the population.
That does not make the same historical exposure unusable as information about the player. §11 of the
approved framework lists the **Opportunity** family — "minutes, appearances, minutes per appearance,
share at the best tier" — as available in the **single-season** setting, and under the registry as
frozen none of it is buildable there. The preliminary study's two exposure features were retained in
87.5% and 81.2% of its sixteen cells.

**Correction.** `minutes` and `matches` become `predictive_input` in every setting, with the
justification rewritten to say that the column is *both* the eligibility quantity and a legitimate
predictive input, and that the eligibility screen is recorded separately. Per §1.4, this is the approved
reading.

**Scope note.** The same classification exists for the destination and market-value families. Correcting
it there is outside this branch's remit; it should be made once, in the shared registry, so the two
branches and the other objectives stay consistent.

### 4.2 Competitive context: `comp` and `club`

**MEASURED HERE.** `comp` (8 competitions) and `club` (137–200 distinct per positional cell) are
classified `identifier` and withheld. `tier`, `tier_best` and `n_comps` are available. Season is
available: `slot_rs1 == cutoff_season` on every row of every classification dataset, and `slot_rs{k}`
is classified `history_structure`.

**Correction.** Per §1.5, reclassify `comp_s{k}` and `club_s{k}` as **available for contextual
investigation and feature construction**, with the explicit note that **the working preference is not to
encode league or club identity directly in the final feature vector**, but to use them as grouping and
reference keys from which tier-based and characteristic-based context features are derived. The encoding
decision stays open.

A distinct role name — something like `context_reference_key` — would express this better than either
`identifier` or `predictive_input`, and would let the register state plainly that the column may be read
during construction while its raw identity is not itself a candidate.

### 4.3 Sub-position

**Correction.** Per 3.3, `pos_primary_s{k}` and `pos_list_s{k}` are added as `predictive_input`.
The coarse `pos` remains an `identifier` and a stratifier — it is constant within a cell by construction.

---

## Part 5 — The complete proposed raw candidate information set

For **career classification only**. Legend for **status**:

- **IN** — already in the frozen Stage 1 classification datasets and already available
- **ROLE** — in the datasets, requires only the metadata correction of Part 4
- **JOIN** — requires the additive enrichment of Part 2 / 3
- **OUT** — investigated and deliberately excluded

Legend for **kind**: **input** (raw candidate), **key** (grouping / reference, read during construction,
not itself a candidate), **admin** (identifier, validation or eligibility; never read).

### 5.1 Professional performance — unchanged

| | |
|---|---|
| **sets** | **GK 21 · DEF 71 · MID 71 · FWD 68** (81 distinct names), from `measurement/revision9/p04_sets.json` |
| **status** | **IN** — unslotted in single, `_s{k}` for k = 1..5 in multi |
| **companion** | `avail_{metric}` / `avail_{metric}_s{k}` — `history_structure`, **IN** |
| **source** | Wyscout, via Combined Data → `s01` → `s09` → the datasets |
| **cutoff** | slot *k* is a qualifying season at or before the cutoff, by construction |
| **note** | unchanged, not reopened. §7.4–§7.7's measured coverage, zero-saturation, redundancy and drift properties apply |

### 5.2 Demographic and physical

| field | kind | status | source | at cutoff | historical | note |
|---|---|---|---|---|---|---|
| `age` | input | **IN** | Combined Data `Birthday` | yes | per slot in multi | numeric; the preliminary study used an exact continuous age anchored at RS1 |
| `height` | input | **IN** | Combined Data `Height` | yes | static | |
| `weight` | input | **IN** | Combined Data `Weight` | yes | static | not used by the preliminary study |
| `foot` | input | **IN** | Combined Data `Foot` | yes | static | `foot_is_left` was removed in the preliminary study's revision 2 |
| `birth_country` | input | **IN** | Combined Data | yes | static | categorical; high cardinality |
| `passport_country` | input | **IN** | Combined Data | yes | static | categorical; high cardinality |

### 5.3 Playing exposure

| field | kind | status | source | at cutoff | historical | note |
|---|---|---|---|---|---|---|
| `minutes` | input | **ROLE** (single) / **IN** (multi `_s{k}`) | Combined Data `Minutes played` | yes | per slot | Part 4.1 |
| `matches` | input | **ROLE** (single) / **IN** (multi `_s{k}`) | Combined Data `Matches played` | yes | per slot | Part 4.1 |
| `n_rows` / `n_rows_s{k}` | key | **IN** | Stage 1 | yes | per slot | how many spells built the season; a data-structure fact, not exposure |
| league-season available minutes | — | **OUT** | Combined Data, derived | — | — | the preliminary denominator for `minutes_share`. **Not present in Stage 1.** A share can instead be formed against the observed maximum within (competition, season); that is an EDA decision |

### 5.4 Positional information

| field | kind | status | source | at cutoff | historical | note |
|---|---|---|---|---|---|---|
| `pos` | key | **IN** | Stage 1 | yes | constant | the coarse group; constant within a cell |
| `pos_primary_s{k}` | input | **JOIN** (from `s01`) | Wyscout `Primary position` | yes | per slot | 27 codes, 0.09% null — Part 3.3 |
| `pos_list_s{k}` | input | **JOIN** (from `s01`) | Wyscout position list | yes | per slot | the player's positional range that season |
| `pos_dominant_share` | admin | **IN** | Stage 1 | — | — | validation provenance |

### 5.5 Competitive context

| field | kind | status | source | at cutoff | historical | note |
|---|---|---|---|---|---|---|
| `tier` / `tier_s{k}` | input | **IN** | frozen eight-league split | yes | per slot | 1 = Top Five, 2 = Tier 2 |
| `tier_best` / `_s{k}` | input | **IN** | Stage 1 | yes | per slot | best tier the player reached that season |
| `n_comps` / `_s{k}` | input | **IN** | Stage 1 | yes | per slot | in-scope competitions contributing to the season |
| `comp` / `comp_s{k}` | key | **ROLE** | Combined Data file name | yes | per slot | 8 values — Part 4.2 |
| `club` / `club_s{k}` | key | **ROLE** | Combined Data `Team` | yes | per slot | 137–200 per cell — Part 4.2 |
| club-season layer | key | **IN** (`data/_core/s06_club_seasons.parquet`) | Stage 1 | must be restricted to slot seasons | — | Part 3.4; no enrichment proposed |

### 5.6 Economic — market value

| field | kind | status | source | at cutoff | historical | note |
|---|---|---|---|---|---|---|
| `mv_end_eur` / `_s{k}` | input | **IN** | Transfermarkt, dated, via Combined Data | yes — season-end of a slot at or before the cutoff | per slot | the approved valuation representation; **not reopened** (§7.11) |
| `mv_start_eur` / `_s{k}` | input | **IN** | as above | yes | per slot | a feature, never an eligibility condition (§4.2) |
| `mv_start_date`, `mv_end_date` | key | **OUT** | Combined Data | — | — | present in `s01`, not carried to the datasets. Not requested: §7.11 fixes the representation as seasonal, not dated |

**MEASURED HERE:** `mv_end_eur` is non-null on 636 of 681 and `mv_start_eur` on 622 of 681 MID single
observations — genuine missingness, carried with its indicator, never imputed at this stage.

### 5.7 Historical transfer information — **the new block**

All seven **JOIN**, all `predictive_input`, all slotted in multi, coverage **1.0000** everywhere.

| field | type | meaning | at cutoff | note |
|---|---|---|---|---|
| `tm_prior_paid_sale` | 0/1 | any prior permanent transfer with a positive fee | season start + 62 d | 0 = nothing documented |
| `tm_prior_paid_transfer_count` | int | how many | " | max observed 8 |
| `tm_prior_max_fee_eur` | EUR | highest such fee | " | max observed € 222 m |
| `tm_prior_max_fee_date` | date | its date | " | null exactly when count = 0 |
| `tm_prior_last_paid_fee_eur` | EUR | most recent such fee | " | |
| `tm_prior_last_paid_date` | date | its date | " | yields recency; **unused by the preliminary study** |
| `tm_prior_move_count` | int | **all** movement events — paid, free, undisclosed, loan, loan return | " | the column that separates "free/undisclosed" from "no career" (2.7) |

Plus one derived-at-enrichment indicator: `tm_no_documented_movement` = `move_count == 0`
(0.32–0.40% of observations).

### 5.8 Availability and injury

| field | kind | status | source | at cutoff | note |
|---|---|---|---|---|---|
| `avail_{metric}` / `_s{k}` | input | **IN** | Stage 1 | yes | measurement availability; never merged with `obs_s{k}` |
| `inj_count` / `_s{k}` | input | **JOIN** | Combined Data 131 | yes — season-scoped | Part 3.1 |
| `inj_days_out` / `_s{k}` | input | **JOIN** | Combined Data 132 | yes | the preliminary study's one availability feature |
| `inj_games_missed` / `_s{k}` | input | **JOIN** | Combined Data 133 | yes | |
| `inj_max_days` / `_s{k}` | input | **JOIN** | Combined Data 134 | yes | |

### 5.9 Historical season structure

All **IN**, all `history_structure`, all available.

| field | meaning |
|---|---|
| `slot_rs1..rs5` | the calendar season of each slot. **`slot_rs1 == cutoff_season` on every row** |
| `rs_s1..s5` | the research-season ordinal of each slot |
| `obs_s1..s5` | slot occupancy |
| `g1..g4` | calendar years between consecutive slots |
| `n_obs_seasons`, `span_years`, `n_gap_years` | depth and spacing. **MEASURED HERE: `n_obs_seasons == depth` on every classification row** — the depth blocks are exactly rectangular |
| `depth`, `depth_name`, `depth_i` | the input depth |

### 5.10 Excluded, deliberately

| field | why |
|---|---|
| `Contract expires`, `On loan` | **MEASURED HERE: a 2026 export-time snapshot, not contemporaneous.** Future information at every classification cutoff (Part 3.2) |
| `sofa_id` | an external identifier with no predictive content |
| `Market value` (Wyscout) | removed upstream: a single undated snapshot, non-zero for 34.7% of the matched population; replaced by the dated Transfermarkt fields |
| Professional Level Index scores and all derivatives | excluded from all three objectives by §6.2 |
| any pre-window professional statistics | §2.8 point 4 — the transfer block is the only pre-window information admitted |
| `final_class`, `cutoff_season`, `pid`, `obs_id`, `player_name`, `setting`, `split`, `n_rows`-as-provenance | target, identifiers, eligibility and validation; never read as inputs |

### 5.11 Scale of the proposed base

**PROPOSED, per cell, counting raw columns before any feature construction.**

| block | single | multi |
|---|---:|---:|
| professional metrics | 21–71 | 105–355 |
| metric availability indicators | 21–71 | 105–355 |
| demographic / physical | 6 | 6 + (age × 5) |
| exposure | 2 *(after 4.1)* | 10 |
| positional | 2 *(new)* | 10 *(new)* |
| competitive context | 3 + 2 keys | 15 + 10 keys |
| economic | 2 | 10 |
| **transfer history** | **8 *(new)*** | **40 *(new)*** |
| **injury** | **4 *(new)*** | **20 *(new)*** |
| history structure | ~15 | ~20 |

**Net addition to the raw base: 14 columns per single cell and 70 per multi cell**, against 82–400
existing predictive inputs — a 12–18% increase, all of it in categories the preliminary study either
used or demonstrably lacked.

---

## Part 6 — Principles carried forward from the preliminary study

With the actual formulas. **What is inherited is the mechanism, not the candidate features and not the
selected vectors.**

### 6.1 How the blocks were constructed

**IMPLEMENTED** — four blocks, assembled in this order, target joined last.

| block | single-season (RS1) | multi-season | mechanism |
|---|---|---|---|
| **professional level** | position pool | the same pool | one column per metric, aggregated over the horizon by its family rule (6.2) |
| **common level** | 9 columns | 10 | profile, participation, market-value level, market history, availability, tier context |
| **development** | — | 7–9 | professional trends, role trend, economic change, tier direction |
| **target** | 1 | 1 | `final_class`, joined **after** every feature column exists |

### 6.2 Multi-season aggregation — the part worth keeping exactly

**IMPLEMENTED** (`consolidate`, lines 434–537; `agg_percent` / `agg_wmean`, 544–567). Two stages:
spells → player × Research Season, then Research Seasons → horizon. Every metric belongs to exactly one
family, and the family decides the rule.

```
ACC   accumulators        sum

PER90 / PAdj              minutes-weighted mean
                          value = Σ(v_i · m_i) / Σ(m_i)          m = season minutes

AVG   averages            volume-weighted mean, with TWO different volumes
                          'Average pass length, m'      weighted by TOTAL pass volume
                          'Average long pass length, m' weighted by LONG pass volume

PCT   percentages         numerator and denominator reconstructed from the volume partner,
                          carried as _num:: and _den::, then re-divided at the horizon:
                          value = 100 · Σ(num_i) / Σ(den_i)
                          — never the mean of the per-season ratios
```

Two quantities sit outside the families:

```
clean_sheet_rate = Σ(Clean sheets) / Σ(Matches played)
minutes_share    = minutes / league-season available minutes,   clipped to (0, 1.05)
```

**Why this matters more now than it did then.** The approved sets are far more percentage-heavy than the
preliminary pools, and §7.4 establishes that **100% of the undefined percentage values are
denominator-zero**. Averaging ratios would weight a player's 3-attempt season equally with his
200-attempt season. The numerator/denominator reconstruction is the only correct aggregation, and the
volume partners it needs are now themselves approved inputs.

**One refinement.** The preliminary study took profile attributes and the transfer columns from the
**highest-minutes spell**. For a cumulative running value the correct choice is the spell with the latest
cutoff. **MEASURED HERE, the two agree on every row of this population** (2.4) — so this is a
correctness improvement with no effect on the data, which is the best kind to adopt.

### 6.3 How metric types were handled

| type | handling |
|---|---|
| per-90 rates | aggregated by minutes; used raw, untransformed |
| possession-adjusted (`PAdj`) | treated exactly as per-90; **kept alongside** the conventional twin, deliberately |
| percentages | reconstructed, never averaged; the volume partner kept raw wherever it served as a weight |
| averages with a unit (`m`) | volume-weighted, with the *correct* volume per metric |
| counts | summed |
| derived rates (`clean_sheet_rate`) | numerator and denominator summed, then divided |
| economic | the only logged quantities: `log(mv)` and `log1p(fee)` |

**One finding to carry with the PAdj pair.** §7.7 measures `Interceptions per 90` drifting 1.61 sd
across 2015–2025 and `PAdj Interceptions` still drifting 1.37. **Possession adjustment is not a
comparability fix** and must not be used as one.

### 6.4 How development and change were represented

**IMPLEMENTED.** One form, no horizon branching, no professional trend at RS1:

```
Form A:   trend(x) = x[last observed horizon season] − mean(x[earlier observed seasons])
```

**The evidence behind it** (DOCUMENTED §18.1), which transfers intact to the new design:

- **At RS1-2 all five candidate forms are literally the same number** — last − previous mean, last −
  previous peak, last − first, late mean − early mean, and linear slope have pairwise |r| = **1.000**.
  A two-season horizon admits exactly one trend formulation.
- **Level contamination** (|r| between the trend and the metric's own level): A 0.05–0.12 — the lowest.
  "Last − peak" is worst (0.04–0.24) because subtracting a maximum is mechanically tied to scale.
- **Form C's apparent stability advantage is an artefact**: at RS1-5 it ignores three of five seasons,
  so three of five leave-one-season-out variants are no-ops. It was rewarded for discarding information.
- **The decisive reason is not statistical.** Form A compares observations on the *research-season
  index*, so it is indifferent to calendar spacing — and **9.1% / 14.5% / 24.7%** of eligible players
  have at least one calendar gap inside RS1-2 / RS1-3 / RS1-5, with gaps up to six years.

**And the terminology rule that follows**, which this branch adopts verbatim:

> No development feature is described as a slope, a rate of change, a per-year change or a time trend.
> They are **differences between research-season observations**.

**How many trends, and the measurement behind the restraint** (§18.2): four per position, five for DEF,
plus one role trend. The maximal alternative was built and measured — **6 metrics × 10 representations =
60 trend columns per position, at +0.0174 to +0.0312 standalone but −0.0007 to +0.0004 incremental**. A
trend copy of everything is a known dead end in this project, and that measurement is the main reason
the new pool must be dimension-first rather than metric-first.

**What this branch adds rather than inherits.** Stage 1 exposes `g1..g4`, `span_years` and
`n_gap_years` as inputs. The preliminary study *avoided* calendar gaps by choosing a spacing-free form;
this branch can *represent* them. That is a genuine extension, and §8 of the approved framework already
specifies the shape — all four forms exposed rather than collapsed:

```
d1_raw      = x[s1] − x[s2]
d1_gap      = g[1]
d1_rate     = d1_raw / g[1]
d1_adjacent = 1 if g[1] == 1 else 0
```

### 6.5 How exposure and competitive progression were expressed

```
minutes_share_horizon                = Σ(season minutes) / Σ(season available minutes),  min(·, 1.05)
minutes_per_appearance_horizon       = Σ(minutes) / Σ(matches)
weakest_season_minutes_share_horizon = min over the horizon's seasons of minutes_share
minutes_share_trend_horizon          = Form A applied to the per-season minutes_share
tier1_minutes_share_horizon          = Σ(tier-1 minutes) / Σ(minutes)
tier_direction_horizon               = +1 if (first tier 2 → last tier 1);
                                       −1 if (first tier 1 → last tier 2); else 0
```

**Three principles worth keeping.** Exposure is expressed as **ratios of summed exposure**, never as a
mean of per-season ratios. A **weakest-season** reduction sits next to the average, so a player who was
marginal once is distinguishable from one who was uniformly moderate. And **competitive context is
expressed as a share of exposure at the higher level** — not as a league label.

**The limitation.** `tier_direction_horizon` compares only the first and last seasons and takes three
values. With `tier_s{k}` now a per-slot series, the *path* through competitive levels is representable.

**One source note.** `minutes_share` needs league-season available minutes, which Stage 1 does not
carry (5.3). An alternative denominator is an EDA decision, not a blocker.

### 6.6 How economic development and transfer history were incorporated

```
mv_log_last_horizon      = log( mv of the LAST horizon season )      # mv_end_eur, else mv_start_eur
mv_recent_change_horizon = log(mv[last]) − log(mv[last−1])
mv_vs_prior_peak_horizon = log(mv[last]) − log( max(mv[earlier]) )   # RS1-3 and RS1-5 only:
                                                                     # at RS1-2 it equals the above

prior_paid_transfers_horizon            = tm_prior_paid_transfer_count at the LAST horizon RS
prior_max_paid_transfer_fee_log_horizon = log1p( tm_prior_max_fee_eur ) at the LAST horizon RS
```

**Three principles.** Economic level is **logged**, because valuations are multiplicative. Economic
development is expressed as **self-relative** quantities — the player against his own recent and peak
valuation — not against the market. And the horizon value of a cumulative field is read from the **last**
Research Season, because it is cumulative and the last observation carries the most information.

**The one explicit refusal, now reopened by §1.3.** `mv_pos_pctile_*` — market value as a positional
standing — was removed from the RAW pool so that the RAW/NORMALIZED comparison stayed clean (§20.1,
§26). That comparison has since been run and answered. A positional or season-relative economic standing
is now an ordinary candidate mechanism inside RAW, to be justified like any other.

### 6.7 Which principles the preliminary study supported with evidence

| principle | the evidence |
|---|---|
| Form A as the trend form | the five-form comparison across 11 core metrics: collapse at RS1-2, lowest level contamination, and the drop-one artefact that disqualifies Form C |
| Four trends per position, not sixty | the maximal build measured at −0.0007 to +0.0004 incremental |
| Trend metrics chosen on conceptual coverage | §18.3 selection was concept-first, with stability and redundancy used only to choose *between* candidates for the same dimension, and **no target label consulted** |
| Dropping the second market-value trend at RS1-2 | the two forms are algebraically identical at two seasons; the build refuses to emit both |
| Volume-weighted averages with the correct volume | the "§10.3 correction" — long-pass length must be weighted by long-pass volume |
| Aggregation partners kept raw under any transformation | a transformed weight makes 41–54% of weights negative and rebuilds percentages as −2,040% to +4,311% |
| Within-season normalization would suffice if any were needed | the percentile-translation diagnostic: −12.7 pp Eredivisie, −13.3 pp Primeira Liga, −17.5 pp Championship, versus −21 to −23 pp for the leagues excluded on these grounds |
| Publishing low selectivity rather than tuning | `ANOVA_SELECTIVITY_REPORT.md` states the F > 0.4 threshold passes ~67% of pure noise under the null, and records the result as a finding |

### 6.8 Limitations that motivate the improved approach

1. **Selection barely selected** — 559 candidates → 484 (86.6%); ANOVA dropped 62, correlation dropped
   **13 across all sixteen datasets**, and the concept-preference table was **empty at freeze**.
2. **The raw base was narrow** — 39 distinct metrics. Pass direction, pass destination, reception,
   flank-specific crossing, duel structure, finishing quality and discipline had no representation.
3. **Development was one formula on four metrics** — no consistency, no acceleration, no persistence.
4. **Calendar gaps were avoided, not represented** — a deliberate and correct choice then, unnecessary
   now that `g1..g4` are inputs.
5. **Context was one number plus a three-valued indicator.**
6. **Transfer history carried magnitude but no timing, and no distinction between a free move and no
   move** — both now available and measured (2.7).
7. **Injury was one summed total**, the weakest member of the common block; frequency, severity and
   match cost were merged.
8. **Sub-position was never a feature** — CB, FB and WB entered DEF as one undifferentiated group.
9. **Peer standing was excluded by design, not on evidence** — and the normalization that *was* tested
   used robust z-scores, explicitly rejecting percentile rank. **Percentile-space representation has
   never been tested in this project.**

---

## Part 7 — The transition to EDA

### 7.1 What the next stage does

Investigate the raw information specified in Part 5; identify statistical relationships and professional
patterns; and develop improved features representing performance, professional development, economic
development, competitive context and meaningful interactions. Feature selection follows candidate
construction.

The five-round plan in `PRELIMINARY_METHODOLOGY_INVESTIGATION.md` Part 6 stands, with two amendments
from this document: Round 2 now covers the transfer, injury and sub-position blocks, and Round 4 gains
the question of how transfer history is best expressed (magnitude, recency, responsibility, or a
combination).

### 7.2 What is deliberately not fixed

Per §1.9: **candidate-pool size, statistical screening thresholds and the final selection methodology
are left open**, for the coordinated investigation with the hybrid branch.

### 7.3 The 500-observation screening minimum — recorded as a question, not worked around

**MEASURED HERE.** §8 of the approved framework requires a minimum of 500 rows per screening statistic.
Development populations by cell:

| family | setting | GK | DEF | MID | FWD |
|---|---|---:|---:|---:|---:|
| classification_A | single | **110** | 653 | 553 | **398** |
| classification_A | multi | **330** | 1,981 | 1,604 | 1,227 |
| classification_B | single | **211** | 1,154 | 938 | 733 |
| classification_B | multi | **319** | 1,880 | 1,480 | 1,172 |

**Five of sixteen cells fall below 500** — all four goalkeeper cells and classification_A single FWD.
The gap is severe for GK: 110 development observations against 21 approved metrics, with **7 development
Superstars** in classification_A single and 21 in classification_A multi.

Three further facts the later investigation will need: the figures above are *before* any
pairwise-complete reduction, so the effective count per statistic is lower still; the minimum was written
for a framework spanning market value (hundreds of thousands of rows) and destination performance (92,902),
where 500 is trivial; and GK's thinness is a **population fact carried from Stage 1 as a named risk**, not
something feature engineering can repair.

**No workaround is implemented here.** Recorded for the coordinated selection-methodology investigation,
where it must be settled identically for the classical and hybrid branches.

---

## Part 8 — Decisions requiring approval

### 8.1 Approve the additive enrichment

| # | block | columns | coverage | status |
|---|---|---:|---:|---|
| 1 | **historical transfer** (Part 2) | 7 + 1 indicator | **1.0000** | feasibility verified; join exact at 47,539/47,539 |
| 2 | **injury** (Part 3.1) | 4 | **1.0000** | feasibility verified |
| 3 | **sub-position** (Part 3.3) | 2 | 0.9991 | already inside Stage 1 (`s01`); no external source |

Written as an **additive Stage 1 layer** — new columns only, no existing value altered, no row added or
removed, no population changed — with its own script, log and fingerprint, re-validated against all four
Stage 1 suites, and published to `stage_03_advanced/` on identical terms.

**Explicitly rejected and recorded:** `Contract expires` and `On loan`, on the measured evidence of
Part 3.2 that they are a 2026 export-time snapshot and therefore future information.

### 8.2 Approve the three metadata corrections

1. **Exposure** — `minutes` and `matches` become `predictive_input` in every setting (Part 4.1). Needed
   before any Opportunity feature can be built in the single-season setting. *Note: the same correction
   applies to the destination and market-value families, and should be made once in the shared registry.*
2. **Competitive context** — `comp_s{k}` and `club_s{k}` become available for contextual investigation
   and construction, with the working preference against direct identity encoding recorded alongside
   (Part 4.2). A distinct `context_reference_key` role is suggested.
3. **Sub-position** — `pos_primary_s{k}` and `pos_list_s{k}` added as `predictive_input` (Part 4.3).

### 8.3 Confirm the single-season history position

Per 2.8: admit the transfer block in both settings on identical definitions; record explicitly that it is
the only input reaching before the observed season in the single-season setting, alongside `age`; report
the measured pre-window career it implies (**median 5 documented club moves at median age 23**) wherever
a single-season result rests on it; and admit **no** further pre-window career information.

### 8.4 Note the peer-percentile reference procedure, for when it is investigated

Not a decision now. Recorded so §1.6 has a concrete shape when the time comes: the reference is the
**broader relevant player population**, for which `data/_core/s09_u8_rs_panel.parquet` is the natural
candidate (23,706 player-research-seasons, **1,546–2,551 rows per season**, 2015–2025, full metric
block). The constraints that make it leakage-safe: a season's reference uses only that season's rows; no
label from either version touches it; the parameters are frozen and published. This matters because
**MEASURED HERE**, computed inside the classification datasets, GK peer cells fall below the §11 minimum
of 30 in **5 of 6** Version A seasons and **6 of 8** Version B seasons, while DEF, MID and FWD clear it
everywhere.

---

**No EDA was begun, no feature was derived, no statistical selection was performed, no frozen Stage 1
dataset was modified, and no model was trained. Presented for review and approval.**
