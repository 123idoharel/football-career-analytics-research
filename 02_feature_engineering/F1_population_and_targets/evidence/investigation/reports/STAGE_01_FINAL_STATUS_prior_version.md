# Stage 1 — Final Status

**Prepared for approval · 19 December 2026**

This document closes the brief *Stage 1 — Final Decisions and Remaining Verification*. It is the
authoritative statement of the Stage 1 research infrastructure. Where it disagrees with
`STAGE_01_REPORT.md`, `STAGE_01_FINAL_RECONCILIATION.md` or `STAGE_01_APPROVED_CORRECTIONS.md`, this
document is correct and those are superseded for the destination-performance figures; the
classification and market-value figures are unchanged in all four documents.

Work stayed inside `stage_01_data_construction/`. Sagi's handover package was opened read-only and not
modified. No external artifact was published. Stage 2, feature engineering, MALMAS, feature selection,
model training and paid API experiments were not begun.

---

## 0. What changed, in one table

| | before this brief | after |
|---|---|---|
| admitted destination observations | 96,494 | **92,975** |
| distinct players | 47,945 | **47,411** |
| internal first-team / reserve-team movements admitted (U1) | 190 of the 93,165 that met every other condition | **0** |
| observations whose ordering rests on the minutes fallback (U3) | 10,264 (11.0%) | **1,629 (1.75%)** |
| of those, likely to be the wrong endpoint | — | **23** |
| admitted pairs whose destination season window opens before the source's | 1,633 | **56**, every one a dated within-season cross-calendar move |
| admitted pairs whose named endpoint career continuity contradicts | 3,685 | **214**, of which **23** where continuity actually gives a verdict |
| contextual competition labels naming an excluded competition (D4) | 48 | **0** |
| post-transfer-capable valuations inside the predictive allow-list (§6) | 10 column forms | **0** |
| `dst_minutes` / `dst_matches` classified as prediction targets (§7) | yes | **no — eligibility and validation** |
| within-season observations | 714 | **2,568** |
| **Version A classification population** | 2,101 × 4 depths | **2,101 × 4 depths — unchanged** |
| market-value observations | 261,743 | **261,743 — unchanged** |

Two findings drove most of this. The first is the one the brief asked about; the second was not
anticipated by it and is the larger of the two.

---

## 1. U1 — internal first-team / reserve-team movements: **excluded**

### The relationship was verified before the rule was applied

`investigation/k02_internal_moves.py`. Of the 93,165 observations that meet every other admission
condition, **190 are a movement between two levels of one club family**, covering **187 players** and
**93 distinct club pairs**.

| check | result |
|---|---|
| pairs whose normalised base names agree | 190 / 190 |
| pairs sitting at the **same** team level — which would mean a normalisation collision, not a promotion | **0** |
| club pairs corroborated as one club by players holding **both sides inside one season** | 93 / 93 |
| club pairs corroborated by **shared squad members** over the full history | 93 / 93 |
| club pairs with **neither** corroboration | **0** |

The level transitions are: reserve → first 126, first → reserve 51, U23 → first 7, third → reserve 4,
first → U23 2. Every pair is listed in `investigation/out/k02_internal_pairs.csv`, with its
concurrency and shared-squad counts.

### Reserve clubs themselves remain eligible

**2,242 admitted observations involve a reserve, third-team, U23 or youth side. 190 are the internal
movements excluded above; the other 2,052 are genuine *external* transfers and are retained** —
reserve → first 1,317, first → reserve 566, reserve → reserve 78, U23 ↔ first 52, third → first 15,
and smaller groups. `investigation/out/k02_external_reserve_arrivals.csv` lists them. Examples
retained: Borussia Dortmund II → Trabzonspor, Club Brugge II → Lommel SK, Lech Poznań II → Pogoń
Siedlce.

### Cost

190 observations and 187 players; **82 players lose their only observation**. Final admitted
population **92,975**. By position: DEF 79, MID 58, FWD 35, GK 18. By setting: multi 118, single 72.
By evidence: corroborated 80, inferred 70, verified 40. Cross-season 139, within-season 51.

### A coverage limit, measured and reported rather than acted on

The family relationship is read from the club **label**. A reserve side with a level suffix — *Ajax
II*, *Getafe B* — is caught. A reserve side with its own proper name is not, and there is no
adjudicated parent-club crosswalk in the project: `PROJECT_CLUB_ENTITIES.csv` carries a team *level*
but no parent. Measured residual: **14 club pairs, 32 admitted observations** (see U6 below).

---

## 2. U2 — the 450-minute pre-cutoff requirement: **confirmed on all four points**

Approved and retained for cross-season and within-season transfers alike, unchanged, with no separate
within-season threshold. The four confirmations the brief asks for, each tested in
`validation/v03_source_level.py`:

| | confirmation | evidence |
|---|---|---|
| 1 | only eligible pre-cutoff football contributes | exposure is accumulated from `minutes_scope`, the approved-competition minutes; no admitted observation's exposure exceeds the approved minutes of its source season (`U2`), and none falls below 450 (`U1`) |
| 2 | the destination and any other post-transfer club contribute nothing | the destination club is excluded by identity, and for a concurrent move only spells ordered at or before the source count (`U3`) |
| 3 | no independent source-club threshold was introduced | **7,903 admitted observations draw their pre-cutoff exposure from more than one club** — a source-club threshold would have excluded them (`U4`) |
| 4 | different competition calendars remain permissible | **7,068 cross-calendar observations admitted, 7.60%** (`U7`) |

The within-season population is **2,568**, not the 714 reported earlier. The increase is not a relaxed
threshold — the threshold is identical, and the funnel is unchanged: **9,607** candidate pairs sit
inside one competition season, **6,320** of those carry the arrival evidence D2 Rule 1 requires, and
**2,568** clear the 450-minute and eligibility conditions as well. The increase follows from the
chronology correction in §3: once each spell is placed at the time the evidence puts it, a concurrent
move's two endpoints can be identified, where before the inverted sort made the pair unusable.

---

## 3. U3 — the ordering residual: **resolved, not marked**

### 3,772 and 10,264 measure different things

| figure | population it was measured on | what it counts |
|---|---|---|
| **15,148** | the **pre-correction** admitted population (98,742 cross-season arrivals) | arrivals with one endpoint chosen by the minutes fallback |
| **3,772** | the same frame | of those, the ones continuity could not settle — j05 category C. This was a **simulation**: continuity ordering was not yet in the build |
| **10,264** | the **post-correction** build, in which continuity ordering *is* applied | a newly measured set of admitted arrivals still depending on the fallback |

They are not nested and not comparable. Tracked observation by observation
(`investigation/k03_fallback_reconciliation.py`), against the population as it stood when the brief was
written:

- of the 3,772, **1,791 (47.5%) were still admitted**, **1,332 still fallback-dependent**, and
  **1,863 were no longer an arrival at all** — the pair ceases to exist once continuity ordering and
  the conservative club key are applied;
- of the 10,264, **1,364 (13.3%)** came from the 15,148; **8,900** did not, because j04 looked only at
  `gap == 1` pairs while the rebuilt population also admits same-label cross-calendar pairs, and
  because D1 and D4 moved different observations into the admitted set.

### Then the ordering rule itself was found to be wrong

Investigating the residual exposed a defect the brief's framing did not anticipate. Two symptoms:
**1,633 admitted arrivals ran backwards in real time** — the destination's competition season opened
*before* the source's — and **3,685 named an endpoint that career continuity contradicts**, although
the build already applies continuity ordering.

Both have one cause. The sort ranked every **dated** spell ahead of every undated one. A recorded
Transfermarkt arrival date marks the club the player moved **to**, so ranking it first inverts the
pair. Continuity never got the chance to correct it, because a two-club period with one dated club was
treated as already orderable.

`investigation/k04_ordering_rule_test.py` scored four candidate rules against **independent ground
truth**: the 7,949 two-club periods in which Transfermarkt records a transfer from one of the period's
own clubs directly to another, which states the true order outright and is used by none of the rules
being scored.

| rule | correct | accuracy |
|---|---|---|
| **R0 — dated spells first (the previous build)** | 3,473 | **43.69%** |
| **R1 — each spell at its evidenced time (adopted)** | 7,634 | **96.04%** |
| R2 — continuity first, then timing | 7,650 | 96.24% |
| R3 — minutes alone | 3,613 | 45.45% |

By stratum, R0 against R1: both clubs dated 98.8% / 98.8%; **exactly one club dated 4.6% / 95.5%**;
windows differing 53.0% / 94.6%. Where the two rules disagree — 4,287 periods — **R1 is right in
98.5%** of them. R2 is within noise of R1 overall and worse on the strongest-evidence stratum, so R1
was adopted: direct timing evidence first, continuity as the tie-break, minutes below that.

**The adopted rule.** Each spell is placed at the time the evidence puts the player there — his
recorded arrival date at that club where Transfermarkt has one, otherwise the opening of that club's
own competition season, which is the earliest time the record can evidence him being there. This is
what D2 approves: *apply the actual competition season windows and transfer evidence*.

Out-of-scope competitions carry no season window; 181,563 senior club-seasons were affected. They are
never admitted as an endpoint but they do occupy a position in the club history, so their window is
imputed from the median opening of the same (season, calendar format) — otherwise they would be pushed
to the end of every period and corrupt the sequence of the spells that *are* admitted.

### What the correction did

| | before | after |
|---|---|---|
| club-seasons sequenced by the minutes fallback | 39,617 | **13,809** |
| admitted observations depending on the fallback | 10,264 (11.0%) | **1,629 (1.75%)** |
| admitted pairs whose destination season window opens before the source's | 1,633 | **56** |
| admitted pairs whose named endpoint career continuity contradicts | 3,685 | **214** |

The 56 that remain are not errors and are not the same phenomenon. Every one is a **within-season**
move between two leagues on different calendars, carrying a **recorded arrival date** — a player leaves
a European 2019/20 league in August 2019 for a calendar-2019 league that opened in January. The
destination's season *opened* earlier; the player joined it later. No admitted pair has its destination
season **ending** before the source season starts, and no pair has the destination season label below
the source (`v03` T1a, T1b).

### The four questions, on the final population

Of the 1,629 that still depend on the fallback:

- **does the fallback fix the endpoints or only the order of intermediate spells?** For **1,628 of
  1,629 (99.9%)** the *direction* is fixed by the real season windows — the destination season opens a
  full year after the source. Minutes choose only *which club of a multi-club season is the endpoint*,
  never the direction. One observation remains where the windows do not separate the two spells.
- **independent support:** 25 have Transfermarkt evidence for the exact pair, 21 are corroborated by
  career continuity at the other club, 1,559 have the direction certain with the endpoint inferred —
  **1,628 of 1,629 (99.9%) carry at least one independent support**.
- **genuinely unsupported:** **1** — no timing evidence, no Transfermarkt record on either side and no
  continuity on either side.
- **likely wrong:** **23**, where continuity gives a verdict and that verdict contradicts the recorded
  endpoint. These 23 are inside the 1,628 above: their *direction* is supported by the real season
  windows, and it is only the *choice of endpoint club* that the evidence contradicts. (An earlier
  count of 207 came from a looser test that fired even when continuity gave no
  verdict — if the player held both clubs in the adjacent period too, their order is not thereby
  settled. The tightened test mirrors the verdict rule.)

| class | observations | share |
|---|---|---|
| A — the pair is on record at Transfermarkt | 25 | 1.5% |
| B — corroborated by career continuity | 21 | 1.3% |
| C — direction certain, endpoint inferred | 1,559 | 95.7% |
| D — likely wrong | 23 | 1.4% |
| E — wholly unsupported | 1 | 0.1% |

### Recommendation

Retain classes A, B and C: **1,605 observations whose reconstructed relationship is meaningful and
reliable**, which is what the brief asks for. **Exclude D and E — 24 observations, 0.026% of the
population** — because for those the evidence points the other way and retaining them would keep
reconstructions the records contradict. Population effect: 92,975 → 92,951, players 47,411 → 47,403.

The brief says to quantify before making an additional material exclusion decision, so **this is
presented and not applied** (U7 below). Representative observations for every class, with the player's
full surrounding club history, are printed in `investigation/out/k03_run.txt`; the per-observation
classification is `investigation/out/k03_fallback_classification.csv`.

---

## 4. D4 — does the competition fold reach the metric values?

**It does not reach the performance metrics. It did reach 55 contextual labels, now corrected.**

### The structural claim, and the test of it

Every metric-bearing layer is built from `s01_spells`, and `s01` decides whether to open an export file
by its competition: an out-of-scope export is never read. Competition filtering therefore precedes
every aggregation. A structural claim is not evidence, so
`investigation/k01_metric_scope_integrity.py` tests it against the **original competition-level export
files**, on the observations where it would fail most visibly.

| verification | result |
|---|---|
| **V1** competitions present in the metric layer | 131, **0 outside the approved scope**, 0 without an approved tier |
| the export files behind it | 1,290, all approved competitions |
| admitted observations whose **destination** club-season also holds excluded football | 97 (78,372 excluded minutes) |
| admitted observations whose **source** club-season also holds excluded football | 166 (155,945 excluded minutes) |
| eligible player-seasons also holding excluded football | 8,406 |
| **V2** destination **target** values rebuilt from the approved rows alone | **926 of 926 (100%)** |
| **V3** **source slot s1** values rebuilt from the approved rows alone | **1,632 of 1,632 (100%)** |
| **V4** **historical slots s2–s5** rebuilt from the approved rows alone | **45,350 of 45,350 (100%)** |
| **contaminated values found** | **0 of 47,908 comparisons** |
| values where the scope filter genuinely changes the number | **32,846** — the filter is doing real work, not matching trivially |

The verification re-reads the original exports for the 1,849 players whose club-seasons hold approved and
excluded football side by side — 1,771 files, 19,309 competition-level rows, of which 4,409 are outside
the approved scope and must not appear in any stored value.

### The brief's own example, from the original files

`TM596909`, 2024, Vélez Sarsfield:

| competition | status | minutes | matches | file |
|---|---|---|---|---|
| Argentina LPF | **approved** | 2,507 | 26 | `Argentina LPF 2024.csv` |
| Argentina Copa de la Liga | **excluded** | 1,712 | 17 | `Argentina Copa de la Liga 2024.csv` |

| metric | stored | approved rows only | all competitions |
|---|---|---|---|
| Conceded goals per 90 | 0.540 | **0.540** | 0.641 |
| Shots against per 90 | 3.050 | **3.050** | 3.091 |
| Exits per 90 | 0.830 | **0.830** | 0.793 |

The stored value equals the approved-only reconstruction and differs from the mixture, on this case and
on the other two printed in `investigation/out/k01_run.txt`. The two tournaments are separate export
files, so nothing is double counted either — the point established in the previous brief.

### What the fold *did* reach

`comp`, `tier`, `tier_best`, `fmt` and `age` on the arrival rows come from `s06`'s representative fold,
not from `s01`. That representative is the competition carrying the most minutes in the **consolidated**
club-season, in scope or not, and it is chosen by the **player's own** minute distribution across that
season. Both are wrong for a prediction-time field:

- **4** admitted destinations and **44** admitted sources were labelled with a competition outside the
  approved scope;
- which competition a player logged most minutes in is settled by how the season went, not by anything
  knowable when he signed.

**Correction.** The destination environment is a property of the **club's** season, which is public
when the transfer is agreed — the fixture list is known. `ctx_dst_competition`, `ctx_dst_tier`,
`ctx_dst_tier_best`, `ctx_dst_season_format` and their source-side counterparts are now taken from the
club-season itself: the approved competition in which that club fielded the most minutes **across its
whole squad**, never from the individual's own record. `ctx_age_at_transfer` is taken from the source
spell in the approved-scope panel.

This changed **998** destination labels and **1,025** source labels — far more than the 48 out-of-scope
cases, because it also removes the player-specific dependence. **0 dataset rows now carry a
`ctx_dst_competition` or `ctx_src_competition` outside the approved scope**, and no row lacks a
destination tier.

`tier_best` was checked separately and was already clean: out-of-scope competitions carry no tier, so
they cannot lower a minimum — but that was an accident of the mapping, so it was measured rather than
assumed (0 disagreements).

### No aggregation methodology was introduced and the league population is unchanged

131 competitions, the approved duplicate-spell rule, the approved section 7.8 aggregation.

---

## 5. U4 — the Professional Level Index is **unaffected**. Closed.

`investigation/k07_pli_exposure.py` inspects the handover package and the reconstruction scripts
read-only.

| question | answer | evidence |
|---|---|---|
| does the PLI filter competitions before aggregating? | **yes** | `DATA_CONSTRUCTION.md` §6: *"Aggregate only spells in the 131 approved competitions… Filtering the competitions **before** aggregating removes this entirely"*; `p01_pop.py:37` and `p03_panel.py:38` both read `if comp not in SCOPE: continue` **before** the `pd.read_csv` on the next line — an out-of-scope export is never opened |
| does it aggregate player-seasons directly from eligible source rows? | **yes** | §5 spell grain `(pid, season, competition, club)` → §6 `groupby(['pid','season'])`. That is the **only** groupby grain in either script |
| does it use any club-season folding mechanism? | **no** | neither script has a grain containing the club; `club` appears only inside the duplicate-spell `drop_duplicates(['pid','season','comp','club'])` |
| is it affected by the `s06_club_seasons` issue? | **no** | the artefact needs a layer that folds competitions under one club-season and then tests a condition on the surviving label. The PLI has no such layer and no such test |

`s06_club_seasons` exists only inside this Stage 1 directory, to reconstruct a player's ordered club
history for the destination population. Nothing in the PLI reads it; 0 PLI player-season rows are built
from it. Empirically: 629,633 spells in the PLI-equivalent layer, **0** outside the approved scope, so
out-of-scope minutes cannot reach the aggregation — the rows do not exist in the layer being aggregated.

**U4 is closed. No correction needs to be communicated to Sagi for the folding problem.**

### One separate matter found while inspecting — reported, not acted on

`DATA_CONSTRUCTION.md` §7 documents the positional career-carry as carrying *"the player's own **latest
resolved** group across his other seasons"*, and `p01_pop.py:126` / `p03_panel.py:163` implement it as
`groupby('pid').pos.last()` over ascending seasons — the player's **last** resolved season, which for an
early unresolved season is a **future** one. Stage 1 corrected this to a backward-only carry under §9 of
the previous brief. The two constructions therefore diverge:

- Stage 1 eligible player-seasons **427,327**; the PLI gate documents **427,558** — a **231-row**
  divergence;
- Stage 1 carries 132 positional groups, **0 from a later season**.

This is a documentation and reproducibility matter for the PLI owner, not a scope-contamination one.
The brief forbids modifying the handover package, so nothing in it was changed. **U8** below.

---

## 6. Transfer-time economic information — approved and measured on the final population

### Coverage

| | observations | share |
|---|---|---|
| with a valid pre-transfer valuation | **86,423** | **92.95%** |
| without one — **preserved as missing**, never substituted | **6,552** | 7.05% |

The previously reported 124,695 was measured on the wider candidate frame of arrivals, which now stands
at 130,099 with 119,024 valuations. The final admitted figure is 86,423.

### By position and history setting

| position | multi | coverage | single | coverage |
|---|---|---|---|---|
| DEF | 27,356 | 94.66% | 7,287 | 84.66% |
| MID | 21,326 | 95.44% | 5,738 | 86.18% |
| FWD | 19,807 | 95.13% | 5,674 | 85.32% |
| GK | 4,369 | 95.06% | 1,418 | 86.25% |

Single-setting coverage is consistently about ten points lower: a depth-1 observation is a player's
first qualifying season, and Transfermarkt begins valuing players a little later than Wyscout begins
recording them.

### By transfer type

| | observations | coverage |
|---|---|---|
| cross-season | 90,407 | 92.89% |
| within-season | 2,568 | 95.09% |
| cross-calendar | 7,068 | 96.31% |
| same calendar | 85,907 | 92.68% |

### Valuation-to-transfer gap

Median **29 days**; quartiles 14 and 85; 5th and 95th percentiles 3 and 394; maximum 5,001.

| | same day | 1–30 d | 31–90 d | 91–182 d | 183–365 d | 1–2 y | over 2 y |
|---|---|---|---|---|---|---|---|
| observations | 170 | 44,797 | 20,950 | 7,425 | 7,824 | 2,966 | 2,291 |
| share | 0.2% | 51.8% | 24.2% | 8.6% | 9.1% | 3.4% | 2.7% |

**0 valuations are dated after their transfer** — the match is backward-looking by construction.

### What the correction replaced

| | observations |
|---|---|
| whose source season-end valuation **post-dates the transfer** | **15,557** (16.73%) |
| of those, **replaced** by a genuine pre-transfer valuation | **15,215** |
| of those, **not recoverable — left missing** | **342** |
| whose season-end valuation was already at or before the transfer | 60,661 |

### The allow-list no longer exposes a post-transfer valuation

The brief's check found a real defect. `mv_end_eur_s1` — the **source season-end** valuation — was
classified `predictive_input`. Measured against the cutoff on the admitted population: **`mv_end_eur` at
slot s1 post-dates the transfer for 11,552 observations, `mv_start_eur` at slot s1 for 111, and
`mv_end_eur` at slot s2 for 99**; slots s3–s5 are clean on this build.

Carving out only the columns that happen to be clean today is not a guarantee for a frozen
infrastructure, so the rule is stated once and holds by construction: **in the destination objective
the only approved economic input is the pre-transfer valuation, whose date is checked against the
cutoff when it is built. Every season-anchored valuation is anchored to a season boundary, not to the
transfer, and is outside the allow-list for this objective.**

The columns stay in the datasets — an original source column is never removed and **the approved
`mv_end_eur` definition is not overwritten anywhere**; the market-value objective is untouched and
`mv_end_eur` remains its approved anchor. Economic columns now inside the destination allow-list: the
seven `*mv_pre_transfer*` forms, **0 capable of post-dating the transfer**.

No additional economic feature and no valuation-imputation mechanism was introduced.

---

## 7. Destination context and the input specification

The explicit column-role registry replaces the blanket `_s`/`_d` suffix rule. Verifying every admitted
contextual field against the brief's requirement found **three further defects**, all now corrected.

| defect | what it was | correction |
|---|---|---|
| `dst_minutes`, `dst_matches` classified **`target`** | directly contrary to the brief: they "remain eligibility and validation information, not additional prediction objectives" | reclassified **`population_eligibility`** — never an input, never an objective |
| all 18 `ctx_` fields classified **`predictive_input`** | erased the distinction the brief requires between approved raw predictive information and known destination context | the destination environment is now **`known_destination_context`**; the player's own pre-transfer valuation and age remain **`predictive_input`** |
| `ctx_dst_competition`, `ctx_dst_tier`, `ctx_src_competition`, `ctx_src_tier`, `ctx_dst_tier_best`, `ctx_dst_season_format`, `ctx_age_at_transfer` depended on the player's own destination-season activity | the exact class §7 names: "fields whose meaning could depend on multiple competitions, complete destination-season records or subsequent playing activity" | taken from the **club-season, squad-wide**, and from the approved-scope source spell (§4 above) |

### Every `ctx_` field and what establishes it before the transfer

| column | role | established by |
|---|---|---|
| `ctx_dst_club` | context | the destination club itself — the observation is defined by it |
| `ctx_dst_club_level` | context | the club label, read by `clublib` |
| `ctx_dst_competition` | context | the approved competition the destination **club** fielded most minutes in — the fixture list |
| `ctx_dst_tier`, `ctx_dst_tier_best` | context | `leagues.csv`, on that club-level competition |
| `ctx_dst_season_format` | context | `season_windows.csv` — a property of the league |
| `ctx_src_competition`, `ctx_src_tier` | context | the same, on the source side |
| `ctx_tier_change`, `ctx_cross_calendar` | context | derived from the two club-level values; no new information |
| `ctx_same_club_family` | context | the two club labels |
| `ctx_within_season` | context | the two competition season windows |
| `ctx_is_return` | context | the club history **strictly earlier** than this spell |
| `ctx_transfer_evidence` | **validation provenance** | grades our *records*, not the football — never an input |
| `ctx_mv_pre_transfer_eur` / `_date` / `_lag_days` | **input** | the last valuation dated at or before the cutoff |
| `ctx_age_at_transfer` | **input** | the source spell in the approved-scope panel |

All 18 have a documented provenance; 0 do not.

### The six categories the brief requires

| category | column occurrences | roles mapped onto it |
|---|---|---|
| approved raw predictive information | 6,520 | `predictive_input` |
| known destination context | 216 | `known_destination_context` |
| historical structure and availability | 6,236 | `history_structure`, `target_availability` |
| identifiers | 472 | `identifier` |
| eligibility and validation metadata | 876 | `population_eligibility`, `validation_provenance`, `destination_side_not_input`, `prediction_time_unverified`, `predictive_input_OUT_OF_SET` |
| actual prediction targets | 152 | `target` |

**0 unclassified columns.** Every row of `STAGE_01_COLUMN_REGISTRY.csv` now carries an explicit
`in_predictive_allow_list` flag, which is the thing the brief asks about, rather than leaving it to be
inferred from a role name. Verified on the saved datasets: **0 destination-side columns, 0 outcome
columns and 0 post-transfer-capable valuations inside any allow-list.**

No additional contextual or economic feature was constructed. The agreed feature-engineering scope is
retained.

---

## 8. U5 — small classification populations: no action, as instructed

All classification populations, positional groups and thresholds are retained unchanged. The five cells
below 500 observations remain a question for the feature-engineering stage.

---

## 9. Final population reconciliation

### Sequential, each step applied to the survivors of the previous

| step | observations | change |
|---|---|---|
| club-seasons across every competition (`s06`) | 911,079 | |
| senior club-seasons, youth competitions removed | 810,397 | −100,682 |
| **all distinct consecutive club transitions — the starting population** | **304,914** | |
| reaching 900 destination minutes in the **approved** scope (D4) | 136,514 | −168,400 |
| both sides holding football in an approved competition | 130,099 | −6,415 |
| within one season of each other (the primary stratum) | 117,746 | −12,353 |
| meeting D2 Rule 1 — arrival evidence where the spells are concurrent | 114,459 | −3,287 |
| whose source season is an eligible player-season (≥450 min) | 98,792 | −15,667 |
| with ≥450 approved minutes **before** the cutoff (D3) | 93,265 | −5,527 |
| whose positional group resolves from pre-transfer information (D1) | 93,165 | −100 |
| excluding internal first-team / reserve-team movements (U1) | **92,975** | −190 |
| **final admitted observations** | **92,975** | matches `in_primary_dataset` and the saved datasets |

### Final observations and players

**92,975 observations, 47,411 distinct players, 92,975 distinct observation ids.** 0 rows in the
datasets are an internal club movement.

### Positional and history-setting distribution — read from the saved files

| position | multi | single | total | players |
|---|---|---|---|---|
| DEF | 27,356 | 7,287 | **34,643** | 18,776 |
| MID | 21,326 | 5,738 | **27,064** | 16,120 |
| FWD | 19,807 | 5,674 | **25,481** | 14,500 |
| GK | 4,369 | 1,418 | **5,787** | 3,336 |
| **all** | **72,858** | **20,117** | **92,975** | 47,411 |

### Transfer types

| | observations | share |
|---|---|---|
| cross-season | 90,407 | 97.24% |
| within-season (one competition season in real time) | 2,568 | 2.76% |
| cross-calendar (different season formats) | 7,068 | 7.60% |
| a return to a previously held club | 6,986 | 7.51% |
| ordering used the minutes fallback at one end | 1,629 | 1.75% |

Evidence: verified 25,841, corroborated 46,343, inferred 20,791. Season gap: 0 → 5,554, 1 → 87,421.

### Target availability — the 36 approved targets

| position | setting | observations | targets defined | mean present | every target | none |
|---|---|---|---|---|---|---|
| DEF | multi | 27,356 | 10 | 9.997 | 27,348 | 8 |
| DEF | single | 7,287 | 10 | 9.992 | 7,280 | 6 |
| MID | multi | 21,326 | 10 | 9.999 | 21,322 | 3 |
| MID | single | 5,738 | 10 | 9.995 | 5,735 | 3 |
| FWD | multi | 19,807 | 10 | 9.998 | 19,802 | 0 |
| FWD | single | 5,674 | 10 | 9.993 | 5,669 | 0 |
| GK | multi | 4,369 | 6 | 5.991 | 4,359 | 3 |
| GK | single | 1,418 | 6 | 6.000 | 1,418 | 0 |

**23 observations carry no measurable target at all** — destination spells in approved competitions for
which the source supplies minutes and matches but no event metrics (Brazil Serie C, Uzbek Super League,
El Salvador Primera División, Chilean Primera B, Segunda RFEF, Irish Premier Division, 2. HNL, Romanian
Liga II). They cannot serve the objective. **U9** below.

### The D1 redistribution, restated on the final population

The earlier table described 96,555 — an intermediate count, as the brief noted. On the **92,975**
admitted observations, **12,837 (13.81%)** have a pre-transfer positional group that differs from the
destination-season group the previous build used.

| destination-season group ↓ / pre-transfer group → | DEF | FWD | GK | MID | total |
|---|---|---|---|---|---|
| DEF | 32,555 | 982 | 1 | 1,491 | 35,029 |
| FWD | 694 | 20,251 | 1 | 4,023 | 24,969 |
| GK | 0 | 3 | 5,783 | 1 | 5,787 |
| MID | 1,394 | 4,245 | 2 | 21,549 | 27,190 |
| **total** | **34,643** | **25,481** | **5,787** | **27,064** | **92,975** |

### The inventory of all 32 datasets

| family | DEF multi | DEF single | FWD multi | FWD single | GK multi | GK single | MID multi | MID single |
|---|---|---|---|---|---|---|---|---|
| classification_A | 2,417 | 795 | 1,504 | 490 | 405 | 135 | 1,977 | 681 |
| classification_B | 2,293 | 1,431 | 1,444 | 912 | 395 | 255 | 1,826 | 1,156 |
| destination_performance | 27,356 | 7,287 | 19,807 | 5,674 | 4,369 | 1,418 | 21,326 | 5,738 |
| market_value | 76,634 | 20,546 | 50,426 | 15,294 | 15,432 | 4,978 | 61,194 | 17,239 |

**32 datasets, 372,834 rows, 200.2 MB. 0 datasets whose manifest row count disagrees with the file.**

### The three unchanged families

| family | observations | players |
|---|---|---|
| classification A | **8,404** | **2,101** |
| classification B | 9,712 | 3,754 |
| market value | 261,743 | 69,943 |

**Version A is unchanged: 2,101 players at each of the four depths.** Class distribution 6,612 Regular
/ 1,496 Elite / 296 Superstar over the four depths — **1,653 / 374 / 74 per depth**, the corrected
figures.

---

## 10. Final verification

All three suites were re-run on the rebuilt data.

| suite | PASS | FAIL | INFO | output |
|---|---|---|---|---|
| `v01_validate.py` — construction, s01 → s11 | **41** | **0** | 22 | `validation/v01_validate.out` |
| `v02_validate_corrections.py` — the six approved corrections | **114** | **0** | 17 | `validation/v02_validate.out` |
| `v03_source_level.py` — **new**, the source-level checks §10 requires | **34** | **0** | 6 | `validation/v03_validate.out` |

`v03` adds five groups that neither existing suite covered. Each is a direct source-level check, not a
re-reading of a derived column.

- **S — competition scope (S1–S7).** 131 competitions in the metric layer, 0 unapproved, 0 without an
  approved tier, over 629,633 spells; all 1,290 export files behind it are approved competitions; the
  900-minute condition was evaluated on approved minutes (minimum 900); all 92,975 rows' `ctx_dst_`
  and `ctx_src_competition` labels are in scope. **S5 (INFO):** 97 admitted observations whose
  consolidated minutes exceed their approved minutes — that difference is the excluded football, and
  §4 proves it reaches no metric.
- **T — transfer chronology (T1–T9).** No same-season-label pair runs backwards in evidenced time
  (5,554 pairs); no pair has the destination season label below the source; **no pair has its
  destination season ending before the source season starts**; every within-season arrival carries a
  dated arrival and none was sequenced by the minutes fallback; the cutoff never precedes the source
  season opening; the adopted ordering rule re-scores at 96.04% against 43.69% on 7,949 independent
  periods. **T1c (INFO):** 56 pairs open earlier at the destination and 2,623 close no later — the
  expected consequence of two leagues on different calendars, which D2 retains rather than excludes.
- **U — the four §2 confirmations (U1–U7)**, each a separate test, reported in §2 above.
- **P — prediction-time information (P1–P11).** 0 destination-side columns, 0 outcome columns and 0
  post-transfer-capable valuations in any allow-list; `dst_minutes`/`dst_matches` classified
  `population_eligibility`; the destination environment classified `known_destination_context`; every
  admitted positional group resolved from pre-transfer information (90,407 from the source season,
  2,568 from pre-cutoff spells); 132 carried groups, **all from an earlier season**; 0 pre-transfer
  valuations dated after their transfer; 1,117 internal club movements excluded from the arrival frame
  and 0 surviving in the datasets.
- **Y — target correctness (Y1–Y3).** **10,800 of 10,800 stored target values rebuilt from the spell
  layer, 0 mismatches**; `dst_minutes` confirmed to equal the destination **spell**, not the
  destination player-season, with 0 discrepancies. **Y3 (INFO):** the 23 observations with no
  measurable target (U9 below).

Rebuilt: `s07`, `s09`, `s10`, `s11`, the column registry and the input specification. `s01`–`s06` and
`s08` were untouched, so the classification and market-value populations could not move; `k06`
confirms they did not.

`s11_split.py` reports two DIFFs. Both are the approximate test-share expectations (0.1913 and 0.1996
against a stated ~0.2000) compared exactly; no split is outside the 0.15–0.25 band and no row is
unassigned. This is pre-existing reporting behaviour, not a failure.

---

## 11. Outstanding decisions

Nothing below has been applied. Each is presented with the evidence needed to decide.

| | decision | size | recommendation |
|---|---|---|---|
| **U6** | Reserve sides with their own proper name are not caught by the label-based family rule. Measured residual: **14 club pairs, 32 admitted observations** — **9 pairs by name containment with an explicit reserve designator, 26 observations** (Real Madrid Castilla → Real Madrid, Real Madrid C → Real Madrid Castilla, Sevilla Atlético → Sevilla, Juventus Next Gen → Juventus, Hammarby Talang → Hammarby, Osasuna ↔ Osasuna Promesas, and the alias pairs Barcelona B ↔ Barcelona Atlètic and Osasuna B ↔ Osasuna Promesas); **5 pairs by a legal-form token, 6 observations**. | 32 obs | **Exclude the 9 containment pairs (26 obs)** — they are the same relationship U1 excludes. **Do not** extend the legal-form list: it contains genuine false positives (SD Logroñés and UD Logroñés are different clubs, concurrency 0) and would collapse 5,948 club identities to 5,937, moving the whole population. Of the 26, 14 are an alias pair of *one* reserve team (Barcelona B ↔ Barcelona Atlètic, Osasuna B ↔ Osasuna Promesas) rather than a first-team move — a club-identity defect, not a transfer. Both are new club-matching rules, which §10 excludes, so they are tabled. |
| **U7** | 24 fallback-dependent observations are likely wrong (23) or wholly unsupported (1). | 24 obs | **Exclude.** 92,975 → 92,951, players 47,411 → 47,403. |
| **U8** | The PLI's documented and implemented career-carry is forward-looking; Stage 1's is backward-only. The constructions now diverge by 231 player-seasons (427,558 against 427,327). | documentation | **Communicate to the PLI owner.** The handover package was not modified. A rebuild following `DATA_CONSTRUCTION.md` §7 as written will not reproduce Stage 1's eligible population, and the PLI's own positional group for an early unresolved season is decided by a later season. |
| **U9** | 23 admitted observations carry no measurable target in any of their position's approved metrics, because the source supplies no event metrics for those competitions. | 23 obs | **Exclude.** They cannot serve the prediction objective. |
| **U5** | The five classification cells below 500 observations. | — | No action now, by instruction. Carried to feature engineering. |

The three exclusion sets are **pairwise disjoint** — 26, 24 and 23 observations, 73 in all. If U6's nine
containment pairs, U7 and U9 are all approved, the population becomes **92,902 observations**, a further
0.08%. If none is approved it stays at **92,975**. Either way the datasets as they stand are internally
consistent and fully validated; these are refinements, not blockers.

---

## 12. Artefacts

| path | what it is |
|---|---|
| `scripts/s01`–`s11` | the construction chain |
| `scripts/clublib.py` | the conservative club-identity matcher |
| `investigation/k01_metric_scope_integrity.py` | D4 — the metric-scope verification against the raw exports |
| `investigation/k02_internal_moves.py` | U1 — the family verification and the residual |
| `investigation/k03_fallback_reconciliation.py` | U3 — 3,772 against 10,264, and the final classification |
| `investigation/k04_ordering_rule_test.py` | the ordering-rule scoring against independent ground truth |
| `investigation/k05_economics_and_context.py` | §6 and §7 — economics and the `ctx_` provenance |
| `investigation/k06_final_reconciliation.py` | §9 — every final table, read from the saved datasets |
| `investigation/k07_pli_exposure.py` | U4 — the PLI inspection |
| `validation/v01_validate.py`, `v02_validate_corrections.py`, `v03_source_level.py` | the three suites |
| `STAGE_01_COLUMN_REGISTRY.csv`, `STAGE_01_INPUT_SPECIFICATION.json` | the role registry and the per-cell allow-list |
| `manifests/datasets.csv` | the 32 datasets with row counts and hashes |
| `investigation/out/k0*.csv` | every supporting table referenced above |

Stage 2 has not been begun.
