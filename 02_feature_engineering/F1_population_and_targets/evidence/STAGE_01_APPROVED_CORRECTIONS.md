# Stage 1 — Approved Corrections and Final Outstanding Investigations

**Scope** `research/academic_research/full_research/feature_engineering/stage_01_data_construction/`
**Date** 2026-12-18 · Stage 2, feature engineering, model training and paid API experiments were not begun.

> **Superseded for the destination-performance figures by
> [`STAGE_01_FINAL_STATUS.md`](STAGE_01_FINAL_STATUS.md) (19 December 2026).** The round that closed
> U1–U5 replaced the spell-ordering rule, excluded internal first-team/reserve-team movements and
> rebuilt the destination contextual fields, so the destination population in this document (96,494
> observations / 47,945 players) is an intermediate count. The final figures are **92,902 observations
> and 47,375 players**. The classification and market-value populations in this document are unchanged
> and remain correct. The approved corrections themselves, and the implementations described in Part 1,
> all stand; **Part 11** below records the construction rules added afterwards.

---

## 0. What this document reports, and the one correction to make first

Every approved correction in the brief has been implemented, every investigation has been carried out
against the original source records, the affected datasets have been rebuilt, and both validation suites
now pass with no failures. **All 32 datasets exist and reproduce.**

Before anything else, one finding in my previous reconciliation must be withdrawn.

> ### CORRECTION TO MY OWN PREVIOUS REPORT — D4 was misdiagnosed
>
> `STAGE_01_FINAL_RECONCILIATION.md` §9 and decision row D4 claimed that the approved duplicate-record
> rule discards genuine second tournaments — "542,331 minutes, 980 spells", with Argentina's Apertura
> and Clausura recorded as two rows **inside a single export**. **That claim is false.** Reading the
> original files established:
>
> * Across all **1,850** export files, Combined Data contains **37** duplicate (player, club) groups, in
>   35 files. `Argentina LPF 2024.csv` contains **none** — 0 of 928 player-team groups. F. Mancuello
>   (Wyscout 69072) has exactly one row there: 18 matches, 881 minutes.
> * The second Argentine record is in a **different file**, `Argentina Copa de la Liga 2024.csv`
>   (12 matches, 763 minutes for the same player at the same club).
> * `s06_club_seasons` has grain (player, season, club) and **folds a club-season's competitions
>   together**, keeping one representative label, `src_file` and `in_scope` flag while recording the
>   count in `n_comps`. Comparing that fold against the spell layer therefore measures **the other
>   competitions**, not a discard. The "980 spells" are the 980 folded club-seasons whose representative
>   competition is in scope; the "542,331 minutes" are **out-of-scope football that was never admitted**.
>
> The correction has been written into `STAGE_01_FINAL_RECONCILIATION.md` §9 and its decision table, and
> into the docstring of `investigation/i14_duplicate_spells.py`, which is marked superseded.
>
> **Report §F.7 was right all along**: the 11 cases arise because the ≥900 condition was applied to
> `minutes_d`, which sums every competition. **No aggregation rule change is needed, and none was made.**

---

## Part 1 — Approved corrections and how each was implemented

| # | Correction | Where | Status |
|---|---|---|---|
| **§1** | Version A retained unchanged: 2,101 players, four depths, original positional assignments, fixed outcome window, verified labels. Documented distribution corrected to **74 / 374 / 1,653**. | `s05_classification_a.py` | **verified, unchanged** — 35 checks MATCH, 0 DIFF; `class_label_identical_across_depths = 2,101` |
| **§1** | Version B accepted as implemented; earlier counts treated as preliminary measurements. Prediction-time positional assignments retained. The one player with no valid raw professional observations excluded. | `s08_classification_b.py` | **accepted** — populations reported in Part 5 |
| **§2** | Market value framework retained: season basis, `mv_end_eur`, three independent log growth targets, independent target availability, the existing valuation-resolution rule, the 1,127 out-of-scope-valuation observations. | `s03`, `s04` | **retained, unchanged** |
| **§3 / D1** | **Positional group, metric set and target family assigned from pre-transfer information only.** | `s07_destination.py` | **implemented and rebuilt** |
| **§4 / D2** | Rule 1 implemented; **cross-calendar transfers retained**; chronology from actual competition windows, never the season label. | `s07_destination.py` | **implemented** |
| **§5 / D3** | Source eligibility from **pre-cutoff exposure only**; no separate source-club threshold. | `s07_destination.py` | **implemented** |
| **§6 / D4** | Investigated; **no aggregation rule introduced**. ≥900 condition moved onto the approved competition scope. | `j01`–`j03`, `s07` | **investigated; one change, reported below** |
| **§7 / D5** | Conservative club identity: adjudicated identifiers first, exact normalised matching that **preserves team level**; reserve sides in approved senior leagues remain eligible. | `scripts/clublib.py`, `s07` | **implemented** |
| **§8 / D6** | Ordering ambiguity investigated; resolved by **continuity** before any minutes fallback. | `j04`, `j05`, `s07` | **investigated and implemented** |
| **§9** | **Future-dependent positional carry removed.** The carry is now backward only. | `s02_player_seasons.py:136` | **implemented and rebuilt** |
| **§10** | Transfer-time economic field added with its own definition and provenance; `mv_end_eur` untouched. | `s07_destination.py` | **implemented** |
| **§11** | **Blanket `_s`/`_d` suffix rule removed.** Destination context retained and made accessible; destination performance and exposure still excluded. | `s10_assemble.py`, `i15` | **implemented** |
| **§12** | Two-setting architecture retained; destination slot convention documented; no new aggregation, trend or representation mechanism introduced. | — | **retained** |
| **§13** | Affected infrastructure rebuilt; validation extended with the thirteen named checks. | `validation/v02_*` | **114 PASS / 0 FAIL / 17 INFO** |

---

## Part 2 — Investigation results

### D4 — what the records actually are (§6)

The brief asked whether the records come from the same file, whether they are separate competitions or
phases, whether they overlap, and whether one contains the other. Answers, from the exports themselves:

| Question | Answer | Evidence |
|---|---|---|
| Same export file or different files? | **Different files.** | `Argentina LPF 2024.csv` and `Argentina Copa de la Liga 2024.csv` |
| Separate competitions, phases or tournaments? | **Separate tournaments.** The LPF file carries up to **27** league rounds; the Copa file up to **17**. | `j03_containment.csv` |
| Mutually exclusive or overlapping? | **Mutually exclusive.** In 605 shared (player, club) pairs, **0** have identical minutes. | `j02` |
| Does one record already include the other's matches? | **No.** | `j03` |
| Genuine duplicates, alternative exports, or separate observations? | **Separate performance observations.** | `j01`–`j03` |
| How do minutes, matches and metrics differ? | F. Mancuello at Independiente 2024 — LPF 18 matches / 881 min / 77.86% pass accuracy; Copa 12 matches / 763 min / 83.64%. | `j02_eleven_cases_source_rows.csv` |

Across the whole dataset, **52,337** club-seasons span more than one competition at true source grain.
The pairings are ordinary football, not data errors: Eerste Divisie + Eredivisie (605, a promoted or
relegated club), Serie B + Serie C, Championship + League One, MLS + MLS Next Pro, Argentina LPF +
Argentina Reserve League. Of the top 20 pairings, **16 never coincide on minutes** and the remaining 4
coincide on 1–2 club-seasons each.

**Recommendation, and what was done.** No general duplicate-aggregation rule is warranted, and none was
introduced. The only genuine duplicates are the 37 groups, which the existing §4.2 rule already handles.
The one change the finding compels: the ≥900 destination requirement is now evaluated on the **approved
competition scope**, because out-of-scope football must not satisfy an approved condition. This removes
the 11 observations. Nothing is retained on an unverified sum.

**Relation to the Professional Level Index.** The PLI shares `s01`/`s06`'s construction definitions, so
the same grain distinction applies there: a club-season row folds competitions and its `in_scope` flag
belongs to the representative competition only. Any PLI quantity that filters on that flag inherits the
same artefact. **Sagi's handover package was not modified** — this is recorded as a finding for whoever
maintains it.

### D5 — club identity (§7)

| | |
|---|---|
| distinct club labels | 6,024 |
| distinct club identities after conservative matching | 5,948 |
| labels present in the project entity register | 5,921 (98.3%) |
| labels absent from the register | 103 |
| alias groups resolved onto one identity | 75 groups, 151 labels |
| club families holding a first team **and** a lower side | 591, covering 1,614 labels |

The residual collisions are exactly the categories the brief asked about and are **correct** merges:
historical aliases (`B 93` / `B.93`), punctuation and legal-form variants (`Astana II` / `Astana Res.`,
`Club América U18` / `América U18`), and superseded entities (`Ancona 1905` / `Ancona 1905 (OLD)`).

Two false positives in my first draft of the matcher were found and fixed before anything was built:
`B 93` was being reduced to `93` at reserve level because the level token was read anywhere in the
string rather than as a suffix, and `Aldosivi Res.` was read as a first team because the trailing period
defeated the token boundary. `clublib.py` reads the level as a **suffix** and both now resolve correctly.

**A finding the brief's premise did not anticipate.** The first-team/reserve relationship is not only a
matching question. **20,871** player-seasons hold two sides of one club family — and 3,131 hold in-scope
minutes on both. These are **concurrent** first-team and reserve spells, not a sequence: an Estonian
player appears for *Tallinna Kalev* (Meistriliiga) and *Tallinna Kalev II* (Esiliiga A) in the same
calendar year. Ordering such a pair is meaningless, and a "transfer" between them is not a transfer.
**225** admitted arrivals remain between two sides of one family (reserve→first 477 and first→reserve 303
at pair level, before the later filters). They are retained and flagged `ctx_same_club_family`, because
the brief keeps reserve sides eligible; **whether an internal promotion should count as a transfer at all
is left as an open decision** (Part 10).

### D6 — the ordering ambiguity (§8)

Of the 15,148 affected arrivals in the previous build: **11,740** uncertain at the source end only,
**2,780** at the destination end only, **628** at both. In **14,692** the uncertain period holds exactly
two clubs, so the choice is binary.

Four independent sources of evidence were applied:

| Evidence | Result |
|---|---|
| continuity with the adjacent period | confirms 1,955 · **contradicts 7,632** |
| differing competition windows inside the period | 4,023 |
| the exact pair on Transfermarkt record anyway | 2,022 |
| the arrival is a return to a previously held club | 6,330 |

Classifying as the brief asks:

| Category | Count | Share |
|---|---|---|
| 1 — ordering reliably established | 5,431 | 35.9% |
| 2 — endpoint uncertain, transition defensible | 3,769 | 24.9% |
| 3 — reconstruction probably wrong | 5,940 | 39.2% |
| 4 — unresolvable | 8 | 0.1% |

**The brief permits using subsequent observations to reconstruct the historical transfer itself, so the
question is not whether to exclude these but whether the right endpoint can be derived.** Continuity
settles **11,376 of 15,148 (75.1%)**:

| Disposition | Count | Share |
|---|---|---|
| A — confirmed, the minutes fallback happened to be right | 1,710 | 11.3% |
| B — corrected to a different club | 2,684 | 17.7% |
| C — unsettled, retained as inferred | 3,772 | 24.9% |
| D — **not an arrival at all** once ordered correctly | 6,982 | 46.1% |

A real example of category D (TM1000136): 2023 *Getafe B* 88 min and *Getafe* 10 min; 2024 *Getafe B*
1,214 and *Getafe* 33; 2025 *Getafe B* 1,000. The build recorded an arrival *Getafe* (2024) → *Getafe B*
(2025). Continuity shows *Getafe B* is the 2024 period's last club, so the corrected pair is
*Getafe B* → *Getafe B* — **not a transfer**, merely a player in one club's system across three years.

A real example of category B (TM1000187): 2024 *Tallinna Kalev II* 1,497 and *Tallinna Kalev* 479; 2025
*Harju JK* 959. The build named *Tallinna Kalev* the source; continuity names *Tallinna Kalev II*.

**Recommendation, implemented.** Order by Transfermarkt date, then by continuity, and only then by
minutes. This is a population-definition reconstruction; it never enters the predictive representation.
In the rebuilt data **2,634** admitted arrivals are ordered by continuity and **10,264** still rest on the
minutes fallback, each flagged in `src_order_source` / `dst_order_source`.

### §10 — transfer-time economic information

`Values_Transfers_Injuries/market_values.csv` holds a fully dated valuation history (1,563,877 rows
matched to canonical players). The transfer cutoff is the Transfermarkt arrival date where one exists,
otherwise the destination season-window start.

| | |
|---|---|
| arrivals with a transfer cutoff date | 136,030 of 136,039 |
| **carrying a genuine pre-transfer valuation** | **124,695** |
| with none — **preserved as missing** | 11,344 |
| source-season valuations dated **after** the transfer | 25,038 |
| — of those, recoverable from a true pre-transfer valuation | 24,056 |
| — of those, **not** recoverable, left missing | 982 |
| median lag between valuation and transfer (admitted rows) | 30 days |

No post-transfer valuation was substituted, no value was invented, and **`mv_end_eur` keeps its approved
meaning for the market value objective**. No original source column was overwritten.

### §11 — what the `_s` and `_d` columns are

The full inventory is `investigation/out/j09_sd_inventory.csv` (87 distinct columns) and
`STAGE_01_COLUMN_REGISTRY.csv`. Summary of roles:

| Role | Columns | Meaning |
|---|---|---|
| `predictive_input` | 23 | source-spell raw fields, plus the new `ctx_` transfer context |
| `validation_provenance` | 26 | diagnostics and reconstruction helpers; never inputs |
| `population_eligibility` | 15 | decided admission, including destination exposure |
| `known_destination_context` | 9 | destination identity, tier, window and arrival timing |
| `identifier` | 7 | names the observation |
| `destination_side_not_input` | 6 | describes the destination spell after arrival |

**The blanket suffix rule is gone.** A `_d` suffix says *which spell* a field describes, not *when it
became known*. The destination club, its competition, its tier and its season window are fixed by the
transfer agreement and known at the cutoff — and since the objective is to forecast performance **at a
named club**, withholding them would pose a different question. Each field is now classified on its own
provenance, and the destination environment is exposed to feature engineering under an explicit `ctx_`
prefix so nothing depends on reading a suffix:

`ctx_dst_club`, `ctx_dst_club_level`, `ctx_dst_competition`, `ctx_dst_tier`, `ctx_dst_tier_best`,
`ctx_dst_season_format`, `ctx_src_competition`, `ctx_src_tier`, `ctx_tier_change`, `ctx_cross_calendar`,
`ctx_same_club_family`, `ctx_within_season`, `ctx_is_return`, `ctx_age_at_transfer`,
`ctx_mv_pre_transfer_eur`, `ctx_mv_pre_transfer_date`, `ctx_mv_pre_transfer_lag_days`.

`ctx_transfer_evidence` is present but deliberately classified **`validation_provenance`, not an input**:
it grades *our records*, not the football, and admitting it would let a model learn from data provenance.

Post-arrival performance remains excluded. `dst_minutes` and `dst_matches` are retained **solely** for
the eligibility, outcome and validation purposes the brief allows; they are neither inputs nor targets.

### §9 — positional career-carry leakage

**Located exactly.** `s02_player_seasons.py` resolved an unresolved position by taking the player's
**last** resolved season — which for an early season is a **future** one. The carry is now backward only:
the most recent resolved season at or before the row; otherwise the position stays unresolved and the row
is excluded, which the brief prefers to a future-dependent assignment.

| | before | after |
|---|---|---|
| rows resolved by career carry | 363 | 132 |
| **carries importing a LATER season** | **320** | **0** |
| eligible player-seasons | 427,558 | **427,327** (−231) |
| — DEF / MID / FWD / GK | 160,806 / 125,738 / 107,232 / 33,782 | 160,701 / 125,687 / 107,194 / 33,745 |

**The frozen Version A research population is unaffected**: `s05` still returns 2,101 at every depth,
8,404 observations, 35 checks MATCH / 0 DIFF. The downstream effect is confined to the market value and
classification B populations, reported in Part 4.

---

## Part 3 — Representative real observations

| Case | Player | What it shows |
|---|---|---|
| D4 source records | Wyscout 69072 (F. Mancuello), Independiente 2024 | LPF 18 matches / 881 min and Copa 12 / 763 — two tournaments in two files, never equal |
| D6 category D | TM1000136, Getafe | the recorded arrival is not a transfer once continuity orders the period |
| D6 category B | TM1000187, Tallinna Kalev | the source club is corrected from the first team to the reserve side |
| D6 category C | TM100128 | Varzim 2018 → Arda 2019 / Feirense 2019 → Penafiel 2020; nothing adjacent settles the 2019 order |
| D6 category 3 | TM100160 | Dinamo București 2015 → {Rostov, Dinamo} 2016 → Zenit 2017; continuity makes Rostov the source, not Dinamo |
| Concurrency | TM1000138, Schalke 04 | 1,382 min at Schalke 04 II and 119 at Schalke 04 in one season — parallel, not sequential |
| Club matching | `B 93` / `B.93` | an alias pair the previous build reported as a transfer |

---

## Part 4 — Population reconciliation, before and after each correction

**The published 113,744 was never reproduced by the Stage 1 build either.** The pre-correction run
reached **138,144** at that step. The corrected run is reconciled against that, not against a figure no
build has produced.

| | pre-correction | corrected | change |
|---|---|---|---|
| arrival rows after the scope filter | 138,144 | 136,039 | −2,105 |
| **admitted observations** | **101,284** | **96,494** | **−4,790** |
| distinct players | 48,988 | 47,945 | −1,043 |
| gap 0 / 1 / 2 / 3 / 4 / 5+ | 10,433 / 115,286 / 8,317 / 2,422 / 981 / 705 | 12,993 / 110,687 / 8,263 / 2,412 / 980 / 704 | — |

### The sequential reconciliation (each step applies to what survived the previous ones)

| Step | Observations | Change | New in this round? |
|---|---|---|---|
| primary stratum, gap ≤ 1, after corrected sequencing and club identity | 123,680 | — | — |
| after **D2 Rule 1** — within-season arrivals need reliable arrival evidence | 116,676 | −7,004 | **yes** |
| after the source season must be an eligible player-season | 100,699 | −15,977 | no (pre-existing) |
| after **D3** — 450 in-scope minutes accumulated **before** the cutoff | 96,579 | −4,120 | **yes** |
| after **D1** — a positional group resolvable from pre-transfer information | 96,555 | −24 | **yes** |
| after the §9 rebuild of the shared population | **96,494** | −61 | **yes** |

### Where the within-season observations went

| Step | Count |
|---|---|
| pairs inside one competition season in real time | 8,716 |
| carrying a Transfermarkt arrival date at the destination | 1,712 |
| and neither endpoint left to the minutes fallback | 1,712 |
| and the source season is an eligible player-season | 1,712 |
| and **450 in-scope minutes before the cutoff** | 738 |
| and a pre-transfer positional group | **714** |

Of the 1,712 pairs meeting Rule 1, pre-cutoff exposure is 1–449 minutes for **974** and ≥450 for **738**.
This is the direct arithmetic consequence of restricting eligibility to pre-cutoff exposure: a
mid-season move truncates the source spell, so most such spells do not themselves reach 450 in-scope
minutes. **It is also, in a two-club season, indistinguishable from a source-club threshold**, which the
brief asked not to introduce separately. Only 36 within-season arrivals draw exposure from more than one
pre-cutoff club. **This is flagged for decision in Part 10.**

### D1 redistribution — the positional reassignment

Of 96,494 admitted observations, **13,339 (13.8%) sat in the wrong positional dataset.**

| pre-transfer group ↓ / destination-season group → | DEF | FWD | GK | MID |
|---|---|---|---|---|
| **DEF** | 33,784 | 713 | 0 | 1,426 |
| **FWD** | 992 | 21,012 | 2 | 4,423 |
| **GK** | 2 | 1 | 5,910 | 1 |
| **MID** | 1,565 | 4,220 | 1 | 22,503 |

| Dataset | previous | corrected | net |
|---|---|---|---|
| GK | 5,913 | 5,914 | +1 |
| DEF | 36,343 | 35,923 | −420 |
| MID | 28,353 | 28,289 | −64 |
| FWD | 25,946 | 26,429 | +483 |

Small net movement with large churn is the signature of the leak: players reclassified **after** arriving
were being routed by their new role.

### §9 effect on the other objectives

The market value and classification B builds already differed slightly from the published report figures
before this round — that was established in the previous reconciliation — so the comparison below is
**current build against published**, not against the pre-correction build.

| Quantity | published | current | note |
|---|---|---|---|
| MV +1y observations | 240,019 | 241,301 | the gap is largely pre-existing, not caused by §9 |
| MV +2y observations | 190,232 | 191,291 | — |
| MV +3y observations | 148,987 | 149,831 | — |
| MV observations with ≥1 target | — | 261,743 | — |
| Version B Elite, RS1 depths 1/2/3/5 | 814 / 672 / 533 / 286 | 817 / 678 / 541 / 288 | §1 treats these as preliminary measurements |
| Version B Regular, same depths | 2,821 / 2,036 / 1,465 / 676 | 2,818 / 2,030 / 1,457 / 674 | exact mirrors; Superstar unchanged |
| **Version A, all four depths** | **2,101** | **2,101** | **unchanged, as required** |

One check improved outright: `h1_rejected_target_ends_at_or_before_anchor` is now **0** against a
published 14.

---

## Part 5 — The 32 datasets

| Objective | Position | Setting | Rows | Cols | Players | Targets |
|---|---|---|---|---|---|---|
| classification_A | GK | single | 135 | 92 | 135 | 1 |
| classification_A | GK | multi | 405 | 308 | 135 | 1 |
| classification_A | DEF | single | 795 | 192 | 795 | 1 |
| classification_A | DEF | multi | 2,417 | 808 | 837 | 1 |
| classification_A | MID | single | 681 | 192 | 681 | 1 |
| classification_A | MID | multi | 1,977 | 808 | 750 | 1 |
| classification_A | FWD | single | 490 | 186 | 490 | 1 |
| classification_A | FWD | multi | 1,504 | 778 | 578 | 1 |
| classification_B | GK | single | 255 | 83 | 255 | 1 |
| classification_B | GK | multi | 395 | 305 | 194 | 1 |
| classification_B | DEF | single | 1,431 | 183 | 1,431 | 1 |
| classification_B | DEF | multi | 2,293 | 805 | 1,116 | 1 |
| classification_B | MID | single | 1,156 | 183 | 1,156 | 1 |
| classification_B | MID | multi | 1,826 | 805 | 925 | 1 |
| classification_B | FWD | single | 912 | 177 | 912 | 1 |
| classification_B | FWD | multi | 1,444 | 775 | 750 | 1 |
| market_value | GK | single | 4,978 | 96 | 4,978 | 3 |
| market_value | GK | multi | 15,432 | 318 | 4,638 | 3 |
| market_value | DEF | single | 20,546 | 196 | 20,546 | 3 |
| market_value | DEF | multi | 76,634 | 818 | 23,029 | 3 |
| market_value | MID | single | 17,239 | 196 | 17,239 | 3 |
| market_value | MID | multi | 61,194 | 818 | 21,530 | 3 |
| market_value | FWD | single | 15,294 | 190 | 15,294 | 3 |
| market_value | FWD | multi | 50,426 | 788 | 18,394 | 3 |
| destination_performance | GK | single | 1,442 | 204 | 1,422 | 6 |
| destination_performance | GK | multi | 4,462 | 422 | 2,644 | 6 |
| destination_performance | DEF | single | 7,551 | 312 | 7,473 | 10 |
| destination_performance | DEF | multi | 28,345 | 930 | 15,652 | 10 |
| destination_performance | MID | single | 5,958 | 312 | 5,905 | 10 |
| destination_performance | MID | multi | 22,318 | 930 | 13,371 | 10 |
| destination_performance | FWD | single | 5,859 | 306 | 5,784 | 10 |
| destination_performance | FWD | multi | 20,559 | 900 | 11,837 | 10 |

**376,353 rows, 201.9 MB.** Shared population: **427,327** eligible player-seasons, **111,935** players
(DEF 160,701 · MID 125,687 · FWD 107,194 · GK 33,745).

---

## Part 6 — Historical depth, positional and target-availability distributions

**Destination history depth (admitted):** 1 → 20,810 · 2 → 19,277 · 3 → 15,627 · 4 → 12,400 · 5 → 28,380.
Single-setting 20,810 · multi-setting 75,684.

**Destination target availability**

| Position | Setting | Targets | Mean availability | Rows with every target |
|---|---|---|---|---|
| GK | single | 6 | 0.9997 | 1,441 / 1,442 |
| GK | multi | 6 | 0.9988 | 4,454 / 4,462 |
| DEF | single | 10 | 0.9992 | 7,544 / 7,551 |
| DEF | multi | 10 | 0.9998 | 28,339 / 28,345 |
| MID | single | 10 | 0.9993 | 5,954 / 5,958 |
| MID | multi | 10 | 0.9999 | 22,315 / 22,318 |
| FWD | single | 10 | 0.9994 | 5,854 / 5,859 |
| FWD | multi | 10 | 0.9998 | 20,555 / 20,559 |

**Market value target availability** is independent per horizon, as approved: +1y 50,858 single /
190,443 multi; +2y 42,568 / 148,723; +3y 36,180 / 113,651. 14,627 observations have a +3y target but no
+1y target — the independence is real and preserved.

---

## Part 7 — The final input schema per objective

`STAGE_01_COLUMN_REGISTRY.csv` and `STAGE_01_INPUT_SPECIFICATION.json` are regenerated. **14,448 column
occurrences, 1,287 distinct names, 0 unclassified.**

| Role | Occurrences |
|---|---|
| predictive_input | 6,672 |
| history_structure | 6,204 |
| validation_provenance | 436 |
| identifier | 472 |
| population_eligibility | 304 |
| target | 168 |
| known_destination_context | 112 |
| destination_side_not_input | 48 |
| target_availability | 32 |

Approved metric sets unchanged and complete in every cell: **GK 21 · DEF 71 · MID 71 · FWD 68**, 81
distinct. Guarantees re-verified: no approved input is a target or availability field; no cell's
allow-list contains a target; no metric appears outside its position's approved set.

Predictive inputs per cell range from 32 (classification_A GK single) to 423 (destination DEF/MID multi).

---

## Part 8 — Validation checks executed and their outcomes

**`validation/v01_validate.py` — 41 PASS / 0 FAIL / 22 INFO.** Five expectations were updated to the
corrected shared population (427,327 and its positional split), with the reason recorded in the file; no
check was weakened or removed.

**`validation/v02_validate_corrections.py` — 114 PASS / 0 FAIL / 17 INFO.** The thirteen checks §13 names:

| § | Check | Result |
|---|---|---|
| 1 | positional assignment uses pre-transfer information only | PASS (0 from the destination season; 0 unresolved; 0 misfiled) |
| 2 | each dataset carries its own approved metric and target set | PASS (0 missing, 0 foreign, counts match the manifest) |
| 3 | source and destination identity and chronology | PASS (0 same-identity pairs, 0 reversed, 0 gap > 1) |
| 4 | temporal validity from real competition windows | PASS (0 undated within-season; 0 cross-calendar misclassified) |
| 5 | source exposure measured before the cutoff | PASS (0 below 450 pre-cutoff; destination excluded by construction) |
| 6 | no post-transfer economic leakage | PASS (0 valuations dated after the cutoff; `mv_end_eur` untouched) |
| 7 | destination context present, destination performance absent | PASS (all 8 cells carry the context; 0 exposure exposed as context) |
| 8 | no future-derived positional routing | PASS (**0** carries from a later season) |
| 9 | no new aggregation rule | PASS (0 non-unique spells; 0 admitted below 900 in-scope minutes) |
| 10 | all targets resolve from the destination spell | PASS (0 flag disagreements; 0 rows below 900) |
| 11 | allow-list completeness | PASS (0 unclassified columns) |
| 12 | Development/Test consistency | PASS (0 double assignments) |
| 13 | saved dataset integrity and reproducibility | PASS (32 datasets, 0 duplicate observation ids) |

---

## Part 9 — Remaining data limitations

1. **10,264 admitted arrivals still rest on the minutes fallback** for their ordering (down from 15,148
   affected). Continuity cannot settle a period whose adjacent periods share no club.
2. **21,064 arrivals have no positional group resolvable from pre-transfer information** and are
   excluded rather than routed by a later role.
3. **11,344 arrivals carry no pre-transfer valuation**, preserved as missing; 982 of these had only a
   post-transfer valuation available, which was not substituted.
4. **103 club labels are absent from the project entity register** and rest on conservative normalisation
   alone.
5. **Within-season destination observations are now 714**, a research population too small to support
   within-season-specific modelling on its own.
6. **Five classification cells remain below 500 rows** — classification_A GK single (135), GK multi
   (405), FWD single (490); classification_B GK single (255), GK multi (395). **Their populations and
   screening thresholds were not altered**, as instructed; this is carried forward as a question for
   feature engineering.
7. **Transfermarkt arrival dates do not exist for every multi-club period**, which is what makes
   items 1 and 5 unavoidable rather than a processing choice.

---

## Part 10 — Unresolved decisions

| # | Decision | Evidence | Options | My recommendation |
|---|---|---|---|---|
| **U1** | Should an internal move between a first team and its own reserve side count as a transfer? **225** admitted observations, plus 20,871 player-seasons holding both sides concurrently. | `j06_same_family_arrivals.csv`, `j06_concurrent_family_seasons.csv` | (a) retain as transfers, flagged — current; (b) exclude as internal movements; (c) retain but report separately | **(a) for now.** They are correctly identified and flagged `ctx_same_club_family`; the brief keeps reserve sides eligible and I did not want to impose an exclusion it did not authorise. |
| **U2** | Does the ≥450 **pre-cutoff** source-season requirement, applied to a two-club season, amount to the source-club threshold the brief asked not to introduce? It reduces within-season observations from 1,712 to 738. | Part 4 | (a) keep as implemented; (b) lower the bar for within-season observations only; (c) count the whole source season and accept the post-transfer contamination | **(a), but flagged.** It is the literal reading of D3, and (c) reintroduces the leak. If within-season coverage matters, (b) needs explicit approval. |
| **U3** | 3,772 arrivals (category C) remain ordered by the minutes fallback with no corroborating evidence. | `j04`, `j05` | (a) retain as inferred, flagged — current; (b) exclude | **(a).** The brief asks for a broad research population and these are flagged; excluding them costs observations without evidence that they are wrong. |
| **U4** | The PLI shares the `s06` competition-fold definition, so any PLI quantity filtering on `in_scope` inherits the same artefact. | Part 2, D4 | (a) notify the PLI owner; (b) leave as is | **(a).** Sagi's handover package was not modified, per instruction. |
| **U5** | Five classification cells below 500 rows. | Part 9 item 6 | deferred to feature engineering by instruction | **no action now**, as instructed. |

---

## Appendix — Artefacts produced in this round

| Path | Contents |
|---|---|
| `scripts/clublib.py` | the conservative club-identity matcher, shared by investigation and build |
| `scripts/s07_destination.py` | rewritten with D1–D6, §10 and §11 |
| `scripts/s02_player_seasons.py` | §9 backward-only positional carry |
| `scripts/s10_assemble.py` | §11 destination context block |
| `investigation/j01`–`j07` | the six investigations and the sequential reconciliation |
| `investigation/out/j0*.csv`, `j08`, `j09` | every supporting table, including the inventories |
| `validation/v02_validate_corrections.py`, `V02_RESULTS.csv/json` | the thirteen §13 checks |
| `STAGE_01_COLUMN_REGISTRY.csv`, `STAGE_01_INPUT_SPECIFICATION.json` | regenerated, 0 unclassified |
| `data/_core/_pre_correction/` | the pre-correction arrival table and player-season layers, for reconciliation |
| `STAGE_01_FINAL_RECONCILIATION.md` | §9 and decision row D4 corrected in place |

---

## Part 11 — Construction rules added in the final round (19 December 2026)

Four rules were added after this document was first written, each applying a principle already approved
rather than introducing a new methodological decision. Their evidence and population effects are in
[`STAGE_01_FINAL_STATUS.md`](STAGE_01_FINAL_STATUS.md); this part is the methodology record.

### 11.1 Spell ordering — each spell at its evidenced time (`s07_destination.py`)

Within a player-season period, spells are ordered by **the time the evidence puts the player at that
club**: his recorded Transfermarkt arrival date at that club where one exists, otherwise the opening of
that club's own competition season, which is the earliest time the record can evidence him being there.
Career continuity at an adjacent period is the tie-break where two spells share an evidenced time, and
realised minutes rank below that. This is D2 applied as approved — *"apply the actual competition season
windows and transfer evidence"*.

It replaces a sort that ranked every dated spell ahead of every undated one. A recorded arrival date
marks the club moved **to**, so that sort inverted pairs; measured against independent ground truth
(7,949 two-club periods in which Transfermarkt records a move directly between two of the period's own
clubs) it was correct in **43.69%** of cases against **96.04%** for the adopted rule.

Out-of-scope competitions carry no season window, so for ordering purposes only their window opening is
imputed from the median opening of the same (season, calendar format) — 181,563 senior club-seasons.
They remain ineligible as an endpoint; without the imputation they would sort to the end of every period
and corrupt the sequence of the spells that are admitted. No metric, target or eligibility decision uses
the imputed value.

### 11.2 U1 — internal first-team / reserve-team movements are not transfers

`internal_club_move = same_club_family & (club_level_s != club_level_d)`, excluded from
`in_primary_dataset`. Reserve clubs in approved senior competitions remain eligible, and genuine
external transfers involving them remain in the population. 190 admitted observations excluded; 2,052
external reserve-side transfers retained.

### 11.3 Destination context is a property of the club-season, not of the player

`ctx_dst_competition`, `ctx_dst_tier`, `ctx_dst_tier_best`, `ctx_dst_season_format`,
`ctx_src_competition` and `ctx_src_tier` are taken from the **approved competition in which that club
fielded the most minutes across its whole squad** in that season — information the fixture list carries
before the transfer. `ctx_age_at_transfer` is taken from the source spell in the approved-scope panel.

They were previously read from `s06`'s representative fold, which chose the competition carrying the
player's **own** most minutes across the consolidated club-season, in scope or not. That is settled by
how the season went and so is not prediction-time information. This is D4's approved principle —
competition filtering precedes aggregation — applied to the contextual fields.

### 11.4 Season-anchored valuations are outside the destination allow-list

In the destination objective the only approved economic input is the pre-transfer valuation, whose date
is checked against the transfer cutoff when it is built. Every season-anchored valuation — `mv_end_eur`,
`mv_start_eur`, `mv_start_eur_anchor`, `mv_anchor_eur`, at every slot — is anchored to a season boundary
rather than to the transfer and is therefore outside the allow-list for this objective. The columns stay
in the datasets and **the approved `mv_end_eur` definition for market value forecasting is unchanged**;
it remains that objective's anchor.

The rule is stated once rather than as a list of the columns that happen to be clean on this build:
measured on the admitted population, `mv_end_eur_s1` post-dates the transfer for 11,552 observations,
`mv_start_eur_s1` for 111 and `mv_end_eur_s2` for 99, while slots s3–s5 are clean — a distribution that
is a property of this build, not a guarantee.

### 11.5 The column-role registry carries the allow-list explicitly

`STAGE_01_COLUMN_REGISTRY.csv` carries `in_predictive_allow_list` as its own column and a
`brief_category` mapping every role onto the six categories the specification distinguishes: approved
raw predictive information, known destination context, historical structure and availability,
identifiers, eligibility and validation metadata, and prediction targets. `dst_minutes` and
`dst_matches` are `population_eligibility` — never an input and never a prediction objective.

---

## Part 12 — The four final approved decisions (19 December 2026)

Approved under §1 of the final brief and applied in this build. Evidence, population effects and the
assessments that accompany them are in
[`STAGE_01_FINAL_STATUS.md`](STAGE_01_FINAL_STATUS.md); this part is the methodology record.

### 12.1 U6 — internal movements between two NAMED sides of one club

`s07_destination.py` carries `U6_PAIRS`, an explicit list of **nine** club pairs, and
`internal_club_alias_move` excludes an arrival whose two clubs match one of them. These are the same
relationship §11.2 (U1) excludes, in cases where the reserve side carries its own proper name rather
than a level suffix and so cannot be reached by the label-based family rule. Each pair was verified in
`investigation/k02_internal_moves.py` by name containment plus an explicit reserve designator.

It is a **list, not a rule**, so the exclusion is auditable and cannot widen. The five further pairs
that differ only by a legal-form token are deliberately **not** included: that reading produces genuine
false positives (SD Logroñés and UD Logroñés are different clubs, with zero squad concurrency) and
applying it would collapse 5,948 club identities to 5,937, moving the whole population. No broader
club-merging rule was introduced.

**Effect: 26 observations excluded.**

### 12.2 U7 — contradicted or unsupported reconstructions

`s07_destination.py` grades every arrival whose ordering rests on the minutes fallback at one end into
`u3_class`, and `ord_unsupported_or_contradicted` excludes two of the classes:

- **D — likely wrong.** Career continuity gives a verdict and it contradicts the named endpoint: the
  adjacent period intersects the uncertain one in **exactly one** club and that club is the one named,
  so it must have been that period's first (or last) spell instead. Where the intersection holds two or
  more clubs, continuity gives no verdict and nothing is inferred.
- **E — wholly unsupported.** No timing evidence, no Transfermarkt record on either side, no continuity
  on either side, and the season windows do not separate the two spells.

The retained classes are **A** the pair is on record at Transfermarkt, **B** corroborated by career
continuity, and **C** the direction is fixed by the real competition season windows and only the
endpoint club is inferred.

This is a **reproducible rule, not a list of observation ids**: a rebuild re-derives the grading from
the data. It applies the already-approved continuity evidence and the already-approved competition
season windows; it introduces no new evidence source.

**Effect: 24 observations excluded. 1,603 fallback-dependent observations (1.73%) retained, all in
classes A, B or C.**

### 12.3 U8 — the Professional Level Index position-resolution difference

Documented in [`STAGE_01_PLI_POSITION_RESOLUTION_NOTE.md`](STAGE_01_PLI_POSITION_RESOLUTION_NOTE.md).
Sagi's handover package was **not** modified. No construction rule changed.

### 12.4 U9 — observations with no measurable prediction target

`s10_assemble.py` drops a destination observation for which **none** of its position's approved targets
has a measurable value. These are destination spells in approved competitions for which the source
supplies minutes and matches but no event metrics at all (Brazil Serie C, the Uzbek Super League,
El Salvador Primera División, Chilean Primera B, Segunda RFEF, the Irish Premier Division, 2. HNL,
Romanian Liga II). Such an observation cannot serve the prediction objective.

It is applied in `s10` rather than `s07` because target measurability is only known once the targets
have been attached. The approved target sets, the aggregation rule and the competition population are
unchanged.

**Effect: 23 observations excluded.**

### 12.5 The resulting population

92,975 − 26 (U6) − 24 (U7) − 23 (U9) = **92,902 observations, 47,375 players**. The three exclusion sets
are pairwise disjoint. The classification and market-value populations are untouched: `s01`–`s06` and
`s08` were not re-run.

`validation/v03_source_level.py` asserts each decision held — **P11a** (U6), **P11b** (U7), **P10** (U8)
and **Y3** (U9) — and all three suites pass with **192 checks and 0 failures**.

---

## Part 13 — The freeze pass (19 December 2026)

The closing brief asked for six documentation inconsistencies to be resolved, a systematic inspection
of all 32 saved datasets, and the stage to be frozen. **No dataset was rebuilt or modified.** The two
defects found were defects in *metadata about* the datasets and were fixed by correcting the classifier
in `investigation/i15_column_registry.py` and regenerating the registry and specification.

### 13.1 `dst_order_source` was classified as a prediction target

`i15` ended its destination-side branch with a blanket `return 'target'` for anything beginning `dst_`.
`dst_order_source` is a **provenance string** — `'single_club'`, `'transfermarkt_date'`,
`'season_window'`, `'minutes_fallback'`, `'continuity'` — recording how that spell was sequenced. Its
source-side twin `src_order_source` was always `validation_provenance`.

Unfixed, Stage 2 reading the registry would have found **44** destination targets instead of the
approved **36**, one of them a categorical string about our own bookkeeping.

Fixed by classifying it as `validation_provenance` beside its twin, and by replacing the blanket
fallback with `UNCLASSIFIED`, so an unrecognised destination-side column is surfaced rather than
guessed at. Verified: every destination dataset now reports exactly GK 6 / DEF 10 / MID 10 / FWD 10.

### 13.2 `avail_y_*` was classified as historical structure

The availability regex `^avail_(.*)$` returned `history_structure` for every match, which put
*"is this observation's **target** measurable"* in the same category as *"is this **past input**
available"*. That category is one Stage 2 is told it may use. Fixed by returning `target_availability`
when the captured name begins `y_`, and by moving that role out of the brief's "historical structure
and availability" category into "actual prediction targets", where `has_t1`/`has_t2`/`has_t3` and
`n_targets` also now sit.

### 13.3 `available_to_feature_engineering` — a clarification, not a change of rule

`in_predictive_allow_list` only ever flagged **one** role, `predictive_input`: the approved raw
professional, economic and demographic block. It was being read as though it meant "everything feature
engineering may use", which it never did — it excluded the **known destination context** and the
**historical structure**, both known at prediction time and both legitimately needed. A destination
performance model that may not know which club, league or tier the player joined is not a model of
anything.

The registry now carries a second column stating availability in its own right. Three roles are
available (`predictive_input`, `known_destination_context`, `history_structure`); the other seven are
withheld, each for a reason recorded on the row. `STAGE_01_INPUT_SPECIFICATION.json` now carries those
blocks per cell together with `withheld` grouped by reason, while keeping its previous top-level shape
for existing readers.

**The leakage guarantee is now asserted over the wider available set, per cell.** One subtlety had to
be handled: `mv_end_eur` and `mv_start_eur` carry *different roles in different families*, correctly —
the prediction-time anchor in market value and both classification families, a post-transfer valuation
in destination performance. A name-level assertion reported twelve false leaks; the check is keyed by
`(family, position, setting, column)`.

### 13.4 The chronology correction, measured instead of derived

`investigation/m05_chronology_decomposition.py` re-runs the archived pre-correction `s07` against the
current intermediate layers and differences the two admitted populations one relationship at a time.
The previously reported **−5,175** was an arithmetic residual; the measured result is **18,825
relationships removed and 10,526 recovered**, each individually identified and attributed. Its baseline
(101,224) is **not** the historically reported 96,494, because the archive now runs on corrected inputs
— stated explicitly in §3.2a of the final status so the two are not read as one series.

### 13.5 Three figures corrected in the final status document

| was | is |
|---|---|
| minimum market-value observation-to-input ratio **69:1** | **43:1** — GK multi y_3, 6,606 development observations against 154 inputs. The 69:1 figure was the smallest *absolute* population, not the smallest *ratio* |
| **15,488** players moved in both competitive directions | **5,918**. 15,488 counts players appearing in more than one of the three direction *categories* (`direction.nunique() > 1`), which includes upward+same-tier and downward+same-tier. It exceeded the 14,082 upward movers, which was impossible on its face |
| GK single upward **261**, rising to 289 at 720 minutes | **271**, rising to **299**. A transcription error against §9, which had it right |

### 13.6 The Kish effective sample size, qualified

Documented with its assumptions and limits: it is a **lower bound** under a worst-case
within-player correlation assumption, it ignores clustering *between* players entirely, it is blind to
what is being predicted, and it is **not** a degrees-of-freedom count. It is used only to compare two
representations of the same data, and no conclusion rests on its absolute value.

### 13.7 `validation/v04_dataset_inspection.py` — the closing inspection

A fourth validation suite reading the **parquet files** and treating the manifests, registry,
specification and the status document only as the expectation to test against. **41 checks, 41 pass,
0 fail.** Stage 1 now stands at **233 checks across four suites, 0 failures**.

It confirms: the four approved metric sets exactly (GK 21, DEF 71, MID 71, FWD 68) with no dataset
short of its set and none carrying another position's; no historical performance block in any
single-season dataset; correct slot ordering, depth and availability indicators in every multi-season
dataset; three independently attached market-value horizons; all 36 destination targets with their
27 known-context columns; each classification version's own outcome, population and cutoff structure;
the leakage guarantee over the whole available set; and development/test isolation across datasets,
horizons, versions and settings.
