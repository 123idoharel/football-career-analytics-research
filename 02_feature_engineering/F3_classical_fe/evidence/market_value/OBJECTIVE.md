# The classical market-value objective — what is being predicted, from what

**Status: the objective is established.** Every quantity in this document is measured from the
approved datasets on development rows and re-derivable by
[`eda/scripts/m01_objective.py`](eda/scripts/m01_objective.py)
(evidence: `eda/evidence/m01_*.csv`, log `eda/evidence/_m01.log`). Nothing is asserted from the
earlier research without being re-checked against the data as it now stands.

No feature has been built, nothing is selected, and no model is fitted.

---

## 1. The prediction question

> Given everything observable about a player **at the end of an anchor season Y**, how will the
> market's valuation of that player **change** over the following one, two and three years?

The question is about **change**, not level. The level at the cutoff is itself a candidate input
and is known exactly; what is unknown is where it goes. This framing is what makes the objective
different from the career-classification objective, and §4 below shows that the difference is not
rhetorical — the same inputs describe the current level far better than they describe the change.

## 2. The approved targets

**y_H = log(MV[Y + H]) − log(MV[Y])**, for H = 1, 2, 3 — the log ratio of the season-end valuation
H seasons later to the season-end valuation of the anchor season.

Re-derived from the absolute valuations on development rows: maximum absolute error
**1.9 × 10⁻⁶** at +1y, 1.7 × 10⁻⁶ at +2y and +3y (`m01_target_identity.csv`).

Four properties of the definition matter for everything downstream.

**(a) The baseline is a candidate input.** `mv_season_end_eur` equals the target's own denominator
`mv_anchor_eur` on **1.000000** of development rows in all four positions. The model therefore sees
the number the target is measured against. This is deliberate — a growth target is only
interpretable beside its starting point — but it means the dominant structural relationship in the
objective is mean reversion, and a feature's association with the target is not the same question
as its association with the valuation.

**(b) The target is on a log scale, and the valuation series is coarse.** 20–28% of +1y targets
are **exactly zero**: the valuation did not move at all. The median +1y target is exactly 0.0000 in
every position. The target is therefore semi-discrete with a large point mass at zero, which is a
property of the measurement process (valuations are revised in discrete steps at discrete times),
not of the players.

**(c) The absolute future valuations are prohibited.** `mv_t1_eur`, `mv_t2_eur`, `mv_t3_eur`,
together with `birth_country`, `player_name` and `weight`, are prohibited inputs. Verified: **none
is reachable from any cell's `predictive_inputs`**.

**(d) The season index, not a date window, defines the horizon.** The anchor season label Y maps to
the target season label Y + H. Measured in the earlier research: median elapsed time exactly
365 / 731 / 1096 days, 100.00% of non-format-changers within ±182 days of the anniversary. Two
guards are part of the approved construction — a tie-break where a player holds two season-end
valuations sharing one season label, and a ±182-day validity guard.

## 3. The three horizons

| | +1y | +2y | +3y |
|---|---|---|---|
| development rows carrying it (single-season) | 83–89% | 69–74% | 59–63% |
| standard deviation of the target | 0.606–0.647 | 0.854–0.897 | 0.985–1.052 |
| exactly zero | 0.199–0.281 | 0.112–0.160 | 0.082–0.122 |
| median absolute change, read back as a percentage | 28.6–33.3% | 42.9–50.0% | 50.0–56.3% |
| mean reversion, ρ(y_H, log MV_end) | −0.098 to −0.124 | −0.157 to −0.179 | −0.192 to −0.210 |

**Dispersion grows by a factor of ~1.6 from +1y to +3y while the centre barely moves.** The three
horizons are not three difficulties of one problem; they are three signal-to-noise regimes over the
same inputs, and three progressively smaller populations.

**They are not nested.** A row can carry the +2y target without the +1y one — 520 such rows for
goalkeepers, 1,488 for defenders. Coverage is a property of the valuation series, not a filter
applied in order. The shared representation therefore serves three overlapping but distinct row
sets, which is why **screening statistics are computed per target** even though the representation
and the selected feature list are one per cell.

**How much of the +2y movement is new?** On rows carrying both, ρ(y₁, y₂) = 0.74–0.77 and
ρ(y₁, y₃) = 0.63–0.66, but the *increment* y₂ − y₁ correlates with y₁ at only **0.06–0.13**. The
second year is almost entirely new information rather than a continuation of the first.

## 4. The relationship to the current season-end valuation

This is the structural fact a market-value study has to confront, and it is measured
(`m04_level_vs_target.csv`, `m05_block_variance.csv`):

| | explains the **current** valuation | explains the **+1y change** |
|---|---:|---:|
| median \|ρ\| over all candidate inputs | 0.091–0.135 | 0.022–0.038 |
| all non-economic inputs together, rank R² | **0.624–0.689** | **0.089–0.118** |
| competitive context (`tier`, `club_tier`) alone | 0.475–0.565 | 0.003–0.006 |
| professional metrics together | 0.229–0.267 | 0.050–0.056 |
| **age alone** | **0.011–0.022** | **0.055–0.082** |

The inputs explain roughly **two thirds** of the rank variance of the current valuation and roughly
**one tenth** of the change. `tier` has ρ = −0.68 to −0.69 with the current valuation and
+0.04 with the change: it is almost pure level information.

**Age is the only information block that explains the change better than the level** — by a factor
of three to six. That single contrast is the orientation for the whole feature-engineering effort,
and it is the clearest signal that career-classification intuitions must not be carried over
unexamined.

## 5. Population, datasets, settings and cutoffs

**Eight datasets** — four positions × two history settings — each serving all three horizons.

| setting | GK | DEF | MID | FWD | candidate inputs |
|---|---:|---:|---:|---:|---|
| **single** rows / development | 4,978 / 3,993 | 20,546 / 16,420 | 17,239 / 13,815 | 15,294 / 12,249 | 33 / 84 / 84 / 81 |
| **multi** rows / development | 15,432 / 12,264 | 76,634 / 61,241 | 61,194 / 49,067 | 50,426 / 40,442 | 187 / 442 / 442 / 427 (depth 5) |

261,743 rows in total, 209,491 development. **The single-season setting is the depth-1 stratum**:
one observed season per player, so each row is a distinct player and the repeated-player clustering
of the multi-season setting does not arise there. The multi-season setting stacks depths 2, 3 and 5
and averages 3.3 rows per player.

- **Split**: one shared, player-grouped assignment, ~80/20. Verified **zero** player overlap between
  development and test in every position; test share 0.1979–0.2008.
- **Anchor seasons**: 2015–2024, ten seasons. The single-season development population is weighted
  toward 2015 (11,289 of 46,477 rows across the four positions), which is a left-censoring property
  of the depth-1 stratum and is recorded as a limitation.
- **Prediction cutoff**: the **end of anchor season Y**, as a season boundary. No valuation-date
  exclusion, no timestamp window and no alternative valuation-selection rule — those were
  investigated and withdrawn. The restriction is about subsequent *seasons*, not dates.
- **Population composition**: median age 22 (GK 24), 1st-percentile 17, 99th 34. League tier spans
  all eight tiers — 3.0–4.2% tier 1, 24–26% tier 6 — and club tier spans its four levels evenly
  (11% / 23–24% / 30–31% / 33–36%).

## 6. The approved shared raw information base

All eight cells read `stage_01_data_construction/enriched/` — the same v3.1 layer the
career-classification objective used, 577 validation checks, 0 failed. Inputs are taken from
`INPUT_SPECIFICATION.json`, never from `df.columns`.

| category | columns | note |
|---|---|---|
| professional metrics | GK 21 · DEF 71 · MID 71 · FWD 68 | the approved metric sets, unchanged |
| economic | `mv_season_start_eur`, `mv_season_end_eur` | this objective's approved pair |
| exposure | `minutes`, `matches` | |
| context | `tier`, `club_tier` | both ordinal, both retained as ordinals |
| age | `age` | |
| physical | `height`, `foot` | `foot` unordered categorical |
| injury | `inj_count`, `inj_days_out`, `inj_max_days` | 84–87% exactly zero |
| role | `pos_primary` | candidate on outfield (5–11 levels), **constant on GK** |

**Coverage is the binding constraint on what can be built** (`m03_inputs.csv`):

- `mv_season_end_eur` — **1.0000**. `minutes`, `matches`, the injury block — 1.0000.
- `mv_season_start_eur` — **0.679–0.755**, and **not missing at random**. Rows without it are
  cheaper (mean log value 12.12 against 12.58 for defenders), younger (22.4 against 23.7) and have a
  **much higher mean +1y target (+0.282 against +0.120)**. Any construction using both economic
  inputs is defined on a systematically different, lower-growth subpopulation.
- `height` 0.880–0.921, `foot` 0.913–0.921, `age` and `club_tier` ≈ 0.998.
- Professional metrics are mostly complete, with named exceptions: `Penalty conversion, %` on
  forwards is **0.183**, the flank-crossing accuracies 0.613–0.954 on defenders.

## 7. Findings carried in from the earlier market-value research

Re-checked where they are checkable; each is a decision already taken, not reopened here.

| decision or finding | status |
|---|---|
| **131-league common scope**, adopted exactly from the Professional Level Index | binding |
| **Season-index targets**, not a date window; the tie-break and ±182-day guards | binding |
| **Log growth as the target.** Fitted OLS on the log level gives R² 0.847 / 0.698 / 0.575 across the horizons against an unfitted persistence baseline of 0.846 / 0.686 / 0.539 — at +1y they are the same thing to 0.002, and the gap *is* mean reversion, appearing only by +3y | binding; consistent with §4 |
| **Player-grouped evaluation across all seasons, not chronological.** Chronological is not harder (0.1977 against random CV 0.1863) and its test partition drifts ten times more | binding |
| **One representation per position and history setting, shared across all three horizons**; screening statistics computed per target | binding |
| Naive no-change reconstruction: median absolute percentage error 28.6 / 50.0 / 58.3% | re-measured here as 28.6–33.3 / 42.9–50.0 / 50.0–56.3% on the single-season development stratum |

## 8. What is preserved, and what this stage does not do

**Preserved and not modified:** the eight approved datasets, the target definitions, the population,
the split assignment, the approved professional metric sets, the single-season versus multi-season
separation, and the shared raw infrastructure.

**Not done at this stage, by instruction:** no model fitting, no predictive evaluation, no feature
selection, no normalisation, no imputation, and no implementation of any proposed construction.
Development rows only; the test split is never read.
