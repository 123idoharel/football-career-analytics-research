# Professional Level Index — research methodology
 
**Final revision, 2026-12-18.** Supersedes all previous revisions.
**Status:** for approval. Nothing implemented; no model trained; no paid API call made.

A universal 0–100 measure of a footballer's professional level, comparable across competitive environments,
built by two methodologically independent approaches — one classical, one LLM-based — and evaluated without
using market value to construct, calibrate or select either index.

Labels used throughout: **VERIFIED** (measured from project data during preparation), **APPROVED** (a fixed
research decision), **OPEN** (to be resolved during the research).

Companion document: `FEATURE_ENGINEERING_REVIEW.md` — not modified by this revision; §2.6.5 reconciles
its population figures against this document's, and §4.2.2 reconciles its coverage figures.

> The operational Professional Level (`PL_CANON`, `PL_OBSERVED`, `pl_*`, `sq_wmean`, `LEVEL`, `B61_PL` and
> all derivatives) is excluded completely: not an input, not a baseline, not a comparator.

---

## Contents

1. [Objective and definition](#1-objective-and-definition)
2. [League scope and population](#2-league-scope-and-population)
3. [Data-quality and eligibility requirements](#3-data-quality-and-eligibility-requirements)
4. [Classical methodology](#4-classical-methodology)
5. [Independence of the two approaches](#5-independence-of-the-two-approaches)
6. [LLM methodology and configurations](#6-llm-methodology-and-configurations)
7. [Scoring scale and reference profiles](#7-scoring-scale-and-reference-profiles)
8. [Sampling strategy](#8-sampling-strategy)
9. [Evaluation framework](#9-evaluation-framework)
10. [Pilot, compute and API](#10-pilot-compute-and-api)
11. [Execution plan and artifacts](#11-execution-plan-and-artifacts)
12. [Summary and decisions requiring approval](#12-summary-and-decisions-requiring-approval)
13. [Appendix A — included leagues](#appendix-a--included-leagues-131)
14. [Appendix B — excluded leagues](#appendix-b--excluded-leagues)

---

## 1. Objective and definition

### 1.1 The construct **(APPROVED)**

**The Professional Level Index of a player-season is the professional standard of football that player
demonstrated in that season, expressed on a 0–100 scale whose meaning does not depend on the competition he
played in.**

The scale is intended primarily for **comparison between players in the same positional group across
different competitive environments**. Two forwards with the same score played to the same professional
standard, whether in the Premier League or the Icelandic Besta-deild karla.

### 1.2 Boundaries

| It is not | Consequence |
|---|---|
| A league ranking | Competitive difficulty is something the index accounts for, not something it outputs. §9.2 examines whether this holds, descriptively. |
| A market-value proxy | Market value enters once, after both indices are frozen (§9.3). Never an input, target, weight or selection criterion. |
| A prediction | It measures a demonstrated standard in an observed season. Forecasting belongs to the companion document. |
| A within-league percentile | Standardising inside a competition says "above average for this league" and cannot support cross-environment comparison. Within-league statistics remain available as *components* of the classical approach (§4.3) and as LLM input (§6.4). |
| A performance translation | It does not predict what a player's metrics would be elsewhere. |

### 1.3 The research problem

Observed output confounds the player with his circumstances — the difficulty of the competition, his tactical
role, the quality of his team, his playing time, and chance. Separating the player from the rest is the
research question. **This document does not claim to solve it**; it proposes two independent attempts and an
honest evaluation of both.

### 1.4 Contribution

1. A player-level professional index built from measured football alone, with economic information excluded
   from construction entirely and held out as an external comparison.
2. A head-to-head comparison of a statistical index and an anchored LLM assessment on the same
   player-seasons under the same scale definition.
3. A controlled investigation of **what information representation improves an LLM's professional
   judgement** (§6), rather than the uninformative exercise of supplying all available data and reporting a
   correlation.

---

## 2. League scope and population

### 2.1 Summary **(APPROVED, figures VERIFIED)**

**131 competitions · 79 countries · tiers 1–8 · seasons 2015–2025.**
**Screened population 427,782 player-seasons / 112,159 players; scoreable population (resolved position)
427,558 / 111,935 — see §2.6.1.**

Full league list: [Appendix A](#appendix-a--included-leagues-131). Exclusions: [Appendix B](#appendix-b--excluded-leagues).

### 2.2 Exclusion of youth and development competitions **(APPROVED)**

Youth competitions are excluded by source — `tiers/youth_tiers.csv` (52 competitions) is a separate,
non-poolable scale.

**Reserve-team clubs competing in ordinary senior leagues are retained.** The exclusion applies to
competitions designed for reserve or age-restricted football, not to clubs. Bayern München II in the
Regionalliga, Barcelona Atlètic in Segunda RFEF and Jong AZ in the Eerste Divisie all remain in the
population; within the 131 eligible leagues they account for **1.90% of rows (VERIFIED)**.

A competition is excluded as a development competition if **either**:

- **A — club composition:** ≥50% of its qualifying player-seasons are at second teams or age-restricted
  teams of a parent club; **or**
- **B — age profile:** median player age ≤21 **and** ≥50% of player-seasons aged ≤21.

**Four competitions are excluded (VERIFIED):**

| competition | country | tier | reserve-club share | median age | share ≤21 | criterion |
|---|---|---|---|---|---|---|
| Premier League 2 | England | 6 | **100.0%** | 19.0 | 90.9% | A + B |
| Kazakh 2. Division | Kazakhstan | 8 | **72.4%** | 19.0 | 78.8% | A + B |
| MLS Next Pro | USA | 8 | **72.3%** | 21.0 | 55.6% | A + B |
| Nigerian Creative Championship | Nigeria | 8 | 0.0% | **17.0** | **95.7%** | B |

Each criterion is necessary. Criterion A alone misses the Nigerian Creative Championship, whose clubs carry
ordinary names but whose median player is seventeen. Criterion B alone would be a blunt instrument without
the club-composition evidence that makes the Kazakh and MLS cases unambiguous — the Kazakh clubs are
literally named *Astana Res.*, *Atyrau Res.*, *Aksu Reserve*.

**190 senior competitions remain** (519,789 player-seasons at ≥450 minutes, 145,864 players).

### 2.3 Audit of the age screen **(VERIFIED — requested verification)**

Every tiered senior competition with median age ≤23, ordered:

| competition | tier | obs | median age | mean age | share ≤21 | outcome |
|---|---|---|---|---|---|---|
| Nigerian Creative Championship | 8 | 675 | **17.0** | 17.1 | 95.7% | excluded — development |
| Kazakh 2. Division | 8 | 1,126 | **19.0** | 20.1 | 78.8% | excluded — development |
| Premier League 2 | 6 | 1,179 | **19.0** | 19.5 | 90.9% | excluded — development |
| Estonian Esiliiga A | 8 | 646 | **20.0** | 20.9 | 69.0% | **retained as senior**; fails data screen (646 obs, 3 seasons) |
| Lithuanian 1 Lyga | 7 | 631 | **21.0** | 21.9 | 54.0% | **retained as senior**; fails data screen (631 obs, 3 seasons) |
| MLS Next Pro | 8 | 2,151 | **21.0** | 21.0 | 55.6% | excluded — development |
| Irish First Division | 8 | 1,170 | 22.0 | 23.2 | 38.1% | retained |
| 2. HNL | 7 | 2,272 | 22.0 | 23.5 | 39.3% | retained, **eligible** |
| Azeri Birinci Dasta | 8 | 1,512 | 22.0 | 22.4 | 46.5% | retained, **eligible** |
| Kazakh 1. Division | 8 | 1,125 | 22.0 | 23.2 | 43.5% | retained |
| Serie D – Girone A | 8 | 742 | 22.0 | 23.8 | 42.7% | retained |
| *(22 further competitions at median 23.0)* | | | | | | retained |

**Three findings from the audit:**

1. **The ≤21 boundary falls in a clean gap.** No competition has a median age between 21 and 22. Every
   competition at median 22 or above is unambiguously senior; every competition at ≤21 is either a confirmed
   development competition or a second division dominated by reserve teams and teenagers.
2. **Two borderline cases were reinstated as senior.** The Estonian Esiliiga A (43.1% reserve clubs) and the
   Lithuanian 1 Lyga (30.5%) are official second divisions. Under the revised rule — exclude development
   *competitions*, not reserve *clubs* — they are senior competitions. Both then fail the data screen on
   observation count and season coverage, so the population is unchanged, but **they are now excluded for
   data reasons rather than misclassified as development football.**
3. **No legitimate senior competition is excluded by the age criterion.**

### 2.4 Independent corroboration of professional status **(VERIFIED)**

The project holds an independently researched competition classification in
`speed_enrichment/LIVE_SOFASCORE_LEAGUE_MAPPING.csv`, built from external tournament research in October 2026
with country attributed as the modal country of resolved club entities. It classifies competitions as
`SENIOR_PROFESSIONAL`, `SENIOR_SEMI_PRO_AMATEUR`, `YOUTH_U17_U23`, `RESERVE_B_TEAM` or
`COLLEGE_UNIVERSITY` — a source constructed for an unrelated purpose and therefore a genuine external check.

Across the 194 tiered competitions it matches 192, and the agreement is close to complete:

- It flags exactly two as `YOUTH_U17_U23`: **Premier League 2 and the Nigerian Creative Championship** — the
  same two that criterion B identifies. **Independent confirmation of the age screen.**
- It flags seven as `SENIOR_SEMI_PRO_AMATEUR`: Swiss 1. Liga Classic, English Non-League Step 7, and the five
  German Regionalliga divisions. **All seven already fail the data-quality screen** (§3).
- **Every one of the 131 eligible leagues is classified `SENIOR_PROFESSIONAL`**, with the single exception of
  the Belarusian Premier League, which is simply absent from the mapping and is Belarus's top division.

It classifies MLS Next Pro and the Kazakh 2. Division as `SENIOR_PROFESSIONAL`, where our club-composition
evidence does not. We retain the exclusion: 72% reserve clubs and a median age of 19–21 is direct measurement
of what those competitions are, and is stronger evidence than a name-based classification.

### 2.5 Whether to exclude exceptionally low-level competitions **(investigated — recommendation: no further exclusion)**

The concern is legitimate: including very weak competitions could distort the scale for the population of
primary interest. Three lines of evidence were examined, none using index scores or market values.

**(a) Professional status.** The independent classification of §2.4 finds no semi-professional or amateur
competition among the 131 eligible leagues. The seven it identifies are all removed by the data screen
already. The screen has, in effect, done the professional-relevance filtering.

**(b) Participation in the professional pyramid.** For each eligible tier-8 league, the share of its players
ever observed at tier ≤6 **(VERIFIED)**:

| league | ever tier ≤6 | league | ever tier ≤6 |
|---|---|---|---|
| J3 | 56.0% | Besta-deild karla | 25.7% |
| China League One | 41.7% | K4 League | 21.2% |
| Cyprus 2. Division | 39.6% | Polish II Liga | 19.9% |
| English National League | 32.0% | Azeri Birinci Dasta | 19.0% |
| Ettan | 31.7% | Guatemalan Liga Nacional | 16.5% |
| K3 League | 29.2% | Norwegian 2. Division | 14.7% |
| Irish Premier Division | 25.8% | USL League 1 | 14.1% |
| Segunda RFEF | 13.3% | Panama LPF | 12.8% |
| Northern Irish Premiership | 12.7% | Honduran Liga Nacional | 12.5% |
| El Salvador Primera División | 11.9% | Danish 2. Division | 11.2% |
| Thai League 2 | 8.6% | Nicaragua Primera Division | 5.8% |

Every eligible tier-8 league exchanges players with the professional core. The median tier-7 league sits at
39.6% and the lowest tier-8 league at 5.8% — thinner, but not an isolated pocket.

**(c) National top divisions at tier 8.** Eight of the 22 eligible tier-8 leagues are a country's entire
senior top division: Iceland, Republic of Ireland, Northern Ireland, Guatemala, El Salvador, Panama,
Honduras, Nicaragua. A tier cutoff would remove eight countries completely from a study whose claim is
cross-environment comparability.

**(d) The distributional worry is answered by the scale, not by the population.** The concern that weak
leagues compress the region of interest would apply if the scale were pinned to population quantiles. It is
not: §7.1 defines the scale by qualitative professional descriptions, with **no requirement that the
population median equal 50** and no prescribed share of scores at either end. Extending the population
downward therefore extends the lower tail; it does not move the region of interest.

**Recommendation: no exclusion beyond the data screen.** Any further cut would need a criterion we cannot
justify on professional-relevance or data grounds — and the only remaining discriminator would be the
resulting scores, which is explicitly ruled out.

### 2.6 Final population **(VERIFIED)**

#### 2.6.1 Two population figures, used consistently

The index is assigned per positional group, so a player-season without a resolved position cannot be scored.
Two figures are therefore distinguished **throughout this document and in every artifact**:

| population | definition | player-seasons | players |
|---|---|---|---|
| **Screened population** | passes league eligibility (§3.2) and player-season eligibility (§3.3) | **427,782** | **112,159** |
| **Scoreable population** | screened **and** with a resolved position — the population both approaches operate on | **427,558** | **111,935** |

**224 player-seasons (0.05%) have no resolved position** even after the career-carry rule (§3.3). They
affect 224 distinct players, none of whom has another eligible season, so the player count falls by 224.

**Every figure below, every sampling frame, every evaluation population and every artifact row count refers
to the scoreable population of 427,558 unless the row is explicitly labelled "screened".** The screened
figure is retained only to document what the 585 exclusions cost. The league tables in Appendix A report
screened observations, since league eligibility is decided before position resolution; the difference is at
most a handful of rows per league.

#### 2.6.2 Scoreable population by tier

Player counts per tier sum to more than 111,935 because a player observed in two tiers is counted in both.

| tier | leagues | countries | player-seasons | players | MV coverage |
|---|---|---|---|---|---|
| 1 | 5 | 5 | 20,462 | 5,845 | 99.1% |
| 2 | 6 | 6 | 25,650 | 9,441 | 94.8% |
| 3 | 8 | 8 | 30,072 | 10,675 | 93.9% |
| 4 | 17 | 17 | 59,181 | 20,699 | 92.1% |
| 5 | 18 | 18 | 55,318 | 21,330 | 79.9% |
| 6 | 27 | 27 | 92,037 | 35,977 | 81.8% |
| 7 | 28 | 28 | 83,010 | 35,405 | 71.7% |
| 8 | 22 | 21 | 61,828 | 28,930 | 40.8% |
| **total** | **131** | **79** | **427,558** | **111,935** | **77.6%** |

#### 2.6.3 Scoreable population by position × tier

Academic mapping: GK / DEF / MID / FWD, attacking midfielders to MID.

| position | T1 | T2 | T3 | T4 | T5 | T6 | T7 | T8 | total |
|---|---|---|---|---|---|---|---|---|---|
| DEF | 7,923 | 9,498 | 11,197 | 22,162 | 20,663 | 35,008 | 30,895 | 23,460 | **160,806** |
| MID | 6,234 | 8,557 | 9,133 | 17,787 | 17,536 | 26,106 | 23,958 | 16,427 | **125,738** |
| FWD | 4,855 | 5,657 | 7,533 | 14,685 | 12,720 | 23,592 | 21,372 | 16,818 | **107,232** |
| GK | 1,450 | 1,938 | 2,209 | 4,547 | 4,399 | 7,331 | 6,785 | 5,123 | **33,782** |
| **total** | **20,462** | **25,650** | **30,072** | **59,181** | **55,318** | **92,037** | **83,010** | **61,828** | **427,558** |

**Distinct players by position × tier** — the frame the sample is drawn from (§8.1):

| position | T1 | T2 | T3 | T4 | T5 | T6 | T7 | T8 |
|---|---|---|---|---|---|---|---|---|
| DEF | 2,375 | 3,602 | 4,151 | 8,071 | 8,178 | 14,402 | 13,720 | 11,587 |
| MID | 2,166 | 3,695 | 3,859 | 7,501 | 8,107 | 12,189 | 12,124 | 9,055 |
| FWD | 1,825 | 2,795 | 3,427 | 6,734 | 6,524 | 11,573 | 11,395 | 9,434 |
| GK | 425 | 708 | 761 | 1,626 | 1,642 | 2,980 | 2,979 | 2,534 |

#### 2.6.4 Screened population by season × tier band

The season table is reported on the **screened** population, since the 585 position-unresolved rows are
spread thinly across it and do not change any pattern.

| season | T1–2 | T3–4 | T5–6 | T7–8 | total |
|---|---|---|---|---|---|
| 2015 | 3,793 | 6,519 | 8,748 | 2,269 | 21,329 |
| 2016 | 3,853 | 7,385 | 11,569 | 6,300 | 29,107 |
| 2017 | 3,931 | 7,761 | 12,380 | 9,251 | 33,323 |
| 2018 | 4,025 | 7,801 | 12,976 | 10,530 | 35,332 |
| 2019 | 4,091 | 7,908 | 13,095 | 13,056 | 38,150 |
| 2020 | 4,462 | 8,111 | 14,177 | 14,009 | 40,759 |
| 2021 | 4,380 | 8,606 | 14,697 | 18,029 | 45,712 |
| 2022 | 4,406 | 8,680 | 15,310 | 18,061 | 46,457 |
| 2023 | 4,397 | 8,898 | 14,479 | 18,218 | 45,992 |
| 2024 | 4,377 | 8,853 | 14,776 | 17,790 | 45,796 |
| 2025 | 4,397 | 8,731 | 15,201 | 17,496 | 45,825 |
| **total** | **46,112** | **89,253** | **147,408** | **145,009** | **427,782** |

Lower-tier coverage expands sharply between 2015 and 2021 and is stable thereafter. Any analysis pooling
across seasons must account for this; tier-band × season is the natural reporting cut.

#### 2.6.5 Reconciliation with the feature engineering document **(VERIFIED)**

`FEATURE_ENGINEERING_REVIEW.md` §2.6 reports **427,989 eligible player-seasons over 112,610 players**
against the **427,558 / 111,935** of §2.6.1 — a gap of 431 player-seasons (0.10%) and 675 players (0.60%).
The two documents describe the same construct and adopt the same competition filtering, season conventions,
aggregation rules, identity exceptions and positional mapping. The gap is a **measurement** difference, it
is located exactly, and **the figures of §2.6.1 are authoritative.**

Both chains were re-run from `Combined Data_2026-09-01/` under identical rules. The difference reduces to
two factors:

| factor | in the feature engineering measurement | in this document |
|---|---|---|
| **identity grain** | counted on the raw `Wyscout id`: the Transfermarkt-key merge and the 218 `EXCLUDE` adjudications are not applied at the counting stage | `production_player_id` plus all 595 exceptions (§3.3; `DATA_CONSTRUCTION.md` §4) |
| **position resolution** | minutes-weighted **modal** position across the player-season's rows, no career-carry | `Primary position` → `Position` list → career-carry (§3.3 item 7) |

Holding one factor fixed at a time (**VERIFIED**, all four cells measured on the same rebuild):

| identity grain | position rule | player-seasons | players |
|---|---|---|---|
| Wyscout id | modal | 428,018 | 112,613 |
| Wyscout id | `Primary position` → list → career-carry | 428,316 | 112,604 |
| production id + 595 exceptions | modal | 427,262 | 111,944 |
| **production id + 595 exceptions** | **`Primary position` → list → career-carry** | **427,558** | **111,935** |

- **Identity grain accounts for −756 player-seasons and −669 players.** It splits into the Transfermarkt-key
  merge of Wyscout ids (−382 player-seasons, −452 players), the 377 `REMAP` adjudications (−67 / −98) and
  the 218 `EXCLUDE` adjudications (−310 / −120).
- **Position resolution accounts for +296 player-seasons and −9 players.** Career-carry resolves 296
  player-seasons the modal rule leaves unresolved; the modal rule resolves a small number that the dominant
  row's `Primary position` and `Position` list do not.

The top-left cell reproduces the feature engineering figure to within **29 player-seasons (0.007%) and 3
players** — tie-break detail inside the modal rule, not a third factor.

**Three rows of that table are at a different scope and are not a disagreement.** Its rows 7, 8 and 9 —
449,382 competition-rows at ≥450 minutes, and 436,064 / 438,205 player-seasons — **include season 2026**,
while its rows 5, 6 and 10 exclude it. Measured on 2015–2025 alone those three are **439,761, 426,445 and
428,541**, and the 37 season-2026 files contribute exactly **9,621** and **9,619** to the first two. Row 6's
591,427 consolidated player-seasons is reproduced exactly at the Wyscout-id grain.

**No eligibility rule differs between the two studies.** There is no objective-specific difference here to
preserve: the shared underlying population is the scoreable population of §2.6.1.

**Other distributions (VERIFIED):** minutes 450–900 89,623 · 900–1,800 158,146 · 1,800–2,700 122,059 ·
2,700+ 57,730. Age ≤21 66,062 · 22–25 136,489 · 26–29 121,669 · 30+ 102,844. Observed seasons per player:
1 → 31,602 · 2–3 → 31,228 · 4–5 → 19,773 · 6+ → 29,332.

---

## 3. Data-quality and eligibility requirements

### 3.1 Sources **(VERIFIED)**

| Artifact | Path | Role |
|---|---|---|
| **Raw source** | `Combined Data_2026-09-01/` — 1,290 in-scope CSV files | **the sole performance input**; metrics, position, minutes, age, club, competition |
| Construction spec | `DATA_CONSTRUCTION.md` (handover package) | identification, spell and aggregation rules; reconciliation gate |
| Identity exceptions | `reference/identity_exceptions.csv` (595 rows) | the 595 adjudicated identity decisions not derivable from Combined Data |
| Senior tiers | `tiers/league_tiers.csv` (194, time-invariant) | tier; LLM context (§6.3), classical option (§4.4) |
| Youth tiers | `tiers/youth_tiers.csv` (52) | excluded entirely |
| Competition classification | `speed_enrichment/LIVE_SOFASCORE_LEAGUE_MAPPING.csv` | country and professional-status corroboration (§2.4) |
| Market value | `Combined Data_2026-09-01/*.csv` → `mv_end_eur` | held out until §9.3; coverage 77.6% of the scoreable population |
| Global recognition lists | `awards/` in the handover package — Ballon d'Or 348, FIFPRO World 11 122, European Golden Shoe 111, with their completeness and absence evidence | supplementary sanity check only (§9.6). No other award dataset is used or shipped |

### 3.2 League eligibility screen **(APPROVED)**

Metric availability is **strictly bimodal (VERIFIED)**. Counting metrics present on ≥95% of a league's
player-seasons across the 190 senior competitions: **9 leagues carry ≤10**, **none carry 11–60**, **180 carry
61 or more**. The nine hold goals, assists, cards and appearances and nothing else — no duels, no passing
breakdown, no expected goals — so no positional professional profile is constructible for them.

| # | Requirement | Threshold | Basis |
|---|---|---|---|
| 1 | metrics complete on ≥95% of player-seasons | **≥60** | the bimodal split; a property of the data, not a chosen cut |
| 2 | player-seasons at ≥450 minutes | **≥1,500** | needed for stable per-(league, season, position) reference distributions |
| 3 | seasons covered | **≥5** | needed for any temporal or league-level estimate |

**131 of 190 pass.** 59 excluded (Appendix B): 11 for metrics, 48 for coverage. Only three leagues at tier ≤6
are excluded, all for recency — South African PSL (2 seasons), Jordan Pro League (3), Bahrain Premier League
(4).

### 3.3 Player-season eligibility **(APPROVED)**

1. Senior competitions only, per §2.2.
2. **≥450 minutes** in the player-season.
3. **Season 2026 excluded** — 59 calendar-year competitions only, all rows flagged `season_partial`, no
   European 2026/27 season exists in the project.
4. A resolved position.
5. One row per (player, season); multi-competition seasons attributed to the competition holding most minutes
   and flagged.
6. **Aggregation scope — the 131 approved competitions only.** A player-season aggregates only spells played
   in the 131 eligible competitions; minutes and metrics from youth competitions and from senior competitions
   outside the 131 are excluded, and the ≥450-minute threshold in (2) is applied to in-scope minutes alone.
   Competitions are filtered **before** aggregation. Without this, the panel admits youth minutes into 2,529
   senior player-seasons (median 18.4% of the row, maximum 57.8%) and out-of-scope senior minutes into 4,743
   more.
7. **Position resolution order:** `Primary position`, then the `Position` list, then the player's own latest
   resolved group across his other seasons (career-carry). 224 rows remain unresolved and are dropped.

---

## 4. Classical methodology

Research principles and the space of options. **The final indicators, blocks, transformations, normalisation
mechanism and weights are outputs of the classical research process, not inputs to it**, and are deliberately
not prescribed here.

### 4.1 Pipeline

```
raw position-specific metrics
  → indicator selection and transformation        (§4.2)
  → professional ability blocks                   (§4.3)
  → competitive-context adjustment                (§4.4)
  → exposure and reliability treatment            (§4.5)
  → aggregation and weighting                     (§4.6)
  → a 0-100 professional level                    (§7.1)
```

The ordering of the context adjustment relative to block construction is itself a question for the research.

### 4.2 Position-specific indicators

Indicators are selected **per position** for construct validity — because they describe something a player in
that position is professionally required to do — not for variance explained or association with any outcome.
Goalkeepers: shot-stopping, command of the area, distribution. Defenders: duel resistance, aerial authority,
anticipation, build-up. Midfielders: circulation, progression, creation, carrying, defensive contribution.
Forwards: finishing, chance volume, creation, one-v-one, link play.

**Every candidate indicator must carry a measured, non-null value on ≥95% of player-seasons in every
eligible league**, or cross-league comparison fails at the data layer before any method is applied. This
gate is about **non-null availability**; it is not a claim that every percentage metric is *defined* on
95% of player-seasons, which is a separate property measured in §4.2.2.

#### 4.2.1 The approved raw metric sets **(APPROVED, availability VERIFIED)**

The position-specific raw performance metric sets are **final**. They define the **shared professional
information base** used by both research components — one common set per positional group, selected once
and used by both. They are **not** the classical ability blocks, weights, normalised indicators or the LLM
scoring representation; each approach remains independent in how it uses this base.

| positional group | metrics | of which also serve as a denominator | further columns to read |
|---|---|---|---|
| GK | **21** | 6 | 2 (`Clean sheets`, `Matches played`) |
| DEF | **71** | 20 | 0 |
| MID | **71** | 20 | 0 |
| FWD | **68** | 21 | 0 |
| **total** | **231 assignments · 81 distinct metrics** | | |

DEF, MID and FWD share a **common 66-metric outfield base**. DEF and MID each add five defensive metrics
(`Interceptions per 90`, `Sliding tackles per 90`, `Shots blocked per 90`,
`Successful defensive actions per 90`, `Yellow cards per 90`); FWD adds `Penalty conversion, %` and
`Penalties taken`.

**Amendment of 2026-12-18 (APPROVED).** The six assignments previously carried for aggregation only —
`Short / medium passes per 90` and `Vertical passes per 90` (GK), `Duels per 90` (DEF, MID, FWD) and
`Penalties taken` (FWD) — are now **regular approved input metrics**, available to both methodologies as
ordinary inputs while keeping their role in denominator reconstruction. The sets move from 19/70/70/66 to
**21/71/71/68**, from 225 to **231** positional assignments and from 79 to **81** distinct metrics. One
consequence is structural: **every percentage denominator is now itself a member of the same set**, so no
column has to be carried outside the sets for aggregation.

**Complete enumerated lists: [Appendix C](#appendix-c--approved-raw-metric-sets).** Column-by-column
families, denominators, per-league availability and the measured data-quality findings are in
`reference/metric_sets.md` of the handover package.

**Verification (VERIFIED).** All 1,290 in-scope Combined Data files share an identical 142-column header.
**80 of the 81 distinct metrics match a source column name exactly**; the single exception is
`clean_sheet_rate`, derived as `Clean sheets / Matches played` from two accumulators. All 231
(group, metric) pairs satisfy the ≥95% **non-null** availability requirement in every one of the 131
leagues (§4.2.2). The league screen and the metric sets are therefore mutually consistent: no metric
re-opens the league scope.

**Raw-information principles (APPROVED).**

1. **All approved raw metrics are retained.** Missingness, historical comparability, undefined-percentage
   structure and redundancy are measured and documented, but are **not** grounds for automatic removal.
2. `Smart passes per 90` is retained as an ordinary raw input with **no mandatory normalisation**.
3. **Duplicate export columns are not independent metrics.** `Aerial duels per 90` appears twice in the
   header; the second instance (`Aerial duels per 90.1`) is identical on 100.0000% of rows where both are
   populated and is dropped.
4. **Accumulator and denominator columns are retained wherever aggregation requires them** (§6.2–6.3 of
   `DATA_CONSTRUCTION.md`). All 70 percentage assignments resolve to a denominator; none is unpaired.

**Measured redundancy, recorded not acted on:** 31 metric pairs reach |r| ≥ 0.90 and **none reaches 0.99**
— a possession-adjusted metric beside its raw counterpart, `Passes per 90` beside its largest sub-component,
`Goals per 90` beside `Non-penalty goals per 90`, and, new with the amendment, a goalkeeper's
`Short / medium passes per 90` beside `Vertical passes per 90` at 0.946. Each pair carries two different
constructs and is retained deliberately.

#### 4.2.2 Three kinds of availability **(VERIFIED)**

Three different properties are routinely called "availability", and they give very different numbers for
the same metric. All three are measured on the scoreable population of §2.6.1:

| concept | question | measured result |
|---|---|---|
| **source-column availability** | does the column exist in the export? | **100.00% for all 231 assignments.** One identical 142-column header across all 1,290 in-scope files; no metric is missing for any league or season because of the export format |
| **non-null availability** | does the player-season carry a measured value? | **≥99.85% overall for every assignment**; ≥96.33% in every one of the 131 leagues; ≥95.74% in every season × tier cell; ≥99.27% in every season. **No assignment falls below 95% anywhere** |
| **defined-value availability** | for a percentage, is the denominator non-zero, so the ratio exists at all? | **11 of the 70 percentage assignments fall below 95% overall**; 23 fall below 95% in at least one season × tier cell |

**The §4.2 gate is the second row, and it is satisfied.** The third row is a different property and is
reported here because it was not stated in the earlier revision.

**An undefined percentage is not a missing measurement.** When the denominator is zero the player attempted
none of the action: a centre-back who never crossed from the left flank has no left-flank cross accuracy.
The value must remain `NaN`, must never be imputed as 0, and the volume partner carries the information the
ratio cannot — which is one reason the amendment above promoted every denominator to a full metric.

The assignments whose defined-value coverage falls below 95% overall:

| group | percentage | denominator | defined overall | min over the 131 leagues |
|---|---|---|---|---|
| FWD | `Penalty conversion, %` | `Penalties taken` | **27.9%** | 12.7% |
| DEF | `Accurate crosses from left flank, %` | `Crosses from left flank per 90` | **63.5%** | 44.3% |
| DEF | `Accurate crosses from right flank, %` | `Crosses from right flank per 90` | **68.8%** | 46.6% |
| DEF | `Accurate smart passes, %` | `Smart passes per 90` | **70.8%** | 40.0% |
| MID | `Accurate crosses from left flank, %` | `Crosses from left flank per 90` | **88.7%** | 68.5% |
| DEF | `Accurate crosses, %` | `Crosses per 90` | **89.5%** | 72.6% |
| FWD | `Accurate smart passes, %` | `Smart passes per 90` | **89.7%** | 70.7% |
| MID | `Accurate smart passes, %` | `Smart passes per 90` | **91.5%** | 73.4% |
| FWD | `Accurate through passes, %` | `Through passes per 90` | **92.4%** | 76.6% |
| FWD | `Accurate crosses from left flank, %` | `Crosses from left flank per 90` | **93.0%** | 78.0% |
| MID | `Accurate crosses from right flank, %` | `Crosses from right flank per 90` | **93.9%** | 78.5% |

**`Penalty conversion, %` is the sharpest case and is stated plainly: it is defined for 27.9% of
forward-seasons**, because roughly three quarters of forwards took no penalty. The missingness is itself
informative — "took penalties at all" and "converted them" are two different facts, and the FWD set now
carries both, the first through `Penalties taken` and the second through the rate. Any result that leans on
this metric must state the coverage it rests on.

The full per-assignment figures, including the minimum over season × tier, are in
`reference/metric_sets.md` §6.1.

> `FEATURE_ENGINEERING_REVIEW.md` §7.3–7.4 reports the same structure with slightly different numbers —
> `Penalty conversion, %` at 0.246 rather than 0.279, for instance. Two things differ: its figures are
> **minima over season and tier** rather than overall shares, and they are measured on its own 427,989-row
> population (§2.6.5). The qualitative finding is identical, and the figures above are the authoritative
> ones, measured on the scoreable population.

Transformations (logit for proportions, variance-stabilising for heavy-tailed rates) are fixed before
modelling and published. **OPEN.**

### 4.3 Professional ability blocks

Indicators are grouped into a small number of interpretable blocks per position, named and justified in
football terms before the data is examined. A factor analysis is run **afterwards as a check** on whether the
intended structure is present — never as its source. If the data contradicts the intended blocks, that is a
finding to report, not a reason to adopt the factors silently. **OPEN.**

Within-(league, season, position) standardisation is expected to be a component of block construction. It is
a normalisation step inside the pipeline, **not a separate research arm**: standardising within a competition
does not address cross-competition comparison, which is the objective.

### 4.4 Competitive-context adjustment **(OPEN — the central classical question)**

How to make scores comparable across competitive environments. **This is the central open question of the
classical approach, and it is assigned to the researcher responsible for it rather than settled here.**

The expectation is that **several justified alternatives are developed and compared**, with the choice made
on the §9 evidence and documented. The table below is a starting set of directions — **not exhaustive, and
not a list every item of which must be implemented.** Approaches developed from the data and from
football-domain reasoning that are not listed here are welcome, and may well be better than these.

| Direction | Basis | Note |
|---|---|---|
| **Existing league tiers** | the hand-assigned 1–8 scale | simple and available for every league; but hand-made, undocumented in derivation, and **time-invariant across a decade in which real league strength moved** |
| **Statistical characteristics of competitive environments** | measured league-season properties — scoring rate, pass volume, duel intensity, squad-age profile, within-league dispersion | endogenous and season-varying; but a league's style is not its difficulty, and the mapping from one to the other is itself an assumption |
| **Calibration informed by observed player movements** | within-player contrasts across 73,694 adjacent-season league switches by 37,598 players (VERIFIED) | the largest body of direct cross-environment evidence; **but see §4.4.1** |
| **Combinations** | — | permitted where the investigation justifies it; each component's assumptions still apply |

#### 4.4.1 The limitation of transfer-based calibration **(important — retained)**

**A player's metrics changing after a move between leagues does not identify a difference in competitive
difficulty.** At least five other mechanisms produce the same observation:

1. **Development and decline** — players are not constant between seasons.
2. **Tactical role** — a move usually comes with a different job; a midfielder bought to progress the ball
   posts different numbers than the same player in a holding role, at identical ability.
3. **Team quality** — output depends heavily on teammates.
4. **Selection** — movers are not random, and selection differs by direction. Upward movers are selected on
   recent form, so regression to the mean alone produces an apparent difficulty effect. **This project has
   already measured severe selection into downward moves** (high-discrimination propensity model, ROLE
   research).
5. **Playing opportunity** — a move changes minutes, role security and match context.

**If this direction is pursued**, the research must report how much of the estimated effect survives
conditioning on age trajectory, role, team strength, pre-move form and minutes, and must report upward- and
downward-derived estimates separately — their divergence measures residual selection directly. If the
conditioned effect is small relative to the raw one, the output is largely selection and must be described as
such.

#### 4.4.2 The composition-skew artefact **(VERIFIED — a measured trap)**

In `research/clubfit_r16_crossleague_2026-10-21/CLUBFIT_R16_VALIDATION.md`, a related cross-league measure
showed an apparent spread of **26.06 points** across destination environments at economic parity against an
anchor spread of **2.97**; per-destination-tier re-centring reduced it to **14.32**, implying roughly **45% of
the apparent cross-league effect was a centring artefact** produced by differing player composition between
environments rather than by any real difference between them.

Whichever adjustment is chosen, report the composition of each league-season cell (age, role mix, minutes
distribution) alongside its adjustment, and re-estimate with composition covariates included and excluded.
The difference is the composition-attributable share. Re-centring within environment is a diagnostic, not a
remedy.

### 4.5 Exposure and measurement reliability

A block score from 500 minutes carries far less information than one from 3,000. The approach must treat this
explicitly — shrinkage toward a reference distribution with a per-block constant estimated from within-player
season-to-season variance, or an equivalent mechanism. **OPEN.**

Two constraints: the treatment must precede aggregation and context adjustment, or small-sample noise is
attributed to the environment; and **minutes are not exogenous** — playing time is partly a consequence of
level, so shrinkage is a reliability correction, not a judgement that a low-minutes player is average.

### 4.6 Aggregation and weighting **(OPEN)**

Schemes to investigate: equal weights within and across blocks; pre-registered football-reasoned weights;
reliability-based weights; a single latent factor per position.

**Weights may not be fitted to market value, transfer fees, wages or any economically derived quantity**,
which removes the conventional tuning target. Every scheme adopted is therefore reported with a perturbation
analysis showing how far conclusions move when weights shift.

### 4.7 Uncertainty **(APPROVED)**

Every index value carries an interval. A 500-minute season in a thinly connected tier-8 league is a far
weaker measurement than a 3,000-minute Premier League season, and publishing the index without that
distinction would be misleading given that cross-environment comparison is the point.

### 4.8 Role heterogeneity **(VERIFIED — an open problem, not a solved one)**

Across the eligible population, the median share of a player's minutes in his nominal primary position is
**41% for midfielders**, 63% for forwards, 71% for defenders, 100% for goalkeepers. **99.8% of midfielder
player-seasons are below 100%.**

The typical midfielder does not play one role. Both approaches therefore receive the **minutes distribution
across positions**, not only a primary label. Segmenting into eleven fine-grained roles is not a viable
answer — it would fragment the per-cell populations the normalisation depends on. This is an open
methodological problem and is stated as a limitation rather than claimed as handled.

---

## 5. Independence of the two approaches

**(APPROVED — enforced by build gate)**

### 5.1 The firewall

**The LLM must never receive, in any form:** the classical approach's constructed ability blocks, selected
weights, composite indicators, professional level scores, calibration outputs, or any quantity whose value
depends on a classical model fit.

**Both approaches may receive:** the same raw position-specific professional metrics; playing exposure;
position and role information; competitive context (league identity, tier); and **statistical descriptors
computed directly from the underlying data**, such as within-league performance percentiles.

The dividing line: **facts computed from the data may be shared; outputs of a method may not.** A
within-(league, season, position) percentile is a descriptive statistic anyone with the data can compute. A
block score or a context adjustment is the product of a model fit.

### 5.2 Absolute exclusions

The operational Professional Level and all derivatives are excluded from both approaches. **Market value,
transfer fees, wages and any economically derived score may not be used to construct, calibrate, select or
optimise either index**, nor to choose between LLM configurations or classical options.

### 5.3 Enforcement

A build gate fails the pipeline if any column whose provenance is a classical model fit appears in an LLM
prompt payload, or if any economic or operational-PL column (`mv_*`, `fee_*`, wage, `PL_*`, `sq_wmean`,
`LEVEL`, `B61_*`) appears in any construction path of either approach. All prompt payloads are logged in full
and are auditable.

---

## 6. LLM methodology and configurations

### 6.1 The task

Given an anonymised professional profile of one player-season, the model assigns an overall **0–100
professional level** on the scale of §7, with a short justification. **Three configurations only.**

### 6.2 Excluded from every configuration **(APPROVED)**

Player name, club, nationality; market value, fee, wage, contract or any economic quantity; any classical
index output; awards, honours and international record; any other identifying biographical detail.

**Residual identifiability is acknowledged and measured, not claimed solved.** A 21-year-old with 0.95 goals
per 90 in a named top-tier league is recognisable. §9.1 reports how often the model believes it recognises a
player and whether recognition is associated with score inflation.

---

### 6.3 Baseline — raw professional assessment

**Inputs:**

| Supplied | Form |
|---|---|
| Position-specific professional metrics | raw values, per 90 and percentages |
| Position and role | primary position **and the minutes distribution across positions** (§4.8) |
| Playing exposure | minutes, matches, minutes per appearance |
| Age | years at season |
| League identity | competition name and season |
| League tier | the tier number **with an explanation of the 1–8 competitive scale**, including example leagues at each level |
| Task definition | what professional level means and what is being asked |
| Scale definition | the §7.1 qualitative definition, in words |

**Metrics are presented in a neutral, conventional order — not grouped according to the classical ability
blocks**, and the model is not instructed to follow any particular assessment structure. How to weigh the
evidence is the model's own business; that is precisely what is being measured.

**Output:**

```json
{
  "overall_score": 0-100,
  "confidence": "low" | "medium" | "high",
  "reasoning": "2-4 sentences",
  "limiting_factor": "the single piece of evidence that most constrained the score"
}
```

`confidence` enables a direct test of whether the model knows when it is guessing (§9.1). `limiting_factor`
makes the between-approach disagreement analysis interpretable.

---

### 6.4 E1 — reference-supported assessment

**Change:** a consistent set of **24 real anonymised player-season reference profiles for the evaluated
player's positional group** — three performance levels in each of the eight tiers — with illustrative
professional level scores (§7.2), included in every call. Nothing else changes.

**Question:** do concrete reference examples improve the consistency, interpretation and differentiation of
the professional level scale, relative to a verbal definition alone?

**Rationale:** "a typical senior professional" is an abstraction the model must operationalise itself,
potentially differently on each call. Concrete profiles replace that with a comparison it can actually
perform. The reference set is also the main instrument for conveying that the scale is **absolute rather than
relative to the league**: because it spans every tier at three performance levels, the assigned scores show
directly that a strong performer in a weak environment and a modest one in a strong environment are not
ranked by their environment alone.

**Independence:** reference profiles are selected by a descriptive rule and scored by the two researchers
without access to classical index scores or economic information (§7.2).

---

### 6.5 E2 — statistical context enrichment

**Change:** each metric is accompanied by its within-league, season and position percentile. **Raw values
remain, alongside the percentiles.** Nothing else changes.

**Percentile construction (precise):** for metric *m*, player-season *i* in competition *c*, season *t*,
position *p*, the percentile is the proportion of player-seasons in the reference cell (*c*, *t*, *p*) with a
value at or below *i*'s, expressed 0–100. The reference cell comprises players with **≥900 minutes** in that
competition-season-position — a stabler reference than the ≥450-minute inclusion threshold. A cell must hold
**≥20** such players; otherwise it is pooled first with the same competition's adjacent seasons, then with
the competition's full history, and **the pooling level is recorded and shown in the prompt** so the model
knows how well grounded the comparison is. Percentiles are computed **once**, from the full eligible
population, and are identical across all configurations and both approaches.

**Question:** does explicit statistical context help the model interpret raw professional performance across
different competitive environments?

**Rationale:** this addresses the model's single largest informational handicap. Shown "2.4 passes to the
final third per 90" for a midfielder in the Bolivian LFPB, an LLM has no way to know whether that is
exceptional or ordinary in that competition — it has no access to the distribution, and inferring it from
general knowledge is exactly the reputational shortcut the study should avoid. The percentile converts an
impossible inference into a reading task. The raw values are retained because the percentile discards
magnitude, which carries real information about absolute professional output.

**Risk to measure:** percentiles are inherently within-league, so over-reliance could push the model toward a
within-league ranking and *reduce* cross-environment comparability. The §9.2 distributional analysis is where
this would show up.

---

### 6.6 Combined configuration

If both E1 and E2 prove beneficial on the configuration-development observations, a combined configuration
(references **and** percentiles) may be scored and adopted as final. **No further grid, no prompt-wording
variants, no additional arms.**

**The final configuration is whichever of baseline, E1, E2 or the combination performs best on the
configuration-development observations — a decision made before the evaluation sample is touched, and never
using market value (§5.2).** If none improves on the baseline, the baseline is final; that is a legitimate
and reportable result.

### 6.7 Separation of configuration selection from final evaluation **(APPROVED)**

| Observations | Purpose | Used for |
|---|---|---|
| **Configuration-development set** — 1,200 observations, development partition | choosing among baseline, E1, E2, combined | §9.1 and §9.4 measures only |
| **Evaluation sample** — §8, disjoint at player level | the final comparison between approaches | all of §9 |

The evaluation sample is **never** used to choose a configuration.

### 6.8 Model **(APPROVED)**

**Claude Haiku 5.5 (`claude-haiku-5-5`)**, $0.10 / $0.50 per MTok. The system prompt and reference block are
identical across calls within a position, so prompt caching applies.

**One capability check, not a model study.** LLM-Select's published ablations report that performance "is
less consistent with smaller LLMs" and that "a sufficiently large model may be required for reliable
performance" — findings about feature selection, but describing a resolution limit that applies directly to
anchored numerical scoring. The check: score the same 300 pilot observations with Haiku 5.5 and Sonnet 5.5
and report the agreement. If ρ ≥ 0.90 and repeatability is acceptable, proceed with Haiku. **This is one
reported paragraph. The study is not a comparison of model families.**

---

## 7. Scoring scale and reference profiles

### 7.1 The scale **(APPROVED — shared by both approaches)**

Defined **within positional group**, qualitatively:

| Range | Professional meaning |
|---|---|
| **90–100** | Among the very best in the world in this position. |
| **75–90** | Elite professional: a leading performer in a strong competition, or an outstanding one in a mid-level competition. |
| **60–75** | Established high-level professional: a dependable regular in a competitive environment, or a standout in a weaker one. |
| **45–60** | Typical senior professional: holding down a regular place somewhere in the eligible population. |
| **30–45** | Marginal or rotational professional, or a player performing below the standard of his own environment. |
| **0–30** | Below the standard required to compete in the eligible population. |

**No distributional requirement is imposed.** The population median is not required to equal 50; no share of
scores is required at either end; neither approach's distribution is transformed to match the other's; and no
ratio of within-league to between-league variance is prescribed. **The resulting distributions are research
findings** (§9.2).

**How each approach interprets the common scale while scoring independently:**

- The **classical** approach produces a continuous latent quantity and maps it onto 0–100 by a published
  monotone transform anchored on the qualitative definition above, fixed once on the calibration partition
  and then frozen.
- The **LLM** assigns a number on the same defined scale directly, guided by the verbal definition and — in
  E1 — by the reference profiles.

The scale definition is shared because it is what makes the two outputs the same *kind* of quantity. The
mechanisms producing the numbers are entirely separate, and no post-hoc alignment is applied.

### 7.2 Reference profiles **(APPROVED)**

**Real, anonymised player-seasons.** Synthetic composites are not used: they would require construction from
some model, and a synthetic profile can carry internally implausible metric combinations that a real season
never would.

#### 7.2.1 Structure **(APPROVED)**

**Every tier is represented individually, at three performance levels.**

| | |
|---|---|
| per (position, tier) | **3** profiles — relatively weak, typical, relatively strong |
| per position | **24** profiles (8 tiers × 3) |
| **total** | **96** profiles |
| **shown in any one call** | **24** — only the evaluated player's positional group |

Pairing tiers would conflate adjacent environments at exactly the point where the model most needs to see
how output and standard diverge between them. Representing all eight individually, each at three performance
levels, gives the model a two-dimensional grid — environment × performance — which is the structure of the
judgement it is being asked to make.

#### 7.2.2 Candidate selection — descriptive, then reviewed

**Stage 1 — data-driven shortlist.** Within each (position, tier) cell, restrict to player-seasons with
**≥1,800 minutes** so the profile is well measured, and rank by a **within-(league, season, position) output
percentile** computed from the position-core raw indicators. Take candidates near the **25th, 50th and 90th**
percentiles — approximately 15 candidates per target percentile, nearest the percentile and closest to the
local centroid in metric space.

**(VERIFIED) The pool is ample.** Candidates at ≥1,800 minutes per (position, tier) cell range from
**983** (tier 1 goalkeepers) to 16,561 (tier 6 defenders); every one of the 32 cells can supply three
profiles with room for manual rejection.

**Stage 2 — manual professional review.** The two researchers inspect each shortlist and select the profile
that is a clean, interpretable example of its cell — rejecting candidates with distorting features such as a
freak conversion rate over few shots, a role that does not match the positional label, or a metric pattern
that would mislead rather than illustrate. **The shortlist is data-driven; the final choice is professional
judgement, and both are recorded.**

**Stage 3 — independent score assignment.** Each selected profile is rated by **the two researchers
independently**, from the profile and its context alone, **without access to classical index scores, market
value or any economic information**, against the §7.1 scale. Disagreements beyond five points are discussed
and resolved, or the profile is replaced. Both raters' independent ratings and the final value are published.

#### 7.2.3 Selection percentile is not a professional level score **(important)**

**The percentile decides which player-season is shown. It does not decide the score.**

A goalkeeper at the 90th percentile of a tier-8 league and a goalkeeper at the 90th percentile of tier 1 are
both selected as the "relatively strong" profile for their tier, and both are strong *for their environment*.
They will receive very different professional level scores, because the scale is absolute (§7.1). It is
entirely expected that a 25th-percentile tier-1 profile outscores a 90th-percentile tier-8 profile.

**This is the main thing the reference set teaches**, and the selection rule is built to make it visible: the
96 profiles form a grid in which performance rank and environment vary independently, so the assigned scores
show the model how the two combine. The researchers assign scores **after** selection and are explicitly not
required to produce a monotone pattern in percentile within a tier, or in tier at fixed percentile.

#### 7.2.4 Practicality of 24 profiles per call **(VERIFIED by serialisation)**

Measured on real serialised profiles — the **final approved metric set for each positional group** with
actual values, plus tier, age, minutes and the assigned level — using a character- and numeral-aware token
estimate. Recomputed 2026-12-18 against the 21/71/71/68 sets; the earlier estimate used a 19-metric forward
profile and understated every outfield figure by roughly a factor of three.

| positional group | metrics | verbose profile | compact row (+shared header) | 24-profile block, verbose | 24-profile block, compact |
|---|---|---|---|---|---|
| GK | 21 | ~194 tokens | ~75 (+137) | ~4,656 | **~1,937** |
| DEF | 71 | ~618 tokens | ~224 (+447) | ~14,832 | **~5,823** |
| MID | 71 | ~618 tokens | ~224 (+447) | ~14,832 | **~5,823** |
| FWD | 68 | ~590 tokens | ~215 (+424) | ~14,160 | **~5,584** |

**Recommendation: the compact table serialisation**, unchanged. It is 39–42% of the verbose size, and it
presents the 24 profiles as a grid the model can scan across, which matches how they are meant to be used.

Full input per call, and cost at Haiku 5.5 pricing ($0.10 / $0.50 per MTok at this prompt length; cache
read 0.1×, cache write 1.25×), with 400 output tokens:

| configuration | GK | DEF / MID | FWD | cost / call (blended) |
|---|---|---|---|---|
| Baseline (no references) | ~1,354 tok | ~1,778 | ~1,750 | $0.000264 |
| **E1, 24 compact references** | **~3,291 tok** | **~7,601** | **~7,334** | **$0.000314** |
| E1, 24 verbose references | ~6,010 tok | ~16,610 | ~15,910 | $0.000390 |

The blend weights positions by the §8.1 allocation (GK 900; DEF, MID, FWD 1,200 each). Over the ≈24,150
calls of §10.2 the three rows come to **$6.38, $7.58 and $9.43**.

**The full 24-profile reference block costs about $1.16 across the entire study** (was $0.42 at the earlier
19-metric estimate). Prompt length, token consumption and API cost all remain non-issues: the largest
prompt in the study is ~7,600 tokens, far inside any context limit, and the preference for
weak/average/strong within every tier is comfortably affordable.

**Cache behaviour.** The system prompt, tier-scale explanation and the 24-profile block are identical for
every call within a positional group, so each position has exactly one cacheable prefix. **Order the scoring
queue by position** so each block is written once and read thousands of times; the largest cacheable prefix
is ~6,983 tokens and one cache write of it costs $0.00087, so even frequent re-writes are immaterial.

**The genuine constraint is interpretive load, not cost — and the amended sets raise it.** A 24-profile
block is now roughly **1,750 numbers** for DEF, MID and FWD (24 × 71 metrics plus context), against 576 for
GK; the earlier estimate of ~460 was computed on a 19-metric profile. An inability to use the block well
would show up as compressed or unstable scores rather than as an error. **The pilot (§10.1) measures this
directly**, comparing the 24-profile block against a reduced set of 8 (one per tier, the typical profile) on
development observations. If the full set degrades schema validity, scale use or repeatability, the reduced
set is the stated fallback. This is a feasibility check inside the pilot, not an additional research
configuration — but it carries more weight at 71 metrics than it did at 19.

#### 7.2.5 Standing properties **(APPROVED)**

> **Reference profiles are illustrative examples of the intended scale, not validated ground-truth labels.**
> They are never used as targets, never used to score either index, and no evaluation in §9 treats them as
> truth.

**Consistency.** The same 24 profiles for a positional group appear in every reference-supported call for
that group, in the same order. A varying reference set would inject a nuisance source of between-observation
variance into every comparison in the study.

**Independence.** Selection uses descriptive statistics only; scoring is done by the researchers without
access to the classical index, market value or any economic information (§5.1, §5.2).

**Separation.** Reference profiles are drawn from the development partition, and **every player appearing as
a reference is excluded from the evaluation sample entirely** — no other season of that player may appear
either.

---

## 8. Sampling strategy

### 8.1 Cross-sectional core **(APPROVED, sizes PROPOSED)**

**4,500 observations, one season per player — so 4,500 distinct players.** One season per player avoids
within-player clustering in the cross-sectional analyses and simplifies weighting.

| Stratum | Allocation | Rationale |
|---|---|---|
| **Position** | GK 900; DEF, MID, FWD 1,200 each | GK is 7.9% of the population; proportional allocation would leave it underpowered for per-position analysis |
| **Competitive level** | **equal across all eight tiers: 563, 563, 563, 562, 562, 562, 562, 563 = 4,500** | the methodologies are to be evaluated equally well at every competitive level. Database frequency reflects how much data was collected, not how much a tier matters to the research question, and should not confer importance. |
| **Leagues within a level** | no single league above 25% of its tier's allocation | prevents a tier being effectively one league |
| **Season** | proportional within tier band across 2015–2025, floor 250 per season | coverage expands until 2021 (§2.6) |
| **Age** | proportional across ≤21 / 22–25 / 26–29 / 30+ within cells | |
| **Playing exposure** | stratified across 450–900 / 900–1,800 / 1,800–2,700 / 2,700+ | the low band is where reliability treatment and LLM handling are most likely to diverge |
| **Professional performance profile** | **uniform at random within cells** | by construction this reproduces the population's performance distribution, so exceptional players are not over-represented. Deliberately not stratified on any index, which would leak a method into the sample. A post-hoc check confirms the sampled distribution of headline raw metrics matches the population. |

#### Feasibility of the tier × position allocation **(VERIFIED)**

The two allocations intersect at 32 cells, each requiring 150 players (DEF, MID, FWD) or 112 (GK). Against
the distinct-player frame of §2.6.3, **every cell is satisfiable, with the smallest margin at 3.8×**:

| cell | required | available | headroom |
|---|---|---|---|
| **T1 GK** | 112 | **425** | **3.8×** — the binding constraint |
| T2 GK | 112 | 708 | 6.3× |
| T3 GK | 112 | 761 | 6.8× |
| T1 FWD | 150 | 1,825 | 12.2× |
| T1 MID | 150 | 2,166 | 14.4× |
| T1 DEF | 150 | 2,375 | 15.8× |
| all remaining cells | — | — | >15× |

**The tier-1 goalkeeper cell is worth noting explicitly.** 425 distinct goalkeepers is close to the entire
population of top-five-league goalkeepers over eleven seasons, so sampling 112 of them takes roughly a
quarter of that population. The cell is adequate but it is the least independent in the design, and any
tier-1 goalkeeper result should be read with that in mind.

The 25%-per-league cap binds in no tier: the tightest case is tier 1, where five leagues share 563
observations (≈113 each against a cap of 140).

### 8.2 Longitudinal supplement **(APPROVED, size PROPOSED)**

**Pool (VERIFIED):** 40,214 players have a run of ≥4 consecutive eligible seasons; 29,824 have ≥5. Of those
with a run of ≥4, **71.1% change league during the run** — so league changes are naturally embedded in
trajectories and **no separate transfer-pair supplement is needed.**

**Design.** Select **300 players already in the cross-sectional core** who have a run of ≥4 consecutive
eligible seasons, and complete their run. Drawing from players already sampled means no new selection is
introduced.

**Stratification** — none of it using either index:

| Dimension | Levels |
|---|---|
| Position | GK / DEF / MID / FWD — 75 each |
| Competitive level at first season | **all eight tiers individually**, ≈37–38 per tier, balanced within position |
| Career stage at first season | ≤21 / 22–25 / 26–29 / 30+ |
| **Observed performance-change pattern** | improving / declining / stable / variable, classified from the change in the player's within-(league, season, position) percentile on a small set of position-core **raw metrics** between the first and last season of the run — a descriptive statistic, independent of both indices |
| Competitive-context change | runs with and without a league change, both represented |

**Feasibility (VERIFIED).** The candidate pool by first-season tier × position has a minimum cell of **107**
(tier 1 goalkeepers) against a requirement of roughly 9–10 per cell; every other cell exceeds 170.

**Size justification.** 300 trajectories gives 75 per position, ≈37 per tier and roughly 19 per position ×
change-pattern cell — enough to characterise each pattern and to present examples, and few enough to examine
individually, which is what a longitudinal analysis of this kind actually requires. At a mean run length of
~4.5 seasons this adds **≈1,050 observations**.

### 8.3 Totals **(PROPOSED)**

| | observations | distinct players |
|---|---|---|
| Cross-sectional core | 4,500 | 4,500 |
| Longitudinal supplement | ≈1,050 | 0 additional (300 already sampled) |
| **Evaluation sample** | **≈5,550** | **4,500** |

**Both approaches score the same evaluation observations**, which is what licenses paired comparison. The
classical index additionally scores **all 427,558 scoreable player-seasons** (§2.6.1), since it is
inexpensive; the between-approach comparison is restricted to the shared evaluation sample.

### 8.4 Partitions **(APPROVED — player-level, disjoint, hashed)**

| Partition | Purpose | Share of players |
|---|---|---|
| **Development** | classical block construction, constant estimation, context-adjustment development; reference-profile selection; prompt development; the 1,200 configuration-development observations; the pilot | ~60% |
| **Calibration** | fixing each approach's mapping onto the §7.1 scale | ~20% |
| **Evaluation** | all of §9 | ~20% |

**Player-level, not row-level.** A player who contributes a reference profile, or whose seasons informed
block construction or configuration selection, cannot appear in the evaluation sample under any season. A
hash check is run before scoring begins.

### 8.5 Reporting granularity **(APPROVED)**

| Reported at | Which results |
|---|---|
| **Individual league** | only where the evaluation sample holds ≥60 observations for that league. On the proposed design this is roughly the 25–35 largest leagues; most are tiers 1–4. |
| **Tier band** (T1–2, T3–4, T5–6, T7–8) | all cross-league comparisons, all position × level analyses, all market-value analyses |
| **Full population** | the classical index only, where all 427,558 scoreable rows are scored — individual-league distributions **are** reportable here, and this is the right place for per-league analysis |

**Per-league LLM results are not reportable for most leagues**, and the write-up must not imply otherwise.

### 8.6 Weights **(APPROVED)**

The level allocation is non-proportional by design. **Inverse-selection weights are computed and stored with
the sample**, and every population-level statement uses them. Within-stratum statements do not.

---

## 9. Evaluation framework

There is **no ground-truth professional level label**. Each analysis gives complementary evidence about the
consistency, discrimination, coherence or usefulness of each index. **No single analysis establishes that
either index is correct, and the write-up must not claim otherwise.**

A relationship with something supplied as input is not independent evidence of validity. The index will
correlate with tier because tier was provided, and with the raw metrics because they were provided. Those
analyses are worth running — they show whether the index uses its inputs coherently — but they are evidence
of **construct coherence**, not validation.

Six analyses. No others.

---

### 9.1 Consistency

Two complementary properties.

#### (a) Repeated LLM assessment

**Data:** 250 evaluation observations, stratified by position and tier band. Each scored **5 times** under
the final configuration, identical prompt.

**Measures:** ICC(2,1); mean absolute deviation and standard deviation across repeats in score points; the
share of observations whose five repeats span more than 10 points; all broken down by position and tier
band. Plus the correlation between self-reported `confidence` and the observed between-repeat standard
deviation, and the identity-recognition check of §6.2.

**Visualisation:** per-observation repeat spread against mean score (scatter); between-repeat SD by tier band
(box plot).

**Interpretation:** establishes whether the LLM is a measurement instrument. **Reliability caps validity** —
an instrument with ICC 0.85 cannot correlate with anything above ≈0.92 — so correlations elsewhere are
reported raw and attenuation-corrected. **Says nothing about accuracy:** a perfectly reliable instrument can
be reliably wrong.

**Also used to choose the configuration** (§6.7), on the configuration-development observations.

#### (b) Consistency between similar player profiles

**Applies to both approaches.**

**Data:** the full evaluation sample.

**Similarity defined independently of either index:** for each observation, the *k* = 10 nearest neighbours
in standardised raw-metric space, restricted to the same position, the same tier band, a comparable minutes
band and a comparable age band. Distance uses the §4.2 indicator set in its raw standardised form — **not**
block scores, not weights, not either index.

**Measures:** the distribution of absolute score differences between an observation and its neighbours, per
approach; the mean neighbour-score deviation; the share of neighbour pairs differing by more than 10 and 20
points. Compared between approaches on the same pairs, with a paired bootstrap clustered by player.

**Visualisation:** distribution of neighbour score differences, both approaches overlaid; the 25 largest
unexplained gaps tabulated with their profiles.

**Interpretation:** similar profiles in similar contexts should generally receive similar scores. Large
unexplained gaps indicate instability. **This is a consistency assessment, not a correctness claim:** two
genuinely similar profiles may differ in ways the similarity metric does not capture, so individual large
gaps are examined rather than counted as errors.

---

### 9.2 Professional level score distributions

**Data:** the full classical index (427,558 scoreable observations) and the LLM scores on the evaluation sample.

**Measures:**
- Overall score distribution, each approach.
- Distribution, range, dispersion and quantiles **within each positional group**.
- Distribution **across competitive tiers**, and across individual leagues where §8.5 permits.
- **Overlap between competitive environments:** the share of each tier's distribution falling inside the
  interquartile range of the tier above; the count of player-seasons scoring above the median of the tier two
  levels above.
- **Variance decomposition:** the share of score variance attributable to competition versus
  within-competition-between-player — **reported as a descriptive finding, not as a threshold to pass.**
- Spearman correlation between league mean score and the hand-assigned tier, **with a catalogue of the
  leagues where they disagree most.**
- Differences between the two approaches' distributions, reported without alignment.

**Visualisation:** overlaid density plots by tier; ridgeline plot by league for the leagues meeting §8.5;
per-position box plots; the tier-disagreement table.

**Interpretation:** shows whether the score range is informative and whether the index distinguishes players
rather than restating the competitive hierarchy. **No particular distribution or degree of tier separation is
required.** Positional distributions are **not** evidence that cross-position comparability has been
established — the scale is defined within position and no cross-position claim is made.

---

### 9.3 Relationship with market value

**Strict protocol (APPROVED):** both indices and the final configuration are frozen and **hashed** before any
market-value figure is read, and the hash is recorded in the results file. **No result in this section may be
used to select a configuration, adjust weights or recalibrate the scale.**

**Data:** the evaluation sample, joined to `mv_end_eur`; plus the full population for the classical index.
`mv_end_eur` covers **77.6%** of the scoreable population and coverage differs sharply across it — **99.1% at
tier 1, 40.8% at tier 8 (VERIFIED)** — so **every figure in this section is reported with its coverage.**

`mv_start_eur` is **not** used. It is a start-of-season level and is not a valid substitute for an
end-of-season one; admitting it would raise nominal coverage to 83.2% while mixing two different
measurement points into a single validation target.

**Analyses:**

1. Market value distributions across tiers and across individual leagues.
2. Professional level score distributions across market-value bands.
3. **The relationship within individual competitive environments** — within (league, season, position), which
   removes the environment from both sides and is the more informative cut.
4. The relationship across leagues and tiers, and how its strength varies between them.
5. **Players in the same league with substantially different market values** — do their scores differ, and in
   the same direction?
6. **Players with similar scores but different market values** — catalogued and examined individually.
7. **Players with similar market values but substantially different scores** — likewise.
8. Positional and age-group breakdowns.

**Visualisation:** score against log market value, coloured by tier, with per-tier fits; within-league
scatter panels for the largest leagues; grouped box plots of score by market-value band and tier; tabulated
profiles for the selected disagreement cases.

**Interpretation:** a substantial but imperfect association is convergent validity. **A near-perfect
correlation would be a negative result** — the index would be a redundant re-derivation of price. **Systematic
and football-explicable disagreement is the index's value proposition**, and cases 5–7 are where that is
examined. **Cannot conclude** that the index is right or wrong where it disagrees: market value is biased by
age, contract, nationality, league visibility and club wealth, and is not a professional level measure.

---

### 9.4 Differentiation between professional performance levels

**Data:** the evaluation sample, restricted to (league, season, position) cells and tier-band × position
cells with sufficient support.

**The comparison procedure must not use the classical index to define stronger and weaker players.**
Within each cell, players are ranked by a **composite of standardised raw position-core indicators with equal
weights** — a transparent, pre-specified descriptive ranking, computed once, applied identically to both
approaches, and carrying no fitted parameters. Its construction is published.

**Measures:**
- Spearman correlation between each index and the raw-indicator ranking, within cells.
- Score spread within cells: interquartile range and standard deviation, per approach, per tier band.
- Mean score difference between the top and bottom thirds of the raw-indicator ranking within cells.
- The share of cells in which the index is effectively flat (within-cell SD below a stated small value).
- Whether the differences are **professionally interpretable**: for a sample of within-cell pairs with large
  score gaps, the underlying metric differences are tabulated and inspected.

**Visualisation:** within-cell score against raw-indicator rank (binned, by tier band); within-cell spread
distributions; selected paired profiles.

**Interpretation:** **construct coherence, not independent validation** — the professional metrics are also
inputs to both indices, so agreement is expected and its absence is the informative outcome. A near-flat
within-cell distribution would mean the index differentiates environments but not players.

**Distinction from §9.1(b):** §9.1(b) asks whether *similar* profiles get *similar* scores; this asks whether
*meaningfully different* profiles get *appropriately different* scores. Both are needed — an index could pass
either alone by being constant or by being noisy.

---

### 9.5 Professional development over time

**Data:** the 300 longitudinal trajectories (§8.2), ~1,050 player-seasons.

**Not assumed:** that scores are stable; that players of a given age must improve or decline; that a score
should be unchanged after a league move.

**Measures:**
1. Year-over-year score change distribution, overall and by age band and tier band.
2. **Change decomposed** into the part accompanied by a corresponding change in the raw-indicator composite
   (§9.4), the part accompanied by a change in competitive environment, and the unexplained residual.
3. The age profile of score change — the career curve each index produces.
4. The share of large changes (>15 points) with no corresponding change in raw indicators or environment.
5. Trajectories crossing a league change, examined within the trajectory rather than as a separate
   experiment: whether the score moves discontinuously at the move and whether the movement is explicable by
   the accompanying change in raw output.
6. Agreement between the two approaches on the *shape* of each trajectory (rank correlation of the
   season-to-season changes).

**Visualisation:** small-multiple trajectory plots — 20–30 selected cases spanning positions, competitive
levels, career stages and change patterns, each showing both indices alongside the raw-indicator composite
and the competitive context. Plus the aggregate change distribution and age profile.

**Selection of displayed cases is by the §8.2 strata, never by the resulting scores.**

**Interpretation:** whether score trajectories are plausible in relation to actual performance and context
change, and how much year-to-year movement is unexplained. **Cannot conclude** that any individual trajectory
is correct — some genuine careers do jump.

**Is this sufficiently meaningful?** Yes, and it is the analysis closest to how the index would actually be
read. 300 trajectories is enough to characterise the aggregate behaviour and to present a genuinely
representative set of examples, without the complexity of modelling full careers. The main limitation is that
a trajectory of four to five seasons captures a segment of a career, not its arc, and conclusions are
restricted accordingly.

---

### 9.6 Exceptional-player recognition — supplementary sanity check

**Supplementary only. Not a core component. No additional data collection.**

**Data:** the three *global* recognition lists already held — Ballon d'Or (348 rows), FIFPRO World 11 (122),
European Golden Shoe (111). No per-league awards, no team-of-the-season, nothing collected for this purpose.

**Measure:** where a recipient appears in the evaluation sample or the full classical population, whether the
index places him in the upper tail of his position. Reported as counts and percentile positions, with support
stated.

**Interpretation:** a sanity check at the extreme upper end only. It covers a few dozen players at the top of
one tail of tiers 1–2 and **says nothing about the rest of the scale.** It must not be presented as
validation and must not influence construction, calibration or configuration selection. The banned-substring
build gate (`award`, `tots`, `ballon`, `yashin`, `fifpro`, `golden`) prevents any of it entering a feature or
a prompt.

---

### 9.7 Comparing the two approaches

Not a seventh analysis — the comparison runs inside §9.1–§9.5, on the shared evaluation observations.

- **Paired bootstrap over players** (10,000 resamples, clustered by `pid`) for every between-approach
  difference. **Report the difference with a confidence interval, not only a p-value.**
- **Equivalence testing (TOST)** where the claim of interest is that the approaches agree.
- **Bland–Altman** on the 0–100 scale: mean difference, limits of agreement, proportional bias.
- **Disagreement catalogue:** the 50 largest disagreements in each direction, with profiles, contexts and the
  LLM's `reasoning` and `limiting_factor`.
- **Multiplicity:** results are reported with Holm correction within families (analysis, position, tier band)
  and labelled exploratory.

**Agreement between the approaches is not evidence that either is correct.** Both draw on the same underlying
Wyscout metrics, so a defect in the data would affect both and agreement would not reveal it. Agreement is
reported descriptively.

---

## 10. Pilot, compute and API

### 10.1 The pilot **(APPROVED)**

**A preliminary quality and feasibility check. Not a research method and not a result.**

**400 observations** from the development partition, stratified like the main sample at roughly 1/11 scale,
discarded afterwards. It verifies:

| # | Check | Criterion |
|---|---|---|
| 1 | Correct interpretation of the task | manual review of 50 `reasoning` fields |
| 2 | Schema-valid JSON, first attempt | ≥95% |
| 3 | Reasonable use of the scoring scale | **reported descriptively.** A severely compressed distribution (interquartile range under ~10 points) is a diagnostic trigger to revise the scale definition or references before scaling — **not a required distribution** |
| 4 | Repeatability | 60 observations × 5 repeats; mean absolute deviation ≤4.0 points, Spearman ≥0.90 |
| 5 | No economic reasoning in output | **0 occurrences**; keyword scan plus manual review of 50 |
| 6 | Haiku suitability | ρ ≥ 0.90 against Sonnet 5.5 on 300 shared observations |
| 7 | Token consumption and cost | measured, replacing the estimates of §10.2 |
| 8 | **Reference-block load** (§7.2.4) | 200 observations scored with the full 24-profile block and with a reduced 8-profile block (one per tier, the typical profile). Compare schema validity, score dispersion and repeatability. The full set is retained unless it is measurably worse. |
| 9 | **Two-pass averaging** | confirm on the pilot observations that the second pass materially reduces between-pass spread; if the observed ICC is already ≥0.95, a single pass is sufficient and the second is dropped |

**Agreement with the classical index is not a criterion**, and no score distribution is prescribed. Failure of
check 5 even once re-runs the whole pilot after strengthening the prompt, because §9.3's independence claim
depends on it.

### 10.2 API requirements **(recalculated)**

Repeats are used only where they are scientifically necessary. The evaluation sample is scored **twice and
averaged** under the final configuration: by Spearman–Brown, averaging two readings of an instrument with
ICC 0.85 raises effective reliability to ≈0.92, which materially improves every downstream statistic, while
further repeats buy little. **Subject to pilot check 9** — if the instrument turns out to be more reliable
than assumed, the second pass is dropped. Repeatability itself is measured on the focused 250-observation
subset, not on the whole sample.

**Per-call cost is measured, not assumed** (§7.2.4, recomputed 2026-12-18 on the 21/71/71/68 sets):
blended **$0.000264** for the baseline and **$0.000314 for E1 with the full 24-profile compact reference
block**, at Haiku 5.5 pricing with 400 output tokens and the reference block served from cache.

| Workload | Calls | Est. cost |
|---|---|---|
| **Pilot** — 400 obs, 60 × 5 repeats, 200 reference-block check, 300 Sonnet 5.5 | ~1,200 | ~$2 |
| **Configuration selection** — baseline, E1, E2 (and combined if run) × 1,200 obs × 2 passes | ~9,600 | ~$3 |
| **Main scoring** — final configuration × 5,550 obs × 2 passes | 11,100 | ~$3.50 |
| **Consistency subset** — 250 obs × 5 repeats | 1,250 | <$1 |
| Retries and margin | ~1,000 | <$1 |
| **Total** | **≈ 24,150** | **≈ $9, under $15 with margin** |

Of that total, ~$7.58 is Haiku 5.5 across 23,850 calls and ~$1.70 is the 300-call Sonnet 5.5 check.

**The reference-profile redesign — 96 profiles, 24 per call instead of 8 — adds about $1.16 to the study.**
Token consumption is not a constraint on this decision.

The Sonnet 5.5 check is by far the most expensive line per call (~$0.0057 against ~$0.00031) and is
deliberately capped at 300 observations. If the pilot forces Sonnet for the main run, the total rises to
roughly **$137** — **cost must not decide the model question**; §6.8's measurement criteria should.

### 10.3 Local compute

Panel assembly and normalisation over 427,558 rows ≈1 hour; block construction and reliability treatment
≈30 minutes; each candidate context adjustment from minutes (tier-based, characteristics-based) to several
hours (movement-based); clustered bootstraps ≈3 hours.

**Memory is the binding constraint at 13.6 GB**, with other project work competing. Operating rules that have
already cost time in this project: one heavy job at a time; set `OMP_NUM_THREADS` before importing numpy;
read wide parquet files in column batches and cast to float32; prefer sparse iterative solvers over dense
normal equations.

---

## 11. Execution plan and artifacts

### 11.1 Plan

**Phase 0 — governance**
1. Approve §2 (population), §5 (firewall), §7.1 (scale), §8 (sampling), §9 (evaluation).
2. Pre-register the §9 analyses and the §10.1 pilot criteria.
3. Implement both build gates (§5.3) and the award gate (§9.6).

**Phase 1 — population**
4. Build the eligible league table; reproduce the screen, aggregating **only** spells in the 131 approved
   competitions (§3.3 item 6). **Gate: 131 leagues, 629,633 spells, 427,782 screened player-seasons /
   112,159 players; 427,558 scoreable / 111,935 after position resolution; 79 countries.** The full
   reconciliation gate, including per-tier and per-position counts, is in `DATA_CONSTRUCTION.md` §9.
5. Build partitions (§8.4); hash them.
6. Draw the cross-sectional core and longitudinal supplement (§8); store weights.
7. Compute the §6.5 percentile table once, with pooling levels recorded.

**Phase 2 — classical research**
8. Indicator selection and transformation (§4.2) on the development partition.
9. Block construction and the confirmatory check (§4.3).
10. Exposure and reliability treatment (§4.5).
11. Investigate competitive-context adjustment (§4.4), including the §4.4.1 conditioning diagnostics and the
    §4.4.2 composition decomposition where applicable.
12. Compare aggregation and weighting schemes with perturbation sensitivity (§4.6).
13. Select the classical configuration on §9.1(b), §9.2 and §9.4 evidence. Map to 0–100 (§7.1).
    **Freeze and hash.**

**Phase 3 — LLM research**
14. Select and independently rate the 32 reference profiles (§7.2); publish both raters' values and their
    agreement.
15. Build prompts and schema; implement the economic-leakage detector.
16. **Pilot** (§10.1). Produce `PLI_PILOT_REPORT.md`. **Decision gate.**
17. Score baseline, E1, E2 on the 1,200 configuration-development observations; select the final
    configuration (§6.6). **Market value plays no part.**
18. Score the evaluation sample under the final configuration, two passes averaged.
19. Run the 250-observation consistency subset (§9.1a). **Freeze and hash.**

**Phase 4 — evaluation**
20. §9.1, §9.2, §9.4, §9.5 for both frozen indices.
21. **Only now:** §9.3 market value, against the hashed indices.
22. §9.6 supplementary check.

**Phase 5 — reporting**
23. §9.7 paired comparisons, Bland–Altman, disagreement catalogue.
24. `PROFESSIONAL_LEVEL_INDEX_RESULTS.md`.

### 11.2 Artifacts

| Artifact | Content |
|---|---|
| `pli/data/ELIGIBLE_LEAGUES.csv` | all 194 competitions: development flag, every screen measurement, country, professional-status classification, pass/fail with reason |
| `pli/data/POPULATION.parquet` | the 427,782 screened player-seasons rebuilt from Combined Data per `DATA_CONSTRUCTION.md`, flagged for position resolution; the 427,558 scoreable rows are the default view |
| `pli/data/PERCENTILES.parquet` | the §6.5 percentile table with pooling level per cell |
| `pli/data/PARTITIONS.parquet` | player-level partition assignment with hashes |
| `pli/data/SAMPLE.parquet` | the ≈5,550 evaluation observations, strata, trajectory ids, inverse-selection weights |
| `pli/data/REFERENCE_PROFILES.json` | the 32 anchors, anonymised, with both raters' independent scores and selection provenance |
| `pli/data/PLI_CLASSICAL.parquet` | the frozen classical index with intervals, over the full population |
| `pli/data/PLI_LLM.parquet` | frozen LLM scores, per-pass values, configuration-comparison results |
| `pli/prompts/` | every frozen prompt template and schema |
| `pli/llm_calls/` | every request, response, token count and cost — the full audit trail |
| `pli/results/EVAL_9x_*.csv` | one file per analysis |
| `pli/results/CONSISTENCY.csv` | ICC, MAD, SD, confidence–variance relationship, neighbour agreement, by stratum |
| `pli/results/DISAGREEMENTS.csv` | the between-approach and market-value case catalogues |
| `pli/results/TRAJECTORIES/` | the 300 trajectories with plots |
| `PLI_PILOT_REPORT.md` | the pilot against its seven checks |
| `PROFESSIONAL_LEVEL_INDEX_RESULTS.md` | the final report |

---

## 12. Summary and decisions requiring approval

### 12.1 The methodology in brief

A professional level index is built on **131 senior professional competitions across 79 countries and tiers
1–8** — 427,558 scoreable player-seasons from 111,935 players, 2015–2025 — selected by a data-availability screen whose
primary threshold reflects a strictly bimodal property of the data, with four development competitions
removed by a measured rule and reserve-team clubs in ordinary senior leagues retained. No further exclusion
is warranted: an independently researched classification finds every eligible league to be senior
professional, and every semi-professional competition is already removed by the data screen.

Two independent approaches assign a 0–100 score on a **qualitatively defined scale** with no distributional
requirements. The **classical** approach selects position-specific indicators, builds professional ability
blocks, adjusts for competitive context, accounts for exposure and reliability, and investigates alternative
weighting schemes — with the exact mechanisms determined during the research, and with the limits of
transfer-based calibration explicitly retained. The **LLM** approach assesses the same underlying
professional information independently, in **three configurations**: a baseline, reference-supported
assessment using **96 real anonymised reference profiles** (three per tier per position, 24 shown per call),
and statistical context enrichment, with a combined configuration if both help.

A **firewall** prevents any classical output reaching the LLM, and economic information from reaching either.
**≈5,550 evaluation observations** — 4,500 cross-sectional players allocated **equally across all eight
tiers**, plus 300 completed trajectories — are scored by both, twice and averaged. **Six analyses** examine
consistency, score distributions, the relationship with market value (strictly after freezing),
differentiation between performance levels, longitudinal development, and a supplementary check on
exceptional players. Estimated API cost is **≈$9**.

### 12.2 Status of the research decisions

All substantive decisions are now settled, including the raw metric sets. The items below are recorded as
decisions rather than as open questions, and need no further approval unless something changes.

| # | Decision | Status |
|---|---|---|
| 1 | 131 senior competitions, tiers 1–8; reserve-team clubs in ordinary senior leagues retained; no exclusion of low-level competitions beyond the data screen (§2) | **APPROVED** |
| 2 | Screened 427,782 / scoreable 427,558 distinguished throughout (§2.6.1) | **APPROVED** |
| 3 | **Equal allocation across all eight tiers** — 562–563 players each (§8.1); feasibility verified, tightest cell 3.8× | **APPROVED** |
| 4 | Evaluation sample ≈5,550: 4,500 cross-sectional players + 300 trajectories (§8) | **APPROVED** |
| 5 | **96 reference profiles**, 24 per positional group shown per call, three per tier at the 25th / 50th / 90th selection percentiles (§7.2) | **APPROVED** |
| 6 | Two scoring passes averaged, subject to pilot check 9 (§10.1, §10.2) | **APPROVED** |
| 7 | Three LLM configurations — Baseline, E1, E2, plus a combination if both help (§6) | **APPROVED** |
| 8 | Classical normalisation left to the responsible researcher, with several alternatives developed and compared (§4.4) | **APPROVED** |
| 9 | Six evaluation analyses, market value strictly post-freeze (§9) | **APPROVED** |
| 10 | **Aggregation scope restricted to the 131 approved competitions**, applied before aggregation (§3.3 item 6) — youth and out-of-scope senior minutes excluded | **APPROVED** |
| 11 | **Population reconstructed from `Combined Data_2026-09-01/`**, not transferred as a processed dataset; rules and reconciliation gate in `DATA_CONSTRUCTION.md` | **APPROVED** |
| 12 | **Identity by documented rule plus 595 adjudicated exceptions** (`identity_exceptions.csv`), replacing the full crosswalk; verified to reproduce the authoritative identification exactly | **APPROVED** |
| 13 | External validation uses **`mv_end_eur` only** (coverage 77.6%); `mv_start_eur` not used (§9.3) | **APPROVED** |
| 14 | **Raw metric sets: GK 21 / DEF 71 / MID 71 / FWD 68 — 231 assignments, 81 distinct metrics** (§4.2.1, Appendix C), after the 2026-12-18 amendment promoting the six aggregation-only assignments to regular inputs; non-null availability verified ≥95% in all 131 leagues | **APPROVED** |
| 15 | All approved raw metrics retained; missingness, historical comparability, undefined-percentage structure and redundancy documented but **not** grounds for automatic removal (§4.2.1–4.2.2) | **APPROVED** |
| 16 | **Source-column, non-null and defined-value availability reported separately** (§4.2.2); the §4.2 gate is the non-null measure | **APPROVED** |
| 17 | **Population reconciled against `FEATURE_ENGINEERING_REVIEW.md`** (§2.6.5): the whole 431-player-season difference is identity grain and position-resolution rule; 427,558 / 111,935 is authoritative | **APPROVED** |
| 18 | **Award datasets reduced to the three global recognition lists** — Ballon d'Or, FIFPRO World 11, European Golden Shoe — with their completeness and absence evidence; per-league, team-of-the-season and Champions League datasets removed from the package (§9.6) | **APPROVED** |

**No research decision remains open.** The three `OPEN` markers in §4.2–§4.5 are deliberate: transformations,
block structure and the reliability mechanism are **outputs of the classical research process**, left to the
responsible researcher rather than prescribed here.

**Two contingencies resolve inside the pilot rather than by decision now:**

- **Reference-block size** (§7.2.4, pilot check 8) — cost is settled at ~$1.16 for the whole study, so the
  only question is whether 24 profiles per call help or hinder the model. If they hinder, the stated
  fallback is 8 profiles, one per tier. The full set is retained unless measurably worse.
- **Two-pass averaging** (pilot check 9) — dropped if the measured ICC is already ≥0.95.

### 12.3 Limitations to carry into the write-up

1. **There is no ground-truth professional level label.** No analysis establishes correctness.
2. **External comparison is available mainly at the top of the pyramid** — market-value coverage is 99.6% at
   tier 1 and 48.9% at tier 8; the recognition lists cover a few dozen players in tiers 1–2. **The index is
   best compared where it is least needed and least compared where it is most novel.** This belongs in the
   abstract.
3. **Per-league LLM results are reportable for roughly 25–35 leagues only** (§8.5); everything else is
   tier-band level.
4. **Lower-tier season coverage expands sharply to 2021** (§2.6) and is not uniform across the panel.
5. **If movement-based calibration is used, transfer selection is quantified, not solved** (§4.4.1).
6. **The composition artefact may not be fully removed** — measured at ~45% of an apparent effect in a related
   system (§4.4.2).
7. **Role heterogeneity is real and only partly handled** — the median midfielder plays his nominal role 41%
   of the time (§4.8).
8. **Hand-assigned tiers are time-invariant** across a decade in which real league strength moved.
9. **Reference profiles are researcher-rated illustrative anchors**, not validated labels. Where E1 or the
   combined configuration is final, part of the LLM's scale behaviour is attributable to those anchors; the
   baseline comparison bounds how much.
10. **Residual player identifiability** cannot be eliminated, only measured (§6.2, §9.1).
11. **Minutes thresholds define who the index speaks about** — a player with 300 minutes has no index.
12. **The sample's level allocation is non-proportional**; population statements require the stored weights.
13. **Both approaches share the same underlying metrics**, so a defect in the source data would affect both
    and their agreement would not reveal it.
14. **No cross-position comparability is claimed.** The scale is defined within positional group.

---

## Appendix A — included leagues (131)

131 competitions · 79 countries · 427,782 screened player-seasons (427,558 scoreable). Country labels as given by the project's
competition classification (§2.4). "metrics≥95%" is the count of professional metrics present on at least 95%
of the league's eligible player-seasons; "MV cov" is market-value coverage, reported for §9.3 context only
and **not used in selection**.

| league | country | tier | obs | players | seasons | metrics≥95% | MV cov |
|---|---|---|---|---|---|---|---|
| La Liga | Spain | 1 | 4,376 | 1,481 | 11 | 69 | 99% |
| Serie A | Italy | 1 | 4,233 | 1,446 | 11 | 69 | 100% |
| Ligue 1 | France | 1 | 4,127 | 1,665 | 11 | 69 | 99% |
| Premier League | England | 1 | 4,073 | 1,368 | 11 | 69 | 98% |
| Bundesliga | Germany | 1 | 3,653 | 1,257 | 11 | 70 | 99% |
| Championship | England | 2 | 5,536 | 2,138 | 11 | 68 | 84% |
| Brasileirão | Brazil | 2 | 4,915 | 1,885 | 11 | 68 | 96% |
| Süper Lig | Türkiye | 2 | 4,099 | 1,761 | 11 | 68 | 99% |
| Primeira Liga | Portugal | 2 | 3,919 | 1,725 | 11 | 69 | 97% |
| Eredivisie | Netherlands | 2 | 3,624 | 1,520 | 11 | 70 | 99% |
| Belgian Pro League | Belgium | 2 | 3,557 | 1,580 | 11 | 69 | 99% |
| La Liga 2 | Spain | 3 | 5,247 | 2,154 | 11 | 69 | 97% |
| Argentina LPF | Argentina | 3 | 5,232 | 1,947 | 10 | 68 | 91% |
| MLS | USA | 3 | 5,172 | 1,751 | 11 | 68 | 98% |
| Liga MX | Mexico | 3 | 3,757 | 1,215 | 11 | 68 | 96% |
| Greek Super League | Greece | 3 | 3,296 | 1,498 | 11 | 68 | 91% |
| Scottish Premiership | Scotland | 3 | 2,586 | 1,185 | 11 | 68 | 79% |
| Austrian Bundesliga | Austria | 3 | 2,445 | 973 | 11 | 71 | 99% |
| Swiss Super League | Switzerland | 3 | 2,337 | 995 | 11 | 70 | 98% |
| Serie B | Italy | 4 | 4,781 | 1,825 | 11 | 68 | 99% |
| Colombian Primera A | Colombia | 4 | 4,469 | 1,522 | 10 | 68 | 83% |
| Ligue 2 | France | 4 | 4,269 | 1,949 | 11 | 68 | 95% |
| J1 | Japan | 4 | 3,924 | 1,207 | 11 | 69 | 90% |
| 2. Bundesliga | Germany | 4 | 3,809 | 1,601 | 11 | 70 | 99% |
| Serbian Super Liga | Serbia | 4 | 3,765 | 1,535 | 11 | 68 | 94% |
| Ekstraklasa | Poland | 4 | 3,662 | 1,521 | 11 | 68 | 95% |
| Czech Fortuna Liga | Czech Republic | 4 | 3,495 | 1,088 | 11 | 68 | 97% |
| Uruguay Primera División | Uruguay | 4 | 3,439 | 1,348 | 10 | 68 | 73% |
| Saudi Pro League | Saudi Arabia | 4 | 3,367 | 1,381 | 11 | 68 | 79% |
| Russian Premier League | Russia | 4 | 3,249 | 1,186 | 11 | 68 | 99% |
| Ukrainian Premier League | Ukraine | 4 | 3,042 | 1,145 | 11 | 68 | 93% |
| Ligat ha'Al | Israel | 4 | 3,024 | 1,123 | 11 | 68 | 81% |
| Allsvenskan | Sweden | 4 | 3,023 | 1,237 | 11 | 68 | 97% |
| Eliteserien | Norway | 4 | 2,998 | 1,135 | 11 | 68 | 98% |
| Superliga | Denmark | 4 | 2,559 | 1,040 | 11 | 68 | 97% |
| 1. HNL | Croatia | 4 | 2,306 | 1,012 | 11 | 68 | 97% |
| Brazil Serie B | Brazil | 5 | 5,221 | 2,527 | 11 | 68 | 52% |
| Eerste Divisie | Netherlands | 5 | 4,478 | 2,098 | 11 | 69 | 89% |
| Portuguese Segunda Liga | Portugal | 5 | 4,424 | 2,177 | 11 | 68 | 87% |
| Romanian Superliga | Romania | 5 | 3,620 | 1,429 | 11 | 68 | 97% |
| Bulgarian First League | Bulgaria | 5 | 3,263 | 1,335 | 11 | 68 | 80% |
| Egyptian Premier League | Egypt | 5 | 3,202 | 1,084 | 8 | 68 | 56% |
| Ecuador Liga Pro | Ecuador | 5 | 3,096 | 1,132 | 10 | 68 | 94% |
| Cyprus 1. Division | Cyprus | 5 | 3,004 | 1,565 | 11 | 68 | 92% |
| Botola Pro | Morocco | 5 | 2,985 | 1,134 | 9 | 68 | 78% |
| K League 1 | Korea Republic | 5 | 2,853 | 969 | 11 | 68 | 80% |
| UAE Pro League | United Arab Emirates | 5 | 2,720 | 1,001 | 11 | 68 | 57% |
| Slovak Super Liga | Slovakia | 5 | 2,626 | 1,111 | 11 | 68 | 95% |
| NB I | Hungary | 5 | 2,574 | 992 | 11 | 68 | 95% |
| Tunisia Ligue 1 | Tunisia | 5 | 2,572 | 1,112 | 9 | 67 | 78% |
| Slovenian 1. SNL | Slovenia | 5 | 2,359 | 1,056 | 11 | 68 | 84% |
| Qatari Stars League | Qatar | 5 | 2,294 | 829 | 11 | 68 | 73% |
| Belgian First Division B | Belgium | 5 | 2,104 | 1,196 | 10 | 68 | 87% |
| Azeri Premyer Liqa | Azerbaijan | 5 | 1,931 | 802 | 11 | 68 | 73% |
| Serie C | Italy | 6 | 13,450 | 4,457 | 11 | 68 | 96% |
| League One | England | 6 | 5,601 | 2,456 | 11 | 69 | 60% |
| J2 | Japan | 6 | 5,004 | 1,871 | 11 | 68 | 84% |
| 3. Liga | Germany | 6 | 4,476 | 1,974 | 11 | 70 | 98% |
| Turkish 1. Lig | Türkiye | 6 | 4,306 | 2,007 | 11 | 68 | 90% |
| Peruvian Liga 1 | Peru | 6 | 4,033 | 1,275 | 11 | 68 | 84% |
| French National 1 | France | 6 | 3,824 | 1,958 | 11 | 69 | 63% |
| Liga de Expansión MX | Mexico | 6 | 3,597 | 1,511 | 11 | 68 | 57% |
| Chilean Primera División | Chile | 6 | 3,445 | 1,193 | 11 | 69 | 73% |
| Liga Leumit | Israel | 6 | 3,350 | 1,440 | 10 | 68 | 67% |
| Chinese Super League | China | 6 | 3,323 | 1,088 | 11 | 68 | 95% |
| Austrian 2. Liga | Austria | 6 | 3,142 | 1,452 | 11 | 68 | 94% |
| Superettan | Sweden | 6 | 3,119 | 1,445 | 11 | 68 | 87% |
| Czech FNL | Czech Republic | 6 | 3,116 | 1,351 | 10 | 68 | 84% |
| Paraguay Division Profesional | Paraguay | 6 | 2,967 | 1,057 | 10 | 68 | 62% |
| Kazakh Premier League | Kazakhstan | 6 | 2,616 | 1,105 | 11 | 68 | 97% |
| K League 2 | Korea Republic | 6 | 2,509 | 1,213 | 10 | 68 | 82% |
| Greek Super League 2 | Greece | 6 | 2,495 | 1,393 | 6 | 67 | 83% |
| Uzbek Super League | Uzbekistan | 6 | 2,361 | 832 | 9 | 66 | 87% |
| A-League Men | Australia | 6 | 2,200 | 795 | 11 | 68 | 81% |
| Swiss Challenge League | Switzerland | 6 | 2,066 | 985 | 10 | 68 | 93% |
| Belarusian Premier League | Belarus | 6 | 2,050 | 860 | 7 | 68 | 94% |
| V.League 1 | Vietnam | 6 | 1,993 | 792 | 8 | 68 | 52% |
| Scottish Championship | Scotland | 6 | 1,926 | 898 | 10 | 68 | 73% |
| Lithuanian A Lyga | Lithuania | 6 | 1,738 | 853 | 10 | 68 | 71% |
| Malta Premier League | Malta | 6 | 1,707 | 867 | 7 | 68 | 74% |
| Moldovan Super Liga | Moldova | 6 | 1,668 | 767 | 10 | 68 | 83% |
| Argentina Primera Nacional | Argentina | 7 | 6,279 | 2,678 | 10 | 68 | 71% |
| League Two | England | 7 | 5,707 | 2,570 | 11 | 69 | 45% |
| USL Championship | USA | 7 | 5,651 | 2,386 | 10 | 68 | 75% |
| Primera RFEF | Spain | 7 | 4,238 | 2,332 | 5 | 68 | 88% |
| Romanian Liga II | Romania | 7 | 4,056 | 1,932 | 10 | 68 | 84% |
| Polish I Liga | Poland | 7 | 4,041 | 1,798 | 11 | 68 | 79% |
| Brazil Serie C | Brazil | 7 | 3,726 | 2,253 | 11 | 65 | 6% |
| NB II | Hungary | 7 | 3,131 | 1,227 | 8 | 68 | 82% |
| OBOS Ligaen | Norway | 7 | 3,097 | 1,433 | 11 | 69 | 94% |
| Bolivian LFPB | Bolivia | 7 | 3,023 | 1,103 | 9 | 68 | 52% |
| Ukrainian Persha Liga | Ukraine | 7 | 2,944 | 1,374 | 9 | 68 | 82% |
| Thai League 1 | Thailand | 7 | 2,880 | 1,160 | 9 | 67 | 68% |
| Costa Rican Primera División | Costa Rica | 7 | 2,823 | 871 | 10 | 68 | 83% |
| Bosnian Premier League | Bosnia and Herzegovina | 7 | 2,741 | 1,240 | 11 | 66 | 88% |
| Serbian Prva Liga | Serbia | 7 | 2,471 | 1,377 | 7 | 68 | 82% |
| Veikkausliiga | Finland | 7 | 2,437 | 1,041 | 11 | 68 | 84% |
| Danish 1. Division | Denmark | 7 | 2,406 | 1,148 | 11 | 68 | 90% |
| 2. HNL | Croatia | 7 | 2,276 | 1,202 | 9 | 65 | 63% |
| Chilean Primera B | Chile | 7 | 2,268 | 1,026 | 7 | 68 | 77% |
| Portuguese Liga 3 | Portugal | 7 | 2,206 | 1,359 | 5 | 68 | 7% |
| Montenegro First League | Montenegro | 7 | 2,018 | 737 | 10 | 68 | 81% |
| North Macedonia First League | North Macedonia | 7 | 1,971 | 823 | 9 | 68 | 83% |
| Albanian Kategoria Superiore | Albania | 7 | 1,931 | 902 | 10 | 68 | 75% |
| Estonia Meistriliiga | Estonia | 7 | 1,879 | 707 | 10 | 68 | 91% |
| Erovnuli Liga | Georgia | 7 | 1,863 | 804 | 9 | 68 | 89% |
| Armenian Premier League | Armenia | 7 | 1,728 | 804 | 9 | 68 | 84% |
| Indian Super League | India | 7 | 1,673 | 682 | 10 | 68 | 75% |
| Latvian Virsliga | Latvia | 7 | 1,651 | 768 | 9 | 68 | 77% |
| Segunda RFEF | Spain | 8 | 8,939 | 4,854 | 5 | 68 | 67% |
| Ettan | Sweden | 8 | 5,253 | 2,651 | 9 | 68 | 5% |
| English National League | England | 8 | 5,223 | 2,460 | 10 | 68 | 5% |
| Polish II Liga | Poland | 8 | 3,837 | 1,984 | 10 | 68 | 19% |
| Norwegian 2. Division | Norway | 8 | 3,318 | 1,731 | 7 | 68 | 18% |
| China League One | China PR | 8 | 2,952 | 1,441 | 9 | 68 | 88% |
| Danish 2. Division | Denmark | 8 | 2,750 | 1,357 | 9 | 68 | 17% |
| Thai League 2 | Thailand | 8 | 2,723 | 1,389 | 7 | 68 | 56% |
| J3 | Japan | 8 | 2,703 | 1,315 | 7 | 68 | 69% |
| Guatemalan Liga Nacional | Guatemala | 8 | 2,428 | 915 | 9 | 68 | 54% |
| El Salvador Primera División | El Salvador | 8 | 2,365 | 832 | 9 | 67 | 47% |
| Panama LPF | Panama | 8 | 2,151 | 791 | 9 | 67 | 53% |
| Honduran Liga Nacional | Honduras | 8 | 2,110 | 728 | 9 | 68 | 49% |
| Northern Irish Premiership | Northern Ireland | 8 | 1,966 | 720 | 8 | 68 | 58% |
| K3 League | Korea Republic | 8 | 1,882 | 1,007 | 6 | 68 | 27% |
| Besta-deild karla | Iceland | 8 | 1,804 | 655 | 9 | 70 | 89% |
| K4 League | Korea Republic | 8 | 1,781 | 1,189 | 6 | 68 | 31% |
| Nicaragua Primera Division | Nicaragua | 8 | 1,624 | 722 | 7 | 67 | 16% |
| Irish Premier Division | Ireland | 8 | 1,540 | 691 | 8 | 65 | 63% |
| Cyprus 2. Division | Cyprus | 8 | 1,519 | 933 | 6 | 68 | 4% |
| Azeri Birinci Dasta | Azerbaijan | 8 | 1,513 | 718 | 7 | 67 | 6% |
| USL League 1 | USA | 8 | 1,513 | 863 | 7 | 68 | 76% |

---

## Appendix B — excluded leagues

### B.1 Development competitions (4)

Excluded by §2.2. Not subject to the data screen.

| competition | country | tier | obs | reserve-club share | median age | share ≤21 |
|---|---|---|---|---|---|---|
| Premier League 2 | England | 6 | 1,179 | 100.0% | 19.0 | 90.9% |
| MLS Next Pro | USA | 8 | 2,151 | 72.3% | 21.0 | 55.6% |
| Kazakh 2. Division | Kazakhstan | 8 | 1,126 | 72.4% | 19.0 | 78.8% |
| Nigerian Creative Championship | Nigeria | 8 | 675 | 0.0% | 17.0 | 95.7% |

### B.2 Senior competitions failing the data screen (59)

"metrics" = fewer than 60 professional metrics present on ≥95% of player-seasons; "observations" = fewer than
1,500 eligible player-seasons; "seasons" = fewer than 5 covered seasons.

| league | country | tier | obs | seasons | metrics≥95% | reason |
|---|---|---|---|---|---|---|
| South African PSL | South Africa | 5 | 632 | 2 | 68 | observations, seasons |
| Bahrain Premier League | Bahrain | 6 | 828 | 4 | 68 | observations, seasons |
| Jordan Pro League | Jordan | 6 | 630 | 3 | 68 | observations, seasons |
| BRI Liga 1 | Indonesia | 7 | 2,826 | 9 | 6 | metrics |
| Swiss 1. Liga Classic | Switzerland | 7 | 2,543 | 4 | 68 | seasons |
| Slovak 2. Liga | Slovakia | 7 | 1,930 | 6 | 6 | metrics |
| Saudi Division 1 | Saudi Arabia | 7 | 1,517 | 4 | 68 | seasons |
| Swiss 1. Liga Promotion | Switzerland | 7 | 1,368 | 4 | 68 | observations, seasons |
| Kyrgyz Premier League | Kyrgyz Republic | 7 | 1,338 | 8 | 68 | observations |
| Malaysian Super League | Malaysia | 7 | 1,217 | 5 | 68 | observations |
| South Australia NPL | Australia | 7 | 1,156 | 6 | 68 | observations |
| Cambodian Premier League | Cambodia | 7 | 1,150 | 6 | 68 | observations |
| Canadian Premier League | Canada | 7 | 985 | 7 | 68 | observations |
| Singapore Premier League | Singapore | 7 | 946 | 7 | 68 | observations |
| Kosovo Superliga | Kosovo | 7 | 936 | 5 | 68 | observations |
| Ecuador Liga Pro Serie B | Ecuador | 7 | 660 | 3 | 68 | observations, seasons |
| Lithuanian 1 Lyga | Lithuania | 7 | 631 | 3 | 68 | observations, seasons |
| Faroe Islands Meistaradeildin | Faroe Islands | 7 | 522 | 3 | 68 | observations, seasons |
| Western Australia NPL | Australia | 7 | 400 | 2 | 68 | observations, seasons |
| Regionalliga | Germany | 8 | 16,005 | 10 | 6 | metrics |
| Campeonato de Portugal | Portugal | 8 | 11,141 | 9 | 6 | metrics |
| English National League North South | England | 8 | 5,977 | 6 | 6 | metrics |
| Tweede Divisie | Netherlands | 8 | 2,357 | 8 | 6 | metrics |
| English Non-League Premier Division - Step 7 | England | 8 | 2,252 | 2 | 68 | seasons |
| China League Two | China PR | 8 | 1,863 | 4 | 68 | seasons |
| Slovenian 2. SNL | Slovenia | 8 | 1,612 | 6 | 6 | metrics |
| New South Wales NPL | Australia | 8 | 1,411 | 6 | 68 | observations |
| Montenegro Second League | Montenegro | 8 | 1,407 | 7 | 68 | observations |
| Iceland 1. Deild | Iceland | 8 | 1,405 | 7 | 68 | observations |
| Malta Challenge League | Malta | 8 | 1,404 | 5 | 68 | observations |
| Erovnuli Liga 2 | Georgia | 8 | 1,402 | 8 | 6 | metrics, observations |
| Scottish League One | Scotland | 8 | 1,352 | 7 | 68 | observations |
| Scottish League Two | Scotland | 8 | 1,334 | 7 | 68 | observations |
| Queensland NPL | Australia | 8 | 1,255 | 6 | 68 | observations |
| Victoria NPL | Australia | 8 | 1,255 | 6 | 68 | observations |
| Danish 3. Division | Denmark | 8 | 1,213 | 5 | 68 | observations |
| Irish First Division | Ireland | 8 | 1,170 | 6 | 68 | observations |
| Kazakh 1. Division | Kazakhstan | 8 | 1,125 | 4 | 68 | observations, seasons |
| Welsh Premier League | Wales | 8 | 1,119 | 5 | 6 | metrics, observations |
| Belarusian 1. Division | Belarus | 8 | 1,030 | 4 | 68 | observations, seasons |
| Ykkösliiga | Finland | 8 | 985 | 5 | 68 | observations |
| Hong Kong Premier League | Hong Kong | 8 | 980 | 7 | 67 | observations |
| Serie D - Girone H | Italy | 8 | 759 | 2 | 68 | observations, seasons |
| Serie D - Girone G | Italy | 8 | 747 | 2 | 68 | observations, seasons |
| Serie D - Girone A | Italy | 8 | 742 | 2 | 68 | observations, seasons |
| Andorra Primera Divisió | Andorra | 8 | 738 | 4 | 68 | observations, seasons |
| Serie D - Girone B | Italy | 8 | 725 | 2 | 68 | observations, seasons |
| Serie D - Girone D | Italy | 8 | 718 | 2 | 68 | observations, seasons |
| Serie D - Girone F | Italy | 8 | 714 | 2 | 68 | observations, seasons |
| Serie D - Girone E | Italy | 8 | 712 | 2 | 69 | observations, seasons |
| Serie D - Girone C | Italy | 8 | 694 | 2 | 69 | observations, seasons |
| Capital Territory NPL | Australia | 8 | 663 | 5 | 68 | observations |
| Estonian Esiliiga A | Estonia | 8 | 646 | 3 | 68 | observations, seasons |
| Queensland Premier League | Australia | 8 | 627 | 3 | 68 | observations, seasons |
| Regionalliga Nord | Germany | 8 | 377 | 1 | 68 | observations, seasons |
| Regionalliga Südwest | Germany | 8 | 371 | 1 | 68 | observations, seasons |
| Regionalliga West | Germany | 8 | 367 | 1 | 68 | observations, seasons |
| Regionalliga Bayern | Germany | 8 | 363 | 1 | 68 | observations, seasons |
| Hong Kong 1st Division | Hong Kong | 8 | 123 | 1 | 67 | observations, seasons |

### B.3 Youth competitions

All 52 competitions in `tiers/youth_tiers.csv` are excluded in full — U15 to U23 national leagues, the
Primavera and Bundesliga youth systems, the Portuguese Júniores and Liga Revelação, the Argentine and
Belarusian reserve leagues, and 22 NCAA Division 1 conferences.


---

## Appendix C — approved raw metric sets

231 positional assignments · 81 distinct metrics. Column names are exact Combined Data header strings,
except `clean_sheet_rate` (derived: `Clean sheets / Matches played`). Families, denominators, per-league
availability and data-quality measurements: `reference/metric_sets.md`.

Six assignments were promoted from aggregation-only to regular input metrics on 2026-12-18 (§4.2.1):
`Short / medium passes per 90` and `Vertical passes per 90` in GK, `Duels per 90` in DEF/MID/FWD, and
`Penalties taken` in FWD. **Every percentage denominator is therefore a member of its own set**; the only
columns still read that are not metrics are `Clean sheets` and `Matches played`.

### C.1 GK — 21 metrics

1. `Save rate, %`
2. `Prevented goals per 90`
3. `Conceded goals per 90`
4. `xG against per 90`
5. `clean_sheet_rate`
6. `Shots against per 90`
7. `Exits per 90`
8. `Back passes received as GK per 90`
9. `Aerial duels per 90`
10. `Aerial duels won, %`
11. `Passes per 90`
12. `Accurate passes, %`
13. `Short / medium passes per 90`
14. `Accurate short / medium passes, %`
15. `Long passes per 90`
16. `Accurate long passes, %`
17. `Forward passes per 90`
18. `Vertical passes per 90`
19. `Accurate vertical passes, %`
20. `Average long pass length, m`
21. `Successful defensive actions per 90`

**Further columns read, not metrics:** `Clean sheets`, `Matches played` (inputs to `clean_sheet_rate`).

### C.2 Common outfield base — 66 metrics

Included in full in DEF, MID and FWD.

1. `Goals per 90`
2. `Non-penalty goals per 90`
3. `Head goals per 90`
4. `xG per 90`
5. `Shots per 90`
6. `Shots on target, %`
7. `Goal conversion, %`
8. `Touches in box per 90`
9. `xA per 90`
10. `Assists per 90`
11. `Key passes per 90`
12. `Shot assists per 90`
13. `Second assists per 90`
14. `Third assists per 90`
15. `Smart passes per 90`
16. `Accurate smart passes, %`
17. `Through passes per 90`
18. `Accurate through passes, %`
19. `Deep completions per 90`
20. `Passes to penalty area per 90`
21. `Accurate passes to penalty area, %`
22. `Crosses per 90`
23. `Accurate crosses, %`
24. `Crosses from left flank per 90`
25. `Accurate crosses from left flank, %`
26. `Crosses from right flank per 90`
27. `Accurate crosses from right flank, %`
28. `Crosses to goalie box per 90`
29. `Deep completed crosses per 90`
30. `Passes per 90`
31. `Accurate passes, %`
32. `Short / medium passes per 90`
33. `Accurate short / medium passes, %`
34. `Long passes per 90`
35. `Accurate long passes, %`
36. `Forward passes per 90`
37. `Accurate forward passes, %`
38. `Back passes per 90`
39. `Accurate back passes, %`
40. `Vertical passes per 90`
41. `Accurate vertical passes, %`
42. `Average pass length, m`
43. `Average long pass length, m`
44. `Received passes per 90`
45. `Received long passes per 90`
46. `Progressive passes per 90`
47. `Accurate progressive passes, %`
48. `Passes to final third per 90`
49. `Accurate passes to final third, %`
50. `Progressive runs per 90`
51. `Accelerations per 90`
52. `Dribbles per 90`
53. `Successful dribbles, %`
54. `PAdj Interceptions`
55. `PAdj Sliding tackles`
56. `Duels per 90`
57. `Duels won, %`
58. `Defensive duels per 90`
59. `Defensive duels won, %`
60. `Offensive duels per 90`
61. `Offensive duels won, %`
62. `Aerial duels per 90`
63. `Aerial duels won, %`
64. `Fouls per 90`
65. `Fouls suffered per 90`
66. `Successful attacking actions per 90`

### C.3 DEF — 71 metrics

The complete 66-metric outfield base (C.2), plus:

67. `Interceptions per 90`
68. `Sliding tackles per 90`
69. `Shots blocked per 90`
70. `Successful defensive actions per 90`
71. `Yellow cards per 90`

No further column is read for aggregation: `Duels per 90`, the denominator for `Duels won, %`, is item 56
of the base.

### C.4 MID — 71 metrics

The complete 66-metric outfield base (C.2), plus the same five metrics as DEF (C.3, items 67–71).

### C.5 FWD — 68 metrics

The complete 66-metric outfield base (C.2), plus:

67. `Penalty conversion, %`
68. `Penalties taken`

`Penalties taken` is the denominator for `Penalty conversion, %` and is now also an input in its own right.
