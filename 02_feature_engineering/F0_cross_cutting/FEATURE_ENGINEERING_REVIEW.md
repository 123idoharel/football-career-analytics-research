# Feature engineering — the complete academic research methodology

**Revision 10 — final and authoritative.** This document supersedes revisions 1–9 in full and is the
single specification for the feature engineering research. Every substantive research design decision
is approved. What remains open is implementation preparation, not design: the MALMAS licensing path
(§16.1) and the six pilot verifications (§16.3), both of which are prerequisites to building, not
choices about what to build.

**What revision 10 changes.** The approved **separation of single-season and multi-season feature
representations** is incorporated across all four objective/version families (`DEPTH_SEPARATION_REVIEW.md`,
revision 2, approved). Every objective and classification version now carries **two independently
developed representations per position and per methodology** — one built from a single observed season,
one shared across two to five observed seasons. The accounting moves from 24 cells and 72
representations to **32 cells and 96 representations** (§15). Revision 9's "unified representation" for
market value and destination performance is **withdrawn**. Two measured corrections from the same review
are applied: the destination historical-depth distribution (§3.3) and the single-season raw column
widths (§15.4).

**Three technical clarifications**, approved 2026-12-18, correct overstatements in the text above and
change no approved decision: the multi-season representation **may** contain features computable from a
single season and only genuinely historical features require two or more (§6.3.1, §14.7); separating the
settings **substantially reduces** depth-dependent coverage differences between candidates but does not
eliminate them, so it is not claimed that candidates are screened on identical row sets (§8), and
per-target screening statistics remain distinct from the one shared selection they feed (§12.1); and
**positional, economic and contextual information must respect the prediction cutoff on the same terms
as the professional observations** — a cutoff defined **per objective, and per input depth for
classification** — including the within-season-transfer case, which for destination performance is cut
at the transfer itself (§6.3.2, §3.4).

**Scope of this stage.** This document specifies **data preparation, feature generation, feature
selection and the construction of the 96 final predictive representations** — feature engineering, and
nothing beyond it. **Deliberately not specified here, and designed separately when that stage is
reached:** the roster of downstream predictive model families, the tabular foundation models, the master
models that combine their predictions, the downstream prediction, cross-validation and tuning budgets,
the **controlled history-depth experiments**, and the **detailed downstream evaluation protocol**. What
this document does fix, because the later stage depends on it and cannot repair it afterwards, is the
representation architecture (§6), the development/test split and its leakage constraints (§13), and the
evaluation requirements that bind representation development (§14). Nothing here constrains MALMAS's
internal candidate-evaluation mechanism (§9, §12.3) or the approved feature-selection procedures (§12),
which are part of feature engineering and remain fully specified.

**Where this document and its sources live.** This document is the authoritative methodology for the
feature engineering research and lives at
`research/academic_research/full_research/feature_engineering/`. All feature engineering work from
this point — code, data preparation, experiments, results and documentation — is organised under that
directory; the measuring scripts behind the VERIFIED figures of this revision are retained in
`measurement/revision9/` beside it. The Professional Level Index handover package this document reads
from is at `research/academic_research/full_research/professional_level/HANDOVER_SAGI/` and is
**read-only here** — that research is conducted separately, and neither its package nor its
methodology is modified by this study. Paths given below as `HANDOVER_SAGI/…` are relative to that
package; paths given as `research/academic_research/…` are relative to the project root, and the
preliminary research files and historical artifacts they name remain where they were.

Figures labelled **VERIFIED** were measured from project data and the measuring scripts are retained.
There are no `PROPOSED` figures left in this document.

---

## Contents

| § | section |
|---|---|
| 1 | Objectives, methodologies, and what the design can establish |
| 2 | Shared data foundations and the common population |
| 3 | Destination performance: population, targets and transfer evidence |
| 4 | Market value: target definition and population |
| 5 | Classification: Version A and Version B |
| 6 | Representation architecture and historical depth |
| **7** | **The shared raw professional information base — the approved metric sets** |
| 8 | Missing data and incomplete histories |
| 9 | MALMAS adaptations |
| 10 | LLM-Select adaptation |
| 11 | Classical feature engineering |
| 12 | Feature selection |
| 13 | Development and test: the split that governs everything |
| 14 | Evaluation requirements that bind this stage |
| 15 | Final accounting for the feature engineering stage |
| 16 | Implementation prerequisites, reproducibility and execution |
| 17 | Appendix A — provenance of the raw metric sets |
| — | Summary |

---

## 1. Objectives, methodologies, and what the design can establish

### 1.1 The three objectives

| # | objective | unit of prediction | target family |
|---|---|---|---|
| 1 | **Career classification** | player | Regular / Elite / Superstar |
| 2 | **Market value** | player × season | economic development at +1, +2, +3 seasons |
| 3 | **Destination performance** | player × arrival | 36 per-metric targets, positional |

Market value is **one objective with three horizons**, not three objectives.

### 1.2 The three methodologies

| | method | feature generation | feature selection |
|---|---|---|---|
| **A** | Classical | domain-engineered families, built anew (§11) | statistical selection (§12) |
| **B** | LLM | **MALMAS** generation → **adapted LLM-Select** | LLM-Select, data-free |
| **C** | Hybrid | MALMAS generation, **sharing B's candidate pool** | the same statistical selection as A |

**B and C share MALMAS generation wherever the task and representation are identical** — the *candidate
pool*, not the selection and not the trained models. This isolates the selection mechanism between B and
C, and the generation mechanism between A and C. There are exactly three methodologies; no fourth
methodology and no additional methodological baseline is part of this study.

**MALMAS's internal model is not a downstream model.** It scores candidates during generation and is
never reported as a predictive result.

### 1.3 What the design can and cannot establish

Stated as limitations in the paper:

- **Generality beyond football** — three objectives, one sport, one data vendor, one era.
- **That LLM selection beats classical selection in general** — the LLM arm is bounded by the quality of
  the descriptions we author (§10.4 bounds this; it cannot remove it).
- **Causal attribution of historical depth** — natural depth groups confound depth with player quality
  (§6.4).
- **Temporal generalisation or deployment performance** — **the primary protocol deliberately does not
  measure this** (§14). The paper makes no forecasting-deployment claim.
- **That a margin survives a different downstream family** — the downstream family roster is **not
  specified at this stage** (§15.3), so no claim made here may be conditioned on one.
- **That history improves prediction for market value or destination performance** — the single-season
  and multi-season settings are **different populations**, not a controlled contrast (§6.4). The
  controlled history-depth experiment that could answer this belongs to the later stage.

---

## 2. Shared data foundations and the common population

This section is the contract with the Professional Level Index research. Both studies read the same
source, screen the same competitions, identify players the same way, label seasons the same way and
apply the same eligibility rules. Where this document and
`PROFESSIONAL_LEVEL_INDEX_METHODOLOGY.md` both state a figure, they state the same figure or this
document explains the difference (§2.6).

### 2.1 The source and the identification rule

| element | definition | authority |
|---|---|---|
| **Raw source** | `Combined Data_2026-09-01/` — the vendor (Wyscout) season exports, read directly | the Index's §3.1; **the population is reconstructed from the exports, never transferred as a processed dataset** |
| **Player identity** | the documented identification rule **plus the 595 adjudicated exceptions** in `HANDOVER_SAGI/reference/identity_exceptions.csv` | the Index's approved decision 12; verified there to reproduce the authoritative identification exactly |
| **Construction rules** | `HANDOVER_SAGI/DATA_CONSTRUCTION.md` — identification, spell and aggregation rules, and the reconciliation gate | the Index's §3.1 |
| **Senior tier ladder** | `tiers/league_tiers.csv`, 194 competitions, time-invariant, tiers 1–8 | the Index's §2 |
| **Youth register** | `tiers/youth_tiers.csv`, 52 competitions, **excluded entirely** | **VERIFIED disjoint** from the senior universe |

The 595 identity exceptions are adjudicated decisions that cannot be derived from Combined Data. They
are applied here exactly as the Index applies them; this study introduces no identity rule of its own
and resolves no identity case independently.

### 2.2 The 131 approved competitions

`PROFESSIONAL_LEVEL_INDEX_METHODOLOGY.md` performs exactly the screen this study needs, and its final
population is **131 competitions · 79 countries · tiers 1–8 · seasons 2015–2025**. Its chain, adopted
unchanged:

| step | rule | result |
|---|---|---|
| 1 | the tiered senior universe | 194 competitions |
| 2 | **exclude development competitions** — ≥50% of qualifying player-seasons at second or age-restricted teams (**A**), **or** median age ≤21 and ≥50% of player-seasons aged ≤21 (**B**) | −4 → 190 |
| 3 | metrics complete on ≥95% of player-seasons: **≥60** | |
| 4 | player-seasons at ≥450 minutes: **≥1,500** | |
| 5 | seasons covered: **≥5** | **131** |

The four development exclusions are Premier League 2 (100.0% reserve clubs), Kazakh 2. Division
(72.4%), MLS Next Pro (72.3%) and Nigerian Creative Championship (median age 17.0). Criteria A and B are
measured, so they catch competitions a name-based rule would miss. **Reserve-team clubs in ordinary
senior leagues are retained** — the exclusion is of competitions designed for development, not of clubs.

**59 competitions are excluded**: 11 for metrics, 48 for coverage. **At tier ≤6 only three** — South
African PSL (2 seasons), Jordan Pro League (3), Bahrain Premier League (4) — all for recency, none for
quality. The screen is not a disguised tier cutoff.

**Four competitions sit inside an unrestricted screen but outside the Index's 131** — Kyrgyz Premier League, Iceland
1. Deild, New South Wales NPL (all tier 7–8, volume) and China League Two (season coverage) — qualify
only on season-2026 rows, and **season 2026 can be neither a market value anchor nor a destination
season in this study**. **Adopted: the 131 exactly.** Cost: 2,663 player-seasons and 949 destination
arrivals (0.9%).

### 2.3 Eligible-competition filtering comes **before** aggregation

This is the Index's approved decision 10 and it is binding here. A player-season is assembled by
consolidating **only the competition rows that belong to the 131 approved competitions**. Youth minutes
and out-of-scope senior minutes are removed *before* any per-90, percentage or weighted average is
computed — never after, and never by scaling a total afterwards.

The order matters because every aggregation rule in §7.8 divides by a denominator built from the rows
that survive this filter. Filtering after aggregation would attribute out-of-scope minutes to an
in-scope rate.

### 2.4 Season conventions and completed seasons

| element | rule |
|---|---|
| **Season label** | read from each competition's own calendar via `map_season_windows.csv`; European-format and calendar-year competitions each carry their own label |
| **Research range** | **2015–2025**. Season 2026 is excluded from every objective (§2.2) |
| **Completed seasons only** | a season enters as input or as target only when the competition's season window has closed. 2026 is incomplete and therefore unusable as an anchor, a target or a destination season |
| **Format changes** | for a player who moves between a European-format and a calendar-year competition, **one season-step is not twelve months**. This is a property of a season-based framework; it is stated in the paper and is not corrected, because the alternative is timestamp machinery this study does not use |

### 2.5 Positional mapping

Four groups, applied identically in both studies. Only the **first token** of the vendor's compound
position code is read, and the codes map as follows:

| group | vendor codes |
|---|---|
| **GK** | `GK` |
| **DEF** | `CB`, `LCB`, `RCB`, `LCB3`, `RCB3`, `LB`, `RB`, `LB5`, `RB5`, `LWB`, `RWB` |
| **MID** | `DMF`, `LDMF`, `RDMF`, `CMF`, `LCMF`, `RCMF`, `LCMF3`, `RCMF3`, `RMF`, `LMF`, `AMF`, `LAMF`, `RAMF` |
| **FWD** | `CF`, `SS`, `LW`, `RW`, `LWF`, `RWF` |

**The attacking-midfield codes `AMF` / `LAMF` / `RAMF` belong to MID, not to FWD.** This is the mapping
the preliminary study used and the one the Professional Level Index uses; changing it would silently
move roughly a sixth of the MID cohort. `SS` belongs to FWD and `LWB` / `RWB` to DEF.

**The resolution order is part of the definition, not an implementation detail.** Apply the mapping to
`Primary position`; if it does not resolve, apply it to the `Position` list; if it still does not
resolve, **carry the player's own latest resolved group across his other seasons**. **VERIFIED** on the
screened population: 587 player-seasons unresolved from `Primary position`, 587 after the `Position`
list, **224 after the career-carry rule**. Those 224 are dropped, and they are the whole difference
between the screened and eligible populations of §2.6.1.

> Revision 8 resolved the group from `Primary position` alone, without the `Position` fallback and
> without career-carry. That single omission discarded **363 eligible player-seasons** that the
> approved rule retains (§2.6.2).

**A naming note.** This document and the Professional Level Index name the fourth group **FWD**. The
operational destination-performance system names it **ATT**, and every artifact path, column and model
filename there uses `ATT`. They are the same group. This document writes **FWD/ATT** where the
distinction could matter and `ATT` where it is quoting an artifact.

### 2.6 Population reconciliation — one authoritative count

#### 2.6.1 The shared professional population

**The shared underlying professional population is the Professional Level Index's population, exactly.**
It was rebuilt here from Combined Data under `HANDOVER_SAGI/DATA_CONSTRUCTION.md`, and **every checkpoint of that
document's reconciliation gate reproduces to the row. VERIFIED:**

| # | checkpoint | grain | measured | gate |
|---|---|---|---|---|
| 1 | Combined Data files for the 131 competitions, 2015–**2026** | file | **1,327** | — |
| 2 | …the same, **excluding the 37 season-2026 files** | file | **1,290** | 1,290 ✓ |
| 3 | competition-rows, 2015–2026 | player × season × competition | **648,510** | — |
| 4 | …at season 2026 | | **16,279** | — |
| 5 | **in-scope source rows, 2015–2025** | player × season × competition | **632,231** | 632,231 ✓ |
| 6 | distinct `Wyscout id` | vendor key | **163,531** | 163,531 ✓ |
| 7 | **distinct players** after the identification rule and the 595 exceptions | player | **162,095** | 162,095 ✓ |
| 8 | duplicate spells dropped | spell | **2,013** | 2,012 ⚠ |
| 9 | **spells** | player × season × competition × club | **629,633** | 629,633 ✓ |
| 10 | **consolidated player-seasons** with any in-scope minutes | player × season | **589,542** | 589,542 ✓ |
| 11 | **screened**: ≥450 in-scope minutes | player × season | **427,782** | 427,782 ✓ |
| 12 | screened players | player | **112,159** | 112,159 ✓ |
| 13 | position unresolved after career-carry | player × season | **224** | 224 ✓ |
| 14 | **ELIGIBLE player-seasons** | player × season | **427,558** | 427,558 ✓ |
| 15 | **eligible players** | player | **111,935** | 111,935 ✓ |

> Row 8 is the one disagreement, and it is a documentation slip of one row in the Index's gate, not a
> data difference: 632,231 source rows − 585 excluded-identity rows − 629,633 spells = **2,013**. Rows
> 9 and 10, which depend on it, agree exactly. It is recorded here rather than silently corrected.

**Row 14 — 427,558 eligible player-seasons over 111,935 players — is the authoritative size of the
shared raw information base**, and it is the denominator behind every coverage figure in §7. The
by-season, by-tier and by-position breakdowns reproduce the Index's §2.6.2–2.6.3 tables exactly:

| | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| eligible player-seasons | 21,282 | 29,023 | 33,296 | 35,290 | 38,138 | 40,757 | 45,711 | 46,453 | 45,987 | 45,796 | 45,825 |

| tier | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| eligible player-seasons | 20,462 | 25,650 | 30,072 | 59,181 | 55,318 | 92,037 | 83,010 | 61,828 |

| position | GK | DEF | MID | FWD |
|---|---|---|---|---|
| eligible player-seasons | **33,782** | **160,806** | **125,738** | **107,232** |

**Objective-specific populations differ legitimately and are defined in their own sections** — the
destination-performance arrival population (§3.3), the market-value anchor population (§4.7), and the
classification populations at each research depth (§5.3). Each is a *subset or re-indexing* of the
population above, selected by a target's own observability conditions: a player-season with no
subsequent transfer is not a destination observation, and one with no valuation is not a market-value
anchor. **What may not differ is this common base.**

> **One alignment is a build-time requirement, and it is stated rather than assumed.** The three
> objective populations above were each measured from their own source artifacts — transfer events,
> valuation records and the frozen classification file — not from the panel rebuilt in §2.6.1. Each
> must be re-keyed to the identification rule of §2.1 before its features are built, so that a player
> is one player in all four populations. The expected movement is of the order measured in §2.6.2
> (0.10% of player-seasons, 0.60% of players); the figures quoted in §3.3, §4.7 and §5.3 are therefore
> accurate to the counts they report and are re-verified at build time, not re-derived here.

#### 2.6.2 Why revision 8 reported 427,989 / 112,610 — closed

Revision 8 stated the identification rule correctly in §2.1 but **measured without applying it**: its
panel was keyed on the raw `Wyscout id`, with no `tm_id` merge, no adjudicated exceptions, no
duplicate-spell rule and no career-carry position resolution. The gap is fully attributed. Each row
below adds exactly one approved rule to the previous row's rule set, **VERIFIED**:

| rule set | consolidated | screened ≥450 | eligible | players |
|---|---:|---:|---:|---:|
| 0 — revision 8's panel (keyed on `Wyscout id`) | 591,427 | 428,579 | **427,989** | **112,610** |
| 1 — + duplicate-spell rule (§5.2 of `DATA_CONSTRUCTION.md`) | 591,427 | 428,541 | 427,951 | 112,604 |
| 2 — + identification rule (`tm_id` merge) | 590,360 | 428,159 | 427,572 | 112,153 |
| 3 — + the 595 adjudicated identity exceptions | 589,542 | 427,782 | 427,195 | 111,935 |
| 4 — + career-carry position resolution (§2.5) | 589,542 | 427,782 | **427,558** | **111,935** |

| rule | eligible player-seasons | players | what it is |
|---|---:|---:|---|
| duplicate-spell rule | **−38** | −6 | duplicated source rows for one spell were summed twice, inflating minutes across the 450 threshold |
| identification rule | **−379** | −451 | two `Wyscout id` values for one player were counted as two players, and his season as two seasons |
| identity exceptions | **−377** | −218 | the 218 `EXCLUDE` identities — unresolvable conflicts carrying 503,660 in-scope minutes over 585 rows, 136 of which would otherwise pass the screen |
| career-carry resolution | **+363** | 0 | player-seasons whose group `Primary position` alone cannot resolve, recovered rather than dropped |
| **net** | **−431** | **−675** | |

None of these is a judgement call this study is entitled to make independently: the identity exceptions
are manual adjudications made against evidence outside Combined Data, and §2.1 already binds this study
to them. **Revision 8's figures are withdrawn.**

#### 2.6.3 Figures at other grains, relabelled

Three further counts have circulated and are correct only at their own grain:

- **449,382** — quoted in revision 7 §4.2 as "in-scope player-seasons at ≥450 minutes" — is a
  **competition-row** count. Its companion market-value coverage share (75.72%) is a share of
  competition-rows and is read at that grain. The market-value anchor population is unaffected, because
  §4.3's minutes-based resolution already reduces each player-season to one row before an anchor forms.
- **436,064** is player-seasons reaching 450 minutes *in a single competition*; **438,205** is
  player-seasons reaching 450 *total* in-scope minutes before identity resolution. Neither is the
  eligible population.
- Revision 7 §2.3's **425,849** was a sum of per-competition qualifying counts from an earlier
  league-screen table, built before consolidation. It is superseded by row 14, a difference of 0.40%.

### 2.7 Classification scope — the frozen eight-league definition

**The original frozen eight-league research definition for career classification Version A is preserved
unchanged.** The input universe is Premier League, La Liga, Serie A, Bundesliga, Ligue 1, Eredivisie,
Primeira Liga and Championship, with **Top Five outcome evidence**. It is the frozen scientific object
of Version A and is not a free parameter: the population, the outcome definition, the research-season
structure and the class labels are those of the preliminary study.

**VERIFIED: all eight are inside the 131**, so the frozen definition is compatible with the common scope
without modification. The common scope governs the *other two objectives*; it does not widen Version A.

---

## 3. Destination performance: population, targets and transfer evidence

### 3.1 Population definition

Cross-season and within-season moves, returns, non-adjacent seasons, source and destination identified
at **spell** level, Transfermarkt and Wyscout observations deduplicated, **≥900 destination minutes** as
the primary eligibility condition — not a prediction objective, but the condition under which the
targets are measurable.

### 3.2 Verified transfer versus inferred transition

**VERIFIED**, corroborating arrivals against explicit Transfermarkt transfer records on normalised club
names. The absolute level is a lower bound; the gradient is measured under a constant rule:

| calendar gap | arrivals | exact source→destination pair on record |
|---|---|---|
| 0 (within-season) | 15,825 | 12.4% |
| 1 (adjacent seasons) | 110,448 | **15.5%** |
| 2 | 8,030 | **5.7%** |
| 3 | 2,143 | 3.6% |
| 4 | 911 | 3.0% |
| 5+ | 725 | 2.2% |

Corroboration collapses sevenfold between gap 1 and gap 5, and **86.0%** of the gap-≥2 players do have
Transfermarkt moves on record — consistent with intermediate clubs Wyscout never observed. **Two
non-adjacent observed clubs are frequently not a direct transfer.**

**The primary population is gap ≤ 1**; gap ≥ 2 is a separately reported lower-evidence stratum. Every
observation carries a `transfer_evidence` level — `verified`, `corroborated`, `inferred` — and headline
results are reported stratified by it.

### 3.3 The population

**VERIFIED**, applying the 131-league scope and the gap rule:

| step | arrivals | players |
|---|---|---|
| starting population | 138,082 | 65,329 |
| both leagues in the common scope | 113,744 | 52,793 |
| **and gap ≤ 1 — the primary population** | **105,855** | **49,468** |

| dimension | distribution |
|---|---|
| transition kind | cross-season 92,537 · within-season 13,318 |
| position | ATT 39,374 · DEF 39,264 · MID 20,867 · GK 6,350 |
| **historical depth** (qualifying seasons at or before the source season, capped at five) | 1 → **22,344** · 2 → **21,180** · 3 → **17,225** · 4 → **13,582** · 5 → **31,523** |
| destination tier | 1 → 5,271 · 2 → 7,896 · 3 → 8,517 · 4 → 15,746 · 5 → 13,227 · 6 → 23,452 · 7 → 19,532 · 8 → 12,214 |
| destination season | 2015 → 572 · 2016 → 6,721 · 2017 → 8,319 · 2018 → 9,229 · 2019 → 9,133 · 2020 → 9,345 · 2021 → 10,796 · 2022 → 12,755 · 2023 → 13,209 · 2024 → 12,792 · 2025 → 12,984 |
| returns | 9,273 (8.76%) |
| transfer evidence | verified 15.8% · corroborated 43.3% · inferred 36.0% |
| observations per player | mean 2.14 · median 2 · max 12 · **79.8% belong to a player with ≥2** |

> **The depth row is measured on qualifying seasons — the only ones that can populate a slot (§6.3).**
> Revision 9 reported 1 → 20,643 · 2 → 20,291 · 3 → 17,195 · 4 → 13,972 · 5 → 33,754, counting **any**
> season with minutes > 0 in any competition. Restricting to seasons that meet the §2.6.1 eligibility
> rule moves **1,701 arrivals into depth 1 and none out**. The corrected row above is the architectural
> one and is the basis of the **single-season / multi-season** split of §6.1: **22,344 arrivals (21.11%)
> over 21,182 players** in the single-season setting, **83,510 (78.89%)** over 40,786 players in the
> multi-season setting. By position, single-season: **GK 1,541** (1,464 players) · DEF 8,101 (7,662) ·
> MID 4,113 (3,941) · ATT 8,589 (8,115); multi-season: GK 4,809 · DEF 31,163 · MID 16,754 · ATT 30,784.

**Economic coverage, VERIFIED**, at the source season: **83.0%** overall, by destination tier 98.9% (1),
92.5% (2), 94.7% (3), 93.1% (4), 83.7% (5), 84.2% (6), 78.2% (7), **55.0% (8)**. Handled as missingness
with an availability indicator (§8), not by removing the tier.

### 3.4 Within-season transfers

**VERIFIED:** 52,148 multi-club senior player-seasons (6.87% of 758,622); of the 12,988 usable candidates
(two clubs each ≥450 minutes), **10,961 (84.39%)** carry a Transfermarkt date.

**Within-season observations are restricted to the 84.39% that are datable**; the 2,027 undatable
candidates are dropped rather than ordered by assumption. Source performance is truncated at the
transfer date; labels come from the destination *spell*, never from an aggregated player-season.

### 3.5 The 36 destination targets

> **VERIFIED: 36 positional targets — GK 6, DEF 10, MID 10, ATT 10.** Two generations of the operational
> system carry **exactly the same 36**; only the surrounding machinery differs.

Canonical metric names. The training-side label prefix is `cons_`, the serving-side prefix is `B61_`;
the comma in the `, %` names is part of the canonical name and is sanitised away only in model filenames.

| # | **GK** (6) | **DEF** (10) | **MID** (10) | **ATT** (10) |
|---|---|---|---|---|
| 1 | Conceded goals per 90 | Accurate passes, % | Passes per 90 | xG per 90 |
| 2 | Shots against per 90 | Progressive passes per 90 | Accurate passes, % | Goals per 90 |
| 3 | Exits per 90 | Passes per 90 | Progressive passes per 90 | Shots per 90 |
| 4 | Accurate passes, % | Forward passes per 90 | Key passes per 90 | Touches in box per 90 |
| 5 | Passes per 90 | Defensive duels per 90 | Smart passes per 90 | xA per 90 |
| 6 | Forward passes per 90 | Defensive duels won, % | Progressive runs per 90 | Key passes per 90 |
| 7 | — | Aerial duels per 90 | Defensive duels per 90 | Dribbles per 90 |
| 8 | — | Aerial duels won, % | Defensive duels won, % | Progressive runs per 90 |
| 9 | — | Interceptions per 90 | Interceptions per 90 | Offensive duels per 90 |
| 10 | — | Sliding tackles per 90 | Duels won, % | Offensive duels won, % |

**36 positional targets, but only 25 distinct metric names**, because eleven names recur across groups
(`Passes per 90` and `Accurate passes, %` in GK/DEF/MID; `Forward passes per 90` in GK/DEF;
`Progressive passes per 90`, `Defensive duels per 90`, `Defensive duels won, %` and `Interceptions per
90` in DEF/MID; `Key passes per 90` and `Progressive runs per 90` in MID/ATT). This is the "25 core
metrics" of the operational notes, confirmed independently by the 100 `UPG_*` columns = 4 frozen club
benchmarks × 25 metrics.

**What each target means.** From `production_vectors/B6_1/<POS>/post-move/target_manifest.json`:
*club-specific professional performance* — the player's **expected output at a named destination club,
in his first season there, measured from the club's latest season at or before the anchor**, in
**natural metric units**, observable on realised moves only. The 900-minute rule is the
label/evaluation condition, not a candidate filter. Units are per-90 rates for all count metrics and
**percentage points** for the five `, %` metrics.

**All 36 targets are retained**, with their limitations documented rather than resolved by deletion:

| limitation | targets affected | treatment |
|---|---|---|
| **Historical comparability.** `Smart passes per 90` is not on a common scale across the research range — §7.7 measures an eleven-season collapse, not a single break | MID target 5 | **Retained and predicted.** Every result for this target carries the comparability flag and its anchor season. A degradation here is attributed to the measurement before it is attributed to a method |
| **Directionality.** `Conceded goals per 90` and `Shots against per 90` are **lower-is-better** | GK targets 1–2 | Oriented explicitly in every aggregate. An unoriented mean across the GK group rewards the wrong direction |
| **Target overlap.** `Duels won, %` (MID) is close to an aggregate of the separate defensive and offensive duel targets | MID target 10 | **Retained** and reported, so a reader can see that two MID targets are not independent. Correlated targets do not bias a per-target result; they mean a macro-average over the ten weights duel performance more heavily |
| **Coverage.** economic inputs reach 83.0% of arrivals overall and 55.0% at destination tier 8 (§3.3) | all | availability indicators, per §8 |

**Source artifacts**

| artifact | path | what it establishes |
|---|---|---|
| **Model registry** (legacy generation) | `live/MODEL_REGISTRY_B61.csv` | read directly: **40 rows = 36 metric targets + 4 `__PL__`**, one per position. The metric names above are transcribed from it |
| **Trained models** (current generation) | `research/destination_performance_recent_validation/final_methodology/models/{K2022,K2023,K2024,K2025}/{EV,L1}/` | counted directly: **180 `.joblib` files per origin per arm = 36 × 5 mechanisms, 1,440 in total**, resolving to exactly 36 distinct `<POS>__<metric>` cells |
| **Approved methodology** | `…/final_methodology/APPROVED_METHODOLOGY_M2026.12-A.md` | ten metrics per outfield group, six for goalkeepers; one model per (group, metric, origin) |
| **Version pointer** | `…/final_methodology/APPROVED_VERSION.json` | version `M2026.12-A`, approved 2026-12-12, *"approved and frozen; not integrated; not deployed"* |
| **Frozen vector manifests** | `production_vectors/B6_1/{GK,DEF,MID,ATT}/post-move/target_manifest.json` | per-cell target definition and semantics |

**Two traps worth recording**, because either could silently corrupt the target set:

1. **`__PL__` is not one of the 36.** The legacy generation carried a fourth-per-position target
   predicting Professional Level at the destination, served as `B61_PL`. The current methodology drops
   it, and it is excluded here regardless under §7.9.
2. **`HEADLINE_METRICS` in the serving backend is a display list, not a target list.** MID's entry
   includes `xA per 90` and `Dribbles per 90`, which are **not** MID destination targets.

**One figure is not independently verified:** the 556 / 436 feature counts in the approved operational
methodology come from that document, which states they were verified from the models' own feature
lists. Nothing in this study depends on them; they appear only as operational precedent in §6.2.

**The architecture.** **One shared feature representation per position, history setting and
methodology** (§6.1), with an **independent single-output prediction for each of the 36 targets**. No
representation is developed per target: the ten targets of an outfield group, and the six of the
goalkeeper group, are served by the same representation within a setting. This fixes **T = 36** in §15.

---

## 4. Market value: target definition and population

### 4.1 A season-based prediction framework

**This is a season-based framework, not timestamp-level forecasting.** The unit is the player-season;
the cutoff is the end of the anchor season as a *season boundary*; the horizons are seasons, not days.

`mv_end_eur` is **the** season-end market value representation. There is **no valuation-date exclusion,
no timestamp window, and no redefinition of the cutoff around a valuation date.**

### 4.2 Coverage

> **VERIFIED**, in-scope competition-rows at ≥450 minutes: **449,382**, of which **340,256 (75.72%)**
> carry a usable `mv_end_eur`. (On the grain note of §2.6: this is a competition-row count.) A further
> requirement of `mv_start_eur` would cut this to 65.22%, which is why `mv_start` is a feature with an
> availability indicator rather than an eligibility condition.

| tier | rows | with `mv_end` | | season | rows | with `mv_end` |
|---|---|---|---|---|---|---|
| 1 | 21,070 | **99.1%** | | 2015 | 21,796 | 72.6% |
| 2 | 27,148 | 93.4% | | 2016 | 30,464 | 65.7% |
| 3 | 32,609 | 89.7% | | 2017 | 34,173 | 70.5% |
| 4 | 62,336 | 90.9% | | 2018 | 36,369 | 71.7% |
| 5 | 57,649 | 78.7% | | 2019 | 38,971 | 66.6% |
| 6 | 95,894 | 79.8% | | 2020 | 41,539 | 74.9% |
| 7 | 87,696 | 69.2% | | 2021–2024 | ~47,000 each | 82–84% |
| 8 | 64,980 | **39.3%** | | 2025 | 47,268 | 83.2% |

Coverage is a tier phenomenon far more than a season phenomenon. Tier 8 at 39.3% is the binding
constraint, handled at observation level: an anchor without a valuation is simply not an anchor.

### 4.3 Duplicate season records

> **VERIFIED: 48,163 of 471,472 player-season-label cells (10.215%) hold more than one valuation row** —
> 98,514 rows in total. In **86.3%** of those cells every row carries the *same* valuation, so the
> duplication is a bookkeeping artefact; where the rows disagree the cause is a player appearing in two
> competitions with different calendars.

**The resolution rule, season-based and deterministic:** keep the row from the competition in which the
player played the **most minutes** that season; ties broken by the later season end, then by league
name. **VERIFIED: this resolves all 471,472 cells to exactly one row each**, with no residual ambiguity
and no reliance on valuation timestamps. It is applied identically to anchors and to targets.

### 4.4 Season correspondence

The target for horizon *H* is the player's resolved season-end valuation at **season label *Y+H***. An
anchor in 2021/22 takes its targets from 2022/23, 2023/24 and 2024/25.

> **VERIFIED: target seasons that end at or before the anchor season number 14 at +1y (0.0058%), and 0
> at +2y and +3y.** Those rows are rejected — a season-level integrity check, not a timestamp tolerance.

**Never substituted.** If a player has no resolved valuation at season label *Y+H*, the observation is
**ineligible for horizon *H***. **No earlier valuation is ever promoted to a later horizon.** The
horizons are independent populations: **VERIFIED, 14,494 anchors have a +3y target but no +1y target.**

**Intermediate-season requirements: none.** Eligibility at horizon *H* requires a valid anchor and a
valid resolved valuation at *Y+H*. Requiring observation in the intervening seasons would bias the
population toward the stable, high-tier careers that are easiest to predict.

### 4.5 The target — logarithmic growth

```
y_H  =  log V(Y+H)  −  log V(Y)
```

The justification, for the record. The research objective is **economic development**, and a level
target answers most of its own question before any feature is computed:

> **VERIFIED — a fitted regression on the current valuation versus an unfitted persistence baseline:**
>
> | horizon | **fitted OLS** log V_H ~ log V₀ | slope | **persistence** V_H = V₀ | what fitting adds |
> |---|---|---|---|---|
> | +1y | R² **0.8473** | 0.9623 | R² **0.8456** | +0.0017 |
> | +2y | R² **0.6982** | 0.8982 | R² **0.6861** | +0.0121 |
> | +3y | R² **0.5748** | 0.8248 | R² **0.5387** | +0.0361 |
>
> Against a **growth** target the same information explains only **0.85% / 2.88% / 5.75%**.

A level-target R² of 0.85 is, almost entirely, a report that valuations persist.

**Appreciation and decline are both preserved.** **VERIFIED** at +3y: 55.2% negative, 37.3% positive,
7.5% exactly zero. Median growth **+0.000 / −0.134 / −0.182**.

**Reconstruction and dual reporting — required.**

```
V̂(Y+H)  =  V(Y) · exp( ŷ_H )
```

| reporting axis | metric | baseline |
|---|---|---|
| **Economic development** (primary) | R² and MAE on `y_H` | zero-growth, and the fitted log V₀ regression |
| **Reconstructed market value** (required) | median absolute percentage error, and share within ±25%, on `V̂(Y+H)` | persistence, V̂ = V₀ |

> **VERIFIED — the reconstruction baseline to beat.** Predicting no change gives a median absolute
> percentage error of **28.6% (+1y), 50.0% (+2y), 58.3% (+3y)**, with **48.2% / 31.9% / 25.3%** of
> players within ±25% of their true future value.

### 4.6 Architecture

- **Independent eligible populations and independent predictive models for each horizon.**
- **One shared feature representation per position, history setting and methodology, across all three
  horizons.** The representation is **never** developed separately per horizon: +1y, +2y and +3y read
  the same frozen representation within a setting (§6.1, §15.1).
- **All input information relates to the anchor season or earlier.** No information from *Y+1* onward —
  and no fact about target availability, which is itself future information — may enter any feature.

**Joint multi-output prediction is not used.** The tree families fit one model per output internally,
which is architecturally identical to independent models; and the populations are non-nested, so joint
fitting would force an intersection. **VERIFIED: only 125,303 anchors are present in all three horizons
against 240,019 at +1y**, so the intersection would discard 48% of the +1y data.

### 4.7 The population

**VERIFIED**, after the 131-league scope, the minutes-based duplicate resolution and the
season-correspondence check:

| horizon | **observations** | **players** | anchor seasons |
|---|---|---|---|
| **+1y** | **240,019** | 66,651 | 2015/16 – 2024/25 |
| **+2y** | **190,232** | 56,202 | 2015/16 – 2023/24 |
| **+3y** | **148,987** | 47,881 | 2015/16 – **2022/23** |

Anchors: **329,443 player-seasons, 84,531 players.** The anchor ranges fall out of the data and confirm
independently that **2022/23 is the latest anchor season with a complete three-season target.**

By anchor tier:

| horizon | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| +1y | 17,722 | 19,862 | 22,286 | 43,545 | 30,828 | 52,255 | 38,351 | 15,170 |
| +2y | 15,462 | 16,721 | 18,489 | 36,534 | 24,565 | 40,323 | 28,038 | 10,100 |
| +3y | 13,229 | 13,856 | 14,954 | 29,860 | 18,872 | 31,044 | 20,588 | 6,584 |

By anchor season label:

| horizon | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|---|
| +1y | 12,248 | 15,397 | 17,980 | 19,217 | 20,426 | 25,597 | 31,234 | 32,262 | 33,133 | 32,525 |
| +2y | 11,341 | 13,752 | 16,090 | 18,800 | 20,297 | 23,068 | 28,269 | 29,426 | 29,189 | — |
| +3y | 10,591 | 12,139 | 16,015 | 18,379 | 18,690 | 21,150 | 25,948 | 26,075 | — | — |

**By history setting, VERIFIED** — the number of qualifying seasons at or before the anchor, capped at
five (§6.3). A player contributes **exactly one** single-season anchor, so observations equal players in
that setting:

| horizon | **single-season** obs | share | **multi-season** obs | share | depth 1 / 2 / 3 / 4 / 5 |
|---|---:|---:|---:|---:|---|
| +1y | **50,442** | 21.02% | **189,500** | 78.98% | 50,442 · 42,948 · 36,611 · 30,808 · 79,133 |
| +2y | **42,204** | 22.19% | **147,980** | 77.81% | 42,204 · 36,043 · 30,834 · 25,253 · 55,850 |
| +3y | **35,872** | 24.08% | **113,081** | 75.92% | 35,872 · 30,510 · 25,483 · 20,387 · 36,701 |

Single-season observations by position — **+1y** GK 4,115 · DEF 18,005 · MID 15,144 · FWD 13,178;
**+2y** GK 3,461 · DEF 14,983 · MID 12,603 · FWD 11,157; **+3y** GK 2,934 · DEF 12,683 · MID 10,778 ·
FWD 9,477. Multi-season **+1y** GK 13,938 · DEF 71,546 · MID 57,134 · FWD 46,882.

**55.2–56.1% of players appear in both settings** at different anchors, which is why the player-grouped
split is assigned once across settings (§13.2) and why a cross-setting difference is not an
information-contribution result (§6.4). These counts are measured on the 239,942 / 190,184 / 148,953
anchors that join the §2.1 identification rule (§2.6.1).

**Target valuations are not restricted to the common league scope** (96–98% fall inside it anyway). The
scope governs which observations can be *anchors*, because features need reliable metrics; restricting
targets would bias the population toward players who stay in good leagues.

---

## 5. Classification: Version A and Version B

### 5.1 Both versions are retained, in full

**Both are complete, independently usable research designs.** Either may ultimately be chosen as the
primary classification formulation; the document specifies both so that choice stays open. **The
three-class Superstar / Elite / Regular formulation is used throughout.**

| | Version A | Version B |
|---|---|---|
| **what it establishes** | **does additional historical information improve prediction of a fixed future outcome?** | **how well can subsequent career development be predicted from different stages of a career?** |
| outcome window | common and fixed — **RS6–RS10** — at every input depth | begins after each prediction cutoff, capped at five subsequent qualifying seasons |
| class label | **the same label** for a player at every depth | a different label at every depth |
| what varies across depths | **input information only** | input information **and** the prediction target |
| eligibility | **≥6** observed qualifying seasons, at every depth | **≥ depth + 3** — RS1 ≥4, RS1-2 ≥5, RS1-3 ≥6, RS1-5 **≥8** |
| a cross-depth difference measures | **the contribution of historical information** | **the difficulty of the question at successive career stages** |
| depths | RS1, RS1-2, RS1-3, RS1-5 | RS1, RS1-2, RS1-3, RS1-5 |

Version A is a clean information experiment: the same players, the same labels, more input. Version B is
a family of distinct prediction questions, each valid in itself, whose cross-depth comparison must be
read as a difficulty curve rather than as an information-contribution result.

### 5.2 Version A — exactly reproduced

> **VERIFIED — exact reproduction.** Eligible population **2,101**. Classes **Superstar 74 / Elite 373 /
> Regular 1,654**. Agreement with the frozen label file **100.000%**, zero disagreements, zero players in
> one set and not the other.

The frozen population, outcome definition and research-season structure are preserved, and so is the
preliminary study's original evaluation protocol (§14.5).

(Bookkeeping: the frozen label file and its configuration state 74 / 373 / 1,654 while `PROTOCOL.md`
§1.1 states 74 / 374 / 1,653. The label file is what reproduces; the protocol text should be corrected.)

### 5.3 Version B — populations at all four depths

> **VERIFIED. RS1-5 is retained.** **Version B at RS1-5 requires ≥8 observed qualifying seasons (1,031
> players) while Version A at the same input depth requires ≥6 (2,101). The populations differ by 1,070
> players** — Version B's is a strict subset less than half the size. The labels coinciding on the 1,031
> shared players therefore does **not** make the two results interchangeable.

| depth | Version B eligible | Version A eligible | in B not A | in A not B |
|---|---|---|---|---|
| RS1 | **3,755** | 2,101 | +1,654 | 0 |
| RS1-2 | **2,826** | 2,101 | +725 | 0 |
| RS1-3 | **2,101** | 2,101 | 0 | 0 |
| RS1-5 | **1,031** | 2,101 | 0 | **1,070** |

**VERIFIED** class distributions under the five-season cap:

| depth | n | Superstar | Elite | Regular | differs from Version A, shared players |
|---|---|---|---|---|---|
| RS1 | 3,755 | 120 (3.2%) | 814 (21.7%) | 2,821 | 23.7% |
| RS1-2 | 2,826 | 118 (4.2%) | 672 (23.8%) | 2,036 | 19.1% |
| RS1-3 | 2,101 | 103 (4.9%) | 533 (25.4%) | 1,465 | 13.3% |
| RS1-5 | 1,031 | 69 (6.7%) | 286 (27.7%) | 676 | 0.0% |
| *Version A* | *2,101* | *74 (3.5%)* | *373 (17.8%)* | *1,654* | — |

**VERIFIED** positional distribution at RS1 (uncapped): GK n=255 · DEF n=1,455 · MID n=1,161 · FWD n=884.

**VERIFIED** — the players Version B adds are rare-class poor: at RS1, of 1,654 added players only **7
(0.42%)** are Superstars against Version A's 3.52% base rate, an **8.4× dilution**. The higher
percentages above come from re-labelling existing players upward, not from new ones.

### 5.4 Why categories change between the versions

**VERIFIED** — for every shared player whose class differs, the deciding evidence was located by
re-classifying on each sub-window separately:

| | **EARLY** — the pre-RS6 part of B's window alone yields B's class | **ACCUM** — only the union yields it | **DOWN** |
|---|---|---|---|
| RS1 (439 changed of 2,101) | **374 (85.2%)** | 53 (12.1%) | 12 (2.7%) |
| RS1-2 (361 changed) | 291 (80.6%) | 61 (16.9%) | 9 (2.5%) |
| RS1-3 (257 changed) | 187 (72.8%) | 66 (25.7%) | 4 (1.6%) |

> **The dominant cause — 85.2% at RS1 — is players who reached a higher professional level before RS6
> and did not sustain it into Version A's fixed window.**

| player | RS1 | seasons | pre-RS6 | **Version A** | Version B |
|---|---|---|---|---|---|
| Sergio Ramos | 2015 | 9 | Superstar | **Regular** | Superstar |
| Dele Alli | 2015 | 7 | Superstar | **Regular** | Superstar |
| Alex Sandro | 2015 | 9 | Superstar | **Regular** | Superstar |
| Thiago Alcântara | 2015 | 8 | Superstar | **Elite** | Superstar |
| Alisson Becker | 2017 | 9 | Superstar | **Elite** | Superstar |
| Francisco Alcácer | 2015 | 7 | Elite | **Regular** | Elite |
| Mario Götze | 2015 | 11 | Regular | Regular | Elite *(accumulation)* |
| Robin Koch | 2017 | 9 | Regular | **Elite** | Regular *(downgrade)* |

**This is a real property of Version A that Version B exposes**, and it is one reason to keep both: a
fixed RS6–RS10 window systematically under-classifies players whose peak preceded RS6.

**Window length explains essentially none of it, and the sign is the opposite of the intuition.**
**VERIFIED:** capping Version B at five subsequent seasons *increases* disagreement (RS1 20.9% → 23.7%),
because the uncapped window is longer precisely by *containing* Version A's window.

**The multi-season criteria are the mechanism, and the cap's justification.** **VERIFIED: 86.4% of
Version B upgrades at RS1 rest on a repeated or career-family criterion** (84.7% at RS1-2, 83.0% at
RS1-3), all requiring two or more qualifying Top-Five seasons. The confound is measured: **VERIFIED**,
Version B's non-Regular share at RS1 runs 7.4% (3 observed seasons) → 23.8% (5) → 37.2% (7) → **57.5%**
(8+). **The cap equalises criterion opportunity**, which is its real justification.

### 5.5 How much of each outcome is already visible

**VERIFIED**, reported in the paper for both versions:

| depth | Version B: non-Regular outcomes already demonstrated at the cutoff |
|---|---|
| RS1 | **21.3%** |
| RS1-2 | 44.3% |
| RS1-3 | 58.9% |
| RS1-5 | 78.2% |

In **Version A**, 356 of 447 non-Regular players — **79.6%** — already satisfy a qualifying class on
RS1–RS5 evidence. Neither version is free of this, and the paper states it for both.

---

## 6. Representation architecture and historical depth

### 6.1 Representation types — two history settings, everywhere

> **One architecture for all four objective/version families.** Each carries **two independently
> developed feature representations per position and per feature engineering methodology:**
>
> - a **single-season representation**, built exclusively from one observed season, carrying **no
>   historical development features** and therefore **no structurally undefined history columns**;
> - a **multi-season representation**, shared by observations with **two to five** observed seasons,
>   carrying historical development, trends, consistency and competitive-context history.

| objective / version | single-season setting | multi-season setting | the representation is shared across |
|---|---|---|---|
| **Classification, Version A** | RS1 | RS1-2, RS1-3, RS1-5 | the three multi-season depths |
| **Classification, Version B** | RS1 | RS1-2, RS1-3, RS1-5 | the three multi-season depths, against Version B's target |
| **Market value** | depth 1 | depths 2–5 | **all three horizons, +1y, +2y and +3y** |
| **Destination performance** | depth 1 | depths 2–5 | **all approved targets of that positional group** — 10 for DEF, MID and ATT, 6 for GK |

**Two settings × four positions × four objective/version families = 32 representation cells** (§15.1).
Within the multi-season setting, RS1-2, RS1-3 and RS1-5 — and depths 2, 3, 4 and 5 — all draw on the
**same** representation, differing only in how many slots are populated. The number of representations
does not grow with the number of depths, horizons or prediction targets.

**Why the two settings are separated.** The two are different information settings, not two points on a
continuum: a single observed season supports a performance snapshot and current economic and competitive
context; two or more support development, trends, consistency, previous transitions and trajectory. Four
measured facts carry the decision (`DEPTH_SEPARATION_REVIEW.md` revision 2, approved):

| evidence | measurement |
|---|---|
| The single-season population is substantial in every objective | **21.0% / 22.2% / 24.1%** of market value observations at +1y/+2y/+3y, **21.1%** of destination arrivals (§3.3, §4.7); every cell exceeds the classification RS1 populations already accepted |
| A unified vector would leave a large block structurally undefined for those rows | history-only features are **22.0–30.0%** of a multi-season final vector in this project's own precedent (`data/pre_model_raw/`, where the single-season feature list is a **strict subset** of the multi-season one), so across the sixteen (objective, position) cells **4.3%–7.8% of all cells of the delivered matrix** would be structurally undefined — median 5.3%, lowest destination MID at 19.71% × 22.0%, highest market value +3y GK at 26.11% × 30.0% — every one of them inside the single-season rows |
| The multi-season vector need carry **no** structural missingness | a depth-adaptive history feature is computable for **~100%** of the two-to-five stratum (99.93–99.95% on well-covered metrics), against 32.5–41.8% for a fixed five-slot expression (§6.3.1, §8) |
| Selection statistics become **more** comparable within a cell | under one unified cell, candidates are screened on **100% / 79.9% / 34.4%** of the rows and then ranked against one another for a single budget (§12.1); within a setting that depth-driven spread is largely removed. Genuine missingness, and any feature that genuinely needs three or more seasons, still leave different valid-row counts, so this is a substantial reduction, **not identical row sets** (§8) |

**Players with incomplete observed histories are never filtered out.** They are developed in the setting
that matches their information, carrying explicit depth descriptors and availability indicators.

**The costs, stated.** Three, all accepted deliberately:

1. The **controlled history-depth experiment is not available across the setting boundary** — restricting
   a multi-season observation to one season moves it into a different representation. That experiment
   belongs to the later stage and is re-scoped there to depths 2–5 (§6.4).
2. A **cross-setting performance difference is not an information-contribution result** (§6.4, §14.6).
3. **Destination performance, GK, single-season** is the smallest cell: **1,541 arrivals over 1,464
   players** serving six targets (§3.3). It is **retained** — no positional group is dropped — and its
   smaller population is documented here, in §14.5 and in §14.6 rather than discovered later.

### 6.2 Operational vectors are precedent only

The operational market value vectors (236/247/232/268 features, four positional models, expanding
history, nulls never zeros) and the operational destination matrix are methodological background. Four
lessons are taken: nulls never zeros; shared representation with independent per-target models;
peer-percentile space for development features; symmetric source/destination blocks plus an explicit gap
block.

> **One operational lesson is deliberately not taken, and the disagreement is recorded.** Both
> operational generations use a **single** vector per position with expanding history descriptors and an
> explicit observed-season count, and both work at scale. Revision 9 took that as the reason to use one
> representation for market value and destination performance. Revision 10 does not, on the grounds of
> §6.1: the operational systems optimise a serving artifact, while this study's deliverable is the
> representation itself, and their evidence is production performance rather than a controlled
> comparison of the two architectures — no such comparison exists. **Expanding-history descriptors and
> the explicit season count are retained inside the multi-season setting**, which is where they apply.

**No operational engineered vector, block or feature definition is reused as a research feature, and no
existing Professional Level score or derivative of one is used as a research feature in any objective.**
The existing systems are methodological background only.

### 6.3 The history window

**Up to five observed qualifying seasons including the most recent.** Not five calendar years — slots are
consecutive in the *index*, and real calendar gaps are preserved and exposed.

| element | encoding |
|---|---|
| slot ordering | `s1` most recent, `s5` oldest observed |
| observed vs missing season | `obs_s{k}` |
| missing measurement within an observed season | `avail_{metric}_s{k}` — **a different flag, never merged** |
| calendar gaps | `g[k]` = calendar years between slot *k* and *k+1* |
| depth | `n_obs_seasons`, `span_years`, `n_gap_years` |
| minimum information | per-feature `min_slots_required`; NaN where unmet, never computed on fewer |

**This structure is the raw input of the multi-season setting.** The single-season setting carries no
slot axis, no gap vector and no depth block: one observed season, *M* metric columns and *M*
availability flags, plus the contextual and economic columns (§7.11). The structural columns above are
constant there and are removed by the mechanical guard of §10.5 (§15.4).

#### 6.3.1 How multi-season features must be written

> **Within the multi-season setting, a history feature is a reduction over the slots a player actually
> has, not an expression that assumes five.** The vector structure is identical for every observation in
> the setting — the same columns in the same order at depth 2 and at depth 5 — and depth enters as
> `n_obs_seasons`, `span_years` and `n_gap_years`, never as a change of shape.

> **The rules below govern *history* features. They do not make history compulsory.** The multi-season
> representation contains the single-season families too — current performance, peer standing, age,
> economic level, competitive context and opportunity (§11) — and those are computed from the current
> season alone, exactly as in the single-season setting. **Only a feature that genuinely depends on
> historical information requires two or more seasons.** What separates the settings is that history
> features are *available* in one and absent from the other, not that every feature in the multi-season
> representation must use them.

| rule | statement |
|---|---|
| **Preferred form** | available-slot reductions: mean, standard deviation, coefficient of variation, best and worst slot, gap-aware slope over the observed (calendar-year, value) pairs, peer-percentile versions of each |
| **Declared minimum** | every feature declares `min_slots_required` — **1 for a current-season feature**, 2 or more only where the quantity genuinely needs that many seasons; it is NaN where the declared minimum is unmet, never computed on fewer and never filled |
| **Fixed-slot expressions** | rejected **where an available-slot form expresses the same quantity** — `x[s1] − x[s5]` is not an acceptable way to write a trend |
| **Deeper features are not forbidden** | a feature that genuinely requires three, four or five seasons — an acceleration, a persistence run, a five-season volatility — **is permitted with a stated methodological justification**, and is reported with the share of its setting on which it is defined (§14.7) |
| **Applies to all three methodologies** | classical (§11), MALMAS generation (§9) and the hybrid pool alike; no methodology is held to a different standard |

**VERIFIED — this is why the preferred form matters.** In the two-to-five stratum, a `min_slots_required
= 2` reduction is computable for **100%** of observations structurally and **99.93–99.95%** on
well-covered metrics, while a **fixed five-slot expression is computable for only 32.5–41.8%**. The
remaining gaps after an adaptive reduction are **genuine, not structural**, and §8 keeps the two apart:
`Penalty conversion, %` supports a two-season feature on **12.9–15.2%** of the stratum because most
players take no penalties, and economic history (two or more valuations) reaches **84.1%** for
destination arrivals and **93.5–95.0%** for market value anchors. Those are facts about the data, carry
availability indicators, and must never be read as depth.

#### 6.3.2 Everything a representation reads must respect the prediction cutoff

> **Every** value entering a representation must be the value as at the prediction cutoff or earlier —
> not only the professional metrics. **There is no single cutoff for the study.** It is defined per
> objective, and for classification per input depth:

| objective | the cutoff |
|---|---|
| **Market value** | the end of the anchor season *Y*, **as a season boundary** — the unit is the player-season and the horizons are seasons, not days (§4.1) |
| **Classification, both versions** | **the end of the input window, which varies with the input depth: RS1, RS2, RS3 or RS5** — four cutoffs, not one at RS5 (§5.1). Version A's **outcome window remains the fixed RS6–RS10 at every input depth**; Version B's begins after each prediction cutoff |
| **Destination performance** | the end of the source season, **or the transfer itself where the move occurs within a season** (§3.4) |

| information | what the cutoff requires |
|---|---|
| **Professional observations** | slots `s1..s5` hold qualifying seasons at or before the cutoff; nothing after it enters any slot, at any depth, in either setting |
| **Positional information** | where position enters a representation **as a feature**, it carries the player's positional information as at the cutoff. §2.5's career-carry step resolves a positional *group* from the player's own other seasons and can therefore import a later resolution — a case to examine against the data, not to repair by a rule written in advance |
| **Economic information** | **`mv_end_eur` remains the approved season-end valuation representation and is not reopened here**: no valuation-date exclusion, no timestamp window, and no alternative valuation-selection rule (§4.1). The temporal restriction is about **seasons**, not dates — no valuation from a season after the cutoff may enter as an input, at any point in the representation |
| **Contextual information** | club, league, competitive tier, squad and opportunity context as in force at the cutoff |

**Within-season transfers, for destination performance, are cut at the transfer — not at the end of the
season.** This is §3.4's approved rule, restated here so no representation is built against the looser
reading: **source performance is truncated at the transfer date**, the observation is retained only
where that date is available, and labels come from the **destination spell**, never from an aggregated
player-season. **Nothing the player or the squad produced after arriving may enter the predictive
inputs** — that is the target.

**The destination context itself is admitted by definition, not as a relaxation.** The destination club
and league are **inputs by design** (§3.5, §7.11): the move is the premise of the question, so the
destination's *characteristics* at the time of arrival are known information. The distinction is between
the destination's known attributes and the player's post-arrival production, and only the first is an
input.

**The positional-group assignment of §2.5 is unchanged.** It is a population definition shared with the
Professional Level Index and is not reopened here; this subsection governs what a *feature* may read.

**No preprocessing, imputation, position-resolution, valuation-selection or data-completion procedure is
prescribed here.** The requirement is stated; the cases it turns up — how many anchor seasons carry a
within-season club change, how many positional groups rest on the career-carry step, and what each should
do — are examined against the actual data when the build reaches them. The **cutoff audit**, the **season mutation test**
and the **column-provenance audit** of §14.7 are what enforce this subsection mechanically.

### 6.4 What a depth comparison may and may not claim

**Natural depth groups are not causal** — depth confounds with player quality, with age, and with how
much of a career the vendor happened to record. Depth is reported as **descriptive stratification
only**.

> **A difference between the single-season and multi-season settings is not an information-contribution
> result.** The two settings are different populations, measured: median age **22–23** against **26–27**;
> **38.7–47.8%** of single-season observations are aged ≥24 and **24.3–29.5%** fall in season 2015, where
> the observation window opens, at median age 25–26; season total-variation distance between the settings
> **0.31–0.37**, tier **0.08–0.13**. And **55.2–56.1%** of market value players and **25.3%** of
> destination players appear in **both** settings at different anchors. A cross-setting comparison is a
> difficulty curve in the sense of Version B (§5.1), and §14.6 licenses it as nothing more.

**The controlled history-depth experiments are deferred to the later research stage**, with the
downstream model comparison they depend on (§15.3). Recorded here so the later stage inherits the
constraint rather than rediscovering it: a controlled restriction requires the *same trained model* with
every history-dependent feature recomputed, so under the approved architecture it can run **within the
multi-season setting, over depths 2–5**; the single-season setting uses a different representation and
is reported separately — the treatment Version A already required, because reducing its depth also moves
its cutoff. **No depth experiment is specified, scoped or budgeted in this document.**

---

## 7. The shared raw professional information base — the approved metric sets

### 7.1 What this section is, and what it is not

This section fixes the **shared raw professional information base**: the position-specific sets of
vendor performance metrics that every methodology reads. It is **not** the final feature vector, not a
set of professional ability blocks, and not a selection. The classical, LLM and hybrid methodologies
each investigate transformation, combination, normalisation and feature selection independently, from
this common starting point (§11, §12).

**All three methods receive identical information**: the same position-specific raw metric sets, the
same contextual and economic information, the same slots, the same availability indicators.

**MALMAS receives the structured original metrics and contextual information — never domain-engineered
feature blocks.** Handing it pre-engineered blocks would make Method B a re-ranking of Method A's work.

### 7.2 The approved sets

> **GK 21 · DEF 71 · MID 71 · FWD 68 = 231 positional metric assignments over 81 distinct metrics**,
> including the `Penalties taken` accumulator.
> **VERIFIED:** every one of the 81 exists in the measured Combined Data universe under the exact
> column name given; the four sets are internally duplicate-free; and the counts reconcile
> (66 + 5 = 71 for DEF and MID, 66 + 1 + 1 = 68 for FWD, 21 for GK).

The structure is deliberately simple and should stay legible:

| component | size | who gets it |
|---|---|---|
| **Goalkeeper set** | **21** | GK only |
| **Common outfield base** | **66** | DEF, MID and FWD, identically |
| **Defensive supplement** | **+5** | DEF and MID |
| **Penalty-taking supplement** | **+2** | FWD — `Penalty conversion, %` and `Penalties taken` |

A single shared outfield base is a decision with consequences worth stating. It means DEF, MID and FWD
differ only by five metrics, so **positional difference is expressed in the data rather than in the
column list** — a centre-back and a winger receive the same 66 columns and differ in their values. Each
methodology is free to discover positional structure; none of them has it imposed by the schema.

**The final amendment — the six promoted assignments.** Six (position, metric) assignments were
previously carried as *aggregation-only* columns: read so that a percentage could be reconstructed from
its denominator, but barred from entering any feature. **They are now regular raw predictive inputs for
all three methodologies**, while continuing to serve as denominators:

| position | promoted assignment | what it denominates | why it is also an input |
|---|---|---|---|
| **GK** | `Short / medium passes per 90` | `Accurate short / medium passes, %` | distribution **volume**, which the accuracy percentage alone cannot express — a keeper who plays 40 short passes at 90% is not the keeper who plays 8 at 90% |
| **GK** | `Vertical passes per 90` | `Accurate vertical passes, %` | the same, for progressive distribution |
| **DEF** | `Duels per 90` | `Duels won, %` | total duel **involvement**, independent of success rate |
| **MID** | `Duels per 90` | `Duels won, %` | as above |
| **FWD** | `Duels per 90` | `Duels won, %` | as above |
| **FWD** | `Penalties taken` | `Penalty conversion, %` | penalty **responsibility** at the club — a professional role signal that survives where the conversion rate is undefined (§7.4) |

Each of the six was already being read; the amendment removes a restriction rather than adding a
column, so **no new source column, no new aggregation rule and no new experiment follows from it**.
`Duels per 90` leaves the list of universe metrics assigned to no set, which now holds **five**:
`Red cards per 90`, `Corners per 90`, `Free kicks per 90`, `Direct free kicks per 90` and
`Direct free kicks on target, %`.

> **Consistency with the Professional Level Index.** The Index's `HANDOVER_SAGI/reference/metric_sets.md` §4 lists
> these same six as "additional columns that must be read" and is receiving the same amendment. The two
> documents already agree on the underlying quantity: the Index's availability analysis (§6.1 there) was
> measured on **"all 231 (group, metric) pairs — the 225 assignments plus the 6 denominator
> additions"**, which is exactly the 231 approved assignments above. **This document does not modify
> the Index.** Where the two are read together, the 231 is the figure they share.

**Against the preliminary study's sets. VERIFIED, with nothing removed:**

| | GK | DEF | MID | FWD | total slots | distinct names |
|---|---:|---:|---:|---:|---:|---:|
| preliminary study (pool revision 3) | 12 | 21 | 23 | 21 | 77 | 39 |
| approved, revision 8 | 19 | 70 | 70 | 66 | 225 | 79 |
| **approved, final** | **21** | **71** | **71** | **68** | **231** | **81** |
| added against the preliminary study | +9 | +50 | +48 | +47 | +154 | +42 |
| removed | 0 | 0 | 0 | 0 | 0 | 0 |

**Every metric of the preliminary study survives in the same position's set.** The replication of the
preliminary study (§5.2, §14.5) is therefore unaffected by this expansion: it runs on its own frozen
columns, which are a subset of the approved ones.

**Shared and exclusive structure. VERIFIED:** **twelve** metrics are now in all four sets —
`Passes per 90`, `Accurate passes, %`, `Short / medium passes per 90`,
`Accurate short / medium passes, %`, `Long passes per 90`, `Accurate long passes, %`,
`Forward passes per 90`, `Vertical passes per 90`, `Accurate vertical passes, %`,
`Average long pass length, m`, `Aerial duels per 90`, `Aerial duels won, %`. Fifty-five names appear in
exactly three sets, four in two, and ten in one. Pairwise: DEF∩MID = 71 (identical),
DEF∩FWD = MID∩FWD = 66, GK∩DEF = GK∩MID = 13, GK∩FWD = 12. **The goalkeeper set remains nearly
disjoint from the outfield sets**, which is why the positional separation of §6.1 is not negotiable.
The amendment widened the shared core by exactly the two promoted GK passing volumes, which the
outfield sets already carried.

**Five metrics of the 85-metric universe are in no set:** `Red cards per 90`, `Corners per 90`,
`Free kicks per 90`, `Direct free kicks per 90` and `Direct free kicks on target, %`.
`METRIC_UNIVERSE_INVENTORY.md` holds the full universe with a professional definition for each metric
and the reason each excluded one was not carried.

### 7.3 The approved lists

Professional definitions for every metric are in `METRIC_UNIVERSE_INVENTORY.md` §2; they are not
repeated here. What is given here is what governs the build: the exact column name, the unit class, and
the measured limitation attached to that name **in that position**.

#### The goalkeeper set — 21 metrics

Worst coverage is the lowest **valid-value** share over any single season **and** any single tier, on
the 33,782 eligible goalkeeper-seasons; source-column presence is ≥99.27% for every row of this table
(§7.4). **Bold** marks the two assignments promoted from denominator to input by the final amendment.
"Notes" carries a measured limitation; `—` means none.

| group | metric | unit | worst coverage | notes |
|---|---|---|---|---|
| Shot stopping and goal prevention | `Save rate, %` | rate | 0.993 | — |
|  | `Prevented goals per 90` | per 90 | 0.993 | — |
|  | `Conceded goals per 90` | per 90 | 0.993 | — |
|  | `xG against per 90` | per 90 | 0.993 | — |
|  | `clean_sheet_rate` | rate | 1.000 | — |
|  | `Shots against per 90` | per 90 | 0.993 | — |
| Area control and sweeping | `Exits per 90` | per 90 | 0.993 | — |
|  | `Successful defensive actions per 90` | per 90 | 0.993 | — |
|  | `Aerial duels per 90` | per 90 | 0.993 | — |
|  | `Aerial duels won, %` | rate | 0.959 | undefined 2% |
| Distribution | `Passes per 90` | per 90 | 0.993 | — |
|  | `Accurate passes, %` | rate | 0.993 | — |
|  | **`Short / medium passes per 90`** | per 90 | 0.993 | — |
|  | `Accurate short / medium passes, %` | rate | 0.993 | — |
|  | `Long passes per 90` | per 90 | 0.993 | — |
|  | `Accurate long passes, %` | rate | 0.993 | — |
|  | `Forward passes per 90` | per 90 | 0.993 | — |
|  | **`Vertical passes per 90`** | per 90 | 0.993 | drift 1.2 sd |
|  | `Accurate vertical passes, %` | rate | 0.992 | — |
|  | `Average long pass length, m` | metres | 0.993 | — |
|  | `Back passes received as GK per 90` | per 90 | 0.993 | zero 93% |

#### The common outfield base — 66 metrics, in DEF, MID and FWD

Worst coverage is given for each of the three positions, each over its own seasons and tiers
(DEF 160,806 · MID 125,738 · FWD 107,232 eligible player-seasons). A figure below **0.95** is bold; every one of
them is an undefined percentage, never a missing column (§7.4). `Duels per 90` is the assignment
promoted from denominator to input by the final amendment.

| group | metric | unit | DEF | MID | FWD |
|---|---|---|---|---|---|
| Finishing and shooting | `Goals per 90` | per 90 | 1.000 | 1.000 | 1.000 |
|  | `Non-penalty goals per 90` | per 90 | 0.995 | 0.996 | 0.995 |
|  | `Head goals per 90` | per 90 | 0.995 | 0.996 | 0.995 |
|  | `xG per 90` | per 90 | 0.995 | 0.996 | 0.995 |
|  | `Shots per 90` | per 90 | 0.995 | 0.996 | 0.995 |
|  | `Shots on target, %` | rate | **0.938** | 0.985 | 0.991 |
|  | `Goal conversion, %` | rate | **0.938** | 0.985 | 0.991 |
|  | `Touches in box per 90` | per 90 | 0.995 | 0.996 | 0.995 |
| Chance creation | `xA per 90` | per 90 | 0.995 | 0.996 | 0.995 |
|  | `Assists per 90` | per 90 | 0.995 | 0.996 | 0.995 |
|  | `Key passes per 90` | per 90 | 0.995 | 0.996 | 0.995 |
|  | `Shot assists per 90` | per 90 | 0.995 | 0.996 | 0.995 |
|  | `Second assists per 90` | per 90 | 0.995 | 0.996 | 0.995 |
|  | `Third assists per 90` | per 90 | 0.995 | 0.996 | 0.995 |
|  | `Smart passes per 90` | per 90 | 0.995 | 0.996 | 0.995 |
|  | `Accurate smart passes, %` | rate | **0.374** | **0.710** | **0.620** |
|  | `Through passes per 90` | per 90 | 0.995 | 0.996 | 0.995 |
|  | `Accurate through passes, %` | rate | **0.941** | **0.943** | **0.790** |
|  | `Deep completions per 90` | per 90 | 0.995 | 0.996 | 0.995 |
|  | `Passes to penalty area per 90` | per 90 | 0.995 | 0.996 | 0.995 |
|  | `Accurate passes to penalty area, %` | rate | 0.979 | 0.992 | 0.990 |
| Crossing | `Crosses per 90` | per 90 | 0.995 | 0.996 | 0.995 |
|  | `Accurate crosses, %` | rate | **0.874** | 0.969 | 0.986 |
|  | `Crosses from left flank per 90` | per 90 | 0.995 | 0.996 | 0.995 |
|  | `Accurate crosses from left flank, %` | rate | **0.601** | **0.868** | **0.915** |
|  | `Crosses from right flank per 90` | per 90 | 0.995 | 0.996 | 0.995 |
|  | `Accurate crosses from right flank, %` | rate | **0.659** | **0.926** | **0.947** |
|  | `Crosses to goalie box per 90` | per 90 | 0.995 | 0.996 | 0.995 |
|  | `Deep completed crosses per 90` | per 90 | 0.995 | 0.996 | 0.995 |
| Passing | `Passes per 90` | per 90 | 0.995 | 0.996 | 0.995 |
|  | `Accurate passes, %` | rate | 0.995 | 0.996 | 0.995 |
|  | `Short / medium passes per 90` | per 90 | 0.995 | 0.996 | 0.995 |
|  | `Accurate short / medium passes, %` | rate | 0.995 | 0.996 | 0.995 |
|  | `Long passes per 90` | per 90 | 0.995 | 0.996 | 0.995 |
|  | `Accurate long passes, %` | rate | 0.995 | 0.994 | 0.986 |
|  | `Forward passes per 90` | per 90 | 0.995 | 0.996 | 0.995 |
|  | `Accurate forward passes, %` | rate | 0.995 | 0.996 | 0.995 |
|  | `Back passes per 90` | per 90 | 0.995 | 0.996 | 0.995 |
|  | `Accurate back passes, %` | rate | 0.994 | 0.996 | 0.995 |
|  | `Vertical passes per 90` | per 90 | 0.995 | 0.996 | 0.995 |
|  | `Accurate vertical passes, %` | rate | 0.995 | 0.996 | 0.995 |
|  | `Average pass length, m` | metres | 0.995 | 0.996 | 0.995 |
|  | `Average long pass length, m` | metres | 0.995 | 0.994 | 0.986 |
|  | `Received passes per 90` | per 90 | 0.995 | 0.996 | 0.995 |
|  | `Received long passes per 90` | per 90 | 0.995 | 0.996 | 0.995 |
| Progression | `Progressive passes per 90` | per 90 | 0.995 | 0.996 | 0.995 |
|  | `Accurate progressive passes, %` | rate | 0.995 | 0.996 | 0.994 |
|  | `Passes to final third per 90` | per 90 | 0.995 | 0.996 | 0.995 |
|  | `Accurate passes to final third, %` | rate | 0.995 | 0.995 | 0.995 |
|  | `Progressive runs per 90` | per 90 | 0.995 | 0.996 | 0.995 |
|  | `Accelerations per 90` | per 90 | 0.995 | 0.996 | 0.995 |
| Dribbling | `Dribbles per 90` | per 90 | 0.995 | 0.996 | 0.995 |
|  | `Successful dribbles, %` | rate | **0.945** | 0.993 | 0.993 |
| Defensive actions | `PAdj Interceptions` | PAdj | 1.000 | 1.000 | 1.000 |
|  | `PAdj Sliding tackles` | PAdj | 1.000 | 1.000 | 1.000 |
| Duels | **`Duels per 90`** | per 90 | 0.995 | 0.996 | 0.995 |
|  | `Duels won, %` | rate | 0.995 | 0.996 | 0.995 |
|  | `Defensive duels per 90` | per 90 | 0.995 | 0.996 | 0.995 |
|  | `Defensive duels won, %` | rate | 0.995 | 0.996 | 0.994 |
|  | `Offensive duels per 90` | per 90 | 0.995 | 0.996 | 0.995 |
|  | `Offensive duels won, %` | rate | 0.991 | 0.996 | 0.995 |
| Aerial play | `Aerial duels per 90` | per 90 | 0.995 | 0.996 | 0.995 |
|  | `Aerial duels won, %` | rate | 0.995 | 0.995 | 0.995 |
| Discipline and fouls | `Fouls per 90` | per 90 | 0.995 | 0.996 | 0.995 |
|  | `Fouls suffered per 90` | per 90 | 0.995 | 0.996 | 0.995 |
| Attacking composite | `Successful attacking actions per 90` | per 90 | 0.995 | 0.996 | 0.995 |

#### DEF and MID — the five additional metrics

| metric | unit | DEF coverage | MID coverage | notes |
|---|---|---|---|---|
| `Interceptions per 90` | per 90 | 0.995 | 0.996 | DEF: drift 1.6 sd |
| `Sliding tackles per 90` | per 90 | 0.995 | 0.996 | DEF: drift 1.2 sd |
| `Shots blocked per 90` | per 90 | 0.995 | 0.996 | — |
| `Successful defensive actions per 90` | per 90 | 0.995 | 0.996 | DEF: drift 1.7 sd |
| `Yellow cards per 90` | per 90 | 1.000 | 1.000 | — |

#### FWD — the two additional metrics

`Penalties taken` is the assignment promoted by the final amendment, and the only **accumulator**
in any approved set (§7.8).

| metric | unit | FWD coverage | notes |
|---|---|---|---|
| `Penalty conversion, %` | rate | 0.246 | undefined 72% |
| **`Penalties taken`** | count | 1.000 | zero 72% |

### 7.4 Availability — three different things, kept apart

This section and the Professional Level Index both measured "availability" and reported figures that
look irreconcilable: the Index finds **no metric below 99% anywhere**, while revision 8 of this document
reported metrics as low as 0.246. **Both are correct. They measure different quantities.** The
amendment to this section is to name all three and report all three.

| # | quantity | definition | what it answers |
|---|---|---|---|
| **SRC** | **source-column presence** | at least one in-scope source row of the player-season carries a value in that column | *Does the vendor deliver this column for this league and season?* |
| **VAL** | **valid numerical measurement** | the consolidated player-season value is a real number after the §7.8 rules | *Can a model read a number here?* |
| **UND** | **undefined for want of events** | SRC holds but VAL does not, because the denominator events never occurred — no penalty taken, no cross attempted, no long pass played | *Is the blank an absence of data or an absence of football?* |

**SRC — this is the Index's measure, and it reproduces exactly. VERIFIED** on the 427,558 eligible
player-seasons of §2.6.1, across all **231** approved assignments:

| | measured here | Index `reference/metric_sets.md` §6.1–6.2 |
|---|---|---|
| lowest source presence, any assignment | **0.99846** | 99.85% |
| lowest source presence in any single season | **0.99271** (GK, 2015) | 99.27% (GK, 2015) |
| assignments below 99% overall | **0** | 0 |
| assignments below 99% in any season | **0** | 0 |
| assignments below 95% in any of the 131 leagues | **0** | 0 |

The goalkeeper dip at 2015 is **uniform across all 21 GK columns at exactly the same value**, so it is a
small number of goalkeeper-seasons carrying no metrics at all — not a metric-specific gap that would
bias one construct against another. **No approved metric re-opens the league scope**, and the
131-competition screen and the metric sets are mutually consistent. This is the Index's finding and it
stands.

**VAL — this is what revision 8 reported, and it is the figure a model builder needs. VERIFIED**,
counting an assignment as clearing the gate only if its valid-value share is ≥95% in **every** season
**and** in **every** tier:

| | GK | DEF | MID | FWD |
|---|---:|---:|---:|---:|
| approved assignments | 21 | 71 | 71 | 68 |
| **clearing 95% valid in every season and tier** | **21** | **63** | **67** | **63** |
| below the gate | 0 | 8 | 4 | 5 |
| cohort (eligible player-seasons) | 33,782 | 160,806 | 125,738 | 107,232 |

**UND — the entire gap between SRC and VAL is the undefined case. VERIFIED: across all 231 assignments,
100% of the SRC-but-not-VAL rows have a denominator of zero.** There is no residual: not one
player-season anywhere loses a value for any other reason. The two volume-weighted averages behave the
same way — `Average long pass length, m` is undefined on exactly the 1,192 forward-seasons with no long
passes, and `Average pass length, m` on exactly the 195 defender-seasons with no passes at all.

The complete list of approved assignments below the 95% valid gate, with the minimum over seasons and
tiers, and the share of the position's rows for which the metric is undefined:

| position | metric | min valid | undefined | why |
|---|---|---:|---:|---|
| DEF | `Accurate smart passes, %` | 0.374 | 0.291 | the smart-pass denominator is itself collapsing (§7.7) |
| DEF | `Accurate crosses from left flank, %` | 0.601 | 0.364 | flank-specific crossing is rare for a defender who plays the other side |
| DEF | `Accurate crosses from right flank, %` | 0.659 | 0.311 | the same, mirrored |
| DEF | `Accurate crosses, %` | 0.877 | 0.104 | centre-backs cross rarely |
| DEF | `Shots on target, %` | 0.942 | 0.040 | the shot denominator |
| DEF | `Goal conversion, %` | 0.942 | 0.041 | the shot denominator |
| DEF | `Accurate through passes, %` | 0.942 | 0.045 | the through-pass denominator |
| DEF | `Successful dribbles, %` | 0.945 | 0.027 | the dribble denominator |
| MID | `Accurate smart passes, %` | 0.710 | 0.084 | §7.7 |
| MID | `Accurate crosses from left flank, %` | 0.869 | 0.112 | flank partition |
| MID | `Accurate crosses from right flank, %` | 0.928 | 0.060 | flank partition |
| MID | `Accurate through passes, %` | 0.943 | 0.024 | denominator |
| FWD | **`Penalty conversion, %`** | **0.246** | **0.721** | **a penalty taker is a team role, not a positional attribute** |
| FWD | `Accurate smart passes, %` | 0.619 | 0.102 | §7.7 |
| FWD | `Accurate through passes, %` | 0.789 | 0.075 | denominator |
| FWD | `Accurate crosses from left flank, %` | 0.924 | 0.069 | flank partition |
| FWD | `Accurate crosses from right flank, %` | 0.951 | 0.044 | flank partition |

**Availability was never the binding constraint, and nothing is removed on these grounds.** Every
assignment below the valid gate is an **accuracy percentage whose denominator is a rare event for that
position**. The volume partner of each one has SRC ≥ 0.998 and VAL ≥ 0.99 — the information is present;
it is the *ratio* that is undefined, and a ratio over zero attempts is a question football does not ask,
not a measurement the vendor failed to take.

**`Penalty conversion, %` is the one that needs saying plainly.** Its source column is present on
**100%** of forward-seasons; its value is defined on **27.9%**, because 72.1% of forwards took no
penalty. **This is not noise: the missingness is itself informative**, and it is exactly the case §8 is
built for. Since the final amendment it enters as the ratio **plus** its availability indicator **plus**
`Penalties taken` as a regular input in its own right (§7.2), so "takes his club's penalties at all" and
"converts them" are two readable facts rather than one ratio with a hole in it. It is retained as
approved, and this document records that any result leaning on the *ratio* rests on 27.9% of the FWD
population — while the *responsibility* signal rests on all of it.

**Missingness is documented, never used to remove an approved metric.** No metric is dropped for
availability at this stage. The mechanical guard of §10.5 drops a column only above 95% *missing*, which
none of these reaches; everything else is a selection decision made inside each methodology, on the
development population only.

### 7.5 Exact-zero saturation

A different kind of thinness: the metric is present but the value is zero for most of the population.
**VERIFIED**, approved metrics that are exactly zero on ≥50% of their position's eligible rows:

| position | metric | exact-zero share |
|---|---|---:|
| GK | `Back passes received as GK per 90` | **0.930** |
| DEF | `Head goals per 90` | 0.794 |
| DEF | `Third assists per 90` | 0.735 |
| DEF | `Second assists per 90` | 0.691 |
| DEF | `Assists per 90` | 0.582 |
| DEF | `Non-penalty goals per 90` | 0.561 |
| DEF | `Goals per 90` | 0.539 |
| DEF | `Goal conversion, %` | 0.534 |
| MID | `Head goals per 90` | 0.835 |
| MID | `Third assists per 90` | 0.643 |
| MID | `Second assists per 90` | 0.513 |
| FWD | **`Penalties taken`** | **0.721** |
| FWD | `Third assists per 90` | 0.716 |
| FWD | `Head goals per 90` | 0.613 |
| FWD | `Second assists per 90` | 0.542 |

All but one are genuine: a defender who scored no goals really did score no goals, and the zero is a
measurement, not an absence. They are retained and treated as true zeros under §8.

**`Penalties taken` is the clearest case of a genuine zero carrying information.** Its 72.1% exact-zero
share is precisely the complement of `Penalty conversion, %`'s undefined share (§7.4) — the same fact
seen from the numerator side. Promoted to an input by the final amendment, it converts what was a hole
in a ratio into an observed zero, which every methodology can read directly.

**`Back passes received as GK per 90` is the exception and is flagged as a data-integrity concern.** The
metric counts back-passes a goalkeeper receives; **93.0% of goalkeeper-seasons record exactly zero**,
which contradicts the definition — a goalkeeper playing 450+ minutes receives back-passes. This is a
vendor fault, not a selection judgement. It is retained as approved, carried with its own indicator, and
**a provider query is recorded as an implementation prerequisite** (§16.3). Until that is resolved, no
result may be attributed to goalkeeper distribution on the strength of this column alone.

### 7.6 Redundancy inside the approved sets

Correlated metrics are **not** removed when they represent professionally distinct abilities. The
redundancy that exists is measured, documented, and left for each methodology's own selection stage to
act on. **VERIFIED**, Pearson correlations within each positional group on the **391,791 single-spell
player-seasons** (91.6% of the eligible population), which avoids confounding the correlation with
multi-club aggregation — the same basis the Index uses:

| position | pairs at \|r\| ≥ 0.90 | at ≥ 0.95 | highest |
|---|---:|---:|---|
| GK | **1** | 0 | 0.946 |
| DEF | 12 | 3 | 0.982 |
| MID | 12 | 3 | 0.983 |
| FWD | 6 | 2 | 0.974 |

**No pair reaches 0.99 in any group**, so no two approved metrics are substitutes for one another. The
strongest pairs, which a reader should expect to see collapse during selection:

| \|r\| | pair | positions | why both are kept |
|---:|---|---|---|
| 0.982 | `PAdj Sliding tackles` ↔ `Sliding tackles per 90` | DEF 0.982, MID 0.982 | **the conventional/possession-adjusted pair, deliberately retained** — §7.9 |
| 0.983 | `Passes per 90` ↔ `Short / medium passes per 90` | DEF 0.974, MID 0.983, FWD 0.974 | short passes are the bulk of all passes; the pair separates *volume* from *distribution of length* only in combination with the long-pass columns |
| 0.961 | `Passes per 90` ↔ `Received passes per 90` | DEF 0.961, MID 0.950, FWD 0.954 | giving and receiving are distinct roles in a possession structure even when their volumes track |
| 0.946 | `Short / medium passes per 90` ↔ `Vertical passes per 90` | GK | the goalkeeper's only pair, introduced by the final amendment — see below |
| 0.945 | `PAdj Interceptions` ↔ `Interceptions per 90` | MID | the same conventional/PAdj pair |
| 0.942 | `Dribbles per 90` ↔ `Offensive duels per 90` | DEF | a dribble is one kind of offensive duel; the gap between them is everything else |
| 0.939 | `Accurate passes, %` ↔ `Accurate short / medium passes, %` | DEF 0.938, MID 0.939 | overall accuracy is dominated by short passes; the pair carries long-pass accuracy by subtraction |
| 0.929 | `Goals per 90` ↔ `Non-penalty goals per 90` | DEF 0.925, MID 0.929, FWD 0.927 | the difference is penalties, which is a status fact about the player, not noise |

**The final amendment introduced the goalkeeper set's first and only redundant pair**, and it is
recorded rather than smoothed over: a keeper who plays many short passes also plays many vertical ones
(r = 0.946). The pair is retained because short and vertical distribution are different professional
choices — one is retention, the other is progression — and because the alternative is to withhold
distribution *volume* from the goalkeeper schema entirely, which is what the amendment exists to
correct. The remaining 20 GK metrics are still drawn from four genuinely different goalkeeping facets
and no other pair reaches 0.90.

**The mechanical guard (§10.5) prunes at \|r\| > 0.90 for all three methods identically**, so the pairs
above are resolved the same way for A, B and C and cannot advantage one method over another. What the
guard removes is a *feature-pool* decision made on development data; it does not alter this raw base.

### 7.7 Historical comparability

**VERIFIED**, measuring each approved metric's season-mean trajectory from 2015 to 2025 in units of its
own cross-sectional standard deviation. Metrics whose season means traverse **≥1.00 sd** across the
research range:

| position | metrics ≥1.00 sd | of |
|---|---:|---:|
| GK | **1** | 21 |
| DEF | 7 | 71 |
| MID | 5 | 71 |
| FWD | 4 | 68 |

| metric | position | range | net drift | largest one-season step |
|---|---|---:|---:|---|
| **`Smart passes per 90`** | DEF | **2.66 sd** | −2.66 sd | 1.42 sd at 2016 |
| | MID | **2.50 sd** | −2.50 sd | 0.99 sd at 2016 |
| | FWD | **2.34 sd** | −2.34 sd | 0.78 sd at 2016 |
| `Successful defensive actions per 90` | DEF | 1.74 sd | −1.74 sd | 0.51 sd at 2016 |
| `Interceptions per 90` | DEF | 1.61 sd | −1.61 sd | 0.57 sd at 2016 |
| **`Duels per 90`** | MID | **1.37 sd** | −1.37 sd | 0.36 sd at 2016 |
| | FWD | **1.17 sd** | −1.17 sd | 0.30 sd at 2016 |
| | DEF | **1.00 sd** | −1.00 sd | 0.24 sd at 2016 |
| `PAdj Interceptions` | DEF | 1.37 sd | −1.37 sd | 0.50 sd at 2016 |
| `Through passes per 90` | FWD | 1.29 sd | −1.29 sd | 0.29 sd at 2024 |
| | MID | 1.22 sd | −1.22 sd | 0.30 sd at 2024 |
| `Accelerations per 90` | FWD | 1.27 sd | −0.70 sd | 0.43 sd at 2024 |
| | MID | 1.14 sd | −0.74 sd | 0.39 sd at 2024 |
| **`Vertical passes per 90`** | GK | **1.24 sd** | **+1.24 sd** | 0.23 sd at 2017 |
| `Sliding tackles per 90` | DEF | 1.18 sd | −1.18 sd | 0.20 sd at 2016 |
| `PAdj Sliding tackles` | DEF | 1.08 sd | −1.08 sd | 0.17 sd at 2016 |
| `Successful attacking actions per 90` | MID | 1.04 sd | −1.04 sd | 0.38 sd at 2016 |

**Four of the seventeen rows are assignments the final amendment promoted**, and they are the honest
cost of that amendment: `Duels per 90` drifts at or above 1.00 sd in all three outfield positions, and
the goalkeeper's `Vertical passes per 90` is the **only upward-drifting** metric in any approved set.
They are retained and flagged on exactly the same terms as every other metric here. Promoting them did
not create the drift — it was already present in the denominators, where it silently propagated into
every percentage built on them. Making the volumes visible lets a methodology see and model it.

Three further findings matter for how the results are read.

**1. `Smart passes per 90` does not have a single structural break; it has an eleven-season collapse.**
The operational drift taxonomy classes it `STRUCTURAL_BREAK_LOW_COMPARABILITY` with a break at 2017. The
measurement on the full 131-competition panel shows something worse and more gradual: a monotone decline
of about 2.5 sd across all three outfield positions, consistent with a progressive tightening of the
vendor's definition rather than one re-definition event. Its accuracy partner degrades with it — the
`Accurate smart passes, %` coverage figures in §7.4 (DEF 0.374, FWD 0.619, MID 0.710) are the same
phenomenon seen from the denominator side.

**`Smart passes per 90` is retained as an ordinary raw input with no mandatory normalisation**, as
approved. The treatment is reporting, not transformation:

- it is available to all three methodologies on identical terms, with no privileged correction;
- any engineered feature a methodology builds on it inherits the flag;
- it is a **destination target** (MID target 5, §3.5), and every result on that target is reported with
  the comparability flag and the anchor season attached;
- a degradation observed on it is attributed to the measurement before it is attributed to a method.

Each methodology remains free to normalise it — that is exactly the kind of decision §7.1 leaves to
them — but nothing in this design requires or presumes it.

**2. The defensive-action family shifts at 2016, and possession adjustment does not remove it.**
`Interceptions per 90` traverses 1.61 sd; its possession-adjusted twin `PAdj Interceptions` traverses
1.37 sd. The adjustment shrinks the drift but does not absorb it, so **possession adjustment must not be
treated as a comparability fix**. The same holds for the sliding-tackle pair (1.18 vs 1.08 sd).

**3. The 2024 steps in `Accelerations per 90` and `Through passes per 90` are recent and affect the most
data-rich seasons.** They are smaller than the smart-pass collapse but they land where the population is
largest, so they carry more weight in a pooled fit than their size suggests.

**The common treatment.** Every metric in this table carries a comparability flag in the feature
register (§16.2), and the flag propagates to any engineered feature derived from it. Season is available
to every methodology as context, so a method may learn a season effect if it can; nothing is corrected
centrally. **No approved metric is removed for comparability.**

### 7.8 Aggregation: the accumulators, the denominators, and the consolidation rules

A player-season is built from the in-scope competition rows of §2.3. The rules below are the preliminary
study's, reused unchanged, and they are the reason the extra columns of this section must be carried.

| column class | rule |
|---|---|
| **Season accumulators** | `sum(min_count=1)` over in-scope rows — a null stays null, it does not become zero |
| **Per-90 and possession-adjusted rates** | `Σ(x · minutes) / Σ(minutes where x is non-null)` — minutes-weighted, with the denominator restricted to the rows where the metric exists |
| **Percentages** | reconstruct the ratio: `den = partner · minutes / 90`, `num = x/100 · den`, result `100 · Σnum / Σden`. **Never average percentages** |
| **Volume-weighted averages** | `Average pass length, m` weighted by **total pass** volume; `Average long pass length, m` weighted by **long-pass** volume — not by minutes, and not by each other's volume |
| **`clean_sheet_rate`** | `Σ(Clean sheets) / Σ(Matches played)` — the one constructed name in the sets; raw in tier, derived in definition |

**The 17 season accumulators.** These are raw columns in their own right and are carried for
aggregation; they are not themselves model inputs **unless an approved set names them**, which since
the final amendment exactly one of them does — `Penalties taken`, in the FWD set:

`Goals` · `Assists` · `xG` · `xA` · `Non-penalty goals` · `Head goals` · `Shots` · `Yellow cards` ·
`Red cards` · `Conceded goals` · `Shots against` · `Clean sheets` · `xG against` · `Prevented goals` ·
**`Penalties taken`** · `Matches played` · `Minutes played`.

> **`Penalties taken` is an accumulator, and that changes how it must be read as an input.** It is a
> **season count**, not a rate: it aggregates by `sum(min_count=1)` across a player's in-scope spells,
> and it scales with playing time in a way no other approved input does. Any methodology that derives a
> rate from it must do so explicitly, from `Minutes played` or `Matches played`, which are available
> (§7.11). It is the only approved input for which this caveat exists, and the feature register (§16.2)
> carries it as a unit-class flag.

> **A trap worth recording.** `Conceded goals`, `Shots against`, `Clean sheets` and `xG against` are
> recorded as **0 rather than null for outfield players**, while `Prevented goals` is null for them. Any
> aggregate computed over a mixed-position frame must filter by position first, or it will treat an
> outfielder as a goalkeeper who conceded nothing.

**Denominator columns — now also inputs.** Each approved percentage needs its volume partner present
during aggregation. For most percentages that partner is already in the same position's set. For six
(position, metric) assignments it was not, and those six were previously carried **for aggregation
only** and barred from every model input, schema description and candidate expression.

**The final amendment ends that distinction.** The six are now regular raw predictive inputs (§7.2)
*and* continue to serve as denominators. There is no longer any column that is read but withheld:

| position | metric | serves as denominator for | status |
|---|---|---|---|
| **GK** | `Short / medium passes per 90` | `Accurate short / medium passes, %` | **denominator and approved input** |
| **GK** | `Vertical passes per 90` | `Accurate vertical passes, %` | **denominator and approved input** |
| **DEF** | `Duels per 90` | `Duels won, %` | **denominator and approved input** |
| **MID** | `Duels per 90` | `Duels won, %` | **denominator and approved input** |
| **FWD** | `Duels per 90` | `Duels won, %` | **denominator and approved input** |
| **FWD** | `Penalties taken` | `Penalty conversion, %` | **denominator and approved input** (accumulator) |

**VERIFIED:** **every percentage in all four approved sets has its denominator available**, no approved
set is missing a partner, and **all 231 approved assignments are now simultaneously the set of columns
read and the set of columns a methodology may use.** The two roles are no longer distinguished and no
audit needs to separate them.

`Penalty conversion, %` is the only percentage in the universe whose denominator is a season
accumulator rather than a per-90 rate — the one place where the general `partner()` rule does not apply
and a special case is required. The other four special cases are `Goal conversion, %` and
`Shots on target, %` (both over `Shots per 90`), `Save rate, %` (over `Shots against per 90`) and
`Direct free kicks on target, %` (over `Direct free kicks per 90`, neither of which is in any set).

**The one duplicate column.** The Combined Data export contains `Aerial duels per 90` twice, the second
as `Aerial duels per 90.1`. **VERIFIED byte-identical on all 583,165 of the 632,231 in-scope source
rows where both are present** — the same measurement the Index reports — and on all 580,941 rows that
survive the duplicate-spell rule. It is dropped at load. **It must not be carried as an independent
metric**, which is what an earlier count of "86 professional metrics" did; the true universe is **85**.

### 7.9 Conventional and possession-adjusted metrics

Both forms of the two defensive-action metrics are in the approved sets: `PAdj Interceptions` and
`Interceptions per 90`, `PAdj Sliding tackles` and `Sliding tackles per 90` (the conventional forms for
DEF and MID only). They correlate at 0.945 and 0.982 respectively.

**They are retained together deliberately.** The PAdj form answers *how much defensive work does this
player do relative to how much his team allows the opposition the ball*; the conventional form answers
*how much defensive work does this player do*. For a market value or destination objective both are
meaningful, and the second is the form in which two of the 36 destination targets are defined
(`Interceptions per 90` for DEF and MID, `Sliding tackles per 90` for DEF). **A target's own historical
values must be available as an input**, which is decisive here.

**Possession adjustment is not a comparability correction** (§7.7) and is not used as one.

### 7.10 Destination target history — all 36 verified present

> **VERIFIED: every one of the 36 approved destination performance targets appears in its own position's
> approved raw input set.** GK 6 of 6, DEF 10 of 10, MID 10 of 10, FWD/ATT 10 of 10.

This is the property that makes the destination objective coherent: a model predicting a player's
`Interceptions per 90` at his destination can read his own `Interceptions per 90` history at his source
clubs. Under the preliminary study's sets, **12 of the 36 targets had no input counterpart** in their
own position's pool — exactly three in each position. **VERIFIED**, the twelve, closed by nine distinct
metric names:

| position | target that had no input counterpart |
|---|---|
| GK | `Shots against per 90` · `Accurate passes, %` · `Forward passes per 90` |
| DEF | `Forward passes per 90` · `Interceptions per 90` · `Sliding tackles per 90` |
| MID | `Key passes per 90` · `Interceptions per 90` · `Duels won, %` |
| FWD/ATT | `Goals per 90` · `Key passes per 90` · `Offensive duels won, %` |

Three of these are worth noting because the preliminary pool held a *near* relative rather than the
metric itself: DEF held `PAdj Sliding tackles` but not `Sliding tackles per 90` (r = 0.982), MID held
`PAdj Interceptions` but not `Interceptions per 90` (r = 0.945), and FWD held `Non-penalty goals per 90`
but not `Goals per 90` (r = 0.928). A near relative is not the target's own history, which is why all
three conventional forms are in the approved sets (§7.9).

**The temporal rule is unchanged and binds here:** a target's own history is admissible only from the
**anchor season or earlier** (§4.6, §9 adaptation 6, §14.7). Historical availability of a target metric
is not permission to read it at the destination season.

### 7.11 Economic and contextual information

**Part of the common raw base for all three objectives, including destination performance.** There is
**no with-versus-without experimental arm**; economic information is simply present for every
methodology.

The operational destination system excludes market value so a performance forecast cannot become a price
echo — a product constraint the academic study does not share and does not inherit.

**Hard rules:**

- **No economic value from a season after the anchor season may enter any feature.**
- **Existing Professional Level scores and all derivatives remain excluded from all three objectives**
  (§6.2).
- Market value enters as `mv_end_eur` with its availability indicator; `mv_start_eur` is a feature, not
  an eligibility condition (§4.2).

### 7.12 Season 2015 — retained, with league-season exclusions

**Read this section in the vocabulary of §7.4.** The gate below is **source-column presence**, and the
grain is the **league-season**, which is finer than the per-league grain the Index reports. The two
results are consistent and complementary:

> **VERIFIED at the league grain, on the 231 approved assignments: not one falls below 95% presence in
> any of the 131 leagues.** The worst per-league figure anywhere is **0.9633** (the FWD finishing family
> in 2. HNL). This reproduces the Index's §6.1 result on the amended sets.

> **VERIFIED at the league-season grain: the number of metrics that fail the 95% gate in 2015 but pass
> in 2016 is zero.** Metrics clearing 95%: **2015 → 109, 2016 → 109, 2017 → 109**, of 121 measured.

**The thin league-seasons are thin uniformly, not metric by metric.** In Bosnian Premier League 2015
every metric of the DEF set sits at **0.862** presence, and in Brazil Serie C 2015 at **0.921** — the
same figure for every column, which means a share of player-seasons carries *no* metrics at all rather
than any metric being unmeasured. It is the same signature as the 2015 goalkeeper dip in §7.4. Pooled
across a league's eleven seasons it stays above the 95% league gate, which is why the two grains give
different-looking answers to what is, correctly, the same question.

| metric family | 2015 | 2016 | 2017 |
|---|---|---|---|
| crosses (all variants) | **0.993** | 0.994 | 0.996 |
| shots on target, % · successful dribbles, % · through passes | **0.993** | 0.994 | 0.996 |
| goal conversion, % | 1.000 | 1.000 | 1.000 |
| free kicks (all variants) | **0.933** | 0.928 | 0.932 |

**Positionally, VERIFIED:** GK 114/114/114 · DEF 112/112/112 · MID 112/112/112 · FWD 112/112/113. **No
2015-only failure in any position.** In the **eight classification leagues**, metrics clearing 95% are
110 / 111 / 111 of 121, and the eleven below 95% in 2015 are goalkeeper-only metrics, an external
identifier, the two economic columns and the free-kick family — **not one is a professional performance
metric that degrades in 2015**.

**The defect is at league-season level.** **VERIFIED:** league-seasons below 85% of metrics clearing the
gate number **2 in 2015, 5 in 2016, 2 in 2017** — more in 2016 than in 2015:

| league-season | share ≥95% |
|---|---|
| Bosnian Premier League 2015 · Brazil Serie C 2015 | 0.339 |
| Costa Rican Primera 2016 · Czech FNL 2016 · North Macedonia 2016 · Polish II Liga 2016 · Romanian Liga II 2016 | 0.339 |
| El Salvador Primera 2017 · Tunisia Ligue 1 2017 | 0.336 |

**Adopted:** retain season 2015; exclude individual league-seasons below a fixed threshold, applied
uniformly across all years.

**What retaining 2015 preserves:** **VERIFIED, 1,046 of the frozen 2,101 classification players (49.8%)
have RS1 in 2015**; and for the other two objectives it preserves the historical depth of every
observation anchored in 2016–2020.

### 7.13 Schema compression for MALMAS

All three methods compute features on the **identical full structured matrix**; only MALMAS's
*description* of it is compressed, to one entry per raw metric:

```
name            Progressive passes per 90
meaning         forward passes advancing the ball materially toward the opponent goal
unit            count per 90 minutes
slots           s1 (most recent) .. s5 (oldest observed)
availability    per-slot population share AND per-slot null rate
stats per slot  median / IQR, per slot
access          x["Progressive passes per 90"][k] for k in 1..5, NaN if unobserved
gap vector      g[k] = calendar years between slot k and slot k+1
```

Per-slot statistics and null rates are **mandatory**. The §16.3 pilot checks that agents produce
slot-indexed expressions rather than defaulting to slot 1.

**The schema grows with the sets, and it was measured rather than guessed.** Rendering the block above
for every approved metric with real distributional values:

| position | metrics | **multi-season** schema | approx. tokens | **single-season** schema | approx. tokens | ratio |
|---|---:|---:|---:|---:|---:|---:|
| GK | 21 | 13,801 chars | ~3,833 | 5,953 chars | ~1,653 | 0.43× |
| DEF | 71 | 46,630 chars | ~12,952 | 20,166 chars | ~5,601 | 0.43× |
| MID | 71 | 46,625 chars | ~12,951 | 20,165 chars | ~5,601 | 0.43× |
| FWD | 68 | 44,626 chars | ~12,396 | 19,258 chars | ~5,349 | 0.43× |

**The single-season schema carries the same entries without the slot axis**: name, meaning, unit,
availability and distributional statistics for one observed season, and no `slots`, `stats per slot` or
`gap vector` lines. It measures **0.43×** the multi-season block, so the eight single-season cells added
in revision 10 are the least prompt-expensive in the set — **+8 cells is approximately +3.4
multi-season-run equivalents of schema volume** — and they sit further from the pricing boundary below,
not closer to it.

**All six promoted assignments carry a full schema entry**, with the same `meaning` line, unit class and
per-slot statistics as any other metric. `Penalties taken` declares `season count` rather than
`count per 90 minutes` as its unit, so an agent cannot mistake it for a rate (§7.8).

The largest metric schema is **under 13,000 tokens**, so the expanded sets do not approach the 100K-token
pricing boundary of §15.5 even after instructions, contextual blocks and agent memory are added. Prompt
size remains a pilot measurement (§16.3 question 3), but it is no longer a design risk.

---

## 8. Missing data and incomplete histories

> **Structural missingness and genuine missingness are two different things and are never conflated.**
> *Structural* missingness is the absence of historical depth — a slot that no season fills. *Genuine*
> missingness is an absent measurement or an absent valuation in a season that **is** observed. The
> architecture of §6.1 removes structural missingness from the **final vector** in both settings — the
> single-season representation has no history columns to leave undefined, and the multi-season
> representation uses available-slot reductions (§6.3.1) — while the **raw input of the multi-season
> setting remains legitimately ragged**, with `obs_s{k}` marking which slots exist. Genuine missingness
> survives in both settings, carries its own indicators, and is reported separately (§7.4).

| principle | implementation |
|---|---|
| Missing seasons never encoded as zero | NaN preserved end to end; `fillna(0)` removed from MALMAS (§9) |
| True zeros distinct from missing | a measured zero is a zero; a denominator-zero percentage becomes volume columns plus an indicator |
| Availability indicators | `obs_s{k}` and `avail_{metric}_s{k}` — never merged |
| Depth-meaningful features | `n_obs_seasons`, `span_years`, `n_gap_years` |
| Minimum information | per-feature `min_slots_required`, enforced |

**Three kinds of "missing", never conflated. VERIFIED examples from the approved sets:**

| kind | example | treatment |
|---|---|---|
| **Structurally inapplicable** | `Save rate, %` — goalkeepers only | present in the GK set only; never imputed for outfielders |
| **Denominator-zero** — the undefined case of §7.4 | `Penalty conversion, %` (FWD, defined on 27.9%), `Accurate smart passes, %` (DEF, 70.8%), `Accurate crosses from left flank, %` (DEF, 63.5%) | store **numerator and denominator volumes** alongside the ratio, plus an indicator; the ratio stays NaN, never zero. Since the final amendment the denominator volume is itself an approved input wherever the six promoted assignments supply it (§7.2) |
| **Genuinely absent** | the nine defective league-seasons of §7.12 | excluded at league-season level |

**A fourth case is recorded separately** because it is a vendor fault rather than a modelling case:
`Back passes received as GK per 90` reads exactly zero on 93.0% of goalkeeper-seasons (§7.5). Those
values are *recorded* zeros, so no missingness mechanism fires on them. The column carries an explicit
integrity flag in the feature register so that it is not read as a measurement until the provider query
of §16.3 resolves.

**Gap-aware change features** — all four forms exposed rather than collapsed:

```
d1_raw      = x[s1] − x[s2]          the raw difference
d1_gap      = g[1]                   calendar years between them
d1_rate     = d1_raw / g[1]          per-year rate of change
d1_adjacent = 1 if g[1] == 1 else 0  adjacency indicator
```

**Separating the settings substantially reduces depth-dependent coverage differences between candidates.
It does not eliminate them.** Because the multi-season representation uses available-slot reductions, a
`min_slots_required = 2` feature is defined for essentially the whole setting (§6.3.1), so the spread of
100% / 79.9% / 34.4% that a single unified cell would have imposed (§12.1) is largely removed.

> **Structural missingness survives inside the multi-season setting wherever an approved feature
> genuinely requires three, four or five seasons.** §6.3.1 permits such features with a stated
> methodological justification, and they are undefined for the observations that lack the depth.
> **VERIFIED**, within the two-to-five stratum: three seasons or more are available for **77.3%**
> (market value +1y) · **73.0%** (+3y) · **74.6%** (destination); four or more for **58.0%** · **50.5%**
> · **54.0%**; five for **41.8%** · **32.5%** · **37.7%**. So a `min_slots_required = 4` feature is
> structurally undefined on roughly two in five of its own setting, and a five-season feature on three in
> five. That is accepted, not prevented: the feature is reported with
> the share of its setting on which it is defined (§14.7), and no claim about it may omit that share
> (§14.6).

> **What remains is genuine missingness, and it still produces different valid-row counts per feature.**
> A two-season `Penalty conversion, %` feature is defined on **12.9–15.2%** of its own stratum, and a
> two-valuation economic feature on **84.1%** of destination arrivals, because those events and records
> are themselves absent — not because the seasons are. A feature declaring a deeper minimum is likewise
> screened on its own defined subset. **It must therefore not be claimed that all candidates within a
> cell are evaluated on identical row sets.** What the architecture supports is narrower and sufficient:
> **within a setting, no candidate is undefined merely because the population contains observations with
> one season** — the differences that remain come from genuine missingness and from the declared minimum
> of the few features that need more than two seasons, both of which are measured and reported rather
> than assumed away. Each statistic's complete-pair count is recorded with it (§12.1,
> §14.7) so the residual differences are visible wherever a selection is reported.

**Selection-stage handling.** Screening statistics are computed **pairwise-complete**, with the
complete-pair count recorded and a minimum of 500 rows per statistic — never by dropping rows with any
NaN. With the expanded sets this matters more than it did: a listwise-complete DEF matrix would be
dominated by the 0.374-coverage smart-pass accuracy column and would discard most of the population.

---

## 9. MALMAS adaptations

**MALMAS's original methodology is preserved**, including its six generation agents, router, persistent
memory, two-stage JSON → Python candidate pipeline, internal cross-validated gain score **and its
candidate acceptance rule**. The adaptations below are the ones genuinely required by this study, and
no others. All are **VERIFIED from source**.

**Historical missingness:**

| # | change | location |
|---|---|---|
| 1 | **Remove `fillna(0)`** on numeric columns; pass NaN to XGBoost and use its native sparsity-aware splitting | `preprocess_X` |
| 2 | **Enforce `min_slots_required`** on every generated feature | feature materialisation |
| 2b | **Prefer available-slot forms** (§6.3.1). In a multi-season cell the schema block states the population share at each depth, and the generation prompt requires reductions over observed slots rather than fixed-slot expressions where both express the same quantity. In a single-season cell the schema carries no slot axis at all (§7.13), so no history candidate can be proposed | prompt construction |

> **Item 2b is a prompt-level requirement, not a change to the method.** MALMAS's six generation agents,
> its router, its persistent memory, its two-stage JSON → Python pipeline, its internal cross-validated
> gain score and **its candidate acceptance rule are untouched**. Adaptations 1 and 2 already make
> adaptive candidates expressible — an unobserved slot stays NaN and a minimum is enforced at
> materialisation — so what 2b adds is the instruction and the audit (§14.7), not a new capability.

**Feature-description preservation (a hard prerequisite for Method B):**

| # | change | location |
|---|---|---|
| 3 | **Fix the lost `logic` strings.** The persist step reads `logic` and `type` from a frame that has neither, so natural-language descriptions are silently replaced by placeholders | `persist_top_features_and_update_description` |

**Leakage prevention:**

| # | change | location |
|---|---|---|
| 4 | **Remove `target_bin_avg` from prompts** — target-conditioned statistics reaching the generator is target leakage into generation | prompt construction |
| 5 | **Shuffle and seed the regression KFold**; use `GroupKFold` / `StratifiedGroupKFold` by player | CV construction |
| 6 | **Season-provenance guard** — reject any candidate expression referencing a column from a season later than the anchor | validation |

**Multi-target evaluation:**

| # | change | location |
|---|---|---|
| 7 | **Multi-target gain** — return a vector of per-target relative gains, aggregate it, pass the vector to memory. MALMAS's acceptance rule is applied to the aggregate exactly as published | gain computation |

**Safe and reproducible operation:**

| # | change | location |
|---|---|---|
| 8 | **Sandbox `exec`** — candidate code currently executes unsandboxed | code execution |
| 9 | **Bound the retry loop** at 3 attempts, then discard and record | retry loop |
| 10 | **Reproducibility manifest** per run | run harness |

Items 1, 3, 4, 5, 6 and 8 must be verified by test before any production run (§16.3).

**Multi-target aggregation** normalises per-target gains to a relative, unit-free scale, **equally
weighted**, with per-target contributions reported alongside the aggregate. **No composite targets are
constructed** — aggregation happens in the evaluation of a candidate, never in the prediction objective.

**A note the expanded sets make material.** A destination run now scores candidates against up to ten
targets drawn from a 71-metric base. Pilot question 2 (§16.3) — does aggregation collapse onto the
easiest target? — is the check that this remains a genuine multi-target gain rather than a single-target
one in disguise.

---

## 10. LLM-Select adaptation

### 10.1 Meaningful descriptions are a hard requirement

**VERIFIED from the LLM-Select paper:** with anonymised feature names the method falls **below random on
5 of 7 classification and 6 of 7 regression datasets**. Since MALMAS's generated names are
machine-produced, **adaptation 3 of §9 is a hard prerequisite for Method B**.

### 10.2 What each description carries

```
name                 the generated or original name
meaning              the professional meaning, in plain language
derivation           the mathematical form, in readable notation
inputs               the raw metrics and slots it depends on
historical needs     min_slots_required, and the share of the population where it is computable
prediction task      the objective, target family and positional group
```

**No target-conditioned statistics, no gain values, no correlation with the outcome.** The selector is
data-free by design; performance information would turn it into a wrapper method and destroy the
comparison.

### 10.3 One selection process per target family

One evaluation per feature, with the target family described explicitly, asking for one overall
usefulness score plus a note on which targets it is most relevant to. Aggregation across LLM-Score,
LLM-Rank and LLM-Seq uses **Borda count**, as published.

### 10.4 The description-quality control

For a random 200-feature subsample, the selector is re-run with descriptions reduced to `derivation`
only. The score shift bounds how much of Method B's performance is prose quality. Cost: a few dollars.

### 10.5 The common mechanical quality guard

Methods A, B and C pass their pools through an identical **target-independent** guard:

| stage | uses target information? |
|---|---|
| Drop constant and near-constant columns (<2 distinct values, or >99.5% one value) | No |
| Drop columns with >95% missing | No |
| Drop exact duplicates and \|r\| > 0.999 pairs, keeping the first by a fixed rule | No |
| Correlation pruning at \|r\| > 0.90 | No — feature-feature statistics only |
| ANOVA / mutual-information screening | **Yes** — belongs to the A/C selector, not the guard |

**No approved raw metric is removed by this guard**: the lowest coverage in any set is 0.246
(`Penalty conversion, %`, FWD), far above the 95%-missing threshold, and no approved pair reaches 0.999.
The guard operates on the *engineered candidate pool*, where duplicates and near-aliases are generated.

### 10.6 Comparable feature-set budgets

Both selectors produce a feature set of the **same size** for a given cell. The budget is derived from
the classical arm's stability-selection output **on the development population only** (§13), fixed in
advance, and imposed on the LLM arm as a top-*k* cut.

**The budget is set per cell, and a cell is (objective/version, position, history setting).** The
single-season and multi-season settings of the same position therefore receive their own budgets, each
derived from its own population; neither inherits the other's. Within a cell the budget is identical
across the three methodologies, which is what makes the comparison a comparison of methods.

---

## 11. Classical feature engineering

Built **anew** from the common raw base of §7. No operational engineered vector or feature definition is
reused (§6.2).

| family | content | single-season setting | multi-season setting |
|---|---|---|---|
| Level | current-slot metrics, per 90 and percentages | ✓ | ✓ |
| Peer standing | percentile within (position, season), minimum cell 30 | ✓ | ✓ |
| Context | league tier, club tier, minutes share, competitive-level count | ✓ | ✓ (plus tier movement) |
| Economic | per §7.11 | ✓ (current level) | ✓ (level **and** development) |
| Opportunity | minutes, appearances, minutes per appearance, share at the best tier | ✓ | ✓ |
| Availability | the indicators of §8 | ✓ (measurement only) | ✓ (measurement **and** slot) |
| **Development** | gap-aware change, trend, acceleration, persistence, volatility (§8), in peer-percentile space | — | **✓** |
| **Consistency** | expanding standard deviation, coefficient of variation, worst and best slot | — | **✓** |

**The single-season setting is the same list without the two history families**, and nothing in it is
undefined for want of depth; the budget it would otherwise reserve for those families is available for
within-season structure. **The multi-season setting carries all eight**, with the two history families
written as available-slot reductions (§6.3.1).

Specified at family level deliberately: specific definitions, positional differences and the final set
are developed during the research and are not prescribed here.

---

## 12. Feature selection

### 12.1 Methods A and C — statistical selection

Identical for both:

1. Mechanical guard (§10.5).
2. Supervised screening — ANOVA F for classification, mutual information for regression.
3. Correlation pruning at |r| > 0.90.
4. A model-based selector with a stability requirement: survival in ≥60% of bootstrap resamples.

**Run once per representation cell — and a cell is (objective/version, position, history setting) — on
the whole development population of that cell, then frozen** (§13). For multiple targets, A and C screen
per target and take the **union**, capped at the fixed budget by mean rank: one selection for all three
market value horizons, and one for all of a positional group's destination targets, within each setting.

**Two different things are being counted, and they must not be conflated.**

| | per target | per cell, shared |
|---|---|---|
| **Screening statistics** — the ANOVA / mutual-information / correlation figures a candidate earns | **computed separately for each target**, as approved: a feature is scored against each horizon and each positional performance target in turn | — |
| **The selection process and its output** — the union, the mean-rank cap, the budget, the frozen feature list | — | **one per representation cell**, shared across the whole target family: all three market value horizons, or all of a positional group's destination targets |

So per-target statistics are the *input* to the selection, not a separate selection. **No representation
is ever developed, selected or frozen per horizon, per target or per depth** (§6.1, §15.1), and no
feature list is target-specific.

The population a cell's screening sees is its own setting's development population. That substantially
reduces the depth-driven spread in how many rows each candidate is scored on; it does **not** equalise
them, because genuine missingness differs by metric and a feature may declare a minimum above two
seasons (§8). Every screening statistic therefore carries its complete-pair count — **per target, as it
is computed** — and the counts are reported with the selection, not just computed inside it.

### 12.2 Method B — LLM-Select

One evaluation against the target family (§10.3), cut to the same budget, also run once and frozen.

### 12.3 Candidate acceptance inside MALMAS

Unchanged from the published method. Candidate acceptance during generation is MALMAS's own mechanism
and is not part of this study's experimental design.

---

## 13. Development and test: the split that governs everything

### 13.1 The principle

> **One development population, one held-out test population, split by player.**
>
> **~80%** — feature generation, feature selection, representation optimisation, model training and
> hyperparameter tuning. **~20%** — independent final testing, and nothing else.

There is **one** split. No separate representation-development population and no external development
population exists in this design.

| stage | development (~80%) | test (~20%) |
|---|---|---|
| MALMAS generation | ✓ | ✗ |
| LLM-Select and statistical selection | ✓ | ✗ |
| Feature-set budget | ✓ | ✗ |
| Representation freeze | ✓ | ✗ |
| Model training | ✓ | ✗ |
| Hyperparameter tuning (CV inside development) | ✓ | ✗ |
| **The reported final result** | ✗ | **✓** |

**Each representation is developed once, on the entire development population, and frozen.** It is then
used unchanged across every downstream model, prediction target and historical depth in its cell.
Cross-validation inside the development population tunes models; **it never regenerates a
representation, and a fold boundary is not a reason to re-run MALMAS.**

### 13.2 The split

**Player-grouped and stratified across seasons.** One global player-level assignment, drawn once, shared
by market value and destination performance; one further assignment for classification (§13.4). A player
is on one side or the other, never both.

> **The assignment is shared across history settings, not drawn per setting.** A player whose early
> anchor falls in the single-season setting and whose later anchors fall in the multi-season setting is
> on the **same side of the split in both** — which matters, because **55.2–56.1%** of market value
> players and **25.3%** of destination players appear in both settings (§4.7, §3.3). Drawing a second
> assignment per setting would put the same player in one setting's development population and the
> other's test population, and his own seasons are the most informative rows about him. The single
> global assignment forecloses that by construction; the population-separation audit of §14.7 asserts it
> for every setting.

> **VERIFIED — the split, measured:**
>
> | cell | development | | test | | player overlap |
> |---|---|---|---|---|---|
> | | **observations** | players | **observations** | players | |
> | Market value +1y | **192,117** (80.0%) | 53,341 | **47,902** (20.0%) | 13,310 | **0** |
> | Market value +2y | **152,646** (80.2%) | 45,332 | **37,586** (19.8%) | 10,870 | **0** |
> | Market value +3y | **119,467** (80.2%) | 38,500 | **29,520** (19.8%) | 9,381 | **0** |
> | Destination | **84,691** (80.0%) | 39,607 | **21,164** (20.0%) | 9,861 | **0** |

The three market value horizons and the destination objective are cut by **one** player assignment, so a
player used to build the +1y representation cannot appear in the +3y or destination test set either.

> **VERIFIED — balance on market value, development versus test:**
>
> | | +1y dev | +1y test | +2y dev | +2y test | +3y dev | +3y test |
> |---|---|---|---|---|---|---|
> | mean log-growth | −0.0302 | −0.0272 | −0.0835 | −0.0774 | −0.1495 | −0.1474 |
> | sd log-growth | 0.5461 | 0.5466 | 0.7967 | 0.7990 | 0.9800 | 0.9808 |
> | mean anchor tier | 4.8166 | 4.8143 | 4.6939 | 4.6781 | 4.5852 | 4.5690 |
> | mean age | 26.078 | 26.073 | 25.798 | 25.808 | 25.505 | 25.507 |
> | tier ≤2 share | 15.68% | 15.57% | 16.91% | 16.97% | 18.14% | 18.35% |
> | **anchor seasons covered** | **10** | **10** | **9** | **9** | **8** | **8** |

> **VERIFIED — balance on destination**, total-variation distance development versus test: destination
> tier **0.0102**, position **0.0033**, destination season **0.0078**, historical depth **0.0062**.
> Positions: development ATT 31,447 · DEF 31,446 · MID 16,719 · GK 5,079; test ATT 7,927 · DEF 7,818 ·
> MID 4,148 · GK 1,271.

**Every season appears on both sides**, which is the §14 requirement carried into the split itself.

### 13.3 Why the test set stays valid

The test population is excluded from **all four** of feature generation, feature selection,
representation optimisation and model tuning. That is what makes the final number an honest
out-of-sample estimate.

Inside the development population, cross-validation is a **tuning** instrument: it selects
hyperparameters, and its fold scores are *development* estimates, not results. They are optimistic — the
representation was built using every development row, including the rows in each held-out tuning fold —
and the document reports them as development diagnostics, never as the study's findings.

```
DEVELOPMENT  (~80% of players)
  ├─ MALMAS generation · LLM-Select · statistical selection · budget  →  REPRESENTATION FROZEN
  └─ stratified player-grouped CV  →  hyperparameters  →  final refit on all of development

TEST  (~20% of players)
  └─ scored once, with the frozen representation and the fitted model   ← the reported result
```

**The test population is scored once per method and cell, at the end.** Repeated scoring against it,
with choices made in between, would convert it into a development set; the protocol forbids it, and the
artifact register (§16.2) records the test assignment before any generation run starts.

### 13.4 Classification — one assignment across both versions

The same 80/20 principle applies to both versions. **One classification assignment**, drawn at the
widest classification population and applied to both, so a player cannot be in one version's test set
and the other's development set.

> **VERIFIED — one shared assignment over the 3,755 classification-eligible players (752 to test,
> 20.0%), stratified on class label and qualifying-season band:**

| version | depth | population | development | | | | test | | | |
|---|---|---|---|---|---|---|---|---|---|---|
| | | | **n** | S | E | R | **n** | S | E | R |
| **A** | all four | 2,101 | **1,680** (80.0%) | 59 | 298 | 1,323 | **421** (20.0%) | 15 | 75 | 331 |
| **B** | RS1 | 3,755 | **3,003** (80.0%) | 95 | 649 | 2,259 | **752** (20.0%) | 25 | 165 | 562 |
| **B** | RS1-2 | 2,826 | **2,260** (80.0%) | 97 | 535 | 1,628 | **566** (20.0%) | 21 | 137 | 408 |
| **B** | RS1-3 | 2,101 | **1,680** (80.0%) | 84 | 417 | 1,179 | **421** (20.0%) | 19 | 116 | 286 |
| **B** | RS1-5 | 1,031 | **816** (79.1%) | 55 | 222 | 539 | **215** (20.9%) | 14 | 64 | 137 |

**Version A's class shares survive the split to within 0.05 percentage points** — Superstar 3.51%
development against 3.56% test, Elite 17.74% against 17.81%. **VERIFIED: zero Version A test players sit
in any Version B development set**, at any depth, because there is only one assignment.

Version A's population is identical at all four input depths, so one assignment serves all four.

**Replication and comparison are two distinct reported objects**, and conflating them is the risk:

| what is reported | population | protocol |
|---|---|---|
| **Replication of the preliminary study** | the full frozen 2,101 | **the preliminary study's own protocol, unchanged** — already achieved at 100.000% label agreement (§5.2) |
| **The three-method feature engineering comparison** | 1,680 development / 421 test | the 80/20 protocol above |

The frozen population, outcome definition and class labels are preserved in both. What the 80/20 adds is
a held-out test set that the preliminary study did not have, and it is needed precisely because this
study searches over feature representations — a search the preliminary study never ran, and whose
optimism its protocol was never designed to control.

**The honest note:** the three-method comparison for Version A rests on **421 test players carrying 15
Superstars**. Macro-averaged F1 and the Elite-or-better boundary are the metrics that carry weight at
this size; a per-class Superstar claim does not. Version B at RS1 (752 test players, 25 Superstars) is
the better-powered of the two, which is one practical argument for making it the primary formulation.

### 13.5 Why this keeps the work manageable

The representation is developed once per cell and then frozen, so the number of MALMAS runs equals the
number of representation cells — **32** (§15) — and is independent of the number of horizons, targets,
depths, folds and downstream models, which together number in the hundreds. **No MALMAS run is repeated
for a fold, a target, a horizon, a depth or a model.** The history setting is the **only** axis on which
a second representation is developed, and it adds eight cells, not a multiplier.

---

## 14. Evaluation requirements that bind this stage

> **This section is not the downstream evaluation protocol.** The metrics, the stratified reporting
> tables, the significance treatment, the model selection and the controlled history-depth experiments
> belong to the later stage and are **designed separately** (§15.3, §6.4). What is settled here is only
> what representation development itself depends on and what the later stage cannot repair: **why the
> split is player-grouped and season-spanning** (§14.1–14.4), **the development and test populations it
> produces** (§14.5), **the claims the design forecloses** (§14.6), and **the audits that run against
> the representation** (§14.7).

### 14.1 What each protocol answers

| protocol | the question it answers |
|---|---|
| Random / stratified K-fold | how well does the method predict a randomly drawn observation from the same population? |
| **Stratified player-grouped K-fold** | **how well does it predict an unseen player, across the whole historical population?** |
| Chronological development / test | how well does it predict a later period? |
| Development CV + independent final test | both, at the cost of a fixed partition |

The central research question is the **comparative quality of three feature engineering methodologies
and the resulting predictive representations, across a broad historical population**. It is not a study
of historical deployment.

### 14.2 The protocol, and the evidence for it

> **The primary protocol is a stratified player-grouped split spanning all seasons.**

Three measurements establish it.

**First: a season-partitioned test is not harder, so it does not buy rigour.**

> **VERIFIED** — a thin stand-in model (age, log V₀, tier, position, season) on the +1y growth target,
> 242,789 rows, 66,596 players. *This is a protocol diagnostic, not a research model.*
>
> | protocol | R² |
> |---|---|
> | random 5-fold CV | 0.1863 |
> | player-grouped 5-fold CV | 0.1865 |
> | chronological rolling origin | 0.1727 (folds 0.138 → 0.204, rising with training size) |
> | **single chronological holdout, 2023/24+** | **0.1977 — higher than random CV** |

**Second, and decisively: a season-partitioned test population is systematically unrepresentative of the
population the study is about.** Lower tiers entered the dataset over time, so a recent-seasons test set
is disproportionately low-tier, and the market conditions of the last two seasons are not those of the
ten.

> **VERIFIED — development versus test composition, at equal test fractions:**
>
> | | season-partitioned | **player-grouped** |
> |---|---|---|
> | anchor seasons in the test partition (+1y) | **2 of 10** | **10 of 10** |
> | tier total-variation drift, +1y | 0.0887 | **0.0066** |
> | tier total-variation drift, +2y | 0.1001 | **0.0087** |
> | tier total-variation drift, +3y | **0.1299** | **0.0127** |
> | mean log-growth gap dev vs test, +1y | 0.0360 | **0.0048** |
> | mean log-growth gap dev vs test, +2y | **0.0637** | **0.0058** |
> | mean log-growth gap dev vs test, +3y | 0.0526 | **0.0104** |
> | tier ≤2 share, dev vs test, +3y | 20.1% vs **14.6%** | 18.4% vs 17.8% |
> | mean anchor tier, dev vs test, +3y | 4.38 vs **4.96** | 4.58 vs 4.58 |

The season-partitioned test population is **ten times** further from its development population on tier
composition, and up to eleven times further on the target mean.

**Third: a season-partitioned test would evaluate on 20–25% of the seasons.** **VERIFIED:** the +1y test
would cover anchor seasons 2023 and 2024 of ten; +2y 2022–2023 of nine; +3y 2021–2022 of eight. A result
reported on that basis is a result about two recent seasons, presented as a result about the methodology.

**The honest cost, stated plainly.** Under a player-grouped split spanning all seasons, a model
predicting a 2018 observation may have been trained on 2022 observations of other players. That is
information from after the predicted season. It is acceptable here, and only here, for two reasons: it
is **common-mode** — all three methodologies face it identically, and the study reports the contrast
between them — and the study makes **no deployment claim**. §14.6 records exactly which conclusions this
forecloses. **A season-partitioned evaluation is not run as a secondary protocol**, because a number
reported alongside would invite exactly the deployment reading §14.6 forecloses.

### 14.3 Why grouping by player, specifically

**VERIFIED — the repeated-player structure is pervasive:**

| | +1y | +2y | +3y |
|---|---|---|---|
| observations per player | 3.64 | 3.43 | 3.15 |
| median / p90 / max | 3 / 8 / 13 | 3 / 7 / 12 | 3 / 6 / 11 |
| share of observations whose player has ≥2 | **93.1%** | 92.3% | 91.0% |

And those observations are not independent draws. **VERIFIED:**

- **64.6%** of +1y observations form a consecutive-season pair with another observation of the same
  player, sharing up to **4 of 5 history slots**.
- **66.2%** have a target valuation that is *another observation's anchor input*.
- **160,723** player-target pairs are shared between the +1y and +2y populations; 124,867 between +2y and
  +3y.
- **125,303** anchor rows appear in all three horizon populations.

**Every one of these relations is within a player**, so grouping severs all of them with one mechanism.

**VERIFIED — within-player lag-1 autocorrelation: the log *level* of market value +0.9123; log *growth*
+0.1870.** A player's level is almost perfectly autocorrelated, so under a level target recognising a
player would be worth a great deal; growth is barely autocorrelated, so the approved target already
defuses most of the problem. Grouping closes the rest.

The measured inflation from *not* grouping was ≈0 in §14.2 — but that diagnostic used five features with
no player identity in them, so **it bounds the cost of grouping, not the risk of skipping it.** The
research representations carry hundreds of features including five seasons of a player's own metric
profile across up to 71 metrics, which is far closer to a fingerprint. Grouping is kept because it is
free and the risk it covers cannot be measured in advance.

### 14.4 The stratification

The same mechanism cuts the development/test split of §13.2 and the tuning folds inside development.
Players — not observations — are assigned, stratified on **modal competitive tier band, modal position,
number of observations, and career era** (median anchor season). Target balance is **verified and
reported**, not enforced, so the assignment never uses the outcome.

> **VERIFIED**, five-fold assignment on the +1y population, 716 strata:
>
> | assignment | tier TV | position TV | season TV | mean-target gap |
> |---|---|---|---|---|
> | plain random grouped | 0.0099–0.0134 | 0.0134–0.0170 | 0.0029–0.0092 | 0.0011–0.0031 |
> | **stratified grouped** | **0.0057–0.0077** | **0.0059–0.0090** | 0.0044–0.0079 | 0.0013–0.0033 |
>
> Stratification roughly halves tier and position drift at no cost. Both are an order of magnitude
> better than the season-partitioned split's 0.089–0.130.

### 14.5 Per objective, and per history setting

| objective | development (feature engineering, training, tuning) | **test** (reported) |
|---|---|---|
| **Market value +1y** | 192,117 obs / 53,341 players | **47,902 obs / 13,310 players** |
| **Market value +2y** | 152,646 / 45,332 | **37,586 / 10,870** |
| **Market value +3y** | 119,467 / 38,500 | **29,520 / 9,381** |
| **Destination** | 84,691 arrivals / 39,607 players | **21,164 / 9,861** |
| **Classification A** (all four depths) | 1,680 players | **421 players** |
| **Classification B** RS1 / RS1-2 / RS1-3 / RS1-5 | 3,003 / 2,260 / 1,680 / 816 | **752 / 566 / 421 / 215** |

**The same assignment, resolved per representation cell.** The split is not re-drawn; these are the rows
of each setting that fall on each side of the one global assignment (§13.2). Approximately 80/20 holds in
every cell:

> **VERIFIED — single-season cells**, development / test observations:
>
> | cell | GK | DEF | MID | FWD / ATT |
> |---|---|---|---|---|
> | Market value +1y | 3,292 / 823 | 14,404 / 3,601 | 12,115 / 3,029 | 10,542 / 2,636 |
> | Market value +2y | 2,769 / 692 | 11,986 / 2,997 | 10,082 / 2,521 | 8,926 / 2,231 |
> | Market value +3y | 2,347 / 587 | 10,146 / 2,537 | 8,622 / 2,156 | 7,582 / 1,895 |
> | **Destination** | **1,233 / 308** | 6,481 / 1,620 | 3,290 / 823 | 6,871 / 1,718 |
>
> Multi-season development populations are correspondingly larger — market value +1y GK 13,938 · DEF
> 71,546 · MID 57,134 · FWD 46,882 observations before the split, destination GK 4,809 · DEF 31,163 ·
> MID 16,754 · ATT 30,784 (§3.3, §4.7).

**Destination performance, GK, single-season is the smallest cell in the study: 1,233 development and
≈308 test arrivals**, carrying six prediction targets. It is retained (§6.1) and this figure is stated
wherever its results are reported (§14.6). Every other single-season cell exceeds 2,300 development
observations, and all of them exceed the classification RS1 populations the design already accepts.

Inside development, tuning uses **stratified player-grouped 5-fold** cross-validation for market value
and destination, and **stratified 5-fold by class** for classification — where grouping is moot, since a
player appears once per depth.

**Version A additionally reports the replication on its full frozen protocol** (§13.4), unchanged. That
is a separate reported object from the three-method comparison and is not scored on the 421-player test
set.

### 14.6 What the conclusions may say

| claim | licensed? |
|---|---|
| "Method X produces better representations than Method Y on this population" | **yes** — the held-out test population |
| "The margin holds across competitive levels, positions and seasons" | **yes** — stratified reporting within the test population |
| "Superstar-specific performance differs between methods, Version A" | **weakly** — 15 Superstars in the test set (§13.4) |
| "Method X generalises to future seasons" | **no** |
| "Method X would have performed better had it been deployed in 2021" | **no** |
| "History contributes *n* to classification performance" | **descriptively only**, from Version A's four input depths on one frozen population (§5.1); the controlled restriction that would license a causal reading is deferred with the other depth experiments (§6.4) |
| **"History contributes *n* to market value or destination performance"** | **no** — the two settings are different populations, not a controlled contrast (§6.4); the experiment that could license it is deferred |
| **"The multi-season setting is harder or easier than the single-season setting"** | **descriptively only**, as a difficulty statement about two different populations, never as an information-contribution result (§6.4) |
| **"Method X is better for single-season goalkeepers in destination performance"** | **weakly** — ≈308 test arrivals over six targets (§14.5); the figure is stated with the result |
| "Result R on `Smart passes per 90`" | **only with the comparability flag attached** (§7.7) |
| "Result R on `Penalty conversion, %`" | **only with its 27.9% defined share stated** (§7.4) |
| **"Feature F captures development"**, where F declares `min_slots_required` ≥ 3 | **only with its defined share in the setting stated** (§6.3.1, §14.7) |

### 14.7 Leakage audits

| audit | what it does |
|---|---|
| **Mutation test** | perturb a source column; a feature that does not change is not reading what it claims |
| **Season mutation test** | perturb post-anchor-season values only; a feature that changes is reading the future |
| **Column-provenance audit** | every generated expression is parsed and every referenced column checked against the allowed anchor-or-earlier set |
| **Banned-substring gate** | candidate code rejected if it references known target or post-anchor column names |
| **Target-statistic scan** | prompts scanned for target-conditioned statistics before dispatch |
| **Population-separation audit** | assert that no TEST player identifier appears in any generation, selection or tuning log — **run per representation cell, so a player cannot be development in one history setting and test in another** (§13.2) |
| **Setting-purity audit** | assert that **no feature in a single-season representation references a slot other than the observed season**; and, in a multi-season representation, that **every feature which reads more than one slot** declares `min_slots_required` ≥ 2 and is NaN wherever that minimum is unmet (§6.3.1). **A multi-season feature that reads only the current season is permitted and declares `min_slots_required` = 1** — the audit checks that the declared minimum matches the slots the expression actually reads, in both directions, not that every multi-season feature depends on history |
| **Cutoff audit** | assert that every column an expression reads — professional, positional, economic or contextual — carries a value **as at the prediction cutoff or earlier** (§6.3.2), including the within-season-transfer case |
| **Depth-definedness report** | for every feature in a frozen representation, record the share of its own cell's development population on which it is defined, and the complete-pair count behind each screening statistic (§8, §12.1) — the figure §14.6 requires before a development claim may be made |
| **Input-set audit** | assert that every column referenced by a schema description, a candidate expression or a fitted feature list is one of the position's **231 approved assignments** (§7.2) or an approved contextual or economic column (§7.11) |

> **The denominator-column audit of revision 8 is withdrawn.** It asserted that six specific columns
> appeared in no schema description, no candidate expression and no fitted feature list. The final
> amendment makes all six approved inputs, so that assertion is now false by design and must not be
> carried forward in any implementation. The **input-set audit** above replaces it, and it is the
> stronger check: it tests membership of the approved set rather than absence of a fixed list, so it
> also catches a column that belongs to no set at all — `Red cards per 90`, `Corners per 90`,
> `Free kicks per 90`, `Direct free kicks per 90` and `Direct free kicks on target, %` (§7.2), and the
> pure accumulators of §7.8 other than `Penalties taken`.

---

## 15. Final accounting for the feature engineering stage

**This section accounts for the feature engineering stage only.** The quantities that belong to the
downstream modelling comparison are named in §15.3 and are deferred, not omitted by oversight.

### 15.1 Representation cells — the quantity that drives cost

| cell | history settings × positions | representations |
|---|---|---|
| Classification, Version A | 2 × 4 | **8** |
| Classification, Version B | 2 × 4 | **8** |
| Market value | **2 × 4** | **8** |
| Destination performance | **2 × 4** | **8** |
| **total** | | **32** |

**One architecture, applied four times** (§6.1): every objective and classification version carries a
single-season and a multi-season representation in each of the four positions.

**Nothing else in the design multiplies this table.** Version B at RS1-5 adds nothing, because RS1-2,
RS1-3 and RS1-5 share the multi-season representation; the **three market value horizons share one
representation per position and setting**; the **ten destination targets of an outfield position, and
the six of the goalkeeper position, share one**. The representation count grows only with the history
setting, and only by eight.

### 15.2 Generation and selection

| quantity | count |
|---|---|
| **MALMAS generation runs** (one per representation cell, frozen thereafter) | **32** |
| **LLM-Select processes** (Method B) | **32** |
| **Statistical selection processes** (Methods A and C) | **64** |
| **Final methodology-specific feature representations** | **96** (32 cells × 3 methodologies) |

**The eight added cells are the cheapest in the set.** A single-season MALMAS schema measures **0.43×**
its multi-season counterpart (§7.13), so the increase from 24 to 32 runs is approximately **+3.4
multi-season-run equivalents** of prompt volume — about **14%**, not 33%.

### 15.3 What is counted here — and what is deferred

| quantity | meaning | count |
|---|---|---|
| **Representation cell** | one (objective/version, position, **history setting**) for which a representation is developed | **32** |
| **MALMAS run** | one end-to-end generation session on one representation cell and target family | **32** |
| **MALMAS internal fits** | the fits inside a run that score candidates — part of the generation mechanism (§9, §12.3), never reported as results | not counted here |
| **Selection process** | one application of a selection method to one candidate pool | **96** (32 LLM-Select + 64 statistical) |
| **Final frozen representation** | one (representation cell × methodology) | **96** |
| **Destination targets** | independent single-output predictions the representations must support | **36** |

**Deferred to the downstream modelling and evaluation stage, and deliberately not specified here:** the
roster of predictive model families, the tabular foundation models, the master models that combine their
predictions, the number of downstream prediction cells, the final model fits, the cross-validation and
hyperparameter-tuning budgets, the **controlled history-depth experiments** (§6.4) and the **detailed
evaluation protocol, metrics and reporting tables**. Revision 8 carried a provisional model roster and a
derived fit count; **both are withdrawn.** They are a separate design decision with its own evidence
base, and fixing them here would have committed the study to a modelling architecture before that
evidence was examined.

**What this stage must get right regardless, because the later stage cannot repair it:**

| commitment | where | why it cannot be deferred |
|---|---|---|
| **Two history settings per objective/version and position**, single-season and two-to-five | §6.1 | the representation is the deliverable; a vector with a structurally undefined history block cannot be repaired by any downstream model |
| One shared representation per position **and setting** for market value across its three horizons, and one per position **and setting** for destination across its targets | §6.1, §4.6, §3.5 | the representation is frozen once and reused; if it were built per horizon or per target it could not be shared later |
| Multi-season features written as available-slot reductions with a declared `min_slots_required` | §6.3.1 | a fixed five-slot expression is computable for 32.5–41.8% of its own setting; no later stage can rewrite a frozen feature |
| 36 destination targets, each with its own history available as input | §3.5, §7.10 | a target whose own history is missing from the input set cannot be repaired by any downstream model |
| The 80/20 player-grouped split and the single classification assignment across Versions A and B | §13 | a representation developed on test players is permanently contaminated |
| Generation, selection and freezing happen **once** per cell, never per downstream model or fold | §13.1, §14.2 | repeating MALMAS per model would make the comparison a comparison of search budgets |
| The leakage audits of §14.7 | §14.7 | they run against the representation, not against the model |

### 15.4 Input dimensionality under the amended sets

**VERIFIED**, the raw structured matrix per multi-season representation cell, before any engineered
feature:

| position | metrics *M* | metric cells (5 slots) | availability flags | structural | **total raw columns** |
|---|---:|---:|---:|---:|---:|
| GK | 21 | 105 | 105 | 12 | **222** |
| DEF | 71 | 355 | 355 | 12 | **722** |
| MID | 71 | 355 | 355 | 12 | **722** |
| FWD | 68 | 340 | 340 | 12 | **692** |

Structural = `obs_s1..5` (5) + `g1..g4` (4) + `n_obs_seasons`, `span_years`, `n_gap_years` (3).

**The single-season cells carry 2*M* raw columns** — *M* metric columns plus *M* availability flags, and
no slot axis, gap vector or depth block:

| position | metrics *M* | metric columns | availability flags | structural | **total raw columns** |
|---|---:|---:|---:|---:|---:|
| GK | 21 | 21 | 21 | **0** | **42** |
| DEF | 71 | 71 | 71 | **0** | **142** |
| MID | 71 | 71 | 71 | **0** | **142** |
| FWD | 68 | 68 | 68 | **0** | **136** |

> **Correction to revision 9.** It gave these widths as GK 54, DEF 154, MID 154, FWD 148 — 2*M* **plus
> the 12 structural columns**, in the same sentence that says a single-season cell carries no gap or
> depth structure. The 12 are not merely redundant there, they are **constant**: `obs_s1` = 1,
> `obs_s2..5` = 0, `g1..g4` undefined, `n_obs_seasons` = 1, `span_years` = 0, `n_gap_years` = 0 for
> every row. The mechanical guard of §10.5 drops constant columns, so they never reach a selector. The
> effective widths are **2*M***, as tabled above.

Contextual, demographic and economic columns are additional and identical across positions; in a
single-season cell those are the economic **level** columns only, with no valuation-development columns
(§11).

**Against the preliminary study**, the multiplier on *M* is GK 1.75×, DEF 3.38×, MID 3.09×, FWD 3.24×.
The final amendment contributes 20 columns to a GK cell and 10 to each outfield cell — a 2.6%–9.9%
increase on revision 8, which changes no practical requirement. The consequences of the expansion as a
whole, each already handled:

| consequence | where it is handled |
|---|---|
| MALMAS schema grows ~3× | §7.13 — measured at ≤13,000 tokens, well clear of the pricing boundary below |
| Candidate pools and selection screens grow | §12 — selection runs once per cell and is frozen; the budget is fixed in advance |
| Correlation pruning has more pairs to resolve | §7.6, §10.5 — identical guard for all three methods |
| Pairwise-complete screening statistics matter more | §8 — listwise completion would discard most of a DEF matrix |
| Feature-generation cost rises with column count | §15.2 — the count of generation runs is fixed at 24 by the cell structure, not by the column count |

**No additional experiment is introduced by the expanded sets or by the final amendment.** The cell
counts of §15.1–15.3 are unchanged by either: the sets change what is *inside* a representation, not
how many representations exist.

### 15.5 Verified model identifiers and pricing

| model | identifier | input | output |
|---|---|---|---|
| Claude Haiku 5.5 | `claude-haiku-5-5` | **$0.10 / MTok** | **$0.50 / MTok** |
| | | *above a 100K-token prompt:* **$0.50** | **$2.50** |
| Claude Sonnet 5.5 | `claude-sonnet-5-5` | **$2.00 / MTok** | **$10.00 / MTok** (cache reads $0.10) |

**Batch API: 50% off every token, including cache reads and writes; the discount stacks with prompt
caching.** All generation and selection work here is unattended and therefore batch-eligible.

Three planning cautions: the **100K-token boundary on Haiku 5.5 is a 5× price step** — §7.13 measures
the largest metric schema at ~13,000 tokens, so the boundary is not at risk from the expanded sets, but
it remains a boundary to watch as prompts accumulate; **Haiku 5.5's tokenizer counts the same text as
~30% more tokens** than Haiku 4.5; and **prompt caching across agents within a run** is the largest
single lever.

**No cost figure is presented**, because all projections remain provisional until measured in the §16.3
pilot.

---

## 16. Implementation prerequisites, reproducibility and execution

**Every research design decision in this document is approved and settled.** This section covers only
what must be *done* before the build starts. Nothing here is a design choice.

| | nature | status |
|---|---|---|
| §16.1 MALMAS licensing | a legal and practical prerequisite | **open — must be resolved before any MALMAS code runs** |
| §16.3 the pilot | **six** measurements that must come back acceptable | **open — must be answered before the build** |
| §16.4 the provider query | a data-integrity question put to the vendor | **open — does not block the build** |
| §2.6.1 identity alignment of the three objective populations | a build step, not a design choice | **open — must be done before any feature is built** |
| the downstream model comparison | a later research stage (§15.3) | **not in scope here** |
| everything else in §§1–15 | research design | **approved** |

### 16.1 The MALMAS licensing issue

The repository's licensing does not clearly permit the use and modification this study requires. Two
paths remain: **request written permission** from the authors, or **independently reimplement** the
published method from the paper. **No correspondence has been sent and no reimplementation has begun.**
The §9 adaptation list applies to either path, and the methodological principles of the original method
are preserved under both.

This is a prerequisite, not a research decision: the study's design does not change with the path taken.

### 16.2 Reproducibility and artifact tracking

| artifact | what is recorded |
|---|---|
| The development/test player assignment | the seed, the strata, the full player lists, recorded BEFORE any generation run — this is the study's most load-bearing single artifact |
| **The raw metric register** | the 81 approved metrics with their positional assignment, unit class, aggregation rule, denominator partner, coverage, comparability flag and integrity flag — the machine-readable form of §7 |
| Every MALMAS run | model id, temperature, seed, prompt hash, library versions, full candidate log including rejected candidates |
| Every frozen representation | the feature list with definitions, the budget, the generating run |
| Every downstream fit | the feature set, the fold assignment, the hyperparameters, the metrics |
| Every population | the filter chain, with counts after each filter |
| Every leakage audit | the result, per §14.7 |

### 16.3 The pilot — what must be settled before the build

| # | question | why it is open |
|---|---|---|
| 1 | Do schema-compressed descriptions produce **slot-indexed expressions**, or do agents default to slot 1? | a behaviour of the model, measurable only by running it |
| 2 | Does multi-target aggregation **collapse onto the easiest target**? | §9 adaptation 7; more pressing with ten targets over a 71-metric base |
| 3 | What are the **actual prompt sizes**, call counts and per-run costs? | §7.13 bounds the metric schema; the full prompt is unmeasured |
| 4 | Does **MALMAS's internal candidate-scoring model** handle structured missingness evenly across the three methods? | §9, §12.3; a scorer that imputes silently would advantage whichever method generates denser candidates. This is the generation mechanism, not a downstream family — those are a later stage (§15.3) |
| 5 | Do MALMAS adaptations 1, 3, 4, 5, 6 and 8 pass their tests? | §9 |
| 6 | **Does a single-season cell produce a genuinely different candidate pool from its multi-season counterpart — or only a cleaner vector?** Run one position (DEF) in both settings and compare: the share of candidates unique to each pool, the share of multi-season candidates that are available-slot reductions rather than fixed-slot expressions, and whether the single-season pool exploits within-season structure a unified cell would not have surfaced | the load-bearing claim behind §6.1 is **theoretical**, not measured: separation is justified on final-vector quality, which is measured, and on the expectation of better-targeted generation, which is not. This question makes that expectation falsifiable **before** 32 runs are committed. Vector hygiene alone already justifies the architecture; a negative answer is recorded, not hidden |

**The build does not start until all six are answered.**

### 16.4 The one outstanding data question

`Back passes received as GK per 90` reads exactly zero on **93.0%** of goalkeeper-seasons (§7.5), which
contradicts its own definition. A query to the data provider is recorded as an action. It does not block
the build: the column is retained as approved, carried with an integrity flag, and no result may be
attributed to goalkeeper distribution on its strength alone until the query is resolved.

### 16.5 Read-only verifications — status

| # | verification | status |
|---|---|---|
| 1 | League population reconciliation against the Index | **COMPLETE** (§2.2, §2.6) |
| 2 | **Full rebuild against the Index's reconciliation gate — all 15 checkpoints** | **COMPLETE** (§2.6.1) — 14 reproduce exactly; one is a documented one-row slip in the gate |
| 2b | **Attribution of the 427,989 / 112,610 discrepancy, rule by rule** | **COMPLETE** (§2.6.2) — closed to zero |
| 3 | Market value coverage, by tier and season | **COMPLETE** (§4.2) |
| 4 | Duplicate season-record resolution | **COMPLETE** (§4.3) |
| 5 | Season correspondence of targets | **COMPLETE** (§4.4) |
| 6 | Destination population under the final scope | **COMPLETE** (§3.3) |
| 7 | Evaluation-protocol and representativeness diagnostics | **COMPLETE** (§14.2–14.4) |
| 8 | 80/20 development/test split and balance | **COMPLETE** (§13.2, §13.4) |
| 9 | One shared classification assignment across both versions | **COMPLETE** (§13.4) — zero cross-version leakage |
| 10 | Operational destination target list | **COMPLETE** (§3.5) — 36 targets, verified against `MODEL_REGISTRY_B61.csv` and the 1,440 trained-model files |
| 11 | **The 81 approved metrics exist under their exact column names** | **COMPLETE** (§7.2) |
| 12 | **Set counts reconcile: 21 / 71 / 71 / 68 = 231 slots, 81 distinct** | **COMPLETE** (§7.2) |
| 13 | **Availability of every approved assignment, three ways, by season, tier and league** | **COMPLETE** (§7.4) — reconciled with the Index |
| 14 | **Every approved percentage has its denominator available, and every denominator is now an input** | **COMPLETE** (§7.8) |
| 15 | **All 36 destination targets present in their own positional input set** | **COMPLETE** (§7.10) |
| 16 | **The duplicate export column is identified and excluded** | **COMPLETE** (§7.8) |
| 17 | **Historical comparability of every approved assignment** | **COMPLETE** (§7.7) |
| 18 | **MALMAS schema size under the amended sets** | **COMPLETE** (§7.13) |
| 19 | **Historical-depth distribution of all four objective populations, by position, observations and players** | **COMPLETE** (§3.3, §4.7) — one correction applied to §3.3 |
| 20 | **Computability of depth-adaptive history features at depths 2–5, structural against genuine** | **COMPLETE** (§6.3.1, §8) |
| 21 | **History-only share of a final vector, and single-season schema size** | **COMPLETE** (§6.1, §7.13) |

**All read-only verifications are complete.** What remains open is §16.1, §16.3 and §16.4 — execution
prerequisites, not research decisions.

> **The measurement chain for verifications 19–21** is `measurement/depth_separation/d01`–`d07`, with
> `DEPTH_SEPARATION_REVIEW.md` as its report. It reproduces the authoritative counts of §2.6.1, §3.3,
> §4.7 and §5.3 exactly, and it quantifies the §2.6.1 identity-join prerequisite at its predicted
> magnitude: **77 / 48 / 34 market value anchors (0.023–0.032%) and one destination arrival** do not join
> the §2.1 identification rule. That residue does not move any figure in this document and does not
> relieve the re-keying prerequisite.

---

## 17. Appendix A — provenance of the raw metric sets

This appendix records where the approved sets came from, so the expansion is auditable and so superseded
lists are not mistaken for the current one. **The approved sets are §7; this appendix selects nothing.**

### 17.1 The starting point — the preliminary study's professional pool

> **VERIFIED. GK 12 · DEF 21 · MID 23 · FWD 21 = 77 position–metric slots, 39 distinct metric names** —
> the study calls it the **professional pool**, revision 3, specification Table B. Confirmed three ways:
> the `POOLS` dictionary is **byte-for-byte identical** in the two dataset-building scripts (compared by
> parsing both); its metrics are **all present in all sixteen materialised modelling files**; and its
> counts reconcile with the protocol's frozen 65-candidate family map and the manuscript appendix.

**GK — 12:** `Save rate, %` · `Prevented goals per 90` · `Conceded goals per 90` · `xG against per 90` ·
`clean_sheet_rate` · `Passes per 90` · `Accurate short / medium passes, %` · `Long passes per 90` ·
`Average long pass length, m` · `Accurate long passes, %` · `Exits per 90` · `Aerial duels won, %`

**DEF — 21:** `PAdj Interceptions` · `PAdj Sliding tackles` · `Defensive duels per 90` ·
`Defensive duels won, %` · `Shots blocked per 90` · `Aerial duels per 90` · `Aerial duels won, %` ·
`Passes per 90` · `Accurate passes, %` · `Progressive passes per 90` ·
`Accurate progressive passes, %` · `Long passes per 90` · `Accurate long passes, %` ·
`Progressive runs per 90` · `Goals per 90` · `xG per 90` · `xA per 90` · `Crosses per 90` ·
`Accurate crosses, %` · `Touches in box per 90` · `Yellow cards per 90`

**MID — 23:** `Passes per 90` · `Accurate passes, %` · `Progressive passes per 90` ·
`Long passes per 90` · `Accurate long passes, %` · `Passes to penalty area per 90` · `Crosses per 90` ·
`xA per 90` · `Assists per 90` · `Smart passes per 90` · `Dribbles per 90` · `Successful dribbles, %` ·
`Progressive runs per 90` · `xG per 90` · `Non-penalty goals per 90` · `Shots per 90` ·
`Defensive duels per 90` · `Defensive duels won, %` · `PAdj Interceptions` · `PAdj Sliding tackles` ·
`Aerial duels per 90` · `Aerial duels won, %` · `Yellow cards per 90`

**FWD — 21:** `Non-penalty goals per 90` · `xG per 90` · `Shots per 90` · `Shots on target, %` ·
`Touches in box per 90` · `Offensive duels per 90` · `xA per 90` · `Assists per 90` ·
`Passes to penalty area per 90` · `Crosses per 90` · `Dribbles per 90` · `Successful dribbles, %` ·
`Progressive runs per 90` · `Aerial duels per 90` · `Aerial duels won, %` · `Passes per 90` ·
`Accurate passes, %` · `Defensive duels per 90` · `Defensive duels won, %` · `PAdj Interceptions` ·
`Fouls suffered per 90`

**VERIFIED: all 77 slots survive into the approved sets in the same position.** Nothing was removed.

### 17.2 Why expansion was possible, and the measurement that made it so

The preliminary pool was built for one classification task over **eight competitions and eleven
seasons**, with cohorts of GK 135 / DEF 795 / MID 681 / FWD 490 players. Its restraint — in particular
the deliberately small goalkeeper pool — was a response to that sample size, and the study said so.

This research reads **131 competitions and 427,558 eligible player-seasons**, with cohorts of
**GK 33,782 / DEF 160,806 / MID 125,738 / FWD 107,232** (§2.6). The goalkeeper cohort alone is **250×**
the preliminary study's. The constraint that justified the narrower pool does not exist at this scale,
which is what made a three-fold expansion of the outfield sets a reasonable decision rather than an
indulgent one.

### 17.3 The three categories, kept strictly apart

The preliminary study's 65 candidate features were **39 raw metrics + 13 engineered + 13 contextual**.
That separation is preserved here and matters for reading §7:

| category | what it is | in this study |
|---|---|---|
| **1. Raw performance metrics** | vendor match-performance columns, taken directly | **§7 — the 81 approved metrics.** This is the shared base |
| **2. Engineered features derived from them** | development trends and other derived columns | **built anew by each methodology** (§11, §9). The preliminary study's `trend_*` family is **not** carried |
| **3. Contextual, demographic and economic variables** | age, height, exposure, tier, injury, market value, transfer history | **§7.11, §11** — part of the common base, identical across positions |

**The preliminary study's NORMALIZED representation is not a different metric list** — it keeps the same
names and replaces their values with league/season context-adjusted scores. Likewise its per-dataset
"selected feature sets" are ANOVA-and-correlation-pruned *outputs*. Neither is a raw metric definition
and neither is carried here.

### 17.4 Superseded lists — recorded so they are not mistaken for the current one

- **Revision 2 pools (GK 11 / DEF 17 / MID 18 / FWD 18 = 64)** survive verbatim in
  `scripts/verify_pre_model_raw_datasets.py` as `R2_POOLS`, kept only so the verifier can *compute*
  which 13 features revision 3 added. **Revision 3 added 13 and removed none.**
- **`R3_REJECTED` and `R3_SUPERSEDED_ONLY`** in the same file are proposals explicitly rejected in the
  preliminary study and never used — among them `Interceptions per 90` and
  `Successful defensive actions per 90` for goalkeepers. **They must not be read as part of that study.**
  Note that the approved GK set of §7.3 *does* include `Successful defensive actions per 90`: that is a
  decision taken here, on the 33,782-goalkeeper cohort, not a revival of the rejected proposal.
- `archive/SUPERSEDED_2026-10-06_statistical_pool_expansion_audit.md` — a superseded 42-candidate audit,
  computed on the eight-competition substrate. **Its per-candidate figures do not transfer** to the
  131-competition panel and none of them is quoted in §7.
- Revision 7 §17 of this document described the 12/21/23/21 pools as the open question. **That question
  is closed**; §7 is the answer.

### 17.5 Source references

| # | artifact | what it establishes |
|---|---|---|
| 1 | `research/academic_research/scripts/build_pool_from_pre_agg.py` (`POOLS`) | the frozen preliminary pools, in canonical column order |
| 2 | `research/academic_research/scripts/build_pre_model_raw_datasets.py` (`POOLS`, `TRENDS`, `COMMON_RS1`/`COMMON_MULTI`) | **byte-for-byte identical pools**, verified by parsing both files |
| 3 | `research/academic_research/data/pre_model_raw/{GK,DEF,MID,FWD}_{RS1,RS1_2,RS1_3,RS1_5}_RAW.csv` | 16 materialised modelling files — ground truth of what the preliminary models consumed |
| 4 | `research/academic_research/data/pre_model_raw/FEATURE_MANIFEST.csv` | 715-row manifest; raw metrics are the rows with `group = professional_level` |
| 5 | `research/academic_research/data/pre_agg/PRE_AGG_SCHEMA.csv`, `AGGREGATION_MANIFEST.csv` | the role taxonomy and the per-metric aggregation rule of §7.8 |
| 6 | `research/academic_research/METRIC_UNIVERSE_INVENTORY.md` | **the full 85-metric universe** in 13 professional categories, with a definition for every metric, the per-position status, and the accumulator and denominator tables |
| 7 | `research/academic_research/RAW_METRIC_SET_PROPOSAL.md` | the measured proposal that preceded the approved sets, with the decision rules and the per-metric evidence |
| 8 | `research/academic_research/PROFESSIONAL_LEVEL_INDEX_METHODOLOGY.md` | the shared data foundations of §2 — competitions, identity, tiers, aggregation scope |
| 9 | `live/MODEL_REGISTRY_B61.csv` | the 36 destination targets (§3.5, §7.10) |
| 10 | `research/academic_research/full_research/professional_level/HANDOVER_SAGI/` — `DATA_CONSTRUCTION.md`, `PROFESSIONAL_LEVEL_INDEX_METHODOLOGY.md`, `reference/{identity_exceptions.csv, leagues.csv, metric_sets.md, season_windows.csv, metric_redundancy.csv}` | the approved Professional Level Index handover package: the construction rules, identity exceptions, competition ladder and season windows reproduced in §2, and the metric-set agreement of §7.2. **Read-only in this study** |
| 11 | `research/academic_research/full_research/feature_engineering/measurement/revision9/` — `p01_pop.py` … `p08_validate.py`, `p04_sets.json`, `p05_stats.csv`, `p05_stats.json`, `fe_lists.md` | the measuring chain behind the VERIFIED figures of §2, §7 and §15.4: population rebuild and gate reproduction, the rule-by-rule attribution ladder, the shared-population panel, the approved sets, the three-way availability measurement, the §7.3 tables, and the published-table validator |
| 12 | `research/academic_research/full_research/feature_engineering/DEPTH_SEPARATION_REVIEW.md` (revision 2, **approved**) and `measurement/depth_separation/` — `d01_depth.py` … `d07_vector_shape.py` | the investigation behind the representation architecture of §6.1: the depth distributions of §3.3 and §4.7, the composition of the single-season stratum quoted in §6.4, the adaptive-computability measurements of §6.3.1 and §8, the history-only share of a final vector, and the single-season schema size of §7.13. Its recommendation is **incorporated in this revision**; where the two differ, **this document governs** |

---

## Summary

**The shared raw information base.** **GK 21 · DEF 71 · MID 71 · FWD 68 — 231 positional metric
assignments over 81 distinct metrics**, built as one goalkeeper set plus a **66-metric common outfield
base** with a five-metric defensive supplement for DEF and MID and two penalty metrics for FWD. The
final amendment promoted the six previously aggregation-only assignments — GK
`Short / medium passes per 90` and `Vertical passes per 90`, `Duels per 90` in all three outfield sets,
and FWD `Penalties taken` — to regular raw predictive inputs for all three methodologies. They remain
denominators as well, so **every approved percentage still reconstructs correctly** and there is no
longer any column that is read but withheld. Every metric of the preliminary study's 12/21/23/21 pools
survives in the same position; **nothing was removed**, and 154 slots were added. All 81 exist under
their exact Combined Data column names, and **all 36 destination performance targets appear in their
own position's input set**, closing the twelve that the preliminary pools left without an input
counterpart. `Smart passes per 90` is retained as an ordinary raw input with no mandatory
normalisation, carrying a measured comparability flag.

**Measured limitations, documented and not resolved by deletion.** Availability is reported three ways
and the three are never conflated. **Source-column presence** never falls below **99.27%** for any of
the 231 assignments in any season, and below **95% in none of the 131 leagues** — reproducing the
Index's finding exactly. **Valid numerical values** clear 95% in every season and every tier for
**21/21 GK, 63/71 DEF, 67/71 MID, 63/68 FWD**, and **100% of the gap between the two is the undefined
case**: a percentage over events that never occurred. The sharpest is `Penalty conversion, %`, present
on 100% of forward-seasons and defined on 27.9%; since the amendment, `Penalties taken` carries the
penalty-responsibility signal on all of them. `Back passes received as GK per 90` reads exactly zero on
93.0% of goalkeeper-seasons — a vendor fault, flagged, with a provider query recorded. Seventeen
(position, metric) rows drift ≥1.00 sd across 2015–2025, led by `Smart passes per 90` at 2.34–2.66 sd;
four of them are promoted assignments, whose drift was previously invisible inside the percentages they
denominate. Possession adjustment shrinks the defensive-action drift but does not remove it, so it is
not treated as a comparability fix. The goalkeeper set has **one** correlated pair at 0.90 — introduced
by the amendment and retained deliberately — and the outfield sets 6–12 each, documented and left to
each methodology's own selection stage.

**Shared data foundations.** 131 competitions, 79 countries, tiers 1–8, seasons 2015–2025, adopted
exactly from the Professional Level Index, with its identification rule and 595 adjudicated exceptions,
its duplicate-spell rule, its positional mapping (attacking midfielders are MID) **and its career-carry
resolution order**, its completed-season requirement, and its rule that **eligible competitions are
filtered before aggregation**. The population was rebuilt from Combined Data and **every checkpoint of
the Index's reconciliation gate reproduces**: one authoritative count of **427,558 eligible
player-seasons over 111,935 players**. Revision 8's 427,989 / 112,610 is withdrawn and the 431/675 gap
is attributed rule by rule in §2.6.2. Objective-specific populations may differ and are defined in
their own sections; this common base may not. Version A's frozen eight-league research definition is
preserved unchanged.

**Objectives and methods.** Three objectives — career classification, market value and destination
performance — and exactly three feature engineering methodologies: classical, LLM-based (MALMAS →
LLM-Select) and hybrid. Economic and contextual information is part of the common base for all three
objectives, with no with-versus-without arm. No operational engineered vector and no Professional Level
score enters as a research feature.

**One representation architecture, applied to all four objective/version families.** Each carries **two
independently developed representations per position and per methodology**: a **single-season**
representation built from one observed season, with no historical development features and therefore no
structurally undefined history block; and a **multi-season** representation shared by observations with
**two to five** observed seasons, carrying development, trends, consistency and competitive-context
history written as **available-slot reductions with a declared `min_slots_required`** — never as
expressions that assume five populated slots. Within each setting the representation is shared: **one
per position across all three market value horizons** (log-growth targets, with mandatory reconstruction
of absolute values) and **one per position across all of that group's destination targets** — ten for
DEF, MID and ATT, six for GK. Both classification versions keep all four input depths inside the two
settings. Revision 9's unified market value and destination representations are **withdrawn**: the
decision rests on the quality of the final engineered vector, where **22.0–30.0%** of a multi-season
vector is history-only and would be structurally undefined for the **21–24%** of observations with one
season, and on the comparability of selection statistics inside a cell. **Structural missingness and
genuine missingness are kept distinct throughout**, and every positional group is retained, including
destination performance goalkeepers in the single-season setting, whose ≈308 test arrivals are
documented wherever their results appear.

**The split.** One **~80/20 player-grouped, stratified, season-spanning split**, assigned once and
frozen before any generation run, and **shared across history settings** — so a player whose anchors
fall in both settings is on the same side in both, which 55.2–56.1% of market value players and 25.3% of
destination players are. One classification assignment shared by both versions, making cross-version
leakage structurally impossible. Every representation is developed once on the whole development
population of its cell and frozen, then reused across its horizons, targets and depths; no MALMAS run is
repeated for a fold, a target, a horizon or a model. The test population is scored once, at the end. The
replication of the preliminary study under its own frozen protocol remains a separate reported object.

**The accounting for this stage.** **32 representation cells · 32 MALMAS generation runs · 32
LLM-Select processes · 64 statistical selection processes · 96 final methodology-specific feature
representations · 36 destination targets the representations must support.** The eight cells added by
the history separation are the least expensive in the set — a single-season schema is **0.43×** a
multi-season one, about **+3.4 run-equivalents** of prompt volume — and the history setting is the
**only** axis on which a second representation is developed. The amended metric sets raise the raw
column count per multi-season cell to 222 (GK) and 692–722 (outfield), against **42 / 136–142** in a
single-season cell, and the MALMAS schema to ≤13,000 tokens, comfortably clear of the 100K pricing
boundary. Neither change **introduces a new experiment**.

**What is deliberately not specified here.** The downstream predictive model families, the tabular
foundation models, the master models that combine their predictions, the downstream prediction,
cross-validation and tuning budgets, the **controlled history-depth experiments**, and the **detailed
downstream evaluation protocol**. **This stage is data preparation, feature generation, feature
selection and the construction of the 96 final representations.** The provisional model roster and fit
counts carried in revision 8 are withdrawn; that comparison is designed separately, on its own evidence.
What this document does fix for it — because the later stage cannot repair any of them — is the
two-setting representation architecture and its sharing rules, the adaptive form of history features,
the 80/20 player-grouped split and its leakage constraints, the develop-once-and-freeze rule, and the
audits of §14.7.

**What is open.** Three things, none of them a research decision: the **MALMAS licensing path**, the
**six pilot verifications**, and the **provider query** on the goalkeeper back-pass column. One research
prerequisite remains a build step rather than a choice: **re-keying the three objective populations to
the §2.1 identification rule** (§2.6.1), whose residue is measured at 0.023–0.032% of market value
anchors and one destination arrival. No implementation, model training or paid API experiment has been
started.
