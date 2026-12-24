# Stage 1 — Final Reconciliation, Data Integrity Review and Outstanding Decisions

**Date:** 2026-12-18 **Scope:** `research/academic_research/full_research/feature_engineering/stage_01_data_construction/`
**Status:** investigation complete; six decisions await approval. Nothing was rebuilt and no rule was changed.

> **Superseded for the destination-performance figures by
> [`STAGE_01_FINAL_STATUS.md`](STAGE_01_FINAL_STATUS.md) (19 December 2026),** which reports the final
> population of **92,902 observations and 47,375 players** after the ordering correction and U1, U6, U7 and U9. The
> destination tables here — including the D1 redistribution on 96,555 observations — are intermediate
> counts. The six decisions this document raised are answered there; U4 is closed. The classification
> and market-value figures are unchanged and remain correct.

Sixteen investigation scripts were written under `investigation/`, each saving its checks and evidence
tables to `investigation/out/`. The validation suite was re-run and extended. Two deliverables were
added: `STAGE_01_COLUMN_REGISTRY.csv` and `STAGE_01_INPUT_SPECIFICATION.json`.

| script | what it establishes |
|---|---|
| `i01_classification_a.py` | §1 Version A verified player by player at every depth — 43 checks, 0 failures |
| `i02_club_identity.py` | §6 inventory of the project's existing club crosswalks |
| `i03_club_resolution.py` | §6 resolution through the register's own discriminator; the normalisation's two defects |
| `i04_within_season.py` | §5 the candidate universe, the dating rate, the identifiability categories |
| `i05_season_overlap.py` | §5.1 whether two spells sharing a season label overlap in real time |
| `i06_within_recommendation.py` | §5.2 contamination, direction, four candidate rules costed |
| `i07_source_eligibility.py` | §7–§8 the ladders, the eligibility causes, the four playing-time quantities |
| `i08_ladder.py` | §5/§7/§10 the ladder rebuilt and attributed step by step |
| `i09_published_figures.py` | §7 the remaining published figures; the ordering dependence |
| `i10_classification_b.py` | §2.1–2.3 saved populations, the positional reconciliation, the unplaced player |
| `i11_version_b_justification.py` | §2.1 the control argument, the discrepancy bounded, representative players |
| `i12_market_value.py` | §3 attribution, out-of-scope anchors, all three horizons verified |
| `i13_exposure_grain_leakage.py` | §9/§11/§12/§14 exposure, mixed grain, career carry, cell sufficiency |
| `i14_duplicate_spells.py` | §9 the true cause of the 11 cases, and its full extent |
| `i15_column_registry.py` | §13 the column-role registry and the input allow-list |
| `i16_destination_positions.py` | §10/§12 the positional distributions, and a confirmed leakage defect |

---

## Headline

Eleven of the fifteen questions resolve as **confirmed implementation correctness** or **confirmed
documentation errors in the previous report**. Three resolve as **data-quality limitations** that need a
documented decision. One is a **defect in the built datasets** that I recommend correcting before Stage 2:

> **The destination-performance observations are assigned to a positional dataset by the player's
> position in the DESTINATION season — after the transfer.** `s07_destination.py:233` merges the
> position on `season_d`. 14,090 of 101,284 observations (13.9%) sit in a dataset chosen by
> post-transfer information, and because the positional group selects the metric set, this decides
> which predictive inputs and which targets the observation carries. Market value (0 of 261,828) and
> both classification families are unaffected.

---

## §1 Classification Version A — APPROVED, fully verified

`i01` ran 43 checks against the sixteen preliminary-study pool files. **All pass.**

* 8,404 observations = 2,101 players × 4 depths; every player present at all four depths; no duplicates.
* The player set is identical to the preliminary study's at every depth — 0 in Stage 1 only, 0 in the study only.
* **Positional assignments match at every depth**: 0 differences at RS1, RS1‑2, RS1‑3 and RS1‑5, and the
  dominant-position shares agree to within 1e‑6. The per-depth counts are 795/681/490, 804/664/498,
  801/658/507 and 812/655/499 with GK 135 throughout.
* Research-season definitions are unchanged: 0 differences across all five `rs*_calendar_year` columns.
* Labels agree with the frozen file at every row; no player's label varies across depths.
* **74 Superstar / 374 Elite / 1,653 Regular** confirmed.
* Cutoff compliance: 0 history slots at or after the cutoff, and 0 populated slots carrying no metric value.

The previously incorrect class counts in the methodology are a **documentation error**, as instructed.

## §2 Classification Version B

### 2.1 The Elite/Regular discrepancies — explained and bounded

No per-player Version B labels survive anywhere in the research tree (the sixteen pool files are
Version A: 2,101 rows per depth), so a player-by-player diff is impossible. The implementation is
instead justified by a **control argument**, which `i11` verifies:

> The same code path, given Version A's window, reproduces the frozen Version A labels **exactly** —
> 2,101 of 2,101 identical, 74/374/1,653. The mechanism is therefore the frozen one, and Version B
> changes only the window (`ys[H:H+5]`, eligibility `len(ys) >= H+3`).

The discrepancy itself is structurally sound:

| depth | Elite (pub) | Regular (pub) | Superstar (pub) | single-criterion Elite |
|---|---|---|---|---|
| H=1 | 817 (814) | 2,818 (2,821) | 120 (120) ✓ | 311 |
| H=2 | 678 (672) | 2,030 (2,036) | 118 (118) ✓ | 240 |
| H=3 | 541 (533) | 1,457 (1,465) | 103 (103) ✓ | 190 |
| H=5 | 288 (286) | 674 (676) | 69 (69) ✓ | 94 |

The Elite difference (+19) and the Regular difference (−19) are **exact mirrors**, so no observation
entered or left any population: exactly 19 player-depths sit differently on the Elite/Regular boundary.
Every Superstar count reproduces exactly, which is strong evidence that the evidence inputs are
identical, since Superstar uses the same inputs under stricter thresholds. Against 94–311
single-criterion Elite classifications per depth, the differences are 0.96%–4.21% of the boundary
population.

Representative players whose Elite status rests on one criterion (H=1): A. Rebić (`A_market`),
C. Günter (`PERFORMANCE`), M. Halstenberg (`B_successful_club`), K. Danso (`TOTS_ANY`),
G. Simeone (`GA_ELITE`), M. Hjulmand (`MV_ELITE`), R. Malinovskyi (`ASSIST_TOP_ANY`), M. Uth
(`SCORE_TOP5_ANY`), P. Lienhart (`CS_ELITE`), D. van de Beek (`BDOR_YASHIN_LIST`). Full list in
`investigation/out/i11_elite_examples.csv`.

A sanity cross-check: at H=3 the Version A and Version B populations are the *same* 2,101 players, and
292 of them receive a different class — confirming the windows `ys[5:10]` and `ys[3:8]` genuinely differ.

**Finding: confirmed implementation correctness.** I recommend recording the current counts as
authoritative and noting that the earlier figures cannot be reproduced because their script is lost.

### 2.2 The positional distribution — a documentation error, now fully explained

| | GK | DEF | MID | FWD | total |
|---|---|---|---|---|---|
| §C.3 as published | 255 | 1,455 | 1,161 | 884 | 3,755 |
| `pos_career` in the label table | **255** | **1,455** | **1,161** | **884** | **3,755** |
| the saved datasets | 255 | 1,431 | 1,156 | 912 | 3,754 |

§C.3's figures are the **career position** (`posof` over the whole window) and reproduce exactly. The
datasets use the **approved per-horizon rule of §2.5** — the same rule §1 verified against the original
study at every depth. 411 of 3,754 players (10.9%) fall in a different group under the two rules, the
net flow running DEF→MID/FWD and MID→FWD (crosstab in `investigation/out/i10_position_crosstab.csv`).

**Under the approved methodology the datasets are correct**; §C.3's table should be relabelled as the
career position or replaced with the per-horizon distribution.

### 2.3 The one unalignable player — not an identity failure

Wyscout id **441295** (FWD, Regular, 4 qualifying seasons, window 2021–2023) has **zero club-seasons
anywhere in the club history and zero in-scope spells**. It exists in the frozen classification's own
evidence inputs but has no Wyscout season rows in any competition export, so no canonical key can be
formed and no metric row can be built. No identity mapping was invented. The served population is
therefore 3,754 of 3,755 labelled.

### Saved populations and class counts at every depth

| depth | observations | Superstar | Elite | Regular |
|---|---|---|---|---|
| H=1 | 3,755 | 120 | 817 | 2,818 |
| H=2 | 2,826 | 118 | 678 | 2,030 |
| H=3 | 2,101 | 103 | 541 | 1,457 |
| H=5 | 1,031 | 69 | 288 | 674 |

The datasets hold 3,754 single-history rows (GK 255 · DEF 1,431 · MID 1,156 · FWD 912).

## §3 Market value — APPROVED, all three horizons independently verified

### 3.1 Rule-by-rule attribution

| step | observed | published | difference |
|---|---|---|---|
| resolved valuation cells | 471,138 | 471,472 | −334 |
| full anchor population | 331,707 | 329,443 | +2,264 |
| +1y observations | 241,366 | 240,019 | +1,347 |
| +2y observations | 191,346 | 190,232 | +1,114 |
| +3y observations | 149,882 | 148,987 | +895 |

Attribution, rule by rule:

* **Canonical identity alignment.** 653 canonical keys are built from more than one Wyscout id, serving
  687 anchors. Merging *reduces* the count by 660 player-seasons, so identity alignment cannot explain
  a positive difference — it works against it. 11 anchors are keyed `WY` (no Transfermarkt id).
* **File-based season-window mapping.** `season_windows.csv` holds six rows sharing a (competition,
  season) label across three competitions — Argentina LPF 2016, Argentina Primera Nacional 2016,
  V.League 1 2023. Stage 1 keys the window on the **file**, recovering all 631,646 published windows
  where the label key recovered 629,678. 13,153 valuation cells come from these competitions.
  **All 471,138 cells now carry a window; 0 are missing.**
* **Duplicate valuation resolution.** Already applied in `s03`; 0 unresolved (player, season) pairs remain.
* **Eligibility and scope.** Every anchor in the saved table sits on an eligible player-season. 66,286
  valuation cells take their winning row from outside the common scope, which §4.3 permits because it
  selects on minutes, not scope.
* **Residual.** The differences are uniform at +0.56% to +0.69% in the same direction, consistent with
  the identity re-keying residue recorded in §16 of the methodology. Specific added and removed
  observations cannot be named because no per-observation published file survives — only aggregate
  counts were published. This is a **documentation limitation, not a data defect**.

### 3.2 The 1,564 out-of-scope anchors — permitted, and harmless

The saved table holds **1,127**; the remaining 437 sit among the 69,879 targetless anchors that `s04`
drops, which is the whole of the difference from the published 1,564.

* All 1,127 have the valuation keyed to **the same player and the same anchor season** — the cell is
  keyed `(player, season)`, so a different season is structurally impossible.
* All 1,127 also have an **in-scope spell in that season**: the anchor season remains an approved
  player-season. Only the *valuation's* winning competition lies outside the scope.
* Suppliers are second tiers, reserve leagues and youth competitions — Regionalliga (106), Russian First
  League (93), Colombian Torneo BetPlay (63), Argentina Copa de la Liga (58), Primavera 1 (51), MLS Next
  Pro (41), Danish U19 Ligaen (38).
* Resolution follows the approved §4.3 rule exactly: most minutes wins, then later season end, then
  league name. No temporal or identity inconsistency arises.

**Recommendation: retain them.** They are not excluded, as the brief instructs, and the approved rule
selects on minutes rather than scope by design.

### 3.3 Independent verification — every row, all three horizons

| check | +1y | +2y | +3y |
|---|---|---|---|
| observations verified | 241,366 | 191,346 | 149,882 |
| anchor value ≠ the valuation layer | 0 | 0 | 0 |
| target value ≠ the source cell | 0 | 0 | 0 |
| rows with no source cell at anchor + h | 0 | 0 | 0 |
| log ratio ≠ its own two inputs | 0 | 0 | 0 |
| target dated at or before the anchor season end | 0 | 0 | 0 |

The worst log deviation is 1.88e‑06 — float32 storage resolution, not an arithmetic error. The three
horizons are attached independently: 14,643 observations have a +3y target but no +1y target, and
106,127 the reverse. **No earlier valuation is promoted into a later horizon**: each target is read from
the cell at `(player, anchor season + h)`, so substitution is structurally impossible. The 31,741 cases
where the +2y value equals the +1y value are Transfermarkt repeating a valuation across seasons, which
is legitimate. The approved season-based framework is retained; no date or timestamp condition was added.

## §4 The destination principle

Adopted as stated. The recommendations below exclude unreliable observations where exclusion is
justified and measured, and **do not** reverse-engineer the previously reported 105,855.

## §5 Within-season transfers

### The candidate universe — resolved

| universe (two clubs each ≥450 minutes) | player-seasons |
|---|---|
| all competitions | 18,612 |
| senior universe | 16,349 |
| **senior AND inside the 131-competition scope** | **12,733** |
| senior, in scope, *exactly* two clubs | 12,337 |

§3.4's published 12,988 is the **in-scope** reading (12,733, −2.0%); every other universe is 25–45% away.
The residual 255 is the same order as the identity differences measured in §3.

### The ladder, step by step

| step | within-season | cross-season |
|---|---|---|
| all distinct club transitions | — | 321,440 total |
| destination in scope and ≥900 minutes | 15,449 (pub 15,825) | 116,093 (pub 110,448) |
| **and the source also in scope** | 14,241 (pub 13,318) | **110,448 — reproduced exactly** |
| and an eligible source season | — | — |
| gap ≤ 1, eligible source | 14,241 | 94,735 (pub 92,537) |

Two documentation errors surface here. First, **the published gap distribution belongs to the
"both competitions in scope" step, not the "starting population" step its prose names** — the gap‑1
figure 110,448 reproduces *exactly* at that step. Second, §3 never states the source-eligibility
requirement, yet the published 105,855 is only reachable with it: both in scope + destination ≥900 +
eligible source + gap ≤1 gives **108,976** against 105,855 (+2.9%), the same residual as everywhere else.
Without it the count is 124,689. The published population is therefore structurally reproducible and its
definition is the one Stage 1 implements.

### 5.1 The four identifiability categories

On the 10,433 in-scope within-season arrivals:

| category | arrivals | share |
|---|---|---|
| 1 — dated, and the exact source→destination pair on record | 2,054 | 19.7% |
| 2 — dated, but the pair not on record | 489 | 4.7% |
| 3 — on record, but not datable | 6,659 | 63.8% |
| 4 — neither dated nor on record | 1,231 | 11.8% |

Category 3 is dominated by a structural problem the brief anticipated: **a season label is not a season.**

| | within-season (gap 0) | cross-season (gap 1) |
|---|---|---|
| same season calendar on both sides | 6,521 (62.5%) | 106,448 (92.3%) |
| destination season starts after the source season ends | 0 | 111,254 (96.5%) |
| the two windows overlap | 10,433 (100%) | 4,032 (3.5%) |

3,912 within-season arrivals (37.5%) join competitions on different calendars. The representative case
is TM100001: Ferencváros (NB I, 2021‑07‑01…2022‑06‑30, 443 min) → Talleres Córdoba (Argentina LPF,
2021‑01‑01…2021‑12‑31, 2,843 min). These two "season 2021" spells are largely disjoint, and nothing in
the data says which came first — the move may in truth run Talleres → Ferencváros. **Having a transfer
date does not make such a record temporally valid**, exactly as the brief warns.

Other attributes of the population: 431 arrivals sit in a season with three or more clubs (so an
intermediate spell is neither endpoint); 4,487 are a return to a club the player had been at before;
3,912 span two calendars.

Does the source data genuinely isolate pre-transfer performance? Mostly, but not always. A Wyscout
club-season row is the player's *whole* season at that club, so an A→B→A move inside one season puts
post-transfer football into the "source" spell. **150 arrivals demonstrably did return to the source
club inside the same window.** A further 1,212 (11.6%) have no Transfermarkt move at all inside the
window, so there is no direct evidence of the transition.

### 5.2 Recommended inclusion criteria

Direction can be established — a dated arrival at the destination, with no return to the source — for
2,135 arrivals (20.5%). For the other 8,298 the order rests on the minutes fallback, which §3.4 forbids.

| rule | arrivals | players | cross-calendar | returned to source | no TM move | total population |
|---|---|---|---|---|---|---|
| Reading A, as built | 2,542 | 2,411 | 684 | **150** | 17 | 101,284 |
| Reading B, all admitted | 10,432 | 9,224 | 3,911 | **150** | 1,212 | 109,174 |
| **RULE 1 — direction known** | **2,135** | **2,043** | 581 | **0** | **0** | **100,877** |
| RULE 2 — direction known and same calendar | 1,554 | 1,504 | 0 | 0 | 0 | 100,296 |

**Neither current reading is recommended.** Reading A admits 150 observations whose source spell
demonstrably contains post-transfer football and 17 with no transfer evidence at all; Reading B admits
1,212 undocumented transitions and 3,911 whose ordering is a calendar coincidence.

> **Recommendation: RULE 1.** Admit a within-season arrival only where a Transfermarkt date places the
> arrival at the destination inside the season window *and* the player did not return to the source club
> inside that window. This costs 407 observations against Reading A (0.4% of the total population) and
> removes every observation with known contamination or no evidence. RULE 2 is the conservative
> alternative; it additionally drops 581 cross-calendar arrivals whose ordering, though dated, rests on
> two non-overlapping season definitions. I prefer RULE 1 because the date itself establishes the order
> in those 581 cases, and flagging the calendar mismatch preserves the information for sensitivity
> analysis without discarding the observation.

## §6 Club identity matching — the existing infrastructure, measured

The project's club-identity work exists and is substantial:

| source | rows | content |
|---|---|---|
| `live_enrichment/datasets/TM_WYSCOUT_CLUB_MAPPING.csv` | 4,220 | `tm_club_id` → `project_club_entity_id`, with `trust_level` (3,188 VERIFIED_HIGH / 1,032 HIGH), `country_agrees` (4,080), and an `expert_review_result` (2,708 CONFIRMED_ALIAS_OR_REBRAND, 955 CONFIRMED_SAME_ENTITY, 528 REQUIRES_REVIEW, 29 ENTITY_NOT_FOUND) |
| `live_enrichment/state/club_mapping/evidence/PROJECT_CLUB_ENTITIES.csv` | 55,591 | entity labels, 55,661 variant spellings, country, team level, competition lists |
| `transfermarkt_data_refresh/updates/2026-11-30_233341/snapshots/TM_REFRESH_clubs.parquet` | 8,846 | `club_tm_id` with `club_type_id` (7,588 first team, 554 reserve, 264/209/68 youth levels) |

**Stable identifiers exist on both sides**: `transfers.csv` carries `from_club_id` and `to_club_id` as
Transfermarkt club identifiers on all 1,147,966 rows, and the crosswalk is adjudicated and expert-reviewed.
Previous transfer investigations in the project used these identifiers, which is why their dating and
verification rates were higher than name matching achieves.

### But the crosswalk cannot reach this study's population

Resolving the way the register intends — on `(label, competition)`, since it deliberately splits a shared
label by country and supplies `project_club_competitions` for exactly this purpose:

| step | result |
|---|---|
| (club, competition) pairs in the club history resolved to one entity | 2,727 of 8,062 (33.8%) |
| — resolved by label + competition | 1,841 |
| — label unique | 886 |
| — label shared, no competition match | 3,674 |
| — ambiguous even with the competition | 1,542 |
| — label absent from the register | 119 |
| in-scope club-seasons resolved | 90,988 (14.5%) |
| arrivals with **both** endpoints resolved | 4,492 (3.3%) |
| distinct TM club ids in transfers present in the crosswalk | 4,178 of 43,189 (9.7%) |
| project entities the arrivals need, present in the crosswalk | 364 of 934 (39.0%) |
| **arrivals whose both endpoints the crosswalk covers** | **1,085 (0.79%)** |

The crosswalk was built for the live serving layer — current clubs — and the entity register's
competition lists are current, not historical. Neither reaches an eleven-season historical population.

### Where it does reach, it is decisively better

On those 1,085 resolvable arrivals: identifier matching confirms the exact source→destination pair for
**689 (63.5%)**, while name matching confirms **245 (22.6%)**. The disagreements run 446 identifier-only
against 2 name-only. **Name matching is a conservative lower bound, not a source of false positives** —
which is exactly how the published report characterised its own verified rate.

### The name normalisation has two measurable defects

1. **It collapses reserve sides onto their first teams.** The Stage 1 normalisation strips `II`, `B`,
   `U19`, `U21`, `U23` and `Reserves`, merging 1,289 club labels into 577 groups, of which **569 merge
   clubs the register proves distinct** and **517 join a reserve or youth side to its own first team**.
   Keeping the team-level tokens reduces this to 120 labels in 60 groups. Worst cases include
   `leon` (León · León U23 · AC Leon · Club León U19 · Club León U23) and `vitoria guimaraes`
   (Vitória Guimarães · II · U23 · U19).
2. **3,146 admitted arrivals touch a reserve or youth side** (2,732 at the source, 1,757 at the
   destination). Real admitted examples: `Getafe (La Liga) → Getafe B (Segunda RFEF)` marked **verified**;
   `Porto II (Segunda Liga) → Porto (Primeira Liga)`; `Real Zaragoza (La Liga 2) → Real Zaragoza B`.
   Under the current normalisation both directions of a first-team/reserve pair normalise identically, so
   the matcher cannot tell promotion from demotion.

Transfer-status pseudo-clubs are handled correctly: `s07` excludes the five ids behind *Without Club*,
*Retired*, *Unknown* and *Career break* by id, removing 89,551 transfer rows from the evidence base.

> **Recommendation.** (a) Adopt the **team-level-preserving normalisation** — stop stripping II / B /
> U-level / Reserves tokens. This removes 517 of 577 collision groups and costs coverage only where the
> collision was wrong. (b) Use the adjudicated crosswalk as a **validation instrument** rather than the
> primary matcher, since it covers 0.79% of arrivals; where it reaches, it confirms that name matching
> under-counts rather than over-counts. (c) Flag reserve↔first-team transitions as their own category
> (3,146 arrivals) rather than treating them as ordinary transfers. (d) **Do not introduce permissive
> fuzzy matching.** Measured effect on the within-season dating rate: the Stage 1 matcher orders 11,079
> of the §3.4 candidates (67.8%), the team-level-preserving matcher 10,120 (61.9%); the published 84.39%
> is reachable by neither, and the gap is the price of not collapsing distinct clubs.

## §7 Cross-season transfers

The cross-season population is the reliable backbone: **96.5% are clean consecutive moves** (the
destination season begins after the source season ends), no arrival runs backwards in time, and no real
gap exceeds 400 days. Only 4,032 (3.5%) have the destination season starting before the source season
ends, and all of them are cross-calendar.

The transition from the initial to the final eligible population:

| step | arrivals |
|---|---|
| in scope, destination ≥900 minutes | 115,286 |
| **and an eligible source season** | **98,742** (the brief's 98,741, +1) |
| lost at the source-eligibility step | 16,544 |

**Reliability of inferred transitions.** This is where the cross-season stratum has a real weakness.
Because adjacency is computed over an ordered sequence of club-seasons, the identity of the "last club
of the source season" and the "first club of the destination season" depends on the within-season
ordering, which for an undated multi-club season falls back to minutes.

* **15,148 admitted arrivals (15.0%) have their sequence set by the minutes fallback** at one end —
  12,368 at the source, 3,408 at the destination. All 15,148 are cross-season; by construction none are
  within-season under Reading A.
* Only **85.8%** of the arrival set is produced by both the alphabetical ordering the published chain
  used and Stage 1's date-first ordering. 2,093 Stage 1 arrivals appear *reversed* under alphabetical
  ordering, 326 of them admitted.

Where the recorded source club is not in truth the last club of the source season, the transition crosses
an unobserved intermediate club — precisely the relationship the brief says must not be assumed.

> **Recommendation.** Retain these arrivals — a reliably inferred Wyscout transition does not need an
> explicit Transfermarkt record — but **record the 15,148 as a declared reliability stratum** via the
> existing `src_order_inferred` / `dst_order_inferred` flags, so Stage 2 can report sensitivity with and
> without them. Stage 1's date-first ordering is strictly better than the alphabetical ordering the
> published chain used and should be kept.

## §8 Source-season eligibility — the relaxation would recover six observations

The two figures have different denominators:

* **16,545** = arrivals lost at the source-eligibility step on the in-scope, destination-≥900 population
  (16,544 cross-season + 1 within-season). This is the figure `i07` reproduces exactly.
* **21,308** = §F.6's figure, measured on the pre-scope arrival population (15.4% of 138,144).

### 8.1 The causes, counted separately

| cause | arrivals | share |
|---|---|---|
| total in-scope minutes in the source season below 450 | **16,544** | 100.0% |
| eligible by re-derivation (identity or career carry) | 1 | 0.0% |
| no in-scope spell in the source season | 0 | — |
| position unresolved | 0 | — |
| identity exclusion | 0 | — |
| competition or season ineligibility | 0 | — |

15,401 distinct players. The single re-derivation case is TM77206, season 2017 (Tigres, Colombian
Primera A, 400 minutes at the club, 1,485 in scope). There are **no** unresolved-position, identity or
competition-eligibility exclusions, because the arrival construction already required both competitions
to be in scope. Describing these collectively as "an ineligible source season" was accurate but
uninformative; the single cause is insufficient minutes.

### 8.2 The four playing-time quantities, distinguished

| quantity | cross-season (98,742) | within-season (10,432) |
|---|---|---|
| source-club minutes, median | 1,575 | 707 |
| total in-scope player-season minutes, median | 1,737 | 2,196 |
| minutes at other clubs in the source season, median | 0 | 1,312 |
| arrivals whose source club spell is below 450 | 7,219 (7.3%) | 3,825 (36.7%) |
| — of those, below 270 | 5,218 | 2,689 |

**The leakage the brief asks about is real and measurable.** For a within-season arrival the source and
destination spells share a season label, so the destination spell's minutes count toward the
consolidated player-season that establishes eligibility:

> **3,734 of 10,432 within-season arrivals (35.8%) qualify as having an eligible source season ONLY
> because the destination spell's minutes are counted.** In 3,730 of those the source club spell alone is
> below 450. Post-transfer playing time is establishing the sufficiency of pre-transfer information,
> which §8.2 forbids.

Under Reading A the admitted within-season population is 2,542, so the affected subset is a fraction of
that; under Reading B it is the full 3,734.

### 8.3 Recommended rule

An "informative source spell" relaxation was measured against all 16,545 exclusions:

| relaxation | recovered |
|---|---|
| in-scope source spell ≥450 minutes | **6** |
| ≥600 minutes | 4 |
| ≥900 minutes | 0 |
| ≥450 minutes *and* a resolvable position | **0** |

All six have an unresolved position and so could not be assigned to a positional dataset at all.

> **Recommendation: keep the eligible-consolidated-player-season requirement.** There is nothing to
> recover: the excluded seasons are genuinely uninformative (the representative case carries 98 minutes
> in total). No new source-minute threshold is introduced. Separately, **exclude post-transfer minutes
> from the source-season eligibility arithmetic for within-season arrivals** — this is not a new rule but
> the correct application of §8.2, and it is a consequence of whichever within-season rule is approved in
> §5.2.

## §9 Destination exposure — the premise was wrong; the real cause is the duplicate-record rule

> **CORRECTED 2026-12-18 — this section's diagnosis was itself wrong.** The investigation the
> subsequent brief required (`investigation/j01`–`j03`) refuted it from the original export files, and
> the corrected finding is recorded in `STAGE_01_APPROVED_CORRECTIONS.md` §D4. In short:
>
> * **There is no duplicate-record problem.** Across all **1,850** export files the whole of Combined
>   Data contains **37** duplicate (player, club) groups, in 35 files. `Argentina LPF 2024.csv` contains
>   **none** — 0 of 928 player-team groups.
> * **The Apertura/Clausura claim below is false.** The two records are in **two different files**
>   (`Argentina LPF 2024.csv` and `Argentina Copa de la Liga 2024.csv`) and are two genuinely different
>   tournaments: up to 27 league rounds against up to 14 cup games, with **no** player's figures equal
>   between them in 605 shared (player, club) pairs.
> * **The real mechanism** is that `s06_club_seasons` has grain (player, season, club) and folds a
>   club-season's competitions together, keeping one representative label, `src_file` and `in_scope`
>   flag while recording the count in `n_comps`. Comparing that fold against the spell layer measures
>   the OTHER COMPETITIONS, not a discard. The 980 "spells that lost minutes" are the 980 folded
>   club-seasons whose representative competition is in scope; the "542,331 minutes discarded" are
>   **out-of-scope minutes** that were never admitted in the first place.
> * **The 11 cases** therefore arise exactly as report §F.7 originally said: the ≥900 condition was
>   applied to `minutes_d`, which sums every competition, so out-of-scope football satisfied an approved
>   condition. Applying the condition to in-scope minutes removes them.
>
> The claims in the rest of this section are retained only as the record of the superseded reading.

The 11 arrivals do **not** reach 900 minutes with out-of-scope minutes. Every one is an **Argentina LPF
2024** club-season **entirely inside the approved scope**, with **zero** out-of-scope minutes.

The real cause is the approved duplicate-record rule of §4.2. Where a competition splits one labelled
season into two tournaments inside a single export — Argentina's Apertura and Clausura — the second
tournament is not a duplicate record but a genuine second spell, and keeping only the row with the most
minutes discards it.

| | |
|---|---|
| spells that lost minutes to the rule | 980 |
| total minutes discarded | **542,331** |
| total matches discarded | 7,646 |
| distinct players affected | 973 |
| distinct (competition, season) affected | 27 |
| median share of a spell's minutes lost | 24.3% (p75 38.0%, p95 47.8%) |

| competition | spells | minutes | seasons |
|---|---|---|---|
| Argentina LPF | 421 | 254,270 | 2016, 2024 |
| Portuguese Liga 3 | 135 | 146,651 | 2021 |
| Eerste Divisie | 120 | 27,756 | 2018 |
| Scottish Championship | 52 | 11,514 | 2018 |
| Belgian First Division B | 46 | 21,568 | 2018 |
| Colombian Primera A | 19 | 8,261 | 2021 |
| Argentina Primera Nacional | 16 | 10,053 | 2016 |

Consequences: 861 eligible player-seasons carry discarded minutes (median loss 399 minutes);
**31 player-seasons are excluded from the shared population entirely** (below 450 on kept minutes, at or
above 450 when summed); and the **11 destination observations** are those whose kept club minutes fall
below 900 although the summed spell reaches it — e.g. TM96313 at Independiente 2024, 1,644 minutes
summed against 881 kept.

The out-of-scope minutes question itself resolves cleanly: **no out-of-scope minutes enter any target**,
and the target base never exceeds the club spell.

> **Recommendation: report for approval, do not act unilaterally.** The approved rule does not
> adequately address a competition that records two tournaments under one season label, and a rule that
> distinguished a genuine second spell from a duplicate record would be a **new processing rule**, which
> §15 forbids me to introduce. The occurrence is quantified above. The 900-minute condition remains a
> measurement-eligibility condition, not a prediction target; **I recommend retaining all 11
> observations** and flagging them, since their club spells do satisfy the condition on the full record.

## §10 Destination positional mapping

The approved §2.5 mapping is retained throughout; the operational mapping was never adopted. On
identical populations, with only the population varying:

| population | GK | DEF | MID | FWD | resolved |
|---|---|---|---|---|---|
| §F.4 as published | 9,613 | 44,387 | 42,146 | 29,571 | 125,717 |
| gap ≤1, position from the spell layer | 7,753 | 45,133 | 37,152 | 35,367 | **125,405** |
| gap ≤1 and an eligible source season | 6,434 | 40,112 | 32,185 | 30,338 | 109,069 |
| **admitted (reading A)** | **6,076** | **37,405** | **29,886** | **27,917** | **101,284** |

The two in-house positional resolutions — the eligible player-season panel and the spell layer —
**agree on 109,069 of 109,069 overlapping arrivals, with zero disagreements**, confirming the mapping is
applied consistently. §F.4's *total* reproduces to within 0.25% on the gap≤1 population, and DEF to
within 1.7%, but GK, MID and FWD differ by 11–20%. The population is therefore the same and the
**mapping is not** — §F.4's distribution did not come from the approved academic mapping. Per the brief,
the approved mapping stands and **§F.4's table is a documentation error to be corrected**.

**How prediction-time position is determined — and a defect.** It should be, and for three of the four
families is, the position of the last season observed before the cutoff. For destination performance it
is not:

> `s07_destination.py:233` merges the position on `season_d`. **All 101,284 admitted observations match
> the DESTINATION season's position; only 87,194 (86.1%) match the source season's.** 14,090 observations
> (13.9%) are assigned to a positional dataset using post-transfer information — 3,295 in the
> single-history datasets (15.0%) and 10,795 in the multi (13.6%).

The flows are substantial: MID→FWD 4,455, FWD→MID 4,701, DEF→MID 1,498, MID→DEF 1,640, FWD→DEF 1,042,
DEF→FWD 747. Market value is clean (0 mismatches of 261,828 — the anchor season's position is used), and
both classification families use the verified per-horizon rule.

## §11 Historical representation — behaves as designed

`s1` is the **source-club spell**; `s2`–`s5` are the preceding qualifying **player-seasons**. Verified on
the destination datasets:

* No row has two history slots pointing at the same season, and no slot is at or after the source season.
  **Depth counts distinct qualifying seasons and never counts two spells in one season as two.**
* `n_obs_seasons` distributes 2 → 7,390, 3 → 6,152, 4 → 4,941, 5 → 11,312; slot occupancy falls
  100% / 75.2% / 54.5% / 38.0% across s2–s5.
* **The mixed grain is visible and deliberate.** For 83,943 admitted arrivals (82.9%) the source club
  spell *is* the whole source season, so s1 and the player-season coincide. For 17,203 the source season
  holds more than the source club — 100% of within-season arrivals (by definition) and 14.8% of
  cross-season ones. In total **19,902,336 minutes of football at earlier clubs inside the source season
  are omitted from s1.**
* That omitted information **is not lost**: it remains in the retained `s02` player-season layer and in
  the `s01` spell layer, so a later stage can recover it if approved.

Behaviour by case: *cross-season* — s1 is the club the player left, s2–s5 his earlier qualifying seasons;
*within-season* — s1 is the pre-transfer spell only, and the rest of that season (the earlier clubs) is
omitted; *multi-club before the transfer* — only the immediately preceding club enters s1; *gaps* — the
gap columns g1–g4 record them and slots stay empty, never zero; *returns* — a return to a previous club
is flagged (`is_return`) and the earlier stay occupies its own slot.

**No redesign is proposed.** The omission is a documented property, not a defect.

## §12 Temporal leakage and positional career-carry

**Career carry.** 363 eligible player-seasons take their position from career carry, **320 of them from a
LATER season**. Across all 32 datasets, **211 observations** sit on a career-carried source season:

| family | observations on a career-carried season |
|---|---|
| market value | 120 |
| destination performance | 88 |
| classification B | 3 |
| classification A | 0 |

Distinguishing the five impacts the brief asks about:

1. **Observation eligibility** — affected: without a resolved position the player-season is not eligible
   at all, so the carry is what admits these 363 seasons.
2. **Positional dataset assignment** — affected for all 320 later-resolved cases: a future season decides
   which representation receives the observation.
3. **The positional metric set** — affected, and this is the material consequence: the group determines
   which 21/71/71/68 metrics are measured, so future information selects the input columns.
4. **A predictive input column** — not affected: the position is stored as an identifier, and
   `STAGE_01_INPUT_SPECIFICATION.json` contains no positional field.
5. **Historical-slot construction** — not affected: slots are keyed on season and club, independent of position.

So the brief's warning holds: even as metadata, using future information to decide which representation
receives an observation does introduce leakage, through (2) and (3). **No new position-resolution rule is
introduced here.**

**Economic and contextual information for within-season observations.** The season-end valuation of a
*shared* season label is dated after the transfer by construction, because the label spans the whole
season. 2,181 of the 2,542 admitted within-season arrivals carry a season-end valuation on the source
season, and 2,044 carry a season-start valuation. The season-end valuation definition for **market value
forecasting remains unchanged**, as instructed. For **destination prediction** the finding is reported
without acting: a source-season economic observation can contain post-transfer information for a
within-season arrival, and a season-start valuation would be pre-transfer by construction. No new
valuation-selection rule is introduced.

## §13 Column-role registry — delivered

`STAGE_01_COLUMN_REGISTRY.csv` classifies **all 14,016 column occurrences** (1,233 distinct names) across
all 32 datasets. **Zero remain unclassified.**

| role | occurrences |
|---|---|
| `predictive_input` | 6,504 |
| `history_structure` | 6,204 |
| `identifier` | 496 |
| `validation_provenance` | 300 |
| `population_eligibility` | 232 |
| `target` | 168 |
| `destination_side_not_input` | 80 |
| `target_availability` | 32 |

The fields the brief names explicitly are classified as it requires: `dst_minutes` and `dst_matches` as
**targets** (exposure inside the outcome season), transfer evidence and the ordering indicators
(`transfer_evidence`, `src_order_inferred`, `dst_order_inferred`) as **validation provenance**, and the
destination spell identifiers as **identifiers**. All are necessary for population construction and
validation and none is a permissible predictive input.

A principled suffix rule now governs the destination datasets: every `_s` field is source-side and
available at the cutoff; every `_d` field describes the outcome season and is never an input. This caught
`age_d`, `n_comps_d` and similar fields that a name-pattern filter would have passed.

`STAGE_01_INPUT_SPECIFICATION.json` gives the **explicit allow-list per cell** (e.g. `classification_A |
DEF | multi` → 400 approved inputs of 809 columns). Verified:

* **0** allow-listed columns are a target or target-availability field.
* **0** cells have a target in their allow-list.
* **0** metric columns appear outside their position's approved set.
* **Every approved metric is present in every cell** (GK 21 · DEF 71 · MID 71 · FWD 68, 81 distinct).

Stage 2 should read its inputs from this specification rather than from prohibited-name patterns.

## §14 Population sufficiency — 5 of 32 cells fall short

Measured on the **actual Development observations**:

| cell | Development rows |
|---|---|
| classification_A · GK · single | **110** |
| classification_A · GK · multi | **330** |
| classification_A · FWD · single | **398** |
| classification_B · GK · single | **211** |
| classification_B · GK · multi | **319** |

All 8 market-value cells (3,990–61,264) and all 8 destination cells (1,199–23,766) are comfortably above
500, as are the remaining classification cells (553–1,981). Four of the five shortfalls are goalkeepers,
whose populations are structurally small.

Per the brief, **no threshold, architecture or positional group is changed.** This is a documented
question for the feature-engineering stage: statistical screening that requires 500 valid observations
cannot be run in these five cells and will need an alternative there.

## §15 Final validation and reporting

The validation suite was re-run and extended. **Critically, the §9.5 classification-label check had never
executed**: it was guarded by a test for a `wy` column that the classification datasets do not carry, so
`CA` was `None` and the check was silently skipped. It now joins the frozen file through the spell
layer's own `wy → pid` pairs and runs unconditionally, and a parallel check was added for Version B.

```
9.5  canonical keys serving more than one frozen Wyscout id        0  PASS
9.5  classification A rows that could not recover a Wyscout id     0  PASS
9.5  classification A rows with no frozen counterpart              0  PASS
9.5  classification A labels disagreeing with the frozen file      0  PASS
9.5  classification A players whose label varies across depths     0  PASS
9.5  classification B rows with no label row                       0  PASS
9.5  classification B labels disagreeing with their label table    0  PASS
...
PASS 41   FAIL 0   INFO 22
```

All three market-value horizons, all classification labels and outcome windows, and all available
destination targets were verified against their original source records, as set out in §1, §2 and §3
above. The previous 34 successful checks were **not** treated as proof.

### What to correct in the previous report and methodology

| document | correction |
|---|---|
| methodology, class counts | 74 / 374 / 1,653 — a documentation error, not a change of definition |
| report §C.3, Version B positions | the published GK 255 / DEF 1,455 / MID 1,161 / FWD 884 is the **career** position; the datasets correctly hold the per-horizon GK 255 / DEF 1,431 / MID 1,156 / FWD 912 |
| report §C.4 / §F.3, gap distribution | the published gap distribution belongs to the **both-in-scope** step, not the starting population; gap‑1 reproduces exactly at 110,448 there |
| methodology §3 | state the **eligible-source-season requirement** explicitly; the published 105,855 is unreachable without it |
| report §F.4, destination positions | the published distribution is not the approved §2.5 mapping; replace with the table in §10 above |
| report §F.6, the 21,308 | state its denominator (the pre-scope arrival population); on the in-scope population the figure is 16,545 |
| report §F.7, the 11 cases | **report §F.7 was right**: the cause IS out-of-scope minutes satisfying the ≥900 condition. My duplicate-record reading was an artefact of `s06`'s competition fold (corrected 2026-12-18). |
| report §F.5, club normalisation | record that it collapses 517 reserve sides onto their first teams |

### Classification of every issue

**Confirmed implementation correctness** — Version A in full (§1); Version B's mechanism (§2.1); all
three market-value horizons (§3.3); the out-of-scope anchors (§3.2); the mixed-grain history (§11); the
column registry and input allow-list (§13); the source-eligibility requirement (§8.3).

**Confirmed documentation errors** — the methodology's class counts; §C.3's positional table; the gap
distribution's ladder step; the unstated source-eligibility requirement; §F.4's positional distribution;
§F.6's denominator; §F.7's stated cause.

**Resolved data discrepancies** — the 12,988 candidate universe (§5); the 105,855 / 92,537 / 13,318
family (§5); the 21,308 vs 16,545 denominators (§8); the 1,564 vs 1,127 anchors (§3.2); the one
unalignable Version B player (§2.3).

**Actual data-quality limitations** — the cross-calendar season-label collision (3,912 within-season
arrivals, §5.1); the 150 within-season arrivals whose source spell contains post-transfer football
(§5.2); the 15,148 cross-season arrivals sequenced by the minutes fallback (§7); the 542,331 out-of-scope minutes inside folded club-seasons, originally misread as a duplicate-record discard (§9, corrected 2026-12-18); the club crosswalk's 0.79% historical reach (§6); the five
under-populated cells (§14).

**Methodological decisions still requiring approval** — the six items below.

---

## Decision table

| # | decision | recommendation | cost if adopted | brief |
|---|---|---|---|---|
| **D1** | **Destination positional assignment uses the post-transfer season.** `s07_destination.py:233` merges on `season_d`; 14,090 of 101,284 observations (13.9%) are placed by future information, which also selects their metric set. | **Correct it** — assign by the source season under the already-approved §2.5 rule. This is not a new procedure, only the correct time point. Requires re-running `s07`→`s10`; no rule changes. Corrected distribution GK 6,076 · DEF 37,405 · MID 29,886 · FWD 27,917. | no observations lost; 14,090 change dataset | §10, §12 |
| **D2** | **Within-season inclusion rule.** Reading A admits 150 observations with demonstrable post-transfer contamination and 17 with no evidence; Reading B admits 1,212 undocumented and 3,911 calendar-coincidence transitions. | **RULE 1** — a dated arrival at the destination inside the window, and no return to the source club inside it. 2,135 within-season arrivals; total population **100,877**. | −407 against Reading A (0.4%) | §5.2 |
| **D3** | **Post-transfer minutes establish source-season eligibility** for 3,734 of 10,432 within-season arrivals (35.8%). | **Exclude the destination spell from the source-season eligibility arithmetic** for within-season arrivals — the correct application of §8.2, not a new rule. Largely subsumed by D2. | follows from D2 | §8.2 |
| **D4** | ~~The duplicate-record rule discards genuine second tournaments~~ — **THIS DIAGNOSIS WAS WRONG, corrected 2026-12-18.** Combined Data holds only **37** duplicate (player, club) groups in all 1,850 files and **none** in Argentina LPF 2024. The 980 spells and 542,331 minutes are `s06_club_seasons`' competition fold being read as a discard; the minutes are out-of-scope football. | **No aggregation change is needed and none was made.** The ≥900 destination condition is instead evaluated on in-scope minutes, which removes the 11 cases. See `STAGE_01_APPROVED_CORRECTIONS.md` §D4 and `investigation/j01`–`j03`. | 11 observations removed; no minutes recovered, because none were lost | §9, §15 |
| **D5** | **Club matching.** The Stage 1 normalisation merges 517 reserve sides onto their first teams and 569 groups of distinct clubs; the adjudicated crosswalk reaches only 0.79% of arrivals. | **Adopt the team-level-preserving normalisation**; use the crosswalk as a validation instrument; flag the 3,146 reserve↔first-team arrivals as their own category; **no fuzzy matching**. | dating rate 67.8% → 61.9% on §3.4's candidates | §6 |
| **D6** | **Cross-season reliability stratum.** 15,148 admitted arrivals (15.0%) have an endpoint chosen by the minutes fallback. | **Retain and declare.** Keep the existing `src_order_inferred` / `dst_order_inferred` flags as a reported stratum for sensitivity analysis. Keep date-first ordering. | none | §7 |

Items needing no decision, recorded for the record: the five under-populated cells (§14) are a question
for the feature-engineering stage, not a reason to alter the raw populations; §F.4's and §C.3's tables
are documentation corrections; and the 1,127 out-of-scope anchors are retained under the approved §4.3 rule.

**Stage 2 has not been started.** No eligibility change, club-matching rule, exclusion, preprocessing
procedure or feature-engineering decision has been introduced. The datasets, scripts and validation
artifacts from the construction stage are unchanged apart from the two validation checks that were
repaired so they would actually run.
