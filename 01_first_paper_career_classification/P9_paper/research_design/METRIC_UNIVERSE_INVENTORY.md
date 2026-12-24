# The complete professional metric universe in Combined Data — inventory

| | |
|---|---|
| Status | **INVENTORY ONLY. Nothing is finalized, nothing is selected.** No methodology document has been modified, no dataset rebuilt, no model trained, no paid API called |
| What this is | Every rate-type professional performance metric measurable in Combined Data, grouped by professional category, with per-position preliminary and proposed status and every measured limitation — **including the 28 metrics recommended for no position at all** |
| Companion | `RAW_METRIC_SET_PROPOSAL.md` — the recommendation. This file is the information base that recommendation was drawn from |
| Measured on | **427,989 eligible player-seasons** (≥450 minutes) · **112,610 players** · **131 competitions** · seasons 2015–2025, consolidated to the player × season grain with the frozen Part-A/A6 rules |
| Cohorts | GK 33,768 · DEF 160,981 · MID 125,846 · FWD 107,394 player-seasons |

---

## 1. The universe, stated exactly

The Wyscout export in `Combined Data_2026-09-01` carries **142 columns per competition-season
file**, and the file layout is identical across all 1,327 in-scope files.

| Block | columns | What it is |
|---|---:|---|
| Identity, demographic, contract, market value, injury, transfer history, external ids | 40 | Contextual, demographic and economic variables — **not** performance metrics |
| Season accumulators | 17 | Exposure and percentage denominators (§4) |
| Rate-type performance columns | 85 | Of which **one is a verified duplicate** |
| **Distinct rate-type professional metrics** | **85** | **This inventory** — 84 export columns + `clean_sheet_rate`, which is derived |

The 85 = **58 per-90 and possession-adjusted · 24 percentages · 2 volume-weighted averages ·
1 derived rate** (`clean_sheet_rate` = Σ clean sheets ÷ Σ matches played).

> **VERIFIED — `Aerial duels per 90.1`, the goalkeeper block's repeat of `Aerial duels per 90`, is
> byte-identical on all 583,165 rows where both are present, maximum absolute difference 0.0.**
> It is excluded as a column and counted once as a metric. The earlier figure of "86 professional
> metrics" counted it twice.

> **VERIFIED — all 24 percentages have their volume partner present in the corpus**, so every one
> of them can be aggregated by denominator reconstruction rather than approximated by a mean.
> 24 percentages resolve to **23 distinct denominators** (`Shots per 90` serves two).

### 1.1 How to read the four position columns

| Symbol | Meaning |
|---|---|
| **P·R** | In the **p**reliminary study's set for this position **and recommended** in the current proposal |
| **R** | **R**ecommended now, newly — not in the preliminary set |
| b | **b**orderline — a real alternative, deliberately left for your decision, not in the recommended set |
| d | Carried as an aggregation **d**enominator only, not as a model input |
| — | Not used for this position |

Nothing anywhere in this inventory is marked for removal: **every metric in the preliminary sets
carries P·R.** The preliminary study used 39 distinct names across the four positions; the
proposal uses 50.

### 1.2 Where the 85 metrics end up

| | GK | DEF | MID | FWD |
|---|---:|---:|---:|---:|
| Preliminary **and** recommended (`P·R`) | 12 | 21 | 23 | 21 |
| Newly recommended (`R`) | **+5** | **+9** | **+10** | **+7** |
| **Recommended set** | **17** | **30** | **33** | **28** |
| Borderline (`b`) | 4 | 8 | 5 | 7 |
| Denominator only (`d`) | 1 | 0 | 2 | 0 |
| Not used (`—`) | 63 | 47 | 45 | 50 |

Across all four positions: **50 of the 85 metrics are recommended somewhere · 7 more appear only
as borderline or as a denominator · 28 are recommended for no position at all.** Those 28 are in
the tables below with the measurement that excluded each one — they are the part of the
information base you have not seen before, and the point of this document.

### 1.3 Coverage across the eight-tier competition ladder

> **VERIFIED: availability is not the binding constraint.** Metrics at ≥95% non-null in **every**
> tier: **GK 69 · DEF 71 · MID 75 · FWD 74 of 85.** Eligible player-seasons by tier: 1 — 20,472;
> 2 — 25,658; 3 — 30,120; 4 — 59,267; 5 — 55,408; 6 — 92,126; 7 — 82,982; 8 — 61,956.

No metric is unavailable because of a *league*. The only coverage that degrades down the ladder
belongs to the thin-event accuracy rates — `Accurate smart passes, %` falls from 0.796 at tier 1
to 0.606 at tier 8 on DEF — and that is event volume, not recording. xG, xA, the
possession-adjusted metrics and every duel, pass and carry metric are present in all eight tiers.

---

## 2. The inventory, by professional category

Thirteen categories, **an exact cover of all 85 metrics** — every metric appears in exactly one.

| Category | metrics | Category | metrics |
|---|---:|---|---:|
| Goalkeeping | 8 | Dribbling | 2 |
| Finishing and shot volume | 9 | Defensive actions | 6 |
| Chance creation | 13 | Duels | 6 |
| Crossing | 8 | Aerial play | 2 |
| Passing volume, accuracy and range | 16 | Discipline and fouls | 4 |
| Progression | 6 | Set pieces | 4 |
| | | Provider composites | 1 |

All percentages in the "coverage / comparability" column are measured on the eligible population
defined above. "Season drift" is the range of the metric's season means across 2015–2025,
expressed in that position's own standard deviations.

### Goalkeeping — 8 metrics

| metric | professional meaning | GK | DEF | MID | FWD | coverage / comparability |
|---|---|:--:|:--:|:--:|:--:|---|
| `Save rate, %` | share of shots on target that the keeper saves | **P·R** | — | — | — | goalkeepers only — zero or undefined for outfielders |
| `Prevented goals per 90` | goals prevented against the expected goals of the shots faced | **P·R** | — | — | — | goalkeepers only — zero or undefined for outfielders |
| `Conceded goals per 90` | goals conceded while on the pitch | **P·R** | — | — | — | goalkeepers only — zero or undefined for outfielders |
| `xG against per 90` | expected goals of the shots faced — the quality of chances allowed | **P·R** | — | — | — | goalkeepers only — zero or undefined for outfielders |
| `clean_sheet_rate` | share of the keeper’s matches that ended without conceding | **P·R** | — | — | — | goalkeepers only — zero or undefined for outfielders |
| `Shots against per 90` | shots on target faced — defensive workload | **R** | — | — | — | goalkeepers only — zero or undefined for outfielders |
| `Exits per 90` | sweeping and claiming actions outside the six-yard box | **P·R** | — | — | — | goalkeepers only — zero or undefined for outfielders |
| `Back passes received as GK per 90` | deliberate back-passes received from team-mates | — | — | — | — | data-integrity failure — 93.0% exact-zero for goalkeepers, contradicting the metric’s own definition; worth a provider query; inapplicable to GK (93% exact-zero); exact-zero FWD 55% |

### Finishing and shot volume — 9 metrics

| metric | professional meaning | GK | DEF | MID | FWD | coverage / comparability |
|---|---|:--:|:--:|:--:|:--:|---|
| `Goals per 90` | all goals, penalties included | — | **P·R** | — | b | r 0.928 with `Non-penalty goals per 90` on FWD, 0.971 on MID, 0.927 on DEF; inapplicable to GK (99% exact-zero); exact-zero DEF 54%, MID 33% |
| `Non-penalty goals per 90` | goals excluding penalties | — | — | **P·R** | **P·R** | inapplicable to GK (100% exact-zero); exact-zero DEF 56%, MID 36% |
| `Head goals per 90` | goals scored with the head | — | — | — | — | inapplicable to GK (100% exact-zero); exact-zero DEF 79%, MID 84%, FWD 61% |
| `xG per 90` | expected goals — the quality of chances taken | — | **P·R** | **P·R** | **P·R** | inapplicable to GK (98% exact-zero) |
| `Shots per 90` | shot attempts | — | **R** | **P·R** | **P·R** | inapplicable to GK (96% exact-zero) |
| `Shots on target, %` | share of shots that hit the target — striking quality | — | b | **R** | **P·R** | null DEF 4.1%; per-season coverage falls to 0.942 (DEF) |
| `Goal conversion, %` | goals divided by shots | — | — | — | — | null DEF 4.1%; exact-zero DEF 51%, MID 34%; per-season coverage falls to 0.942 (DEF) |
| `Touches in box per 90` | touches inside the opposition penalty area — box arrival | — | **P·R** | **R** | **P·R** | inapplicable to GK (92% exact-zero) |
| `Penalty conversion, %` | penalties scored divided by penalties taken | — | — | — | — | null for more than half of every position (min 72% null, FWD) |

### Chance creation — 13 metrics

| metric | professional meaning | GK | DEF | MID | FWD | coverage / comparability |
|---|---|:--:|:--:|:--:|:--:|---|
| `xA per 90` | expected assists — the quality of chances created | — | **P·R** | **P·R** | **P·R** | inapplicable to GK (93% exact-zero) |
| `Assists per 90` | assists, i.e. chances created and converted by a team-mate | — | b | **P·R** | **P·R** | inapplicable to GK (96% exact-zero); exact-zero DEF 58%, MID 39%, FWD 31% |
| `Key passes per 90` | passes that created a chance, regardless of its quality | — | — | **R** | **R** | inapplicable to GK (91% exact-zero); exact-zero DEF 26% |
| `Shot assists per 90` | passes directly preceding a shot | — | — | — | — | exact-zero GK 88% |
| `Second assists per 90` | the pass before the assist | — | — | — | — | inapplicable to GK (93% exact-zero); exact-zero DEF 69%, MID 51%, FWD 54% |
| `Third assists per 90` | the pass two steps before the goal | — | — | — | — | inapplicable to GK (92% exact-zero); exact-zero DEF 74%, MID 64%, FWD 72% |
| `Smart passes per 90` | creative penetrative passes splitting the defensive structure | — | — | **P·R** | — | severe definition drift: MID season means 1.690 to 0.118, DEF 2.66 sd, FWD 2.35 sd — season-normalized form mandatory; inapplicable to GK (99% exact-zero); exact-zero DEF 29% |
| `Accurate smart passes, %` | share of smart passes completed | — | — | — | — | the denominator is disappearing: coverage falls MID 0.990 to 0.710, DEF 0.965 to 0.374, FWD 0.982 to 0.619; null DEF 29.1%, MID 8.5%, FWD 10.3%; per-season coverage falls to 0.374 (DEF), 0.710 (MID), 0.619 (FWD) |
| `Through passes per 90` | passes played behind the defensive line to a runner | — | — | d | — | definition drift after 2020 — MID 1.143 to 0.420, FWD 0.816 to 0.216; exact-zero GK 37% |
| `Accurate through passes, %` | share of through passes completed | — | b | **R** | — | null GK 36.8%, DEF 4.6%, MID 2.4%, FWD 7.6%; exact-zero GK 31%; per-season coverage falls to 0.502 (GK), 0.942 (DEF), 0.943 (MID), 0.789 (FWD) |
| `Deep completions per 90` | passes completed within 20 m of goal, excluding crosses | — | b | — | b | exact-zero GK 73% |
| `Passes to penalty area per 90` | ground passes played into the opposition box | — | — | **P·R** | **P·R** | clean on every position where it applies |
| `Accurate passes to penalty area, %` | share of passes into the box completed | — | b | **R** | **R** | null GK 24.1%; exact-zero GK 50%; per-season coverage falls to 0.699 (GK) |

### Crossing — 8 metrics

| metric | professional meaning | GK | DEF | MID | FWD | coverage / comparability |
|---|---|:--:|:--:|:--:|:--:|---|
| `Crosses per 90` | crosses attempted from wide areas | — | **P·R** | **P·R** | **P·R** | inapplicable to GK (99% exact-zero) |
| `Accurate crosses, %` | share of crosses that found a team-mate | — | **P·R** | **R** | **R** | null DEF 10.4%, MID 2.1%; per-season coverage falls to 0.877 (DEF) |
| `Crosses from left flank per 90` | crossing volume from the left side only | — | — | — | — | inapplicable to GK (100% exact-zero); exact-zero DEF 36% |
| `Accurate crosses from left flank, %` | left-side crossing accuracy | — | — | — | — | null DEF 36.5%, MID 11.3%, FWD 6.9%; per-season coverage falls to 0.608 (DEF), 0.869 (MID), 0.924 (FWD) |
| `Crosses from right flank per 90` | crossing volume from the right side only | — | — | — | — | inapplicable to GK (99% exact-zero); exact-zero DEF 31% |
| `Accurate crosses from right flank, %` | right-side crossing accuracy | — | — | — | — | null DEF 31.1%, MID 6.0%, FWD 4.5%; per-season coverage falls to 0.659 (DEF), 0.928 (MID) |
| `Crosses to goalie box per 90` | crosses aimed into the six-yard area | — | — | — | — | inapplicable to GK (100% exact-zero); exact-zero DEF 39%, MID 28% |
| `Deep completed crosses per 90` | crosses completed within 20 m of goal | — | — | — | — | inapplicable to GK (99% exact-zero); spanned by the recommended sets, R2 0.84-0.91 |

### Passing volume, accuracy and range — 16 metrics

| metric | professional meaning | GK | DEF | MID | FWD | coverage / comparability |
|---|---|:--:|:--:|:--:|:--:|---|
| `Passes per 90` | all pass attempts — involvement in possession | **P·R** | **P·R** | **P·R** | **P·R** | clean on every position where it applies |
| `Accurate passes, %` | overall pass completion | **R** | **P·R** | **P·R** | **P·R** | clean on every position where it applies |
| `Short / medium passes per 90` | pass attempts under roughly 30 m | d | — | — | — | arithmetic identity — `Passes per 90` minus `Long passes per 90`; R2 1.000 on GK, DEF and MID, 0.991 on FWD; spanned by the recommended sets, R2 0.99-1.00 |
| `Accurate short / medium passes, %` | short build-up completion | **P·R** | — | — | — | clean on every position where it applies |
| `Long passes per 90` | pass attempts over roughly 30 m — switching and clearing | **P·R** | **P·R** | **P·R** | b | clean on every position where it applies |
| `Accurate long passes, %` | long-pass completion | **P·R** | **P·R** | **P·R** | b | clean on every position where it applies |
| `Forward passes per 90` | passes played toward the opposition goal, any distance | **R** | **R** | — | — | clean on every position where it applies |
| `Accurate forward passes, %` | forward-pass completion | — | — | — | — | clean on every position where it applies |
| `Back passes per 90` | passes played backwards | — | — | — | — | exact-zero GK 79% |
| `Accurate back passes, %` | back-pass completion | — | — | — | — | clean on every position where it applies |
| `Vertical passes per 90` | passes advancing inside a narrow forward corridor | — | — | — | — | season drift GK 1.24 sd; spanned by the recommended sets, R2 0.88-0.90 |
| `Accurate vertical passes, %` | vertical-pass completion | b | — | — | — | clean on every position where it applies |
| `Average pass length, m` | mean distance of all passes — distribution style | — | — | — | — | season drift GK 1.32 sd, DEF 0.92 sd, MID 0.89 sd |
| `Average long pass length, m` | mean distance of long passes — distribution range | **P·R** | **R** | b | — | season drift GK 0.84 sd |
| `Received passes per 90` | passes received from team-mates | — | — | — | — | season drift GK 0.82 sd; spanned by the recommended sets, R2 0.93-0.97 |
| `Received long passes per 90` | long passes received — hold-up and target play | — | — | — | **R** | clean on every position where it applies |

### Progression — 6 metrics

| metric | professional meaning | GK | DEF | MID | FWD | coverage / comparability |
|---|---|:--:|:--:|:--:|:--:|---|
| `Progressive passes per 90` | passes advancing the ball materially toward goal | — | **P·R** | **P·R** | — | season drift MID 0.83 sd |
| `Accurate progressive passes, %` | progressive-pass completion | — | **P·R** | **R** | b | season drift GK 0.83 sd, DEF 0.87 sd, MID 0.84 sd |
| `Passes to final third per 90` | passes played into the final third | — | — | — | — | season drift GK 0.84 sd; spanned by the recommended sets, R2 0.75-0.89 |
| `Accurate passes to final third, %` | final-third entry completion | — | b | b | b | clean on every position where it applies |
| `Progressive runs per 90` | carries advancing the ball materially toward goal | — | **P·R** | **P·R** | **P·R** | inapplicable to GK (96% exact-zero); season drift DEF 0.92 sd |
| `Accelerations per 90` | sharp increases of speed with the ball | — | — | — | — | step change at 2024 on all three outfield groups; inapplicable to GK (94% exact-zero) |

### Dribbling — 2 metrics

| metric | professional meaning | GK | DEF | MID | FWD | coverage / comparability |
|---|---|:--:|:--:|:--:|:--:|---|
| `Dribbles per 90` | take-ons attempted against an opponent | — | **R** | **P·R** | **P·R** | exact-zero GK 70%; season drift MID 0.81 sd, FWD 0.87 sd |
| `Successful dribbles, %` | share of take-ons completed | — | **R** | **P·R** | **P·R** | null DEF 2.8%; per-season coverage falls to 0.945 (DEF) |

### Defensive actions — 6 metrics

| metric | professional meaning | GK | DEF | MID | FWD | coverage / comparability |
|---|---|:--:|:--:|:--:|:--:|---|
| `PAdj Interceptions` | interceptions adjusted for the opponent’s possession share | — | **P·R** | **P·R** | **P·R** | season drift DEF 1.40 sd |
| `Interceptions per 90` | passes cut out — reading the game | b | **R** | b | — | r 0.883 with `PAdj Interceptions` on DEF, 0.944 on MID, 0.946 on FWD |
| `PAdj Sliding tackles` | sliding tackles adjusted for the opponent’s possession share | — | **P·R** | **P·R** | b | exact-zero GK 71%; season drift DEF 1.09 sd, MID 0.87 sd |
| `Sliding tackles per 90` | committed tackles made on the ground | — | b | — | — | r 0.980 with `PAdj Sliding tackles` on DEF, 0.972 on MID; exact-zero GK 71% |
| `Shots blocked per 90` | opposition shots blocked | — | **P·R** | b | — | inapplicable to GK (97% exact-zero); exact-zero FWD 34% |
| `Successful defensive actions per 90` | all successful defensive events combined | **R** | — | — | — | provider composite; for goalkeepers it is effectively `Interceptions per 90` (r 0.996) |

### Duels — 6 metrics

| metric | professional meaning | GK | DEF | MID | FWD | coverage / comparability |
|---|---|:--:|:--:|:--:|:--:|---|
| `Duels per 90` | all duels of any type | — | — | d | — | provider composite — the sum of the three duel volumes |
| `Duels won, %` | overall duel success | — | — | **R** | — | a blend of the three duel-type win rates rather than a separate ability |
| `Defensive duels per 90` | duels contested while defending | — | **P·R** | **P·R** | **P·R** | season drift DEF 0.94 sd, MID 0.92 sd |
| `Defensive duels won, %` | ground 1v1 defending success | b | **P·R** | **P·R** | **P·R** | null GK 20.6%; per-season coverage falls to 0.780 (GK) |
| `Offensive duels per 90` | duels contested while attacking | — | b | — | **P·R** | season drift FWD 0.85 sd |
| `Offensive duels won, %` | attacking 1v1 success | — | **R** | b | **R** | null GK 23.0%; per-season coverage falls to 0.629 (GK) |

### Aerial play — 2 metrics

| metric | professional meaning | GK | DEF | MID | FWD | coverage / comparability |
|---|---|:--:|:--:|:--:|:--:|---|
| `Aerial duels per 90` | aerial contests — aerial involvement | **R** | **P·R** | **P·R** | **P·R** | the export repeats this column as `Aerial duels per 90.1`; byte-identical on all 583,165 rows where both are present |
| `Aerial duels won, %` | aerial contest success | **P·R** | **P·R** | **P·R** | **P·R** | null GK 2.1% |

### Discipline and fouls — 4 metrics

| metric | professional meaning | GK | DEF | MID | FWD | coverage / comparability |
|---|---|:--:|:--:|:--:|:--:|---|
| `Fouls per 90` | fouls committed — defensive technique | — | **R** | **R** | **R** | exact-zero GK 66% |
| `Fouls suffered per 90` | fouls drawn — carrying into contact | — | **R** | **R** | **P·R** | clean on every position where it applies |
| `Yellow cards per 90` | yellow cards received | b | **P·R** | **P·R** | **R** | exact-zero GK 34% |
| `Red cards per 90` | red cards received | — | — | — | — | inapplicable to GK (93% exact-zero); exact-zero DEF 80%, MID 84%, FWD 88% |

### Set pieces — 4 metrics

| metric | professional meaning | GK | DEF | MID | FWD | coverage / comparability |
|---|---|:--:|:--:|:--:|:--:|---|
| `Corners per 90` | corners taken | — | — | — | — | inapplicable to GK (100% exact-zero); exact-zero DEF 75%, MID 38%, FWD 54% |
| `Free kicks per 90` | free kicks taken of any kind | — | — | — | — | exact-zero DEF 61%, MID 38%, FWD 55% |
| `Direct free kicks per 90` | free kicks struck directly at goal | — | — | — | — | exact-zero DEF 83%, MID 61%, FWD 67% |
| `Direct free kicks on target, %` | direct free kicks hitting the target | — | — | — | — | null for more than half of every position (min 61% null, MID) |

### Provider composites — 1 metric

| metric | professional meaning | GK | DEF | MID | FWD | coverage / comparability |
|---|---|:--:|:--:|:--:|:--:|---|
| `Successful attacking actions per 90` | all successful attacking events combined | — | — | — | — | provider composite of events held individually; exact-zero GK 74% |

---

## 3. The metrics recommended for no position — grouped by the reason

**28 metrics carry `—` for all four positions.** Three more are named below because they share a
reason while still appearing elsewhere in a non-input role: `Short / medium passes per 90` (GK
denominator), `Duels per 90` (MID denominator) and `Accurate vertical passes, %` (GK borderline).
Every number here is from the tables above; they are grouped so the pattern is legible.

| Reason | Metrics | The measurement |
|---|---|---|
| **Arithmetic identity** | `Short / medium passes per 90` | R² **1.000** on GK, DEF and MID; 0.991 on FWD. It is `Passes per 90` − `Long passes per 90`. Retained as the GK aggregation denominator |
| **Provider composite of events already held** | `Successful attacking actions per 90`, `Duels per 90` | R² 0.82–0.97 and 0.81–0.97 on the three outfield groups. `Duels per 90` is retained as the MID denominator for `Duels won, %` |
| **Near-alias of a recommended metric** | `Received passes per 90`, `Accurate forward passes, %`, `Vertical passes per 90`, `Accurate vertical passes, %` (outfield), `Shot assists per 90`, `Passes to final third per 90`, `Average pass length, m`, `Deep completed crosses per 90`, `Crosses to goalie box per 90` | R² 0.60–0.97 against the recommended set for the positions where each applies, max \|r\| 0.68–0.98 |
| **Flank partitions** | `Crosses from left flank per 90`, `Crosses from right flank per 90`, `Accurate crosses from left flank, %`, `Accurate crosses from right flank, %` | 4.5–36.5% null, and each is a partition of the recommended crossing pair. Which flank a player occupies is role, not ability |
| **Historical comparability failure** | `Accurate smart passes, %`, `Accelerations per 90` | Coverage collapse and a 2024 step change respectively — see §5 |
| **Too few events for one season to measure** | `Head goals per 90`, `Second assists per 90`, `Third assists per 90`, `Red cards per 90`, `Goal conversion, %` | 33–99% exact-zero depending on position |
| **Set-piece duty assignment, not an ability** | `Corners per 90`, `Free kicks per 90`, `Direct free kicks per 90`, `Direct free kicks on target, %`, `Penalty conversion, %` | 38–100% exact-zero or 61–100% null. Note that penalty-taking **duty** is a genuine status marker; it is the *rate* that is unmeasurable at this sparsity |
| **Near-ceiling rate on the easiest action** | `Accurate back passes, %` | Median 89.6% (FWD) to 93.8% (DEF) |
| **Team structure rather than player ability** | `Back passes per 90` | A consequence of how the team builds up |
| **Data-integrity failure** | `Back passes received as GK per 90` | **93.0% exact-zero for goalkeepers** at the season grain, which contradicts the metric's own definition. Excluded on integrity, not redundancy. **Worth a provider query** |

One metric is recommended for **FWD only** and would otherwise sit in the "team structure" row:
`Received long passes per 90`. For a forward, being the out-ball *is* the player's own functional
role — hold-up and target play — and nothing else in the FWD set detects it.

---

## 4. Raw accumulator and denominator columns

These are **not** rate metrics and are **not** proposed as model inputs. They are the columns
feature construction needs: exposure, and the denominators that make percentage aggregation exact.

### 4.1 The 17 season accumulators

> **VERIFIED: 16 of the 17 are 0.00% null on the eligible population.** The exception is
> `Prevented goals`, null for **100% of outfielders** and 0.00% of goalkeepers — correctly, since
> it is undefined for a player who faces no shots. Note the contrast with `Conceded goals`,
> `Shots against`, `Clean sheets` and `xG against`, which are recorded as **0 rather than null**
> for outfielders.

| Column | What it accumulates | Needed for | GK median | DEF | MID | FWD |
|---|---|---|---:|---:|---:|---:|
| `Matches played` | appearances | `clean_sheet_rate`; `minutes_per_appearance`; every availability feature | 19 | 22 | 24 | 24 |
| `Minutes played` | minutes | **every per-90 rate, every possession-adjusted metric and every percentage** — the universal weight | 1,829 | 1,719 | 1,578 | 1,385 |
| `Goals` | goals including penalties | `Goals per 90`; with `Shots`, `Goal conversion, %` | 0 | 0 | 1 | 3 |
| `Non-penalty goals` | goals excluding penalties | `Non-penalty goals per 90` | 0 | 0 | 1 | 3 |
| `Head goals` | headed goals | `Head goals per 90` | 0 | 0 | 0 | 0 |
| `Assists` | assists | `Assists per 90` | 0 | 0 | 1 | 1 |
| `xG` | expected goals | `xG per 90` | 0 | 0.64 | 1.33 | 3.34 |
| `xA` | expected assists | `xA per 90` | 0 | 0.45 | 1.04 | 1.23 |
| `Shots` | shot attempts | **`Shots on target, %` and `Goal conversion, %`** — the two percentages whose denominator is this column | 0 | 7 | 17 | 26 |
| `Yellow cards` | yellow cards | `Yellow cards per 90` | 1 | 3 | 3 | 2 |
| `Red cards` | red cards | `Red cards per 90` | 0 | 0 | 0 | 0 |
| `Conceded goals` | goals conceded | `Conceded goals per 90` | 23 | 0 | 0 | 0 |
| `Shots against` | shots on target faced | **`Save rate, %`** | 76 | 0 | 0 | 0 |
| `Clean sheets` | clean sheets | **`clean_sheet_rate`** | 4 | 0 | 0 | 0 |
| `xG against` | expected goals faced | `xG against per 90` | 22.26 | 0 | 0 | 0 |
| `Prevented goals` | goals prevented versus xG faced | `Prevented goals per 90` | −0.36 | null | null | null |
| `Penalties taken` | penalties taken | **`Penalty conversion, %`** — the only percentage in the universe whose denominator is an accumulator rather than a per-90 rate | 0 | 0 | 0 | 0 |

### 4.2 The percentage → denominator map, all 24

The existing `partner()` rule: strip `, %`, strip a leading `Accurate ` / `Successful `, strip a
trailing ` won`, then look for `<base> per 90` — with **five explicit specials**.

| Percentage | Denominator | |
|---|---|---|
| `Accurate passes, %` | `Passes per 90` | |
| `Accurate short / medium passes, %` | `Short / medium passes per 90` | |
| `Accurate long passes, %` | `Long passes per 90` | |
| `Accurate forward passes, %` | `Forward passes per 90` | |
| `Accurate back passes, %` | `Back passes per 90` | |
| `Accurate vertical passes, %` | `Vertical passes per 90` | |
| `Accurate progressive passes, %` | `Progressive passes per 90` | |
| `Accurate passes to final third, %` | `Passes to final third per 90` | |
| `Accurate passes to penalty area, %` | `Passes to penalty area per 90` | |
| `Accurate through passes, %` | `Through passes per 90` | |
| `Accurate smart passes, %` | `Smart passes per 90` | |
| `Accurate crosses, %` | `Crosses per 90` | |
| `Accurate crosses from left flank, %` | `Crosses from left flank per 90` | |
| `Accurate crosses from right flank, %` | `Crosses from right flank per 90` | |
| `Successful dribbles, %` | `Dribbles per 90` | |
| `Duels won, %` | `Duels per 90` | |
| `Defensive duels won, %` | `Defensive duels per 90` | |
| `Offensive duels won, %` | `Offensive duels per 90` | |
| `Aerial duels won, %` | `Aerial duels per 90` | |
| `Shots on target, %` | `Shots per 90` | **special** |
| `Goal conversion, %` | `Shots per 90` | **special** |
| `Save rate, %` | `Shots against per 90` | **special** |
| `Penalty conversion, %` | `Penalties taken` | **special** |
| `Direct free kicks on target, %` | `Direct free kicks per 90` | **special** |

Reconstruction, per the frozen rule: `den = partner × minutes/90` (or the accumulator itself),
`num = x/100 × den`, with `den` masked wherever `x` is null, and the result
`100 · Σnum / Σden`. Measured against the true reconstructed value, minutes-weighting is off by
0.24–0.65 pp and a plain mean by 0.50–1.08 pp, which is why reconstruction is used.

### 4.3 Denominators the recommended sets need that are not themselves recommended inputs

| Column | Position | Denominator for | Why it is not an input |
|---|---|---|---|
| `Short / medium passes per 90` | GK | `Accurate short / medium passes, %` | Arithmetic identity with the two pass-length columns already held |
| `Offensive duels per 90` | DEF | `Offensive duels won, %` | r 0.942 with the recommended `Dribbles per 90` |
| `Duels per 90` | MID | `Duels won, %` | Provider composite — the sum of the three duel volumes |
| `Through passes per 90` | MID | `Accurate through passes, %` | Excluded on comparability (§5); the accuracy rate drifts only 0.32 sd and is recommended |

### 4.4 Two aggregation rules that are easy to get wrong

1. **`Average long pass length, m` must be weighted by long-pass volume**, not total pass volume.
   The correction is already in the methodology (§10.3) and is applied in every measurement in
   this document. `Average pass length, m` keeps total-pass weighting and is in no set.
2. **Per-90 and possession-adjusted metrics aggregate as `Σ(x·min) / Σ(min where x is non-null)`**
   — minutes-weighted, never an arithmetic mean of club rows. Against a plain mean this agrees at
   r 0.988–0.997 for most metrics but diverges exactly where it matters: `Save rate, %` at
   r 0.938–0.955.

---

## 5. Historical comparability across 2015–2025 — the complete picture

Season means were measured for all 85 metrics on all four positions and expressed in position-sd
units. **Four metrics fail comparability outright.**

| Metric | What was measured | Where it ends up |
|---|---|---|
| **`Smart passes per 90`** | MID season means **1.690 → 0.118** (−93%), range **2.50 sd**, with a 0.99 sd step at 2016 alone. DEF 0.796 → 0.032 (2.66 sd). FWD 1.312 → 0.097 (2.35 sd). A monotone collapse on every position | **MID only** (it is also a destination target), **season-normalized form mandatory** |
| **`Accurate smart passes, %`** | Non-null coverage falls **MID 0.990 → 0.710**, **DEF 0.965 → 0.374**, **FWD 0.982 → 0.619** — the denominator is disappearing | **Excluded everywhere.** The most independent percentage in the universe (R² 0.019–0.029) and unusable |
| **`Through passes per 90`** | MID 1.143 → 0.420 (1.22 sd), FWD 0.816 → 0.216 (1.29 sd), concentrated after 2020 | **MID denominator only** |
| **`Accelerations per 90`** | Range 0.96 sd (DEF) to 1.27 sd (FWD), with the largest step at **2024** | **Excluded everywhere**, despite R² 0.53–0.57 |

This confirms and extends the flag already on the destination target `Smart passes per 90`
(`STRUCTURAL_BREAK_LOW_COMPARABILITY`, break at 2017, `B5_DRIFT_TAXONOMY.csv`): the break is not a
single step at 2017 but a continuous eleven-season collapse, visible on all four positions.

### 5.1 The 2016 defensive-action step

Every defensive-action metric steps down together between 2015 and 2016 and then declines
steadily. DEF season means:

| Metric | 2015 | 2016 | 2025 | range |
|---|---:|---:|---:|---:|
| `Interceptions per 90` | 6.248 | 5.539 | 4.239 | **1.61 sd** |
| `PAdj Interceptions` | 8.247 | 7.406 | 5.906 | **1.40 sd** |
| `Successful defensive actions per 90` | 11.796 | 10.774 | 8.290 | **1.74 sd** |
| `Sliding tackles per 90` | 0.740 | 0.665 | 0.293 | **1.17 sd** |
| `PAdj Sliding tackles` | 0.979 | 0.891 | 0.411 | 1.09 sd |
| `Defensive duels per 90` | 7.550 | 7.189 | 5.820 | 0.94 sd |

**The possession adjustment does not remove it** — `PAdj Interceptions` drifts 1.40 sd against the
conventional form's 1.61 sd. The direction is consistent with the real tactical trend of the
period as well as with a tightening of event definitions; either way it is a level shift the raw
values carry and the season adjustment must absorb. **No metric is excluded on this ground** — but
every one of the 15 affected metrics inside the recommended sets is flagged in
`RAW_METRIC_SET_PROPOSAL.md` §7.1.

---

## 6. What this inventory does not do

It does not select, finalize or propose any metric set. The recommendation lives in
`RAW_METRIC_SET_PROPOSAL.md` and is itself pending your approval. No methodology document has been
modified: `PRE_MODEL_RESEARCH_DESIGN.md`, `PROFESSIONAL_POOL_CONCEPTUAL_EXPANSION.md`,
`FEATURE_ENGINEERING_REVIEW.md` and `PROFESSIONAL_LEVEL_INDEX_METHODOLOGY.md` are unchanged. No
dataset has been rebuilt, no feature generated, no model trained, no paid API called.

### 6.1 One thing that is outside this universe

Combined Data's 142 columns are the Wyscout performance export plus the Transfermarkt and
SofaScore join keys. **Physical and speed data are not part of this universe** — they live in the
separate `speed_enrichment` and physical-running artifacts, at a different grain and a different
population, and no decision in this inventory or the proposal touches them.

---

## 7. Provenance

| | |
|---|---|
| Substrate | `Combined Data_2026-09-01` — 1,327 competition-season files matching the approved 131-competition scope, 632,231 league-season rows for 2015–2025, all 142 columns, identical layout verified file by file |
| Consolidation | Frozen Part-A/A6 rules at the player × season grain — 15 accumulators summed with `min_count=1`, 58 per-90/PAdj minutes-weighted, 24 percentages by denominator reconstruction through the partner map with its five specials, 2 volume-weighted averages (`Average long pass length, m` weighted by long-pass volume), `clean_sheet_rate` derived |
| Position assignment | The population-compatible mapping (`AMF`/`LAMF`/`RAMF` → MID); 5,098 of 591,427 player-seasons unresolved (0.86%) and excluded |
| Eligibility | ≥450 minutes in the season |
| Tier source | `league_characteristics.csv`, 100% of competitions resolved |
| Destination targets | `live/MODEL_REGISTRY_B61.csv` — 40 rows = 36 metric targets + 4 `__PL__` (excluded) |
| Statistics | Non-null rate, exact-zero mass and median per position, per season and per tier; season-mean range and largest single-season step in position-sd units; multiple R² of each metric against each position's recommended set; pairwise \|r\| |
| Not used | No target label, no predictive performance, no model fit of any kind |
