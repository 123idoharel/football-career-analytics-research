> ## POPULATION / TARGET DEFINITION: FROZEN — `Q1`
>
> **This is the authoritative `Y`-side definition for the study.** Every section may be cited
> as final.
>
> The Elite architecture is definition **`Q1`** (§7), independently verified by
> `research/career_population_scope_audit/scripts/VERIFY_Q1.py` — all checks pass, 0
> discrepancies, 18/18 regression cases, Superstar set identical to the frozen baseline, and
> `Q1` label-for-label identical to `P1`. The canonical player-level artifact is
> `research/career_population_scope_audit/data/verify_q1_player_level.csv` (2,101 rows).
>
> **Verified final population:**
> **2,101 eligible — Superstar 74 (3.52%), Elite 374 (17.80%), Regular 1,653 (78.68%),
> Superstar + Elite 448 (21.32%).**
>
> | | |
> |---|---|
> | Status | **FROZEN.** `Q1` supersedes `M1` and every intermediate candidate (`E5`/`E5a`-only, `H8`, `L`, `L+`, `P0`, `P1`), which appear here only where explicitly labelled as superseded (§7.5). |
> | Role | The authoritative source for the target label, eligibility, the Competition Universe, the Research-Season clock and every population fact. |
> | Provenance | Content copy taken 2026-10-05 from `research/career_population_scope_audit/FINAL_POPULATION_DEFINITION.md`, which remains the working document where this methodology is revised. Neither file has been edited by the pre-model work. |
> | Companion | `PRE_MODEL_RESEARCH_DESIGN.md` — the complete standalone research methodology and the authoritative source for the **`X`** / input side. It **integrates** the substantive methodology of this document so that it reads on its own; this file remains the definitive statement of the `Y` side. Where the two appear to differ on a population fact, **this document wins**. |
> | Interface to the input side | Exactly two things: the `final_class` column joined at build time, and the coarse position convention. **No input feature reads a class label.** |
>
> ---

# Final Population Definition — Methodological Record

> **FROZEN - definition `Q1`.** `Q1` is the single frozen population definition. The
> canonical player-level artifact is **`data/verify_q1_player_level.csv`** (2,101 rows, one
> per eligible player, with full concept provenance), produced and independently verified by
> **`scripts/VERIFY_Q1.py`** - all checks pass, 0 discrepancies, 18/18 regression cases.
> No predictive model has been trained.

**Status: frozen methodological record.** The qualifying-season threshold, the Competition
Universe, Research-Season indexing, the input and target windows and the **Superstar**
definition are fixed decisions and are unchanged. The **Elite** definition in §7 is
definition **`Q1`** and is the single active population definition in this document; it
supersedes `M1` and every intermediate candidate, which appear here only where explicitly
labelled as superseded.

The Superstar set is byte-identical to the previously frozen baseline (74 / 3.52%, symmetric
difference 0 against `data/final_population_labels.csv`). Elite and Regular figures are
recomputed from the frozen source artifacts by `scripts/VERIFY_Q1.py`, which also reproduces
every earlier stage (`M1` 373, simplification baseline 372, `P0` 375, `P1` 374) and confirms
`Q1` is label-for-label identical to `P1`.

Study period: **2015/16 – 2025/26**. Corpus: Combined Data, 2,044 league-season files,
533,198 qualifying senior season-rows, 150,238 players, 217 senior leagues.

---

## 1. Population Definition

| Component | Decision |
|---|---|
| Qualifying season | **≥ 450 league minutes** in a senior first-team competition |
| Senior-team rule | reserve, B, academy and youth football excluded (regex on club **and** league name, with a verified whitelist — see §3) |
| Competition Universe | **Top Five + Eredivisie + Primeira Liga + Championship** (8 competitions) |
| Research Season 1 | the player's **first qualifying season inside the Competition Universe** |
| Eligibility | **≥ 6 qualifying Research Seasons** inside the Competition Universe |
| Input horizons | Research Season 1 · 1–2 · 1–3 · 1–5 |
| Target window | **Research Seasons 6–10**, or 6 → last available if fewer than ten |
| Target domestic universe | **Top Five only** |
| Class priority | Superstar → Elite → Regular |

---

## 2. Research Competition Environment

The eight competitions that define research time and all input features:

**Top Five** — Premier League (England), La Liga (Spain), Serie A (Italy),
Bundesliga (Germany), Ligue 1 (France)

**Development / pathway competitions** — Eredivisie (Netherlands),
Primeira Liga (Portugal), Championship (England)

---

## 3. Qualifying Season and Career Indexing

This is the single most important structural choice, and it is deliberately **not** an
all-senior career clock.

```
ResearchSeason1       = first qualifying season inside the Competition Universe
ResearchSeason2,3,... = the player's subsequent qualifying seasons inside that universe
```

Seasons played outside the eight competitions are ignored for research-season numbering,
for the ≥6-season eligibility test, for feature construction and for target-window
numbering. A worked example:

| Real career | Under the final universe |
|---|---|
| Argentina (season 1) | ignored — outside the study environment |
| Championship | **Research Season 1** |
| Premier League | **Research Season 2** |
| Premier League | Research Season 3 |
| Premier League | Research Season 4 |
| … | … |

**This is conceptually analogous to defining an NBA career from entry into the NBA
environment rather than from every professional competition a player appeared in
beforehand.** The study measures development *inside a defined competitive environment*,
so the clock starts when the player enters that environment.

A direct consequence worth stating plainly: because research seasons are contiguous inside
the universe by construction, **no input vector contains a gap**.

### Senior-team exclusion rule (as corrected)

```
non-senior league : (U1[5-9]|U2[0-3]|Youth|Junior|Primavera|Reserve|Development|Academy|Revela)
reserve club      : (\sII$|\sB$|Atl[eè]tic$|Castilla$|\sU2[0-3]\b|\sRes\.?$|Futuro$)
whitelist         : Willem II, Vejgaard B, Holbæk B&I, Slagelse B&I, Juan Pablo II College
```

77,836 player-seasons were excluded across 1,197 (league, club) pairs — overwhelmingly real
youth competitions (U19 Bundesliga, U17 Bundesliga, Primavera 1, Regionalliga II-teams,
Danish U17/U19, Liga Revelação). **The Willem II false positive is resolved and must stay
resolved**: the pattern `\sII$` matched Willem II, a genuine senior Eredivisie club, which
had silently removed 8 players (including Kostas Tsimikas and Vangelis Pavlidis) from the
eligible population. It was found by a programmatic test — a true reserve team's parent club
name also appears in the corpus (`PSV II` → `PSV`), so any match whose stripped name is
absent is a false-positive candidate. Willem II was the only such case reaching one of the
eight competitions.

---

## 4. Early-Career Feature Windows

Input windows are Research Seasons **1**, **1–2**, **1–3** and **1–5**, all drawn from the
eight-competition universe only.

---

## 5. Target Window

Research Seasons **6–10**, or Research Season 6 → last available season when fewer than ten
exist. **Five target seasons are not required.** Short target windows are retained and the
resulting right-censoring is documented as a limitation (§15) rather than removed by
discarding young players.

---

## 6. Superstar Definition

A player is **Superstar** if, inside the target window, he satisfies
**≥ 1 Primary** criterion **OR ≥ 2 counted Secondary** criteria.

### Primary — any one is sufficient

| Criterion | Definition |
|---|---|
| `BDOR_OR_YASHIN_WIN` | Ballon d'Or winner; goalkeeper: Yashin Trophy winner |
| `FIFPRO_XI` | FIFPRO World 11 selection |
| `T5_TOTS_2X` | Top-Five league Team of the Season in ≥ 2 target seasons |
| `UCL_TOTS_2X` | Champions League Team of the Season in ≥ 2 target seasons |
| `POTS_T5_OR_UCL` | Top-Five league Player of the Season, or UCL Player of the Season |
| `UCL_SCORE_LEADER_2X` | MID/FWD: UCL top scorer in ≥ 2 target seasons |
| `GOLDEN_SHOE` | MID/FWD: European Golden Shoe winner |

### Secondary — any two counted are sufficient

| Criterion | Definition |
|---|---|
| `TOTS_ANY` | ≥ 1 Top-Five or UCL Team of the Season |
| `MAJOR_AWARD_RANK` | Ballon d'Or Top 5; GK: **Yashin Trophy Top 3** |
| `MV_STANDING` | market value Top 10 worldwide **or** Top 3 worldwide within position |
| `GA_HIGH_PRODUCTION` | MID/FWD: G+A ≥ 30 in one Top-Five target season **or** G+A ≥ 25 in ≥ 2 |
| `T5_SCORE_LEADER_2X` | MID/FWD: Top-Five league scoring leader in ≥ 2 target seasons |
| `T5_ASSIST_LEADER_2X` | MID/FWD: Top-Five league assist leader in ≥ 2 target seasons |
| `CS_TOP2_TWICE` | GK/DEF: club top 2 in its Top-Five league for clean sheets, player ≥ 80% of available league minutes, in ≥ 2 target seasons |

### Nested-evidence suppression — the only three

| Suppression | Why it is containment |
|---|---|
| `T5_TOTS_2X` or `UCL_TOTS_2X` ⟹ `TOTS_ANY` not counted | "two selections" contains "one selection" |
| Ballon d'Or **winner** ⟹ Ballon d'Or **Top 5** not counted | the winner is a member of the Top 5 |
| Yashin **winner** ⟹ Yashin **Top 3** not counted | the winner is a member of the Top 3 |

**Not suppressed:** TOTS + Ballon d'Or ranking, TOTS + Yashin ranking. Different
electorates, different candidate pools, different questions — independent evidence.

---

## 7. Elite Definition

> **FROZEN - definition `Q1`.** This is the single active Elite definition. It supersedes
> `M1` and every intermediate candidate (`E5`/`E5a`-only, `H8`, `L`, `L+`, `P0`, `P1`), which
> appear in this record only where explicitly labelled as superseded. Verified independently
> by **`scripts/VERIFY_Q1.py`** - all checks pass, 0 discrepancies, 18/18 regression cases.

A player who is eligible and **not** Superstar is **Elite** if he satisfies **at least one**
of three concepts:

```
Elite = NOT Superstar AND ( DIRECT ACHIEVEMENT
                          OR ESTABLISHED_HIGH_LEVEL_PLAYER
                          OR REPEATED_POSITIONAL_PERFORMANCE_WITH_SUPPORT )
```

Class priority remains strict: **Superstar -> Elite among non-Superstars -> Regular.**

> *A non-Superstar is Elite if he either demonstrates direct high-level achievement or
> recognition, or shows sustained high impact through a combination of playing importance and
> independent evidence of quality.*

### 7.1 `DIRECT ACHIEVEMENT` - any one of seven criteria

Each is a single achievement carrying **no participation condition**, and each is individually
load-bearing. They are presented flat, with no internal grouping. Each OR expression below is
**one** criterion.

| # | Criterion | Definition |
|---|---|---|
| 1 | `TOTS_ANY` | >= 1 Top-Five or UCL Team of the Season |
| 2 | `BDOR_YASHIN_LIST` | Ballon d'Or list; GK: Yashin Trophy list |
| 3 | `GA_ELITE` | MID/FWD: G+A >= 15 in >= 2 Top-Five target seasons **OR** mean Top-Five target-season G+A >= 15 |
| 4 | `SCORE_TOP5_ANY` | MID/FWD: top-5 scorer in a Top-Five league **or** top-5 UCL scorer |
| 5 | `ASSIST_TOP_ANY` | MID/FWD: top-5 assists in a Top-Five league **or** top-2 UCL assists |
| 6 | `MV_ELITE` | best target-season positional world market-value rank <= **28** **OR** mean target-season positional market-value percentile <= **0.60%** |
| 7 | `CS_ELITE` | GK/DEF: club top 2 in Top-Five clean sheets, player >= 80% of minutes, >= 2 target seasons |

#### The market criterion

```
MV_ELITE fires  <=>  min( positional rank over target seasons ) <= 28
                OR   mean( 100 x positional rank / positional population ) <= 0.60%
```

Both branches use the **best positional world market-value rank**: the peak branch as an
absolute rank, the sustained branch as a percentile of that season's positional population.
A fixed rank is the right form for the peak branch - rank 28 is the top 0.84% of goalkeepers
but the top 0.17% of defenders, so converting it to a percentile would make goalkeepers far
harder - and a percentile is the right form for the sustained branch, which is a relative
standard by intent.

> **Superseded.** The earlier sustained branch
> `mean(positional rank) <= mean( max(20, round(0.006 x N(s,p))) )` is **no longer active**.
> It required a floor of 20, a population-scaling parameter and a mean-of-changing-thresholds
> comparison, and its absolute strictness drifted by a factor of 2.6 across the study period
> (the defender threshold ran 37 in 2015/16 to 97 in 2025/26). The percentile form states the
> same relative standard directly and differs for exactly one player.

### 7.2 `ESTABLISHED_HIGH_LEVEL_PLAYER` - either branch

> *Strong market standing with meaningful participation - or sustained importance at successful
> clubs, backed by either market standing or starter-level minutes.*

Team success is measured from the **validated real final domestic league standings**
(`data/top5_actual_league_standings_2015_2026.csv`, 1,072 club-seasons reconstructed from
match results and checked against published tables, with 100% club-name reconciliation).
**It is not measured from squad market value.** The earlier market-value `CLUB_LEVEL`
variable is superseded and is not used by any criterion.

A successful club means an **actual final league finish in the Top 30%** of its league:

```
finish_fraction = final_position / league_size  <=  0.30
    -> position <= 6 of 20
    -> position <= 5 of 18
```

**Branch A - strong market standing**

```
>= 2 Top-Five target seasons
AND mean Top-Five target minutes share >= 40%
AND best positional world market-value rank <= 70
```

**Branch B - established at a successful club**

```
>= 2 Top-Five target seasons in which
      the club finished in the actual Top 30% of its league
  AND the player played >= 50% of available league minutes

AND either
      best positional world market-value rank <= 100
  OR  >= 70% of available league minutes in at least two of those successful-club seasons
```

Either branch alone is sufficient; the two form a single concept, not a priority order.

### 7.3 `REPEATED_POSITIONAL_PERFORMANCE_WITH_SUPPORT`

Requires **all** of:

```
>= 2 Top-Five target seasons
AND the relevant position-level performance concept satisfied in >= 2 Top-Five target seasons
AND mean Top-Five target minutes share >= 60%
AND at least one support condition:
      a Top-Five target season with G+A >= 12
  OR  >= 2 Top-Five target seasons at an actual Top-30% club with >= 50% of available minutes
  OR  mean Top-Five target minutes share >= 80%
```

**The repeat requirement applies to the position-level concept, not to the exact same
underlying metric form repeating twice.** All three support conditions are load-bearing, and
the per-season >= 50% clause in the second is not redundant: removing it admits players who
average 60% overall while barely featuring in the successful-club seasons themselves.

### 7.4 Position-level performance concepts

There are **four concepts, one per position**, built from **nine underlying metric forms**.
Each form is a **conjunction of named original Combined Data columns**, percentile-normalised
**within `league x season x position`** at the **75th percentile**. No composite score, no
weighting, and no Premier-League-only construction is used anywhere.

**A concept is satisfied in a target season if any one underlying form for that position is
satisfied in that season.** The performance route then requires the concept in **>= 2** target
seasons.

Two ratios are derived and declared: `clean_sheet_rate = Clean sheets / Matches played`
(goalkeepers) and the club's **team clean sheets per match**, percentile-ranked inside the
league-season. The goalkeeper outcome columns (`Clean sheets`, `Save rate, %`,
`Prevented goals`, `Conceded goals`, `xG against`) are populated for **100% of goalkeeper
seasons and 0% of all other positions**, which is why defender clean-sheet evidence must be
the club's and not the individual's.

| Concept | Form | Combined Data columns |
|---|---|---|
| **GK - GOALKEEPING** | GK-1 | `Prevented goals per 90` **AND** `clean_sheet_rate` |
| **DEF - DEFENDER IMPACT** | DEF-A | team clean sheets per match **AND** (`Defensive duels won, %` **OR** `PAdj Interceptions` **OR** `Aerial duels won, %` **OR** `Shots blocked per 90`) |
| | DEF-B | `Assists per 90` **AND** (`Key passes per 90` **OR** `xA per 90`) |
| | DEF-D | `Aerial duels won, %` **AND** `Aerial duels per 90` |
| **MID - MIDFIELD PLAY** | MID-A | `Assists per 90` **AND** (`Key passes per 90` **OR** `xA per 90`) |
| | MID-B | `Progressive passes per 90` **AND** `Accurate passes, %` |
| | MID-C | `Defensive duels won, %` **AND** `PAdj Interceptions` |
| **FWD - ATTACKING OUTPUT** | FWD-A | `Goals per 90` **AND** (`Shots per 90` **OR** `xG per 90`) |
| | FWD-B | `Assists per 90` **AND** (`Key passes per 90` **OR** `xA per 90`) |

The goalkeeper concept is a **conjunction** of shot-stopping and clean-sheet evidence, so
clean sheets alone can never qualify a goalkeeper. A high-participation defender never needs
goals or assists to demonstrate impact: DEF-A and DEF-D are purely defensive, and DEF-A
carries the team clean-sheet context.

**Multi-league target seasons.** A player can appear in two Top-Five leagues in one target
season after a mid-season transfer abroad. The percentiles are then taken from **the league in
which he played the most minutes that season**, with the league name as a stable tie-break.
This affects **41 of 2,101** players and **no class label**; the rule is fixed so the frozen
artifact is bit-for-bit reproducible.

### 7.5 Superseded Elite structures - none of these is active

| Superseded structure | Replaced by |
|---|---|
| `MULTI_EVIDENCE` (the 2-of-4 evidence counter) | §7.3 - only the performance-bearing pairs were load-bearing; every pair containing the market signal contributed zero labels |
| `HIGH_MINUTE_STARTER` | §7.3 support condition `mean >= 80%` |
| `RECOGNISED_HIGH_IMPACT` | §7.2 branch A |
| `SUCCESSFUL_TEAM_PLAYER` tiers A / B / C | §7.2 branch B and §7.3 |
| Tier 1 / Tier 2 wrappers | the three flat concepts of §7 |
| the four-route `P1` presentation | §7.2 and §7.3 |
| nine separate same-form performance repeat rules | §7.4 - the repeat applies at concept level |
| the near-full market branch `mean >= 80% AND market rank <= 80` | removed; it was worth one player |
| `MV_ELITE` scaled-mean branch `max(20, 0.006 x N(s,p))` | §7.1 percentile branch |
| market-value `CLUB_LEVEL` club strength | actual final league standings (§7.2) |

## 8. Regular Definition

```
Regular = Eligible ∧ ¬Superstar ∧ ¬Elite
```

Class priority is strict: **Superstar → Elite → Regular**.

---

## 9. Population Statistics

### Overall

| | N | % |
|---|---|---|
| **Eligible** | **2,101** | 100 |
| Superstar | **74** | **3.52** |
| Elite | **374** | **17.80** |
| Regular | **1,653** | **78.68** |
| High-level (S+E) | **448** | **21.32** |

Class ratio **1 : 5.1 : 22.3** (Superstar : Elite : Regular).

Of the 374 Elites, **237 satisfy at least one `DIRECT ACHIEVEMENT` criterion**, **253 satisfy
`ESTABLISHED_HIGH_LEVEL_PLAYER`** and **148 satisfy
`REPEATED_POSITIONAL_PERFORMANCE_WITH_SUPPORT`**. The three concepts overlap, and their union
is exactly the 374-player Elite set (verified). **153 Elites qualify on exactly one route.**

### By position

| Position | Eligible | Superstar | % of position | Elite | % of position | Regular | % of position | S+E % |
|---|---|---|---|---|---|---|---|---|
| GK | 135 | 10 | **7.41** | **37** | **27.41** | 88 | 65.19 | 34.81 |
| DEF | 823 | 21 | **2.55** | **114** | **13.85** | 688 | 83.60 | 16.40 |
| MID | 664 | 24 | **3.61** | **125** | **18.83** | 515 | 77.56 | 22.44 |
| FWD | 479 | 19 | **3.97** | **98** | **20.46** | 362 | 75.57 | 24.43 |

Positional spread: Superstar **4.86pp**, Elite **13.56pp**. The defender Elite rate is the
single largest change from the seven-criteria-only form, rising from **6.32%** to **13.61%**:
the defensive natural pathways and the real-standings team route give defenders evidence
routes that the scoring, assist and G+A criteria never could. Forwards remain the best-served
position and goalkeepers now have the highest Elite rate, which reflects the goalkeeper-specific
shot-stopping and clean-sheet pathways.

### By target-window length

| t | Players | Superstar | % | Elite | % | Regular | % |
|---|---|---|---|---|---|---|---|
| 1 | 585 | 2 | 0.34 | **31** | **5.30** | 552 | 94.36 |
| 2 | 485 | 3 | 0.62 | **55** | **11.34** | 427 | 88.04 |
| 3 | 360 | 14 | 3.89 | **63** | **17.50** | 283 | 78.61 |
| 4 | 293 | 10 | 3.41 | **80** | **27.30** | 203 | 69.28 |
| 5 | 378 | 45 | **11.90** | **145** | **38.36** | 188 | 49.74 |

Target-window spread: Superstar **11.56pp** (t5:t1 ratio **35.0**), Elite **33.06pp**
(**t5:t1 ratio 7.24**). The progression is monotonically non-decreasing in t (verified).

The Elite censoring gradient is **steeper** under `Q1` than under the seven direct criteria
alone. This is reported, not corrected. It is the direct and expected consequence of the two
sustained concepts, both of which require at least two Top-Five target seasons: a player
observed for one target season cannot accumulate two seasons of anything.

**This is the largest single limitation of the design and it is structural, not a defect of
any one criterion.** Superstar evidence accumulates: a player observed for one target season
has one chance to be selected to a Team of the Season or placed in a Ballon d'Or top five.
Players with t = 1–2 are overwhelmingly young players still inside their target window at
the end of the data. The population contains **585 players with a one-season target window**,
and 94.9% of them are Regular. Any model trained on this population must treat target-window
length as an explicit confounder.

---

## 10. Empirical Calibration

### Superstar

74 Superstars. **59 reach it through ≥ 1 Primary; 15 are secondary-only.**

| Criterion | Superstars satisfying | load-bearing (sole route) |
|---|---|---|
| `T5_TOTS_2X` | **43 (58.1%)** | **17** |
| `FIFPRO_XI` | 27 (36.5%) | 3 |
| `POTS_T5_OR_UCL` | 17 (23.0%) | 0 |
| `UCL_TOTS_2X` | 8 (10.8%) | 0 |
| `BDOR_OR_YASHIN_WIN` | 7 (9.5%) | 1 |
| `GOLDEN_SHOE` | 3 (4.1%) | 0 |
| `UCL_SCORE_LEADER_2X` | 1 (1.4%) | 0 |
| `TOTS_ANY` (Sec.) | **28 (37.8%)** | **14** |
| `MV_STANDING` (Sec.) | 26 (35.1%) | 6 |
| `MAJOR_AWARD_RANK` (Sec.) | 14 (18.9%) | 3 |
| `GA_HIGH_PRODUCTION` (Sec.) | 13 (17.6%) | 3 |
| `CS_TOP2_TWICE` (Sec.) | 10 (13.5%) | 1 |
| `T5_SCORE_LEADER_2X` (Sec.) | 5 (6.8%) | 0 |
| `T5_ASSIST_LEADER_2X` (Sec.) | 2 (2.7%) | 1 |

`T5_TOTS_2X` is the most load-bearing Primary (sole route for 17 Superstars) and `TOTS_ANY`
is a leg in 14 of the 15 secondary-only Superstars. Both were tested for demotion/removal and
both are structurally indispensable (§13).

### Elite

374 Elites. The three `Q1` concepts and the seven `DIRECT ACHIEVEMENT` criteria are listed in
one table because they are alternatives in the same disjunction
(`data/verify_q1_route_usage.csv`, `data/verify_q1_player_level.csv`).

**Convention:** every route is evaluated for every Elite, so a player already Elite on
`MV_ELITE` still shows the concepts he also satisfies. Counts therefore sum to more than 374.
"Sole route" means the player satisfies that route and no other.

| Route | Type | Elites satisfying | % of Elite | sole route |
|---|---|---|---|---|
| `ESTABLISHED_HIGH_LEVEL_PLAYER` | concept | **253** | 67.6 | **71** |
| `REPEATED_POSITIONAL_PERFORMANCE_WITH_SUPPORT` | concept | **148** | 39.6 | **31** |
| `MV_ELITE` | direct criterion | **138** | 36.9 | **30** |
| `GA_ELITE` | direct criterion | 61 | 16.3 | 3 |
| `TOTS_ANY` | direct criterion | 61 | 16.3 | 9 |
| `SCORE_TOP5_ANY` | direct criterion | 45 | 12.0 | 2 |
| `ASSIST_TOP_ANY` | direct criterion | 39 | 10.4 | 4 |
| `BDOR_YASHIN_LIST` | direct criterion | 25 | 6.7 | 2 |
| `CS_ELITE` | direct criterion | 8 | 2.1 | 1 |

At concept level: **`DIRECT ACHIEVEMENT` 237 players (70 sole) · `ESTABLISHED_HIGH_LEVEL_PLAYER`
253 (71 sole) · `REPEATED_POSITIONAL_PERFORMANCE_WITH_SUPPORT` 148 (31 sole)**. Their union is
exactly the 374-player Elite set, every Elite is in the union, and no Regular or Superstar is
(all verified in `scripts/VERIFY_Q1.py`).

**`ESTABLISHED_HIGH_LEVEL_PLAYER` branch usage** (`data/verify_q1_route_usage.csv`):
branch A (strong market standing) **189** players, **33** of whom satisfy nothing else;
branch B (established at a successful club) **160** players, **23** of whom satisfy nothing
else; the two branches overlap on **96** players. Both branches are load-bearing.

**Concept overlaps** (`data/verify_q1_overlaps.csv`): DIRECT ∩ ESTABLISHED **147** ·
DIRECT ∩ PERFORMANCE **82** · ESTABLISHED ∩ PERFORMANCE **97** · all three **62**.

**The nine-to-four repeat collapse** (§7.4) is verified rather than assumed: **36** players
satisfy their position concept in two seasons only by way of two *different* underlying forms
— they would fail a same-form rule — and **none of them** qualifies as Elite solely through
that, so moving the repeat requirement to concept level changes no label.

### Why these thresholds — the substantive findings

| Finding | Consequence for the definition |
|---|---|
| A three-season participation gate was too restrictive; two seasons was preferable on every axis (more admissions at a lower error rate) | every sustained concept requires **≥ 2** Top-Five target seasons, never three |
| 75th-percentile performance evidence was preferable to the earlier 80th-percentile setup | all nine metric forms use the **75th** percentile (§7.4) |
| The earlier performance pathways were engineering-driven; natural football statistics replaced them | §7.4, each form a conjunction of named original columns |
| Squad-market-value club strength was replaced by **actual final league standing** | §7.2; the real-standings file is the only club-success source |
| Performance evidence alone is far too broad — at the 75th percentile in two seasons it covers 21.6% of the whole population, a fifth of them demonstrably peripheral players | §7.3 never lets performance qualify alone: it always appears with participation **and** a support condition. Removing the support condition entirely would give 410 Elites (19.51%) and a 17.01% defender rate |
| Market standing safely compensates for low participation; performance does not (17–25% questionable admissions in every performance × participation cell against 0% for market) | §7.2 branch A is market-gated, not performance-gated |
| Successful-team participation is a genuinely distinct career type | §7.2 branch B — 160 players, **23** of whom satisfy nothing else |
| High-minute players at weaker clubs are legitimate when a second signal exists; minutes alone are not | §7.3 admits near-full participation only as a **support** condition alongside repeated positional performance |
| Recognised players below starter minutes had no route at all, since rank ≤ 28 is already a direct criterion | §7.2 branch A covers the 29–70 band at ≥ 40% minutes |
| The market ceiling of branch A was set at 70 after auditing the 51–80 band player by player: 61–70 is nine of nine significant, 71–80 is four of six | ceiling **≤ 70**; **≤ 80 was tested and not adopted** |
| Three market branches collapse to two: the near-full branch `mean ≥ 80% AND market ≤ 80` was worth one player, and branch B needs no separate mean clause | §7.2 has exactly two branches |
| The nine named pathways collapse to four position concepts at zero classification cost, but the nine metric forms themselves are irreducible — every removal costs 1–7 labels and every composite replacement is looser | §7.4 — four concepts, nine forms, repeat at concept level |
| The remaining Regular population contains no repeated, generalisable High-Impact career type | the definition is closed; see §14 |

---

## 11. Competition-Universe Selection

### Sequential construction

| Step | Universe | #lg | Eligible | Ref S | S % | Ref E | E % | Pop S | Pop E | Marg. S | Marg. E | Marg. Regular | h3 Top-Five share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **U0** | Top Five only | 5 | 1,324 | 73 | 90.1 | 222 | 75.5 | 66 | 188 | — | — | — | 100.0% |
| **U1** | + Eredivisie | 6 | 1,518 | 73 | 90.1 | 232 | 78.9 | 68 | 201 | 0 | **+10** | +179 | 87.8% |
| **U2** | + Primeira Liga (= O7) | 7 | 1,685 | 75 | 92.6 | 241 | 82.0 | 71 | 211 | **+2** | +9 | +154 | 80.1% |
| **U3** | **+ Championship (FINAL)** | **8** | **2,101** | **77** | **95.1** | **248** | **84.4** | **74** | **222** | **+2** | **+7** | **+402** | **66.8%** |

Benchmark: **81 reference Superstars / 294 reference Elites**, computed on the all-senior
career chronology and used **only** as an external coverage yardstick, never to build a
candidate universe.

> **Note on the `Pop E` column.** The universe-selection analysis in this section was computed
> under the seven-criteria Elite form that was current when the Competition Universe was
> chosen, which is why `Pop E` reads 222 at U3 rather than the 374 of `Q1` (§7, §9). The
> marginal-contribution argument is unaffected: it compares *the same* Elite definition across
> candidate universes, and the later Elite revision changes every row in the same direction.
> **The Competition Universe decision is not reopened and is not affected by `Q1`.** These
> counts are retained as the historical record of how the universe was selected.

### Rejected additions

| Alt | Universe | Ref S | S % | Ref E | E % | Eligible | Marg. Regular vs U3 | Verdict |
|---|---|---|---|---|---|---|---|---|
| A1 | O7 + Belgium | 75 | 92.6 | 242 | 82.3 | 1,873 | −221 | **0 Superstars, +1 Elite** |
| A2 | U3 + Belgium | 77 | 95.1 | 249 | 84.7 | 2,298 | +190 | +0 S, +1 E |
| A3 | U3 + Ligue 2 | 77 | 95.1 | 251 | 85.4 | 2,349 | +240 | +0 S, widens band to 13.0× |
| A4 | U3 + 2. Bundesliga | 77 | 95.1 | 253 | 86.1 | 2,366 | +255 | +0 S, widens band to 10.8× |
| A5 | U3 + Ligue 2 + Serie B | 77 | 95.1 | 255 | 86.7 | 2,695 | +579 | +0 S |
| A6 | U3 + four second tiers | 77 | 95.1 | 260 | 88.4 | 2,965 | +839 | +0 S, h3 Top-Five 51.2% |
| A7 | U3 + five second tiers | 77 | 95.1 | 262 | 89.1 | 3,367 | +1,234 | +0 S, h3 Top-Five 46.9% |
| A8 | O7 + top-division bundle (BE, AT, CH-Swiss, TR) | 75 | 92.6 | 245 | 83.3 | 2,477 | +377 | **dominated by U3** |

**No addition beyond the Championship recovers a single further Superstar.**

### Exact contribution of each selected addition

| | Eredivisie | Primeira Liga | **Championship** |
|---|---|---|---|
| new eligible players | +194 | +167 | **+416** |
| additional reference Superstars | 0 | **+2** | **+2** |
| additional reference Elites | +10 | +9 | +7 |
| additional Regulars | +179 | +154 | +402 |
| exact Superstars recovered | — | Grimaldo, Vítor Ferreira | **David Raya, Michael Olise** |
| high-level careers touched in RS 1–5 | — | — | **40 of 375** |
| would be Research Season 1 for | — | — | **30** |
| early qualifying seasons contributed | — | — | **68** |
| share of h=3 input rows | 9.5% | 7.3% | **16.8%** |

### Why the Championship is exceptional

| Metric | Championship | Belgium | Ligue 2 | 2. Bundesliga | Serie B | La Liga 2 |
|---|---|---|---|---|---|---|
| new Superstars | **2** | 0 | 0 | 0 | 0 | 0 |
| new Elites | **7** | 1 | 4 | 5 | 5 | 2 |
| high-level careers touched early | **40** | 17 | 23 | 18 | 17 | 15 |
| median world MV rank | **3,839** | 4,286 | 7,618 | 6,374 | 7,797 | 7,635 |
| × vs Premier League | **6.5** | 7.3 | 13.0 | 10.8 | 13.3 | 13.0 |
| inside the O7 band (≤ 9.2×)? | **yes** | **yes** | no | no | no | no |
| % later reaching the Top Five | **26.0** | 18.5 | 24.7 | 25.0 | 22.9 | 22.6 |
| normalization shift vs O7 floor | −4.5pp | **+1.2pp** | −1.0pp | −2.7pp | −0.1pp | +1.5pp |

### Why not Belgium

Belgium is comparability-excellent — it sits inside the accepted band (7.3×) and is the
**most translatable candidate in the corpus** (percentile shift −11.8pp, *easier* than the
Eredivisie at −12.7pp and the Primeira Liga at −13.3pp). It was still rejected because it
buys **0 Superstars and 1 Elite** for 188–197 additional eligible players. Compared with the
Primeira Liga (+2 S, +9 E for 167) and the Championship (+2 S, +7 E for 416), its
coverage-per-cost is an order of magnitude worse. Belgium remains the first league to
reconsider if early-career feature coverage later proves more valuable than a compact
feature matrix.

### The 95% Superstar elbow

The final universe retains **77 / 81 = 95.1%** of benchmark Superstars. The four it does not:

| Player | pos | seasons in U3 | short by | leagues outside U3 | would require |
|---|---|---|---|---|---|
| Khvicha Kvaratskhelia | FWD | 4 | 2 | Erovnuli Liga ×2, Russian PL ×3 | Russian Premier League (7.6×) |
| Deniz Undav | FWD | 4 | 2 | 3. Liga ×2, Belgian 1B ×1 | 3. Liga (25.4×) or Regionalliga (46.2×) |
| Artem Dovbyk | FWD | 2 | 4 | Ukrainian PL ×4, Superliga ×1 | Ukrainian Premier League (16.8×) |
| Mateo Retegui | FWD | 2 | 4 | Argentina LPF ×5, Saudi PL ×1 | Argentina LPF (9.3×) |

Reaching 100% requires **four separate leagues, one player each**, including a German third
division, and takes the competition band from 9.2× to 25.4×. This is not one coherent
additional competition layer — it is four one-off annexations. The four players are
documented individually instead.

### Competition comparability — the right question

O7 already contains the Eredivisie (8.8× the Premier League's median world market-value
rank) and the Primeira Liga (9.2×). The relevant test for a candidate is therefore **"does
it lie inside the competitive band the universe already accepts?"**, not "is it as strong as
the Premier League?".

- **Championship 6.5× and Belgium 7.3× are both *stronger* than the two leagues already
  inside O7.** Adding either does not widen the band by a single point.
- **Ligue 2 (13.0×), La Liga 2 (13.0×), Serie B (13.3×) and 2. Bundesliga (10.8×) all fall
  below the current floor** and widen the band by 1.2–1.45×.
- League One (22.5×), 3. Liga (25.4×) and the Regionalliga (46.2×) are far outside.

---

## 12. Why the Input Universe Is Broader Than the Outcome Universe

The two universes answer different questions.

| | Question | Consequence |
|---|---|---|
| **Feature universe** (8 competitions) | *What did this player's development look like before the outcome period?* | strong developmental pathways belong in it |
| **Outcome universe** (Top Five only, for domestic evidence) | *Did this player subsequently reach genuinely high professional achievement?* | domestic outcome evidence stays Top-Five |

```
Broader developmental environment  →  Narrower high-level outcome
```

This asymmetry is intentional. Eredivisie, Primeira Liga and Championship seasons supply
research seasons, input features and development history. Their **domestic** achievements do
not count toward Top-Five outcome criteria:

- an Eredivisie Team of the Season is not a Top-Five TOTS;
- a Primeira Liga Player of the Season is not a Top-Five POTS;
- a Championship scoring rank is not Top-Five scoring evidence;
- Championship clean sheets are not Top-Five clean-sheet evidence;
- Dutch, Portuguese or Championship G+A does not satisfy a criterion that requires
  Top-Five G+A.

Global, European and worldwide evidence remains valid regardless of domestic league:
Ballon d'Or, Yashin Trophy, FIFPRO World 11, Champions League, European Golden Shoe, and
worldwide market-value ranking.

**Why this matters methodologically.** Equating an Eredivisie Team of the Season with a
Premier League Team of the Season would weaken what the outcome class means. It would also
introduce circularity: the same competition would supply both the predictor and the evidence
that the prediction was correct. Keeping them separate means

```
Predictor  ≠  OutcomeEvidence
```

---

## 13. Empirical Validation of the Top-Five Outcome Anchor

Recomputed through the final code path, after the Yashin Top-3 completion:

| | |
|---|---|
| Players with **zero** qualifying Top-Five seasons, 2015/16–2025/26 | **144,242** |
| Of those, satisfying the **Superstar** definition on the most generous window available (the player's entire qualifying senior career) | **0** |
| Of those, satisfying the **Elite** definition on the same window | **12** |

> In the observed corpus, no player without any qualifying Top-Five season satisfied the
> Superstar definition, even when league-independent criteria were evaluated across the
> player's complete available senior career.

This is an **empirical corpus result, not a claim of theoretical impossibility.** The
Superstar criteria include league-independent routes (Ballon d'Or, Yashin, FIFPRO, UCL,
Golden Shoe, worldwide market value), so a zero-Top-Five Superstar is not structurally
forbidden — it simply does not occur in this corpus.

The chain the result supports:

1. early development frequently occurs outside the Top Five;
2. therefore the feature universe is broader than the Top Five;
3. high-end career achievement empirically converges strongly toward Top-Five participation;
4. among the entire 144,242-player zero-Top-Five group, no Superstar was found;
5. therefore restricting **domestic** outcome evidence to Top-Five competitions does not
   appear to omit a parallel Superstar population in this corpus.

### The analogous Elite audit

**12** zero-Top-Five players satisfy the Elite criteria on the whole-career window — by
position: **GK 6, DEF 2, MID 1, FWD 3**. By criterion: `MV_ELITE` 9, `BDOR_YASHIN_LIST` 3,
`SCORE_TOP5_ANY` 1.

| Player | pos | criterion | peak positional rank | leagues |
|---|---|---|---|---|
| Diogo Costa | GK | MV_ELITE, BDOR_YASHIN_LIST | **2** | Primeira Liga |
| Anatoliy Trubin | GK | MV_ELITE | 10 | Primeira Liga, Ukrainian PL |
| Igor Akinfeev | GK | MV_ELITE | 14 | Russian PL |
| Néstor Muslera | GK | MV_ELITE | 15 | Argentina LPF, Süper Lig |
| Uğurcan Çakır | GK | MV_ELITE | 21 | Süper Lig, Turkish 1. Lig |
| Dominik Livaković | GK | BDOR_YASHIN_LIST | 28 | 1. HNL, Süper Lig |
| Hulk (Givanildo de Souza) | FWD | MV_ELITE | 24 | Brasileirão, CSL, Russian PL |
| Gonçalo Inácio | DEF | MV_ELITE | 29 | Primeira Liga |
| Geovany Quenda | DEF | MV_ELITE | 38 | Primeira Liga |
| Ismael Saibari | MID | MV_ELITE | 23 | Eredivisie |
| Moussa Marega | FWD | SCORE_TOP5_ANY | 86 | Primeira Liga, Saudi |
| Julián Quiñones | FWD | BDOR_YASHIN_LIST | 213 | Liga MX, Saudi PL |

**This is expected and the Elite definition is not changed because of it.** The Elite tier
deliberately includes league-independent market standing, so a top-25-in-position goalkeeper
in the Primeira Liga qualifies without Top-Five football. The asymmetry is informative: the
**Superstar** boundary is empirically unreachable without Top-Five football, while the
**Elite** boundary is porous by design. Eight of the twelve are goalkeepers or defenders,
reflecting that market standing is their main available route.

---

## 14. Player-Level Sanity Check and Boundary Cases

80 assignments were flagged for inspection: **47 DEFENSIBLE, 15 BORDERLINE, 18 POSSIBLE
DEFINITION ISSUE, 0 POSSIBLE DATA ISSUE**. Full detail in
`data/final_population_questionable_cases.csv`; mechanism counts in
`data/final_population_sanity_patterns.csv`.

### Mechanisms, with the systematic/isolated distinction

| Mechanism | Flagged | Assessment |
|---|---|---|
| Research-season indexing vs all-senior chronology | **35** | **systematic — by design** |
| Single high G+A season diluted by the window mean | **12** | **systematic — intended** |
| Market peak branch fired on one spike season | **10** | **systematic — intended cost of the OR form** |
| Peak positional rank 26–30, just outside PEAK25 | **10** | **systematic — unavoidable threshold band** |
| Clean-sheet criterion is team-quality dependent | **7** | **systematic — accepted known limitation** |
| Short target window + minimum two Secondaries | 2 | isolated |
| Mean-G+A branch on a one-season window | 2 | isolated |
| Correlated Secondary pair (TOTS + clean sheets) | 1 | isolated |
| One-season window, right-censored | 1 | isolated |

### The five systematic patterns, assessed

**1. Research-season indexing (35 cases, DEFENSIBLE).** Players who are high-level on the
all-senior chronology but Regular or Elite here, because their research clock starts later
inside the eight competitions. This is the design, not an error — it is the same mechanism
that makes the NBA analogue coherent. Examples: Giovanni Di Lorenzo (Superstar → Regular;
his Serie C and Serie B seasons are outside the universe), Alisson, Matz Sels, Gregor Kobel
(Superstar → Elite).

**2. Single high G+A season diluted by the window mean (12, DEFENSIBLE).** Regulars with one
Top-Five season at G+A ≥ 18 who fail `GA_ELITE` because one such season is not two and the
window mean is below 15. Intended: the criterion deliberately requires either repetition or
a genuinely high average.

**3. Market peak branch on one spike season (10, mixed).** De Gea (peak 24, mean 74), Kepa
(23 / 42), Laporte (25 / 159), Koke (25 / 234), Lafont (22 / 66), Nick Pope, Douglas Luiz
(24 / 152), Diego Carlos (27 / 338), Leno, Werner. **This is the known and deliberate cost of
the OR architecture.** The pure-average alternative was tested and rejected because it
removed ten credible players whose peak was unambiguous (Pulisic, Gabriel Jesus, Richarlison,
Zapata, Antonio, Correa, Werner, Chiesa, Giménez, Leno). Keeping the peak branch necessarily
admits players whose later seasons declined. Flagged, not changed.

**4. Peak rank 26–30, just outside PEAK25 (10, BORDERLINE).** The symmetric cost of the same
threshold: Zaha (29), Sancet (29), Ndidi (28), Paquetá (28), Gayá (28), Martial (30),
Guerreiro (30), Pavard (26), Gollini (26), Vanja Milinković-Savić (26). **The single most
arguable exclusion is Milinković-Savić — peak 26 *and* mean 26, against a goalkeeper scaled
threshold of 20.** Every threshold has a near-miss band; moving to PEAK30 was tested and
rejected because it admits Martial at a 0.27 minutes share and Diego Carlos at a mean rank of
338.

**5. Clean-sheet team dependence (7, POSSIBLE DEFINITION ISSUE).** Dante (peak market rank
1,731), Günter (229), Brooks (201), Ndicka (82), Mancini (122), Zubeldía (135), Casteels (30)
are Elite solely because their club finished top 2 for clean sheets twice while they played
80%+ of minutes. **This is a real recurring structural weakness and it is documented rather
than fixed**, because every alternative tested was worse: percentile forms multiplied the
sole-clean-sheet promotions 7 → 14 → 46 with no quality improvement, and deleting the
criterion was the only change in the whole experiment grid that *removed* players (7) while
dropping the already weakest position further (DEF Elite rate 8.5% → 7.3%). Part of the
effect is age: Dante was 32–37 across his window, and market value falls with age.

### Isolated boundary cases worth recording

- **Waldemar Anton** (DEF, Superstar via `TOTS_ANY` + `CS_TOP2_TWICE`) — the only Superstar
  whose two Secondaries both reward *defending well for a strong team*, so the legs are
  correlated rather than independent. **POSSIBLE DEFINITION ISSUE, single case.** A targeted
  "TOTS + clean sheets may not both count for DEF/GK" rule would also affect goalkeepers and
  is not adopted on the strength of one player.
- **Pedri** (recorded as *Pedro González López*) and **Vítor Ferreira** — Superstar on the
  minimum two Secondaries (`MV_STANDING` + `TOTS_ANY`) with a **one-season** target window.
  BORDERLINE by construction: right-censored young players whose classification could not be
  confirmed or denied by a longer window.
- **Max Kruse** and **João Pedro** — Elite on the mean-G+A branch computed from a single
  Top-Five target season, with weak market standing (Kruse peak rank 574). The weakest
  entrants the G+A OR form admits.

### Conclusion of the sanity check

No flagged case indicates a data error. Four of the five systematic patterns are direct,
intended consequences of decisions that were each tested against alternatives and retained
because the alternatives were worse. The fifth — clean-sheet team dependence — is a genuine
structural weakness affecting 8 of 374 Elites, documented as a known limitation. **No
definition was changed on the basis of that review.**

### Boundary audit of the remaining Regular population

A later manual audit ranked the strongest remaining Regulars by ten unweighted independent
signals — both market ranks, peak and total target G+A, maximum single-season minutes share,
number of Top-Five target seasons, pathway-seasons, best domestic scorer/assist rank,
successful-club seasons and career length — ordered by the **median** and by the **best three**
percentiles so that no single signal could carry a player, and inspected the strongest cases
season by season. Its findings are built into `M1` (§7.4, §7.6).

Under `M1` the strongest 30 remaining Regulars group into four phenotypes, **none of which is
a career mechanism**: 10 sit at market rank 71–110, immediately outside the market
ceiling of §7.2 branch A; 6 have strong peak production at unrecognised clubs (market ranks 156 to 1,064);
4 are recognised players below the 40% participation floor; 2 have a one- or two-season target
window. Twenty-six of the strongest 30 are forwards or attacking midfielders — the mirror
image of the defender shortfall the new families were built to address.

Adjacency to a threshold is not an omission: wherever a ceiling or floor is placed, a band of
comparable players sits immediately outside it. Every production rule tested against this
residual reaches market-rank 156–1,064 players and admits demonstrably peripheral ones.
**No repeated, generalisable High-Impact career type remains outside Elite.**

### High-level players the final population does not capture

91 reference high-level players are not high-level here
(`data/final_population_missed_highlevel_cases.csv`): **8 reference Superstars** (4 not
eligible — Kvaratskhelia, Undav, Dovbyk, Retegui; 4 relabelled — Alisson, Sels, Kobel to
Elite and Di Lorenzo to Regular) and **83 reference Elites** (50 not eligible, 33 relabelled).
Of the Elites that fall out on eligibility, the majority are within one or two seasons of the
six-season bar — right-censoring, not league scope.

---

## 15. Methodological Limitations

1. **Target-window length is a confounder.** Superstar rate runs 0.34% at t = 1 to 11.90% at
   t = 5 (ratio 35.0); Elite 5.30% to 38.36% (ratio **7.24**). 585 of 2,101 players have a
   one-season target window. The two sustained `Q1` concepts widen this gradient because both
   require at least two Top-Five target seasons. Any model must handle this explicitly.
2. **The target window observes a fixed part of each career, not each player's best part.**
   This is the sharpest distinction in the document and it separates *population definition*
   from *observation scope*. The target window is Research Seasons 6–10 for every player
   identically, so a career whose strongest period falls in Research Seasons 1–5 is observed
   in its second half. For forwards this is systematic, since the breakout usually sits at
   ages 19–25. In the boundary audit of the strongest 50 remaining Regulars, **26 had their
   peak career years outside the observed window**, 16 of the strongest 20 recorded more
   Top-Five G+A outside the window than inside it, and 13 had a better market rank outside it.
   Three illustrative cases: a forward with an in-window positional market rank of 344 against
   6 outside it, whose window opens at age 32; a midfielder at 64 against 7 outside, with 99
   of 119 Top-Five G+A outside the window; a forward whose window opens at age 34, with 104 of
   143 Top-Five G+A outside it.

   **No outside-window evidence is used to assign any target label.** Every criterion in §7 —
   market rank, minutes share, club finish, performance pathway, production, award evidence —
   is evaluated strictly inside the target window. Outside-window achievement is recorded here
   as a limitation and as context for interpreting individual cases; the names above are
   retained only as illustrations of the limitation and played no part in setting any
   threshold. A player who appears Regular for this reason is correctly Regular *under the
   stated observation scope*, which is the quantity the model is being asked to predict.
3. **Right-censoring.** The corpus ends in 2025/26. Players still inside their target window
   are systematically under-classified, and the majority of reference Elites the universe
   misses are one or two seasons short of eligibility rather than genuinely absent.
4. **Clean-sheet criterion is team-quality dependent** (§14, pattern 5); 8 of 374 Elites
   satisfy `CS_ELITE` and 1 qualifies on it alone. The same dependence applies to the `DEF-A`
   form and to branch B of `ESTABLISHED_HIGH_LEVEL_PLAYER`, both of which are deliberately
   club-contextual: they measure a player's contribution to a successful side, so club quality
   is part of the construct rather than a confound to be removed. The goalkeeper performance
   concept is a conjunction precisely so that clean sheets alone can never qualify a
   goalkeeper.
5. **The market criterion is age-sensitive.** Market value declines with age, so veteran
   players of genuine quality can fall outside both market branches.
6. **Player-level clean-sheet data exists only for goalkeepers** (1,925 non-zero GK seasons;
   zero for DEF/MID/FWD), so the defender clean-sheet route is necessarily a team-level
   approximation.
7. **Award data is secondary-sourced.** All Yashin and FIFPRO provenance is secondary
   (Wikipedia plus corroborating outlets); no machine-readable official ranking source was
   located.
8. **95.1% Superstar / 84.4% Elite coverage, not 100%.** Four benchmark Superstars and 46
   benchmark Elites are outside the eligible population, documented individually.
9. **66.8% of h = 3 input rows come from the Top Five**, so roughly a third of the early
   feature matrix needs league normalization (§16).
10. **Two Yashin rows remain unresolved to a Wyscout id** (Samir Handanović, 2019 and 2021,
   both 10th place) — no Top-3 or label effect.
11. **The Club field in the Yashin block mixes conventions** — existing winner rows record
    the club at announcement, the newly added Top-3 rows record the club during the evaluated
    season. The field is metadata and is not read by any criterion.

---

## 16. Normalization Plan

Feature construction is not part of this stage, but the diagnostics constrain it. The test
used was empirical: for players who move from a league into the Top Five, compare their
within-league-season percentile of G+A per 90 (position-specific) in that league with their
percentile in their first Top-Five season. The benchmark is the two leagues already accepted:
Eredivisie **−12.7pp**, Primeira Liga **−13.3pp**.

| League | movers | mean shift | vs O7 floor | correlation |
|---|---|---|---|---|
| Eredivisie | 570 | −12.7pp | — | 0.30 |
| Primeira Liga | 381 | −13.3pp | — | 0.35 |
| **Championship** | **859** | **−17.5pp** | **−4.5pp** | **0.25** |
| *(Belgium, not selected)* | 519 | −11.8pp | +1.2pp | 0.29 |
| League One / 3. Liga / Regionalliga | 219 / 119 / 74 | −21.1 / −20.8 / −23.0 | −8.1 / −7.8 / −10.0 | — |

**Recommended approach for the eight-competition universe:**

| Feature type | Treatment |
|---|---|
| Rate/production features (G+A per 90, shots, key passes, duels) | **position × league-season percentile** as the primary form, with a position × league-season **z-score** as the alternative; both are computed within the eight competitions |
| Market-value features | already league-independent as **positional world rank**; use rank or the position-scaled form, never raw currency |
| Minutes / availability (minutes share of available league minutes) | **naturally comparable**, no normalization required |
| Age, position, season index | **naturally comparable** |
| Team-context features (club clean-sheet standing, team strength) | normalize within league-season; treat with care given §14 pattern 5 |

The Championship's shift of −17.5pp is 4.5pp beyond the floor already accepted for the
Eredivisie and the Primeira Liga — the same kind of adjustment, not a different one.
**A simple within-league-season normalization should suffice; no translation model is
required.** That conclusion would not hold for League One, 3. Liga or the Regionalliga, which
is one of the reasons they were excluded.

---

## 17. Final Decision Table

| Component | Final decision |
|---|---|
| Competition Universe | **Top Five + Eredivisie + Primeira Liga + Championship** (8 competitions) |
| Research Season 1 | first qualifying season **inside** the Competition Universe |
| Qualifying season | **≥ 450 minutes**, senior first team |
| Minimum research career | **≥ 6** qualifying research seasons |
| Input horizons | Research Seasons 1 / 1–2 / 1–3 / 1–5 |
| Target window | Research Seasons **6–10**, or 6 → last |
| Domestic target universe | **Top Five only** |
| Global/European target evidence | Ballon d'Or, Yashin, FIFPRO XI, UCL, Golden Shoe, worldwide market value — league-independent |
| Superstar | ≥ 1 Primary **OR** ≥ 2 counted independent Secondaries |
| Elite | non-Superstar **and** ( `DIRECT ACHIEVEMENT` **or** `ESTABLISHED_HIGH_LEVEL_PLAYER` **or** `REPEATED_POSITIONAL_PERFORMANCE_WITH_SUPPORT` ) — definition **`Q1`**, §7 |
| `DIRECT ACHIEVEMENT` | any **one** of the seven criteria, presented flat, no participation condition (§7.1) |
| Elite market criterion | best positional rank ≤ **28**, **or** mean positional market percentile ≤ **0.60%** |
| `ESTABLISHED_HIGH_LEVEL_PLAYER` | **A**: ≥ 2 Top-Five target seasons, mean minutes ≥ **40%**, market rank ≤ **70**. **B**: ≥ 2 target seasons at an **actual Top-30%** club with ≥ **50%** of minutes, **and** (market ≤ **100** **or** ≥ **70%** of minutes in two of those seasons) |
| `REPEATED_POSITIONAL_PERFORMANCE_WITH_SUPPORT` | ≥ 2 Top-Five target seasons, position concept in ≥ **2** seasons, mean minutes ≥ **60%**, **and** (a season with G+A ≥ **12** **or** ≥ 2 Top-30% club seasons at ≥ **50%** **or** mean minutes ≥ **80%**) |
| Team success source | **validated real final league standings**, not squad market value |
| Performance evidence | **4** position-level concepts over **9** named metric forms, 75th percentile within league × season × position; the repeat applies at **concept** level |
| Regular | eligible, neither Superstar nor Elite |
| Class priority | Superstar → Elite → Regular |
| Nested-evidence suppression | the three containment cases only |
| Feature normalization | position × league-season percentile (z-score alternative); market as positional world rank; minutes/age naturally comparable |
| Yashin source | **completed Top-3 data** in `awards_and_extra_data_collection/files/06_ballon_dor.csv` |
| Final population | **2,101 eligible — 74 Superstar (3.52%), 374 Elite (17.80%), 1,653 Regular (78.68%); S+E 448 (21.32%)** |
| Elite by position | GK **37/135 = 27.41%** · DEF **114/823 = 13.85%** · MID **125/664 = 18.83%** · FWD **98/479 = 20.46%** |
| Elite by target-window length | t1 **31/585 = 5.30%** · t2 **55/485 = 11.34%** · t3 **63/360 = 17.50%** · t4 **80/293 = 27.30%** · t5 **145/378 = 38.36%**; t5:t1 = **7.24** |
| Verification | `scripts/VERIFY_Q1.py` — all checks pass, 0 discrepancies, **18/18 regression cases**, Superstar set identical to the frozen baseline, `Q1` label-for-label identical to `P1` |
| Superseded Elite forms | seven-criteria-only (222 at ≤ 25/0.005; 238 at E5a ≤ 28/0.006), `H8`, `L`, `L+` (350), `M1` (373), simplification baseline (372), `P0` (375), `P1` (374, same labels as `Q1`) — none is active; see §7.5 |
| Benchmark coverage | 77/81 reference Superstars (95.1%), 248/294 reference Elites (84.4%) |
| Right-censoring | explicitly documented (§9, §15) |
