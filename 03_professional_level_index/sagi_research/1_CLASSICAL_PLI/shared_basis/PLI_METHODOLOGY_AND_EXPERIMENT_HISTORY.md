# Professional Level Index: methodology and experiment history

**State of the project on 2026-12-24, about 12:00.** This document covers the classical index, the first LLM experiment, and the second LLM experiment that is being prepared.

**How it was made.** From the project's code, configuration, decision logs, reports, saved prompts and results. No scoring model was run and no API request was sent. Four read-only checks were made for this document and are marked **[checked]**:

- the saved classical and LLM scores and the frozen code still match their SHA-256 freezes, and so do the Phase 1 and V3 data files
- the worked example in section 2.13 was recalculated from the raw metrics and gives the stored score
- sub-position counts and the combined V3 tables were counted from the V3 files, because no project report contains them
- the prompts quoted below equal the text the code produces

Paths are relative to `HANDOVER_SAGI_PL_RESEARCH/`. `file.py:72` means line 72. Codes such as D15, L22 and E20 are entries in the decision logs:

| Codes | Log |
|---|---|
| D, F, R, A | `PL_CLASSICAL_DEVELOPMENT_STEP/CLASSICAL_DECISIONS.md` |
| V | `PL_CLASSICAL_DEVELOPMENT_STEP/_v2_archive/CLASSICAL_DECISIONS.md` |
| L | `PL_LLM_DEVELOPMENT_STEP/LLM_DECISIONS.md` |
| E | `PL_EVALUATION_STEP/EVAL_DECISIONS.md` |
| F1–F18 "flaw" | `PLI_FLAWS_REGISTER.md` (always written "flaw F…" here, to separate them from the classical fixes F1–F2) |

"The plan" is `PROFESSIONAL_LEVEL_INDEX_METHODOLOGY.md` (2026-12-18), and "§" refers to its sections unless stated otherwise.

## Contents

1. [Research objective and data](#1-research-objective-and-data)
2. [Classical Professional Level Index](#2-classical-professional-level-index)
3. [LLM index: previous experiment](#3-llm-index-previous-experiment)
4. [LLM index: new experiment](#4-llm-index-new-experiment)
5. [Timeline and decisions](#5-timeline-and-decisions)
6. [Current status](#6-current-status)

---

## 1. Research objective and data

### 1.1 What the index measures

The Professional Level Index (PLI) is defined in §1.1 as "the professional standard of football that player demonstrated in that season, expressed on a 0–100 scale whose meaning does not depend on the competition he played in".

- One score belongs to one **player-season**, not to a player's career.
- The scale is defined **within a positional group**. A goalkeeper's 60 and a forward's 60 are not claimed to be equal.
- It is not a league ranking, a percentile within a league, a prediction, or an estimate of market value.
- **There is no true score to compare with.** All evaluation is therefore indirect: repeatability, coherence, and relations with outside information.

Two methods are built separately and then compared: a statistical ("classical") index and an index in which a large language model scores a statistical profile.

### 1.2 The 0–100 scale (§7.1)

| Range | Meaning |
|---|---|
| 90–100 | Among the very best in the world in the position |
| 75–90 | Elite |
| 60–75 | Established high level |
| 45–60 | Typical senior professional |
| 30–45 | Marginal or rotational, or below the standard of his own environment |
| 0–30 | Below the standard required to compete in the eligible population |

The plan sets no target distribution. The two methods reach the scale differently: the classical index through fixed anchor points (section 2.11), the LLM through these verbal descriptions.

### 1.3 Data

Source: Wyscout season exports, `Combined Data_2026-09-01/`. Rules: `DATA_CONSTRUCTION.md`. Code: `pli/build_population.py`, `pli/phase1.py`. Results: `pli/data/BUILD_REPORT.txt`, `pli/data/PHASE1_REPORT.md`.

| Step | Count |
|---|---|
| Source files, in scope | 2,043, of which 1,290 |
| In-scope rows | 632,231 |
| Players after the identity rules | 162,095 |
| Spells (player × club × competition × season) | 629,633 |
| Player-seasons with 450+ minutes | 427,782 (112,159 players) |
| **Scoreable: position also resolved** | **427,558 player-seasons, 111,935 players** |

- **Competitions:** 131 senior competitions in 79 countries, each with a hand-assigned tier from 1 (strongest) to 8 (`reference/leagues.csv`).
- **Seasons:** 2015–2025, labelled by starting year. 2026 is excluded because it was incomplete.

| Tier | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Player-seasons | 20,462 | 25,650 | 30,072 | 59,181 | 55,318 | 92,037 | 83,010 | 61,828 |

| Season | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Player-seasons | 21,282 | 29,023 | 33,296 | 35,290 | 38,138 | 40,757 | 45,711 | 46,453 | 45,987 | 45,796 | 45,825 |

| Group | Player-seasons | Metrics | Includes |
|---|---|---|---|
| GK | 33,782 | 21 | goalkeepers |
| DEF | 160,806 | 71 | centre-backs, full-backs, wing-backs |
| MID | 125,738 | 71 | defensive, central, attacking and wide attacking midfielders |
| FWD | 107,232 | 68 | wingers, centre-forwards |

The four sets contain 231 assignments of 81 distinct metrics (`reference/metric_sets.md`).

### 1.4 Eligibility

**Competitions** needed at least 60 metrics complete on 95% of rows, at least 1,500 player-seasons with 450+ minutes, and at least five seasons. 131 of 190 senior competitions passed. Youth competitions and four development competitions were excluded.

**Player-seasons** needed:

1. a competition among the 131 and a season from 2015 to 2025
2. a valid identity (218 unresolvable Wyscout ids were removed)
3. at least 450 minutes in the eligible competitions
4. a resolved positional group; 224 player-seasons failed this

**Aggregation.** A player with several clubs in a season has one row. Totals are summed, per-90 values are weighted by minutes, and percentages are rebuilt from attempts and successes. Competition and tier come from the spell with the most minutes (`DATA_CONSTRUCTION.md` §6).

**Three traps when rebuilding the data:** the `Competition` column is not the competition of the file; `Team` is the latest club, so `Team within selected timeframe` must be used; negative Wyscout ids are real players.

### 1.5 Development, calibration and evaluation groups

Players, not player-seasons, were split, so one player never appears in two groups. Code: `pli/phase1.py:109`. Output: `pli/data/PARTITIONS.parquet`.

| Group | Players | Player-seasons | Used for |
|---|---|---|---|
| Development | 67,073 (59.9%) | 254,923 | Fitting parameters, choosing configurations, LLM pilots and references |
| Calibration | 22,324 (19.9%) | 85,584 | Fixing the classical 0–100 mapping |
| Evaluation | 22,538 (20.1%) | 87,051 | Comparison of the final indices |

Goalkeepers of tiers 1–3 have a larger evaluation share (39.9%, 23.9%, 22.3%), because few exist. The development group was split again inside the classical work into a fitting part and a holdout part.

### 1.6 Economic information and independence (§5)

**Market value, transfer fees, wages and contract data may not build, calibrate, select or optimise either index.** An earlier operational level score is also barred. Market value was opened only after both freezes, as one of several outside comparisons.

**The methods are independent of each other.** The LLM never receives classical blocks, weights, scores or calibration. Both may use the same facts: raw metrics, minutes, position, tier and descriptive percentiles.

| Safeguard | Location |
|---|---|
| Blocks economic columns and locks evaluation rows until the classical freeze exists | `pli/classical/data_access.py:29` |
| Stops LLM code from reading classical outputs or economic columns | `pli/llm/common.py:41` |
| Checks every LLM request for forbidden terms, player name and club | `pli/llm/prompts.py:220` |
| Flags economic language in LLM answers | `pli/llm/prompts.py:243` |

**One later change must be reported.** Market value now influences *which players* are in the V3 evaluation sample (section 4.1). It is still never shown to a model or used to fit one.

---

## 2. Classical Professional Level Index

**Status: frozen on 2026-12-23**, `classical_sha256 68bd05f4…` (`PL_CLASSICAL_DEVELOPMENT_STEP/FREEZE.json`). Summary: `PL_CLASSICAL_DEVELOPMENT_STEP/PHASE2_SUMMARY.md`. Code: `pli/classical/`.

### 2.1 The process at a glance

```
raw metrics
  → 2.1 transform and set direction
  → 2.2 cap, standardise within league-season-position, combine into ability blocks
  → 2.3 shrink each block toward a typical value, more when minutes are few
  → 2.4 add a league-strength offset to each block
  → 2.5 weighted average of the blocks (latent score)
  → 2.6 map to 0–100, with a 90% interval
  → 2.7 freeze, then score all rows
```

| Step | Input | Output (in `PL_CLASSICAL_DEVELOPMENT_STEP/`) | Code |
|---|---|---|---|
| 2.1 | `pli/data/POPULATION.parquet` | `2.1/INDICATORS_T.parquet`, `INDICATORS_SPEC.csv` | `pli/classical/step2_1_indicators.py:117` |
| 2.2 | 2.1 | `2.2/BLOCK_SCORES.parquet`, `BLOCKS.csv`, `CAPS.csv`, `STANDARDISATION_CELLS.parquet` | `pli/classical/step2_2_blocks.py:162` |
| 2.3 | 2.2 | `2.3/SHRUNK_BLOCKS.parquet`, `RELIABILITY.csv`, `PRIOR_MEANS.csv` | `pli/classical/step2_3_reliability.py:42` |
| 2.4 | 2.2, 2.3 | `2.4/CONTEXT_EFFECTS.csv`, `CONTEXT_DIAGNOSTICS.csv` | `pli/classical/step2_4_context.py:93` |
| 2.5 | 2.3, 2.4 | `2.5/WEIGHTS.csv`, `CONFIG_METRICS.csv`, `SELECTED.json`, `PERTURBATION.csv` | `pli/classical/step2_5_weights.py:94` |
| 2.6 | 2.5, calibration rows | `2.6/MAPPING.csv` | `pli/classical/step2_6_mapping.py:19` |
| 2.7 | everything above | `2.7/PLI_CLASSICAL.parquet` | `pli/classical/step2_7_freeze_score.py:153` |

Steps 2.1–2.5 are fitted on development players and step 2.6 on calibration players.

### 2.2 Preprocessing and eligibility

Eligibility is described in section 1.4. Two rules matter for the calculation:

- **A percentage without attempts is undefined, not zero.** It stays missing and gets no weight.
- **A block needs at least half of its possible weight** (Σw ≥ 0.5), otherwise it is missing and the composite uses the remaining blocks.

52 goalkeeper rows have no usable metric and therefore no score.

### 2.3 Feature selection by position

**Method.** Every approved metric gets a direction: +1 (higher is better), −1 (lower is better) or 0 (describes style, role or exposure, so it is not scored). Only directed metrics enter the index. For goalkeepers, team-dependent results such as conceded goals are also left out (D6).

| Group | +1 / 0 / −1 | Scored metrics | Descriptive only |
|---|---|---|---|
| GK | 11 / 9 / 1 | 10 | 11 |
| DEF | 54 / 15 / 2 | 56 | 15 |
| MID | 54 / 15 / 2 | 56 | 15 |
| FWD | 51 / 16 / 1 | 52 | 16 |

**Why.** Counting crosses or long passes as quality would reward a style. The directions are football judgement, not estimates. Code: `DIRECTION`, `pli/classical/step2_1_indicators.py:38`; `GK_DIRECTION`, `pli/classical/step2_1_indicators.py:86`.

### 2.4 Transformation and normalisation

**Percentages** become a log-odds value that is pulled toward the average when attempts are few:

```
n = attempts per 90 × minutes / 90          s = percentage / 100 × n
T = log( (s + 2·p0) / (n − s + 2·(1 − p0)) )     p0 = pooled development success rate
```

**Per-90 rates** use the identity, square root or log(x + c), where c is half the median positive value. The option with the smallest absolute skew is chosen, but only if it lowers the skew by at least 0.25.

**Then each metric is:**

1. multiplied by its direction
2. capped at the 0.5th and 99.5th development percentiles
3. standardised: `z = (T − mean) / SD`

The mean and SD come from development players with 900+ minutes in the same **competition, season and position**. A cell needs 20 players; otherwise adjacent seasons, then the competition's full history, are used (`pli/classical/step2_2_blocks.py:38`).

**Why.** Three successes from three attempts should not equal 90 from 90. Standardising within the league separates "how good among his peers" from "how strong are the peers", which step 2.4 handles.

### 2.5 Professional ability blocks

A block is a weighted mean of its standardised metrics, standardised again within the same cell:

```
block = Σ w·z / Σ w        w = 1 for rates
                           w = min(1, attempts / median development attempts) for percentages
```

| Block | Metrics |
|---|---|
| **GK** Shot-stopping (2) | Save rate; Prevented goals |
| **GK** Command of area (4) | Exits; Aerial duels; Aerial duels won %; Successful defensive actions |
| **GK** Distribution (4) | Accuracy of all, short/medium, long and vertical passes |
| Finishing (8; FWD 9) | Goals; Non-penalty goals; Head goals; xG; Shots; Shots on target %; Goal conversion %; Touches in box; FWD also Penalty conversion % |
| Chance creation (17) | xA; Assists; Key passes; Shot assists; Second and third assists; Smart passes and accuracy; Through passes and accuracy; Deep completions; Passes to penalty area and accuracy; Cross accuracy (all, left, right); Deep completed crosses |
| Circulation (8) | Passes; Received passes; Forward passes; Accuracy of all, short/medium, long, forward and back passes |
| Progression (8) | Vertical, progressive and final-third passes with their accuracy; Progressive runs; Accelerations |
| Carrying and 1v1 (4) | Dribbles; Successful dribbles %; Offensive duels won %; Successful attacking actions |
| Defending (6; FWD 2) | PAdj interceptions; PAdj sliding tackles; not FWD: Interceptions, Sliding tackles, Shots blocked, Successful defensive actions |
| Duelling (3) | Duels won %; Defensive duels won %; Aerial duels won % |
| Discipline (2; FWD 1) | Fouls; not FWD: Yellow cards |

Source: `2.2/BLOCKS.csv`.

**The blocks are football categories, not statistically confirmed factors.** A confirmatory factor analysis fitted poorly for outfield players:

| | GK | DEF | MID | FWD |
|---|---|---|---|---|
| CFI (0.95 is usually called good) | .942 | .435 | .497 | .504 |
| RMSEA (below .06–.08 is usually called good) | .064 | .163 | .155 | .144 |
| SRMR | .049 | .179 | .153 | .117 |

The blocks were kept as *formative*: the metrics define the ability, rather than being symptoms of one hidden trait. The misfit is reported, not hidden (`2.2/` report, D9).

### 2.6 Playing time: reliability and shrinkage

```
R(m) = m / (m + k)                         m = minutes, k = fitted per position and block
S = μ + R(m) · (z − μ)                     μ = mean of players in the same playing-time band
posterior SD = √( σ² · (1 − R(m)) )        σ² = true variance between players
```

`k` and the season-to-season stability ρ are estimated from development players in consecutive seasons (`pli/classical/step2_3_reliability.py:18`). A large `k` means that the block is noisy.

- Median reliability is 0.55 at 900 minutes and 0.71 at 1,800.
- **Highest:** Carrying and 1v1 for defenders (0.94 at 1,800 minutes).
- **Lowest:** goalkeeper Shot-stopping (0.034 at 1,800 minutes, k = 50,946). One season says almost nothing stable about it.

**Why.** Few minutes should lead to a cautious estimate and a wider interval, rather than an extreme score.

### 2.7 League strength and competitive context

Within-league scores cannot be compared across leagues. The correction is learned from players in consecutive seasons, especially those who changed league. Because the same player is compared with himself, his ability cancels out:

```
z_B − z_A = δ_A − δ_B + age band + β·Δlog(minutes) + γ·z_A + error
```

`A` and `B` are consecutive seasons and `δ` is the strength of the environment. If a player's within-league score falls after a move, the new league is stronger. The adjusted block is `S + δ`. Pairs are weighted by their reliability. Code: `pli/classical/step2_4_context.py:45`.

| Option | League correction |
|---|---|
| C0 | None |
| C1 | One offset per tier |
| C2 | Predicted from league characteristics (goals, passing, duels, ages, minutes) |
| **C3** | One offset per league and period (2015–18, 2019–21, 2022–25), with period changes strongly restricted. **Used for DEF, MID, FWD** |
| C4 | A precision-weighted mix of C3 and C2 |

- **Evidence:** about 29,700 league changes (DEF 11,771, FWD 7,878, MID 8,047, GK 2,008).
- **Size:** tier 1 minus tier 8 is largest for Progression (DEF 1.91, MID 1.84 within-league SDs).
- **Uncertainty:** controlling for age, minutes and starting level leaves 5% (GK Shot-stopping) to 98% of the raw tier effect. Four blocks keep less than 55%. Part of the effect therefore reflects who moves, not league strength alone.

### 2.8 Goalkeepers

Goalkeepers use three blocks and, since D17, **tier offsets (C1)** instead of league offsets (C3).

**What went wrong.** In 13 of 131 leagues the C3 offset rested on fewer than five goalkeeper moves. The Uzbek Super League had one, which produced an offset of +1.51 and a mean goalkeeper score of 99.2.

| Holdout error for goalkeeper moves (under W3) | C0 | C1 | C2 | C3 | C4 |
|---|---|---|---|---|---|
| 587 moves | .0530 | **.0529** | .0550 | .0847 | .0550 |

After the correction the Uzbek mean is 39.6 and league means range from 34.7 to 58.1 (`PL_EVALUATION_STEP/4.7/STEP_4_7_REPORT.md`). Outfield scores did not change.

**Two departures from rule D15:** context is now chosen per position, and the tie between C0 and C1 was not given to the simpler C0. The fault was also noticed after the first evaluation results were known. Those results were not used to choose the correction, but the change is not blind.

**Goalkeeper scores remain weak.** The median 90% interval is 48.6 points wide even above 2,700 minutes. Report goalkeepers separately.

### 2.9 Weights and composite

```
latent = Σ w_b · (S_b + δ_b) / Σ w_b
SE²    = Σ w_b² · ( posterior SD_b² + SE(δ_b)² ) / (Σ w_b)²
```

Sums run over the available blocks. Code: `pli/classical/composite.py:72`.

**Selected weights: W2, a football prior** set by judgement (`pli/classical/composite.py:10`).

| Block | DEF | MID | FWD |
|---|---|---|---|
| Finishing | .06 | .10 | .32 |
| Chance creation | .08 | .16 | .18 |
| Circulation | .12 | .16 | .08 |
| Progression | .14 | .18 | .10 |
| Carrying and 1v1 | .06 | .10 | .14 |
| Defending | .22 | .12 | .05 |
| Duelling | .22 | .10 | .08 |
| Discipline | .10 | .08 | .05 |

GK: Shot-stopping .55, Command of area .20, Distribution .25.

### 2.10 Alternatives tested and why C3 + W2 was selected

All 5 contexts × 5 weightings were built and compared on **development holdout** players only. Evaluation players and market value were not used.

| Weighting | Idea |
|---|---|
| W1 | Equal |
| **W2** | Football prior |
| W3 | Football prior, reduced for correlated blocks |
| W4 | By reliability |
| W5 | One statistical factor |

**Rule D15, fixed in advance:**

1. **Context:** the lowest error in predicting score changes of league movers, under W3. Within 2%, the simpler option wins.
2. **Weights:** the highest season-to-season stability of players who stayed in their league, if scores inside a league still spread enough. W3 is kept if it is within 0.01 of the best.

| Context (under W3) | C0 | C1 | C2 | **C3** | C4 |
|---|---|---|---|---|---|
| Mover error (lower is better) | .1562 | .1171 | .1301 | **.1141** | .1120 |

| Weighting (under C3) | W1 | **W2** | W3 | W4 | W5 |
|---|---|---|---|---|---|
| Stability (higher is better) | .7067 | **.7092** | .6711 | .7089 | .6762 |
| Within-league agreement with raw core metrics (reported only) | .482 | **.701** | .747 | .397 | .363 |

C4 had the lowest error, but C3 was within 2% and is simpler. W2 had the highest stability, although its lead over W4 is only .0003. **Changing the weights at random** (500 draws) left the ranking similar: the median Spearman was .974–.988 under W2.

Source: `2.5/CONFIG_METRICS.csv`; rule in `pli/classical/step2_5_weights.py:94`.

**An eight-group version (v2) was also built**, with GK, CB, FB/WB, DM, CM, AM, winger and striker. In its award check it placed more Ballon d'Or nominees in the top 10% of tier 1 regulars (58% against 51%). The researcher chose the four-group version on 2026-12-20 (A1), and it was rebuilt byte for byte (A2). Evidence: `_v2_archive/PHASE2_SUMMARY.md`, `_v2_archive/2.8/`.

### 2.11 Calibration to 0–100

A smooth, always-increasing curve (monotone PCHIP) runs through four anchors per position, calculated on **calibration** players. Beyond the end anchors it continues as a straight line, and the result is cut to 0–100. Code: `pli/classical/composite.py:103`.

| Score | Anchor | GK | DEF | MID | FWD |
|---|---|---|---|---|---|
| 30 | 5th percentile of all player-seasons | −.3520 | −.6276 | −.8444 | −.8898 |
| 52.5 | Median regular (1,800+ minutes) | .0844 | .0774 | .1287 | .1456 |
| 67.5 | Median tier 1 regular | .1901 | .3970 | .6959 | .7089 |
| 90 | 99th percentile of tier 1 regulars | .5523 | 1.3044 | 1.7160 | 1.5998 |

**Consequence:** the average and spread of classical scores follow largely from these chosen anchors. They are not evidence that the scale is right.

### 2.12 Uncertainty

The 90% interval is `latent ± 1.645 · SE`, passed through the same curve. Median width above 2,700 minutes:

| MID | FWD | DEF | GK |
|---|---|---|---|
| 9.9 | 14.1 | 19.9 | 48.6 |

It covers playing-time noise and uncertainty in the league offsets. It does **not** cover the choice of blocks, weights, tiers or anchors, so real uncertainty is larger.

### 2.13 Worked example

**[checked]** A real development player-season, shown by its id `TM123682`: centre-forward, 31, Premier League (tier 1), 2022, 2,033 minutes, 31 matches. All parameters come from the saved files.

**Step 1. Transform the Finishing metrics**

- Goals per 90 = 0.80 → log(0.80 + 0.125) = −0.078
- Shots on target = 52.94%. Attempts = 3.01 × 2,033 / 90 = 67.99 and successes = 36.00. With p0 = .4012: log(36.80 / 33.20) = 0.103

**Step 2. Cap and standardise against 52 Premier League forwards of 2022**

| Metric | Raw | T (capped) | League mean | League SD | z |
|---|---|---|---|---|---|
| Goals per 90 | 0.80 | −0.078 | −0.988 | 0.476 | 1.913 |
| Non-penalty goals per 90 | 0.66 | −0.255 | −1.062 | 0.466 | 1.732 |
| Head goals per 90 | 0.13 | 0.361 | 0.146 | 0.167 | 1.284 |
| xG per 90 | 0.80 | 0.878 (cap; was 0.894) | 0.538 | 0.136 | 2.494 |
| Shots per 90 | 3.01 | 1.735 | 1.395 | 0.246 | 1.382 |
| Shots on target, % | 52.94 | 0.103 | −0.313 | 0.396 | 1.050 |
| Goal conversion, % | 26.47 | −1.041 | −1.964 | 0.717 | 1.287 |
| Touches in box per 90 | 5.05 | 5.050 | 3.706 | 1.179 | 1.141 |
| Penalty conversion, % | 100 | 2.277 | 1.501 | 0.778 | 0.997 |

All weights are 1 here, because attempts exceed the median. The mean z is 1.476. Standardised again: (1.476 + 0.034) / 0.760 = **1.985**.

**Step 3. Shrink for playing time.** R = 2,033 / (2,033 + 1,853) = 0.523. S = 0.136 + 0.523 × (1.985 − 0.136) = **1.103**.

**Step 4. Add league strength.** Premier League, 2022–25, Finishing: δ = 1.191. Adjusted = **2.295**.

**Step 5. Repeat for every block and combine**

| Block | z | R | S (shrunk) | δ | S + δ | Weight | Contribution |
|---|---|---|---|---|---|---|---|
| Finishing | 1.985 | .523 | 1.103 | 1.191 | 2.295 | .32 | .7343 |
| Chance creation | −1.161 | .725 | −0.805 | 0.954 | 0.148 | .18 | .0267 |
| Circulation | −2.052 | .887 | −1.814 | 0.866 | −0.948 | .08 | −.0758 |
| Progression | −1.634 | .892 | −1.450 | 0.777 | −0.673 | .10 | −.0673 |
| Carrying and 1v1 | −1.047 | .883 | −0.917 | 0.689 | −0.227 | .14 | −.0318 |
| Defending | −2.004 | .738 | −1.485 | 0.019 | −1.466 | .05 | −.0733 |
| Duelling | −1.519 | .664 | −0.999 | 0.357 | −0.642 | .08 | −.0514 |
| Discipline | 0.354 | .793 | 0.297 | 0.374 | 0.671 | .05 | .0336 |
| **Latent score** | | | | | | 1.00 | **.4950** |

**Step 6. Map to 0–100.** .4950 lies between the forward anchors .1456 (52.5) and .7089 (67.5). The curve gives **61.7**.

**Step 7. Interval.** SE = .1907, so the latent range .181 to .809 maps to **53.4–70.1**.

The stored values are 61.73, 53.37 and 70.08, and the recalculation agrees to within 0.0001. In words: finishing far above his league peers, almost everything else below them, in a strong league. The result is "established high level".

### 2.14 Verification and results

- The final scoring code recalculates everything from raw metrics. It agreed with the step-by-step outputs on 340,507 rows; the largest score difference was 0.00007.
- 427,506 of 427,558 rows are scored.

Median scores of development and calibration players:

| Position | T1 | T8 |
|---|---|---|
| DEF | 64.9 | 40.6 |
| MID | 64.3 | 41.0 |
| FWD | 62.1 | 40.7 |
| GK | 53.5 | 35.8 |

Evaluation results are given together with the LLM's in section 3.8.

### 2.15 Deviations from the plan and known weaknesses

| Topic | What was done | Reference |
|---|---|---|
| Scale | Anchored on population percentiles, which ties it to the population | Flaw F3 |
| Final version | Award results of v1 and v2 had been seen before v1 was finally chosen | Flaw F5, A1–A3 |
| Goalkeepers | Weak index, included in pooled results; D17 changed it after the evaluation | Flaw F6, D17 |
| Selection criteria | Mover error and stability were used instead of the plan's §9.1b, §9.2 and §9.4 | Flaw F14 |
| Transfer model | A change of role is not controlled for | Flaw F15 |
| Order of steps | League offsets were estimated on scores before shrinkage | Flaw F16 |
| Two bugs, both fixed before the freeze | Stability was missing for all options, so W1 was first picked by list order (F1). Offset errors were about ten times too large (F2) | Fixes F1, F2 |

---

## 3. LLM index: previous experiment

**Status: completed and frozen on 2026-12-23**, `llm_sha256 24985fd1…`, configuration `baseline` (`PL_LLM_DEVELOPMENT_STEP/LLM_FREEZE.json`). Code: `pli/llm/`. All requests and answers: `pli/llm_calls/`.

> `PL_LLM_DEVELOPMENT_STEP/PHASE3_SUMMARY.md` still describes the superseded first version (`eaee1a97…`, with reference profiles). Use `LLM_FREEZE.json` and L22–L27 for the current one.

### 3.1 Why a sample and not the whole population

**Stated in the plan (§8.3).** The classical index scores all 427,558 player-seasons because that is "inexpensive". Both methods score the same evaluation observations, "which is what licenses paired comparison". The comparison therefore needs a shared, well-designed sample, not everyone.

**Supporting reasons:**

- **Representation by design.** The sample is balanced over position and tier, and weights restore the population mix. Adding more players mainly narrows the error margins.
- **Independence.** 80% of players belong to the development and calibration groups, which were used to build the classical index or set its scale. Scoring them would not add independent evaluation evidence.
- **Cost and time.** Each LLM score needs separate paid calls. At the measured average of $0.00014 per call, two calls for everyone would be about 855,000 calls and $120 (my estimate for this document, not a project figure). With Haiku this is affordable, so cost alone does not explain the choice. The plan was written before a model was chosen, and Sonnet would have cost far more: about $80 for the main runs instead of $4 (L19).

### 3.2 Sample

5,634 player-seasons from **4,500 players**, all from the evaluation group (`pli/data/SAMPLE.parquet`, `pli/phase1.py:194`, `pli/phase1.py:352`):

- **Core:** 4,500 players, one season each. Balanced by position and tier, and spread over age, minutes and season. All 131 leagues appear. Used for cross-sectional results.
- **Trajectories:** 300 of these players (75 per position) with 4–5 consecutive seasons, which adds 1,134 player-seasons. Used only for development over time.

| season | core | extra trajectory seasons | all scored |
|---|---|---|---|
| 2015 | 258 | 39 | 297 |
| 2016 | 322 | 65 | 387 |
| 2017 | 356 | 88 | 444 |
| 2018 | 377 | 113 | 490 |
| 2019 | 402 | 139 | 541 |
| 2020 | 424 | 132 | 556 |
| 2021 | 462 | 161 | 623 |
| 2022 | 480 | 140 | 620 |
| 2023 | 473 | 120 | 593 |
| 2024 | 475 | 87 | 562 |
| 2025 | 471 | 50 | 521 |
| **total** | 4,500 | 1,134 | 5,634 |

| position | core | extra trajectory seasons | all scored |
|---|---|---|---|
| DEF | 1,200 | 304 | 1,504 |
| FWD | 1,200 | 250 | 1,450 |
| GK | 900 | 274 | 1,174 |
| MID | 1,200 | 306 | 1,506 |
| **total** | 4,500 | 1,134 | 5,634 |

| tier | core | extra trajectory seasons | all scored |
|---|---|---|---|
| 1 | 563 | 148 | 711 |
| 2 | 563 | 152 | 715 |
| 3 | 563 | 141 | 704 |
| 4 | 562 | 166 | 728 |
| 5 | 562 | 132 | 694 |
| 6 | 562 | 149 | 711 |
| 7 | 562 | 136 | 698 |
| 8 | 563 | 110 | 673 |
| **total** | 4,500 | 1,134 | 5,634 |

### 3.3 Model and API configuration

| Setting | Value | Location |
|---|---|---|
| Model | `claude-haiku-5-5` | `pli/llm/prompts.py:15` |
| Interface | Message Batches API, up to 4,000 requests per batch | `pli/llm/api.py:97` |
| Effort / max output | `medium` / 3,000 tokens | `pli/llm/prompts.py:17` |
| Sampling | default; the model accepts no other temperature | L11 |
| Prompt version | `v2-2026-12-20`, system prompt cached | `pli/llm/prompts.py:18` |
| Output | Structured JSON | `pli/llm/prompts.py:27` |
| Failed answers | Sent once more as a separate, logged run | `pli/llm/api.py:141` |

### 3.4 Prompt

Complete copy: `LLM_PROMPT_AUDIT/01_CURRENT_PROMPT.md`. Eight real requests with answers: `LLM_PROMPT_AUDIT/02_EXAMPLE_REQUESTS.md`. Code: `pli/llm/prompts.py:71`, `pli/llm/prompts.py:167`.

**System prompt** (the four positional versions differ only at `{GROUP}`):

````text
You are an experienced professional football scout. You assess the professional level of one player-season from an anonymised statistical profile.

## What is being measured
The professional level of a player-season is the professional standard of football that player demonstrated in that season, on a 0-100 scale whose meaning does NOT depend on the competition he played in. Two players in the same positional group with the same score played to the same professional standard, whether in the Premier League or the Icelandic Besta-deild karla. It is not a league ranking, not a within-league percentile, not a prediction and not a market valuation.

## Positional group: {GROUP}
The scale is defined within this positional group.

## The scale
| Range | Professional meaning |
|---|---|
| 90-100 | Among the very best in the world in this position. |
| 75-90 | Elite professional: a leading performer in a strong competition, or an outstanding one in a mid-level competition. |
| 60-75 | Established high-level professional: a dependable regular in a competitive environment, or a standout in a weaker one. |
| 45-60 | Typical senior professional: holding down a regular place somewhere in the eligible population. |
| 30-45 | Marginal or rotational professional, or a player performing below the standard of his own environment. |
| 0-30 | Below the standard required to compete in the eligible population. |

## How to read the scale
Read each band exactly as worded and use the whole range. The bands combine two things: the standard of the environment and how the player performed and featured in it.
- Performing at about the typical level of one's own competition is NOT a reason to go below 45. The 30-45 band is for marginal or rotational players, or for players clearly below the standard of their own competition.
- A dependable regular who performs at about the typical level of a strong competition fits the 60-75 description; one who performs at about the typical level of a mid-level competition fits the 45-60 description; a standout in a weaker competition can also reach 60-75.
- Leading performers in strong competitions, and outstanding ones in mid-level competitions, belong in 75-90; 90+ is reserved for the very best in the world.
- Limited minutes, a small sample or weak metrics move a player down within or below these descriptions; strong metrics move him up.

## Competitive environment
Each of the 131 senior competitions in the study has a competitive tier from 1 (strongest) to 8 (weakest). The tier is a fixed, hand-assigned grouping of league strength:
- Tier 1 (5 competitions), e.g. La Liga (Spain), Serie A (Italy), Ligue 1 (France), Premier League (England), Bundesliga (Germany)
- Tier 2 (6 competitions), e.g. Championship (England), Brasileirão (Brazil), Süper Lig (Türkiye), Primeira Liga (Portugal), Eredivisie (Netherlands), Belgian Pro League (Belgium)
- Tier 3 (8 competitions), e.g. La Liga 2 (Spain), Argentina LPF (Argentina), MLS (USA), Liga MX (Mexico), Greek Super League (Greece), Scottish Premiership (Scotland)
- Tier 4 (17 competitions), e.g. Serie B (Italy), Colombian Primera A (Colombia), Ligue 2 (France), J1 (Japan), 2. Bundesliga (Germany), Serbian Super Liga (Serbia)
- Tier 5 (18 competitions), e.g. Brazil Serie B (Brazil), Eerste Divisie (Netherlands), Portuguese Segunda Liga (Portugal), Romanian Superliga (Romania), Bulgarian First League (Bulgaria), Egyptian Premier League (Egypt)
- Tier 6 (27 competitions), e.g. Serie C (Italy), League One (England), J2 (Japan), 3. Liga (Germany), Turkish 1. Lig (Türkiye), Peruvian Liga 1 (Peru)
- Tier 7 (28 competitions), e.g. Argentina Primera Nacional (Argentina), League Two (England), USL Championship (USA), Primera RFEF (Spain), Romanian Liga II (Romania), Polish I Liga (Poland)
- Tier 8 (22 competitions), e.g. Segunda RFEF (Spain), Ettan (Sweden), English National League (England), Polish II Liga (Poland), Norwegian 2. Division (Norway), China League One (China PR)
Statistics are produced against the opposition of the player's own competition: the same numbers mean more in a stronger environment. A strong performer in a weak competition and a modest one in a strong competition are not ranked by their environment alone.

## Input
The profile gives age, competition, season, tier, playing time, the positions played (share of the player's positional appearances) and the position-specific metrics (per 90 minutes and percentages) from event data.

## Task
Assign one overall professional level score (integer 0-100) on the scale above, weighing the evidence as you judge best. Report your confidence, a 2-4 sentence justification and the single piece of evidence that most constrained the score. Judge only from the profile: do not try to identify the player, and do not use or mention market value, transfer fees, wages, contracts or any economic information.
````

**User prompt**

````text
## Player-season to assess
- Positional group: {group}
- Age: {age}
- Competition: {competition}, season {season}
- Competitive tier: {tier} of 8
- Minutes: {minutes}; matches: {matches}; minutes per match: {minutes per match}
- Positions played: {position} {share}%, ...

| metric | value |
|---|---|
| {metric name} | {raw value, or n/a} |
...
````

**JSON output**

````json
{
  "type": "object",
  "properties": {
    "overall_score": {
      "type": "integer",
      "description": "professional level, 0-100"
    },
    "confidence": {
      "type": "string",
      "enum": [
        "low",
        "medium",
        "high"
      ]
    },
    "reasoning": {
      "type": "string",
      "description": "2-4 sentences"
    },
    "limiting_factor": {
      "type": "string",
      "description": "the single piece of evidence that most constrained the score"
    }
  },
  "required": [
    "overall_score",
    "confidence",
    "reasoning",
    "limiting_factor"
  ],
  "additionalProperties": false
}
````

| Shown to the model | Not shown |
|---|---|
| Positional group; up to three positions with shares | Name, club, nationality, height, foot |
| Age, competition, season, tier | Market value, fees, wages, awards |
| Minutes, matches, minutes per match | Classical blocks, weights, scores, calibration |
| All approved metrics as raw values | What is normal for a metric; which direction is better |

The competition and season are visible, so a player could in principle be recognised (section 3.8).

### 3.5 Number of calls and final score

- Each player-season was scored **twice**, in independent requests: 11,268 calls.
- **Final score = the mean of the two answers**, without rounding or rescaling (`pli/llm/step3_6_consistency_freeze.py:43`).
- 250 player-seasons were scored five more times to measure repeatability.
- Every player-season was also asked once whether the model recognised the player.

### 3.6 Experiments with prompts and references

**Pilot** (400 development player-seasons, `PL_LLM_DEVELOPMENT_STEP/3.3/PLI_PILOT_REPORT.md`):

| Check | Pilot 1 (effort low) | Pilot 2 (prompt v2, effort medium) | Required |
|---|---|---|---|
| Valid JSON | 100% | 100% | 95%; passed |
| Width of the middle half of scores | 4 points | 8 points | Below 10 signals a problem; **not met** |
| Spearman between repeated calls | .876 | .874 | .90; **not met** |
| Agreement Haiku–Sonnet 5.5 | .706 | .701 | .90; **not met** |

The plan would have switched to Sonnet. **The researcher kept Haiku for cost** (L19), a declared deviation.

**Configurations** (1,200 development player-seasons, two calls each, `3.4/STEP_3_4_REPORT.md`):

| Configuration | Repeat ICC | Agreement with raw core metrics, within position and tier | Gap to similar players | SD |
|---|---|---|---|---|
| **baseline**: raw values only | .858 | .393 | **4.37** | 6.1 |
| E1: + 24 rated reference players | **.952** | .386 | 5.27 | 7.6 |
| E2: + within-league percentiles | .906 | **.489** | 5.72 | 7.2 |
| E1 in version 1 (Claude's ratings) | .953 | .421 | 5.09 | |

**Reference ratings.** 96 development profiles were chosen by rule: 4 positions × 8 tiers × 3 performance levels (L8).

1. **Claude rated them first** (L10). Tier and performance level explained 98.9% of these ratings, so they were close to a formula (flaw F1).
2. **One researcher then rated them, with names visible** (L22). The ratings were rescaled with one straight line (median 65.5 → 52.5, highest 85 → 85, L23).

The plan asked for two independent raters who do not see names. That was not met.

### 3.7 Selection rule (L15) and outcome

Fixed before the configurations were run. A configuration is *beneficial* if it improves at least two of the three measures and none worsens by more than .02 (ICC or agreement) or 1.0 point (gap). Among the baseline and the beneficial ones, the best sum of ranks wins, and ties go to the simpler. Market value plays no part. Code: `pli/llm/step3_4_configuration.py:47`.

- **Version 1:** E1 passed and was frozen on 2026-12-21.
- **Rerun with the researcher's ratings:** E1 improves only ICC. E2 improves two measures, but its gap worsens by 1.35 points. **The baseline won** (L26), so the final prompt shows no references.

The audit later pointed out a flaw in this rule: a measure that rewards small gaps automatically penalises any prompt that uses more of the scale.

### 3.8 Main results

Reports: `PL_EVALUATION_STEP/PROFESSIONAL_LEVEL_INDEX_RESULTS.md`, `5.2/KEY_FINDINGS.md`, and steps `4.1`–`5.1`. Code: `pli/evaluation/`.

**The run**

- 11,268 of 11,268 answers valid; cost $1.58.
- Three answers were flagged for economic language and read (L27).
- Cost of the rerun including checks: $2.81.

| Measure | Classical | LLM |
|---|---|---|
| Mean, SD (weighted core) | 47.6, 12.4 | 40.1, 5.3 |
| Score differences explained by tier (η²) | .18 | .23 |
| Agreement with raw core metrics, within position and tier | .60 | .42 |
| – by position GK / DEF / MID / FWD | .45 / .71 / .72 / .47 | .52 / .27 / .35 / .58 |
| Gap to similar players (SD units; lower is more consistent) | .648 | .728 |
| Season-to-season score change explained by change in raw metrics | 26% | 6.5% |
| Spearman with market value, all | .56 | .41 |
| Spearman with market value, average within position | .57 | .52 |
| Award rows in the sample in the top 10% (24 rows, 14 players) | 23 | 22 |

**Agreement between the methods:** Spearman .47 (95% interval .45 to .50), or .53 without goalkeepers. Within positions it runs from .50 (GK) to .64 (FWD). Agreement does not show that either is right.

| LLM repeatability | Result |
|---|---|
| Two calls, full sample | ICC .851; expected reliability of the mean .920 |
| Five calls, 250 player-seasons | ICC .871; mean absolute deviation 1.43 points; 5.2% differ by more than 10 points |

**Recognition:** the model believed it knew the player in 2.7% of cases (17% in tier 1) and was right in 0.37% (21 rows). Those 21 scored 5.1 points above comparable rows.

**Separate exploratory run.** The ten highest classical scores of 2025 were also scored with the frozen prompt (`pli/score_classical_top10.py`). The LLM gave them 48–62, against classical scores of 92–100. The players were chosen *by* classical score, so this is an illustration, not evidence.

### 3.9 Limitations and weaknesses

- **Narrow, low scores.** 74% of scores are below 45, and fewer than 1% reach 60. The lowest is 22 and the highest 70.
- **Little separation inside a tier**, especially for defenders and midfielders.
- **Confidence is uninformative:** "medium" in 95% of answers.
- **One cheap model**, kept although the pilot checks on scale use, repeatability and agreement with Sonnet were not met.
- **Reference ratings** did not meet the plan.
- **Not blind.** The first evaluation, including market value and awards, had been seen before both indices were revised (E17).
- **Shared composite.** The same five core metrics per position helped choose the prompt and were used to judge it (flaw F17).

---

## 4. LLM index: new experiment

**Status: the dataset is approved; the prompt is a draft; nothing has been validated or scored.**

### 4.1 Evaluation dataset V3

Approved as final on 2026-12-24 (E20). Files: `PL_EVALUATION_SAMPLE_V3/`. Code: `pli/build_evaluation_sample_v3.py`. Reports: `SAMPLING_REPORT_V3.md`, `BIAS_CHECK.md`.

> The title of `SAMPLING_REPORT_V3.md` and `MANIFEST.json` still say "proposal". E20 is the later, valid decision.

#### Size

| Part | Player-seasons | Players | Purpose |
|---|---|---|---|
| Main sample | 5,117 | 5,117 | Cross-sectional comparison, one season per player |
| Longitudinal sample | 5,048 | 1,262 | Four consecutive seasons: 1,262 main rows + 3,786 history rows |
| Ballon d'Or sample | 280 | 135 | Check at the very top of the scale |
| **Unique player-seasons to score** | **9,141** | **5,205** | 42 rows belong to more than one part and are scored once |

History seasons never enter cross-sectional results.

#### Distributions **[checked]**

The parts overlap, so they do not add up to "all to score".

| position | main | longitudinal (4 seasons) | Ballon d'Or | all to score |
|---|---|---|---|---|
| GK | 1,103 | 1,068 | 20 | 1,922 |
| DEF | 1,343 | 1,356 | 42 | 2,399 |
| MID | 1,357 | 1,328 | 83 | 2,422 |
| FWD | 1,314 | 1,296 | 135 | 2,398 |
| **total** | 5,117 | 5,048 | 280 | 9,141 |

| season | main | longitudinal (4 seasons) | Ballon d'Or | all to score |
|---|---|---|---|---|
| 2015 | 327 | 124 | 23 | 472 |
| 2016 | 317 | 263 | 27 | 601 |
| 2017 | 389 | 415 | 25 | 824 |
| 2018 | 414 | 567 | 28 | 882 |
| 2019 | 450 | 606 | 0 | 917 |
| 2020 | 480 | 633 | 28 | 986 |
| 2021 | 526 | 666 | 30 | 1,066 |
| 2022 | 526 | 695 | 30 | 1,083 |
| 2023 | 541 | 532 | 29 | 931 |
| 2024 | 557 | 366 | 30 | 764 |
| 2025 | 590 | 181 | 30 | 615 |
| **total** | 5,117 | 5,048 | 280 | 9,141 |

| tier | main | longitudinal (4 seasons) | Ballon d'Or | all to score |
|---|---|---|---|---|
| T1 | 845 | 676 | 267 | 1,523 |
| T2 | 610 | 491 | 10 | 939 |
| T3 | 634 | 524 | 1 | 999 |
| T4 | 601 | 727 | 2 | 1,191 |
| T5 | 613 | 679 | 0 | 1,139 |
| T6 | 614 | 763 | 0 | 1,236 |
| T7 | 600 | 664 | 0 | 1,125 |
| T8 | 600 | 524 | 0 | 989 |
| **total** | 5,117 | 5,048 | 280 | 9,141 |

Main sample by position and tier:

| position | T1 | T2 | T3 | T4 | T5 | T6 | T7 | T8 | total |
|---|---|---|---|---|---|---|---|---|---|
| GK | 115 | 128 | 152 | 109 | 149 | 150 | 150 | 150 | 1,103 |
| DEF | 258 | 160 | 160 | 161 | 151 | 153 | 150 | 150 | 1,343 |
| MID | 251 | 161 | 161 | 170 | 158 | 156 | 150 | 150 | 1,357 |
| FWD | 221 | 161 | 161 | 161 | 155 | 155 | 150 | 150 | 1,314 |

Sub-positions, using the role mapping of the draft prompt (`ROLE_OF`, `pli/llm_revised/roles.py:6`):

| sub-position | main | longitudinal (4 seasons) | Ballon d'Or | all to score |
|---|---|---|---|---|
| DEF: centre-back | 693 | 751 | 29 | 1,281 |
| DEF: full-back | 534 | 510 | 11 | 930 |
| DEF: wing-back | 116 | 95 | 2 | 188 |
| FWD: centre-forward | 789 | 996 | 92 | 1,617 |
| FWD: not resolved in the source | 1 | 0 | 0 | 1 |
| FWD: winger | 524 | 300 | 43 | 780 |
| GK: goalkeeper | 1,103 | 1,068 | 20 | 1,922 |
| MID: attacking midfielder | 188 | 166 | 13 | 330 |
| MID: central midfielder | 608 | 676 | 40 | 1,156 |
| MID: defensive midfielder | 354 | 442 | 18 | 688 |
| MID: not resolved in the source | 1 | 0 | 0 | 1 |
| MID: wide attacking midfielder | 206 | 44 | 12 | 247 |
| **total** | 5,117 | 5,048 | 280 | 9,141 |

Age groups:

| age group | main | longitudinal (4 seasons) | Ballon d'Or | all to score |
|---|---|---|---|---|
| GK 24-27 | 323 | 358 | 10 | 605 |
| GK 28-31 | 287 | 308 | 7 | 516 |
| GK 32+ | 230 | 197 | 2 | 359 |
| GK <=23 | 263 | 205 | 1 | 442 |
| Outfield 22-25 | 1,153 | 1,497 | 70 | 2,363 |
| Outfield 26-29 | 1,087 | 1,153 | 88 | 1,991 |
| Outfield 30+ | 930 | 667 | 77 | 1,412 |
| Outfield <=21 | 844 | 663 | 25 | 1,453 |
| **total** | 5,117 | 5,048 | 280 | 9,141 |

Market value (EUR, end of season):

| market value (EUR) | main | longitudinal (4 seasons) | Ballon d'Or | all to score |
|---|---|---|---|---|
| <=100K | 803 | 332 | 0 | 1,051 |
| 100-250K | 1,135 | 922 | 0 | 1,816 |
| 250-500K | 1,003 | 1,004 | 0 | 1,771 |
| 500K-1M | 456 | 685 | 0 | 970 |
| 1-2.5M | 305 | 481 | 0 | 666 |
| 2.5-5M | 307 | 288 | 1 | 511 |
| 5-10M | 300 | 235 | 5 | 467 |
| 10-25M | 300 | 223 | 23 | 487 |
| 25-50M | 162 | 117 | 60 | 295 |
| 50-100M | 83 | 69 | 130 | 238 |
| >100M | 16 | 18 | 61 | 69 |
| missing | 247 | 674 | 0 | 800 |
| **total** | 5,117 | 5,048 | 280 | 9,141 |

Market value is known for 95.2% of the main sample.

#### Selection criteria

- **Eligible:** the rules of section 1.4, a valid age, and at least half of the position's metrics available.
- **Main sample:** at least 150 players per position and tier where enough exist, spread over age, season and playing time. No league may exceed 25% of its tier.
- **High values:** targets of 300 players in each range from EUR 2.5M to 25M and 200 at 25–50M. Every suitable player above 50M is taken. Supply left 162 players at 25–50M.
- **Longitudinal:** four consecutive eligible seasons in one position group. League changes are allowed.
- **Ballon d'Or:** every nomination that matches an eligible season (280 of 323).
- **Draw:** deterministic, from a fixed seed text.

#### Weighting

The main sample over-represents strong tiers, goalkeepers and valuable players. Weights correct this (`pli/build_evaluation_sample_v3.py:198`; largest weight 15 times the median):

| Weight | Represents | Use | Effective sample size |
|---|---|---|---|
| `weight_all` | All 426,281 usable player-seasons | Population results | 1,769 |
| `weight_valued` | The 330,082 with a known market value | Market-value results | 2,509 |

**Unweighted results describe the sample only.** In a simulation with development players, the true correlation between classical score and market value was .529. It came out as .633 unweighted and .531 weighted.

#### Calibration players and players from the first study

- **No development player** is in the main or history data.
- **943 main-sample players are calibration players.** They helped set the classical 0–100 anchors. They were allowed because untouched goalkeepers and valuable players are scarce.
- **95 main-sample players were in the first study,** allowed only above EUR 50M, or above EUR 5M for goalkeepers.
- 62 player-seasons in V3 are exactly the same as in the first study **[checked]**.
- **Ballon d'Or:** 172 of 280 rows are development players. The other 108 should be reported separately.

All are flagged, and main results must be repeated without them.

#### Duplicates

Scoring uses unique player-season keys. A row in two parts is scored once and keeps both labels. Players who seem to appear under two identities (same full name and birthday) were left out of the draw. Only `SCORING_KEYS_NO_NAMES.csv` may select rows for the LLM. It holds no names, values or awards.

#### Alternatives and the move from V2 to V3

| Option | Player-seasons (without Ballon d'Or) | Decision |
|---|---|---|
| C | 4,480 | Smaller margins of precision |
| **D** | about 8,000 | **Chosen, built as V2** (E18) |
| E | 10,000 | Improves the margin by only .003–.004; tier 1 hardly grows |
| F | 13,100 | Mostly adds lower tiers |
| G | 17,700 | Not recommended: breaks the balance and uses up scarce players |

Source: `NEW_EVALUATION_SAMPLE_PLAN.md` §2.

| | V2 | V3 |
|---|---|---|
| Main sample | 4,597 | 5,117 |
| Total to score | 8,275 | 9,141 |
| Main-sample players above EUR 50M | 6 | 99 |
| Main-sample players at EUR 10–50M | 108 | 462 |
| Market value missing | 962 (20.9%) | 247 (4.8%) |
| Market value used in selection | No | **Yes** |
| Checks | One failed: tier 5 goalkeepers 149 of 150 | All 11 passed |

**Why V3 was chosen.** V2 had too few valuable players to say anything about the upper end, and a fifth had no value. The researcher asked for more high-value players and 95–97% coverage.

**What changed.** 3,682 players stayed and 1,435 are new. 715 players without a value were replaced by similar players with one (same position and tier). 200 players worth EUR 0.5–2.5M in tiers 1–4 were removed to make room.

**The price of this choice.** Selection now depends on market value, so results on market value need the weights and must say so.

### 4.2 Audit of the original prompt

`LLM_PROMPT_AUDIT/03_AUDIT_REPORT.md`. It used saved answers for development players only: 1,200 player-seasons with two calls, plus the pilot. No new calls were made.

| Problem | Evidence |
|---|---|
| **Compressed scores** | 74% fall in 30–45 and under 1% reach 60. Five values (33, 38, 40, 42, 50) make up 75% |
| **Underestimation against the prompt's own scale** | Regulars with middle output should not fall below 45, but 27% (tiers 1–2), 50% (3–5) and 85% (6–8) do |
| **No reference context** | A tier 1 forward with 0.80 goals per 90 scored 40 and 42, and his output was called "modest". The 90th percentile is 0.55 |
| **Too dependent on tier** | Tier explains 23% of score differences and output 3%. With percentiles: 12% and 14% |
| **No role-specific instructions** | One text for all defenders, midfielders or forwards. Style and quality metrics are mixed. Forwards with middle output average 36.7, other positions 42–45 |
| **Emphasis on limits** | The answer must name what "most constrained the score", with no question about strengths. The prompt says weak metrics and few minutes move a player "down" |
| **Few minutes treated as low level** | 38.5 on average below 900 minutes, 45.2 above 2,700, for players with typical output |
| **Missing data not explained** | 43% of profiles contain `n/a`. `Back passes received as GK` is 0 for 90% of regular goalkeepers and looks broken |
| **Score before evidence** | The JSON asks for the score first, so the reasoning justifies a number already given |
| **Ambiguous scale** | "Strong" and "weaker" competitions are not linked to tiers, and ranges overlap (75 fits two) |

**Two cautions from the audit**

- **The gap to the classical index does not prove an error.** The classical average follows from its anchors.
- **The model matters too.** Sonnet with the same prompt averaged 47.5 (SD 9.0), and Haiku 41.6 (SD 6.7).

**Percentiles are not automatically more valid.** They raised the link with output from .39 to .52, but partly because that check uses the same percentiles. They did not predict moves to a stronger tier better (.14 against .15, 830 players).

### 4.3 The three proposed improvements

**Status: draft, waiting for approval.** Text: `LLM_PROMPT_REVISION/00_OVERVIEW.md` to `05_EXAMPLE_REQUESTS.md`. Code: `pli/llm_revised/`, separate from the frozen `pli/llm/`. It replaces the audit's earlier drafts P1–P3 (`LLM_PROMPT_AUDIT/04_PROPOSED_PROMPTS.md`).

#### Improvement 1: raw values with statistical context

Each metric shows its raw value and one or two percentiles. Method: `LLM_PROMPT_REVISION/03_PERCENTILE_METHOD.md`. Code: `pli/llm_revised/reference.py:30`.

| Element | Rule |
|---|---|
| Reference players | **Development players only**, 900+ minutes |
| Group percentile | Same positional group, tier and period (2015–18, 2019–21, 2022–25) |
| Role percentile | Same role, tier and period; not for goalkeepers |
| Minimum | 150 player-seasons; otherwise all years (group) or neighbouring tiers (role) |
| Direction | Conceded goals, fouls and yellow cards are reversed, so high is good |
| Few attempts | 10–29: marked `~`. Below 10: `few` |
| Missing | `n/a`, neither good nor bad evidence |

- **Periods** were added because some metrics drifted: 92 of 231 metric-position combinations moved by more than 10 percentile points.
- **Difference from E2:** E2 compared a player with his own league and season. The draft compares him with his *tier*, so strong and weak leagues of one tier share a reference.

#### Improvement 2: positional and sub-positional tuning

Ten roles: goalkeeper; centre-back, full-back, wing-back; defensive, central, attacking and wide attacking midfielder; winger, centre-forward. Priorities: `LLM_PROMPT_REVISION/04_ROLE_PRIORITIES.md`. Code: `pli/llm_revised/roles.py:21`, `pli/llm_revised/roles.py:138`.

- Metrics are listed as **primary**, **secondary** or **context** for the role, **without numeric weights**.
- The system prompt describes what matters for each role, and says that low output in something the role does not need is no weakness.
- **Second roles:** from 40% of appearances, their primary metrics count as primary; at 25–39%, at least as secondary.

| Role | Primary metrics |
|---|---|
| Goalkeeper | Prevented goals; Save rate |
| Centre-back | Defensive duels won %; Aerial duels won %; PAdj interceptions; Accurate passes %; Progressive passes |
| Full-back | Defensive duels won %; PAdj interceptions; Accurate passes %; Progressive passes; Progressive runs; xA |
| Wing-back | Progressive runs; xA; Accurate crosses %; Key passes; Defensive duels won %; PAdj interceptions; Progressive passes |
| Defensive midfielder | Defensive duels won %; PAdj interceptions; Accurate passes %; Progressive passes; Passes to final third |
| Central midfielder | Progressive passes; Passes to final third; Accurate passes %; Progressive runs; Key passes; xA; Defensive duels won %; PAdj interceptions |
| Attacking midfielder | xA; Key passes; Shot assists; Passes to penalty area; Progressive passes; Non-penalty goals; xG |
| Winger, wide attacking midfielder | Successful dribbles %; Dribbles; Progressive runs; xA; Key passes; Shot assists; Accurate crosses %; Non-penalty goals; xG |
| Centre-forward | Non-penalty goals; Goals; xG; Shots; Goal conversion %; Touches in box |

#### Improvement 3: evidence before the score

The API writes JSON fields in schema order, so the model must complete the evidence before it can give a number:

1. role assessment
2. competitive environment
3. 4–6 key indicators with percentile and rating
4. strengths
5. weaknesses
6. data reliability
7. level range
8. score inside that range, then confidence

Strengths and weaknesses get equal space, and "most limiting factor" is gone. Code checks that the score lies in its range and that quoted metrics and percentiles are in the profile (`pli/llm_revised/prompt.py:141`).

#### Proposed system prompt (midfielder, complete)

````text
You are an experienced professional football scout. You assess the professional level of one player-season from an anonymised statistical profile.

## What is being measured
The professional level of a player-season is the standard of football the player demonstrated in that season, on a 0-100 scale. The scale is the same for every competition: two players of the same positional group with the same score showed the same standard, wherever they played. It is not a league ranking, not a rank within a league, not a prediction and not a market valuation.

## Positional group: Midfielder (defensive, central, wide and attacking midfielders)
The scale is defined within this positional group.

## The scale
| Range | Professional meaning |
|---|---|
| 90-100 | Among the very best in the world in this position. |
| 75-89 | Elite: a leading performer in a strong competition, or an outstanding one in a mid-level competition. |
| 60-74 | Established high level: a dependable regular in a strong competition, or a standout in a weaker one. |
| 45-59 | Typical senior professional: a regular performing at the usual level of a mid-level competition or, in the lower part of this range, of a weaker competition. |
| 30-44 | Marginal: clearly below the usual level of his own competition. |
| 0-29 | Below the standard needed to compete in these competitions. |

Strong competitions are tiers 1-2, mid-level competitions are tiers 3-5 and weaker competitions are tiers 6-8. Within each of these, a lower tier number still means a higher standard.

## Competitive environment
Each of the 131 competitions has a tier from 1 (strongest) to 8 (weakest):
- Tier 1 (5 competitions), e.g. La Liga (Spain), Serie A (Italy), Ligue 1 (France), Premier League (England), Bundesliga (Germany)
- Tier 2 (6 competitions), e.g. Championship (England), Brasileirão (Brazil), Süper Lig (Türkiye), Primeira Liga (Portugal), Eredivisie (Netherlands), Belgian Pro League (Belgium)
- Tier 3 (8 competitions), e.g. La Liga 2 (Spain), Argentina LPF (Argentina), MLS (USA), Liga MX (Mexico), Greek Super League (Greece), Scottish Premiership (Scotland)
- Tier 4 (17 competitions), e.g. Serie B (Italy), Colombian Primera A (Colombia), Ligue 2 (France), J1 (Japan), 2. Bundesliga (Germany), Serbian Super Liga (Serbia)
- Tier 5 (18 competitions), e.g. Brazil Serie B (Brazil), Eerste Divisie (Netherlands), Portuguese Segunda Liga (Portugal), Romanian Superliga (Romania), Bulgarian First League (Bulgaria), Egyptian Premier League (Egypt)
- Tier 6 (27 competitions), e.g. Serie C (Italy), League One (England), J2 (Japan), 3. Liga (Germany), Turkish 1. Lig (Türkiye), Peruvian Liga 1 (Peru)
- Tier 7 (28 competitions), e.g. Argentina Primera Nacional (Argentina), League Two (England), USL Championship (USA), Primera RFEF (Spain), Romanian Liga II (Romania), Polish I Liga (Poland)
- Tier 8 (22 competitions), e.g. Segunda RFEF (Spain), Ettan (Sweden), English National League (England), Polish II Liga (Poland), Norwegian 2. Division (Norway), China League One (China PR)

## How to read the statistics
Each metric shows the raw value and how it compares with other players:
- **Group percentile:** compared with regular players (900+ minutes) of the same positional group and tier, in the same period of years.
- **Role percentile:** the same, but only against players whose main role is the same. When the two differ, rely more on the role percentile.
- 50 is the usual level of that comparison group. Higher is always better, except under "Context", where a percentile only shows how high the number is. For metrics marked "reversed", the percentile is already turned round, so a high percentile means a low, good value.
- A percentile describes performance **relative to one tier**. It is not the professional level. The 90th percentile in tier 8 and the 90th percentile in tier 1 are very different standards. Combine the percentile with the strength of the tier.
- "~" marks a percentage based on fewer than 30 attempts: use it with care. "few" means fewer than 10 attempts, too few to compare. "n/a" means not recorded or not applicable. None of these is good or bad evidence.
- Many metrics overlap, such as goals, non-penalty goals and xG. Treat related metrics as one piece of evidence, not several.

## What matters for each role
The profile groups the metrics for this player's role: **Primary** (the core of the role), **Secondary** (supporting evidence) and **Context** (playing style, or strongly dependent on the team). Judge mainly on the primary metrics, use the secondary ones to refine, and use context only to understand the role. Low output in something the role does not require is not a weakness. There are no fixed weights; use football judgement.

- **Defensive midfielder.** First: defensive duels, interceptions, keeping the ball and progressing it. Then: longer distribution, tackling, aerial duels and availability for passes. Goals, assists, shots and dribbles are not expected; low values are no weakness.
- **Central midfielder.** First: progressing the ball by pass or run, secure passing, chance creation and defensive contribution. Players specialise: a strong creator with ordinary defending, or the reverse, can be equally good. Then: arriving in the box and goal threat.
- **Attacking midfielder.** First: creating chances (xA, key passes, shot assists, passes into the box), progressive passing and goal threat. Then: dribbling, final-ball quality and finishing. Defensive and aerial numbers describe the role, not quality.
- **Wide attacking midfielder** (left or right in a line of three; plays much like a winger). First: beating opponents, carrying the ball, creating chances, crossing quality and goal threat. Then: presence in the box and finishing. A creator and a goal-scoring type can be equally good. Defensive and aerial numbers describe the role.

If a player had more than one role, judge each role in proportion to how often he played it.

## Playing time
Being a regular is itself some evidence of level. Few minutes mainly mean less certainty: report that under data reliability and confidence, and do not lower the score only because the sample is small.

## Task
Work through the answer fields in order: role, competitive environment, key indicators, strengths, weaknesses, data reliability. Then choose the level range that the evidence supports, then a whole-number score inside that range, then your confidence. Give positive and negative evidence equal attention; if there is no real weakness or strength, say so. Any score from 0 to 100 may be used.

Judge only from the profile. Do not try to identify the player, and do not use or mention market value, transfer fees, wages, contracts or any economic information.
````

The other groups differ in the group name and the role texts:

````text
## Positional group: Goalkeeper
- **Goalkeeper.** First: shot-stopping, meaning goals prevented against the quality of shots faced, and save rate. Then: command of the area (exits, aerial duels) and passing quality. Goals conceded, clean sheets, shots faced and xG against depend mostly on the team in front of him.

## Positional group: Defender (centre-backs, full-backs and wing-backs)
- **Centre-back.** First: winning defensive and aerial duels, reading the game (interceptions adjusted for possession) and secure, progressive passing. Then: blocks, tackles, discipline and longer distribution. Goals, assists, crosses and dribbles are not expected; low values are no weakness.
- **Full-back.** First: defensive duels and interceptions, together with moving the ball forward by pass or run and creating chances. Then: crossing quality, support near the box and aerial duels. Some full-backs mainly defend and others mainly attack: strong evidence in one part can balance ordinary evidence in the other. Goals are not expected.
- **Wing-back.** First: carrying the ball forward, creating chances and crossing well, plus holding up in defensive duels and interceptions. Then: dribbling, presence near the box and passing security. More attacking output is expected than from a full-back, less than from a winger.

## Positional group: Forward (centre-forwards, second strikers and wide forwards / wingers)
- **Winger.** First: beating opponents, carrying the ball, creating chances, crossing quality and goal threat. Then: presence in the box and finishing. A creator and a goal-scoring type can be equally good. Defensive and aerial numbers describe the role, not quality.
- **Centre-forward.** First: non-penalty goals, xG, shots, finishing and touches in the box (evidence of movement into scoring positions). Then: link play, chance creation, aerial and offensive duels. A target man, a poacher and a link-up forward show different secondary numbers. Few passes, crosses or dribbles are no weakness.
````

Goalkeepers have one role, so they get one percentile column and no sentence about several roles.

#### Proposed user prompt template

````text
## Player-season to assess
- Positional group: {group}
- Main role: {role}[; also judge as: {second role}]
- Share of appearances by role: {role} {share}%, ...
- Age: {age}
- Competition: {competition}, season {season}
- Competitive tier: {tier} of 8
- Minutes: {minutes}; matches: {matches}; minutes per match: {x}
- Percentile reference: {n} regular {group} player-seasons, tier {tier}, {period}

### Primary
| metric | value | group pct | role pct |
|---|---|---|---|
| {metric} | {raw value} | {1-99, ~1-99, few or n/a} | {same} |
...
### Secondary
...
### Context
...
````

#### Proposed JSON schema

````json
{
  "type": "object",
  "properties": {
    "role_assessment": {
      "type": "string",
      "description": "the player's main role and any other relevant role, 1 sentence"
    },
    "competitive_environment": {
      "type": "string",
      "description": "strength of the competition and what is usual there, 1 sentence"
    },
    "key_indicators": {
      "type": "array",
      "description": "the 4-6 most relevant metrics for this role",
      "items": {
        "type": "object",
        "properties": {
          "metric": {
            "type": "string",
            "description": "metric name exactly as in the profile"
          },
          "percentile": {
            "type": [
              "integer",
              "null"
            ],
            "description": "percentile from the profile, null if not given"
          },
          "assessment": {
            "type": "string",
            "enum": [
              "very weak",
              "weak",
              "usual",
              "strong",
              "very strong"
            ]
          }
        },
        "required": [
          "metric",
          "percentile",
          "assessment"
        ],
        "additionalProperties": false
      }
    },
    "strengths": {
      "type": "string",
      "description": "evidence for a higher level, 1-2 sentences"
    },
    "weaknesses": {
      "type": "string",
      "description": "evidence for a lower level that matters for this role, 1-2 sentences"
    },
    "data_reliability": {
      "type": "string",
      "description": "playing time, few attempts, missing values, 1 sentence"
    },
    "level_range": {
      "type": "string",
      "enum": [
        "0-29",
        "30-44",
        "45-59",
        "60-74",
        "75-89",
        "90-100"
      ]
    },
    "overall_score": {
      "type": "integer",
      "description": "professional level 0-100, inside level_range"
    },
    "confidence": {
      "type": "string",
      "enum": [
        "low",
        "medium",
        "high"
      ]
    }
  },
  "additionalProperties": false,
  "required": [
    "role_assessment",
    "competitive_environment",
    "key_indicators",
    "strengths",
    "weaknesses",
    "data_reliability",
    "level_range",
    "overall_score",
    "confidence"
  ]
}
````

#### Example request

The same player-season as in section 2.13. Only the primary metrics are shown; the full request and seven others are in `LLM_PROMPT_REVISION/05_EXAMPLE_REQUESTS.md`.

````text
## Player-season to assess
- Positional group: Forward
- Main role: centre-forward
- Share of appearances by role: centre-forward 100%
- Age: 31
- Competition: Premier League, season 2022
- Competitive tier: 1 of 8
- Minutes: 2033; matches: 31; minutes per match: 65.58
- Percentile reference: 791 regular forward player-seasons, tier 1, 2022-2025

### Primary
| metric | value | group pct | role pct |
|---|---|---|---|
| Goals per 90 | 0.8 | 98 | 98 |
| Non-penalty goals per 90 | 0.66 | 97 | 96 |
| xG per 90 | 0.8 | 99 | 99 |
| Shots per 90 | 3.01 | 92 | 90 |
| Goal conversion, % | 26.47 | 95 | 93 |
| Touches in box per 90 | 5.05 | 93 | 92 |
...
````

Saved scores for this player-season (two calls each), with the classical score 61.7 for comparison: baseline 40 and 42; E2 with percentiles 68 and 66; E1 with references 66 and 62. **The revised prompt has never been run, so it has no answer to show.** One player proves nothing, but he shows what missing context can do.

#### Independence from the classical index

**Kept:** no classical score, block, weight, league offset or anchor is used. The role priorities state general football knowledge as their source. The draft code uses the same protected data loader.

**Points that need care:**

- **More shared information.** Both methods would now use performance relative to peers, plus tier. Agreement may rise for that reason alone and must be reported that way.
- **Overlap with the core metrics.** The primary metrics of centre-backs are exactly the project's five core defender metrics, and other roles overlap partly. These lists had been seen before the priorities were written.
- **Consequence for evaluation (my observation).** "Agreement with raw core metrics" (section 3.8) would rise almost automatically with the new prompt. The draft no longer uses it to choose a prompt; it should not be a headline result either.
- **Players inside their own reference (my observation).** Validation players and 172 Ballon d'Or rows are development players, so those with 900+ minutes are part of the percentiles they are compared with. The effect should be small, because the smallest group has 152 rows, but it should be stated.

### 4.4 Validation and scoring strategy

**None of this has been run.** Current design: `LLM_PROMPT_REVISION/00_OVERVIEW.md`. It replaces the P0–P3 design in §6 of the audit.

#### Candidates

| Version | Content |
|---|---|
| P0 | Current frozen prompt |
| P2 | Evidence first + clear scale, raw values |
| R1 | P2 + group percentiles |
| R2 | R1 + role priorities |
| R3 | R2 + role percentiles: the full proposal |

Each version adds one change, so its effect can be seen.

#### Steps

Only development players never used before and not in V3; about 65,400 were available according to the audit.

| Step | Design | Calls |
|---|---|---|
| 1. Controlled pairs | 160 profiles, each with seven changed copies (for example better primary metrics, stronger tier, fewer minutes), for P0, R2 and R3 | 3,840 |
| 2. Comparison | 640 players, five versions, two calls | 6,400 |
| 3. Confirmation | Winner against P0, another 640 players, five calls. No prompt changes afterwards | 6,400 |
| | **Total** | **16,640** |

#### Criteria and selection rule

**Must pass**

- at least 90% of controlled pairs move in the right direction
- repeat agreement at most .02 below P0
- at least 98% of answers valid, with the score inside its range
- at least 98% of quoted percentiles correct
- players with middle output within 3 points across positions and roles

**Ranked**

- prediction of next-season moves to stronger or weaker tiers
- ranking agreement with the researcher's 96 ratings, within tier
- share of correct directions in the controlled pairs

**Never used to choose:** average, spread, classical scores, market value, awards.

The plan is that ties go to the simpler version, and P0 stays if nothing beats it. The rule for combining the ranked criteria (best average rank) is written only in the audit version and should be restated before any call.

#### Final scoring

- **Five independent calls** per player-season with the frozen winner: 9,141 × 5 = 45,705 calls.
- **Final score = mean of the five**, not rounded.
- Recommended by the audit: at least 4 of 5 valid answers, and the spread of the five saved for every player.
- **Why five:** expected reliability rises from .92 (two calls) to .97 overall, and from .86 to .94 inside a position and tier. Ten calls would add little.
- **Averaging removes random variation, not a shared bias.** Five calls to one model are not five judges.

**Repeatability measures:** ICC for one call and for the mean; Spearman between calls; mean absolute deviation; standard deviation per player-season; share spanning more than 3, 5 and 10 points; share changing level range. All by position, tier, age and season.

#### Cost and time (estimates)

| Run | Calls | With caching | Without caching |
|---|---|---|---|
| Validation | 16,640 | $3.50–5 | up to $7.50 |
| V3, current prompt | 45,705 | $6.42 | $10.79 |
| V3, revised prompt | 45,705 | $9–14 | up to $20; $23–29 if the model thinks a lot |
| Recognition question | 9,141 | about $0.96 | |

**Time:** the project estimates one to two hours of batch time for validation. Full scoring is likely to take 15–50 minutes, or about two hours if batches run one after another. The API allows up to 24 hours per batch. The scoring time was estimated for the current, shorter prompt.

#### Comparing the previous and revised experiments

| | Previous | Revised |
|---|---|---|
| Player-seasons / players | 5,634 / 4,500 | 9,141 / 5,205 |
| Calls per player-season | 2 | 5 |
| Metric context | None | Percentiles by group and role |
| Role guidance | None | Ten roles |
| Order of the answer | Score first | Evidence first |
| Longitudinal seasons | 4–5 | 4 |
| Selection by market value | No | Yes, with weights |

**Scores from the two experiments cannot be compared directly**, because prompt, sample and number of calls all change. Three comparisons are possible:

- **Effect of the prompt:** P0 against the winner on the same validation players.
- **Effect of the number of calls:** the first two calls against all five.
- **Classical against LLM:** repeated on V3 with weights, with and without flagged players.

The 62 player-seasons shared by both samples are too few and too selective for a general statement.

---

## 5. Timeline and decisions

### 5.1 Chronology

| Date | Event | Reference |
|---|---|---|
| 12-18 | Plan written. Population, partitions and first sample built | `PROFESSIONAL_LEVEL_INDEX_METHODOLOGY.md`, `PHASE1_REPORT.md` |
| 12-18 | Classical v1 (four groups) built and frozen, `2a26ff9c…`; fixes F1 and F2 applied before | D1–D16 |
| 12-20 | Classical v2 (eight groups) frozen and checked against awards. Researcher chooses v1 | V1–V8, A1–A3 |
| 12-20 | Reference profiles chosen and rated by Claude. LLM pilots 1 and 2 | L4–L18 |
| 12-21 | Haiku kept despite failed checks. LLM version 1 (E1) frozen, `eaee1a97…` | L19–L21 |
| 12-21 | First evaluation, including market value and awards | E1–E16 |
| 12-23 | Goalkeeper correction. Classical refrozen, `68bd05f4…` | D17 |
| 12-23 | References rated again by the researcher. Baseline selected. LLM refrozen, `24985fd1…` | L22–L27 |
| 12-23 | Evaluation recalculated, article revised | E17, `PLI_ARTICLE/` |
| 12-24 | Ten highest classical scores of 2025 scored by the LLM | `PLAYER_SCORES/` |
| 12-24 | New sample: option D approved and built as V2 | E18 |
| 12-24 | V3 built, then approved as final. Scoring on hold | E19, E20 |
| 12-24 | Prompt audit completed | `LLM_PROMPT_AUDIT/` |
| 12-24 | Revised prompt and new validation design drafted | `LLM_PROMPT_REVISION/` |

### 5.2 Completed and verified

- Population, partitions and first sample; file hashes match **[checked]**.
- Classical index frozen; saved scores and code match the freeze **[checked]**.
- First LLM index frozen; saved scores and code match the freeze **[checked]**.
- Evaluation of both frozen indices, steps 4.1–5.2.
- V3 dataset built with all 11 checks passed; file hashes match **[checked]**.
- Prompt audit on saved answers.

### 5.3 Approved decisions

- Four positional groups; C3 + W2 for outfield players, C1 + W2 for goalkeepers.
- Haiku 5.5 for the LLM index.
- The baseline configuration for the first experiment.
- V3 as the final evaluation dataset, including flagged players.
- Five calls per player-season (approved with option D, E18). The separate ten-call test was dropped.

### 5.4 Proposed, not approved or validated

- The revised prompt with its percentiles, role priorities and answer format.
- The validation design P0, P2, R1, R2, R3 and its criteria.
- The rules on valid answers and saved spread for five calls.

### 5.5 Not executed

- Any call with the revised prompt.
- Prompt validation.
- LLM scoring of V3.
- The V3 comparison between the methods. Classical scores for these rows already exist, except where a row has no score.

### 5.6 Outstanding methodological issues

**To decide before validation**

1. Review of the role priorities by the researcher.
2. The exact rule for combining the ranked criteria.
3. The main outcomes, named before any V3 score is seen (E18).

**To decide before V3 scoring**

4. How to report results with and without calibration, first-study and development players.
5. A new freeze, because the revised prompt creates a new version of the LLM index.

**Lasting limitations**

6. No true score exists, and neither evaluation is fully blind.
7. Goalkeeper scores are weak in the classical index.
8. The classical scale is tied to population percentiles.
9. V3 selection depends on market value.
10. Agreement may rise because the methods share more information.
11. The 96 reference ratings, used as a validation criterion, come from one person who saw the names.
12. All 18 entries in `PLI_FLAWS_REGISTER.md` are still marked OPEN. The article was revised afterwards, but no entry has been formally closed.

**Housekeeping**

13. Update `PHASE3_SUMMARY.md` (describes version 1) and the "proposal" labels in the V3 report and manifest.

---

## 6. Current status

| Component | Status | Version | Next step |
|---|---|---|---|
| **Classical index** | Completed, frozen, evaluated | `68bd05f4…`, 427,506 scores | None needed for scoring; report goalkeepers separately |
| **Original LLM experiment** | Completed, frozen, evaluated | `24985fd1…`, 5,634 player-seasons, 2 calls | Keep as the first version |
| **New evaluation dataset** | Built, checked and **approved** | V3, 9,141 player-seasons | Update the "proposal" labels |
| **Revised prompt** | **Draft, not approved** | `v3-draft-2026-12-24` | Researcher reviews prompt and role priorities |
| **Prompt validation** | **Designed, not run** | P0, P2, R1, R2, R3; 16,640 calls | Approve prompt, design and budget |
| **Final scoring** | **Not started, on hold** (E20) | Planned: 45,705 calls | Only after validation and a new freeze |
