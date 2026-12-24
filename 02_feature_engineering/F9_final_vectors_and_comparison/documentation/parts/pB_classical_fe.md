---

## B — Classical feature engineering

The classical arm is the human, theory-driven branch: every construction was proposed from
professional football reasoning, measured against the data, and then approved, revised or rejected
on that measurement. This section describes the process as it actually ran, objective by objective.

Two conventions hold throughout and are worth stating once:

- **No approved raw metric was ever removed during construction.** Removal is a selection decision
  and belongs to the selection stage. The construction stage adds and, where a construction fails a
  *validity* test, declines to add.
- **Construction never rejects on effect size.** This rule was learned the hard way and is discussed
  in B.2.2.

### B.1 The shared raw information base

All three objectives read one shared enriched raw layer (`stage_01_data_construction/enriched/`,
v3.1): **32 datasets, 7,136 raw candidate inputs, 577 validation checks, 0 failed.** The layer
classifies every column into one of five information classes — direct raw candidate input, raw
information for feature engineering, supporting information, prediction target, or prohibited — and
validation asserts that **no prohibited column appears in any `predictive_inputs` list in any of the
32 cells.**

One rule in the layer deserves emphasis because it prevented a whole class of silent error:
**inputs are taken from `INPUT_SPECIFICATION.json`, never from `df.columns`.** The stored schema also
carries availability indicators, contextual reference keys, outcome-period columns and the
deliberately excluded fields; reading `df.columns` would have admitted all of them without comment.

**Seven fields were excluded, each for a measurement rather than a preference:**

| excluded field | the measured reason |
|---|---|
| `inj_games_missed` | computed from the **resolved end** of an injury, so its own window extends past the prediction cutoff. 1,898 of 43,348 overlapping records (4.38%) end after their season end, affecting 1,825 of 22,059 non-zero player-seasons (8.27%) |
| `birth_country` | **equals the first element of `passport_country` on 1.0000 of rows** in all eight cells — exact, not approximate |
| `weight` | **not a per-season measurement.** It varies across seasons for 3.73% of multi-season players while `height`, which cannot change, varies for 4.06% with the same age pattern: the series tracks source revision, not the player |
| `tm_prior_paid_sale` | **identical to `paid_transfer_count > 0` in every cell**; the count is strictly more informative |
| `tm_identity_present` | join and provenance only; 0.9976–1.0000 on development cells, so near-constant regardless |
| `contract_expires` | a 2026 export-time snapshot, not a historical value — `Premier League 15-16` shows contract-expiry years from 2024 to 2028 |
| `on_loan` | the same snapshot problem; `On loan` counts rise monotonically with season |

Two fields that might have been dropped were instead **kept and reclassified** as *structured
sources* — raw information to build from rather than inputs as they stand: `passport_country` (44–261
raw strings per cell) and `pos_list` (3,255 distinct values overall). **No player was excluded for
want of non-professional information.**

The binding data constraints carried into every EDA were measured rather than assumed:

- **Market value is the only materially incomplete block**, and it is worst exactly where work
  begins: in the classification single-season setting both valuation endpoints are present on only
  **0.8492–0.8625** of DEF/MID/FWD rows. In the market-value objective `mv_season_start_eur` has
  coverage **0.679–0.755** and is **not missing at random** — rows without it are cheaper (mean log
  value 12.12 against 12.58 for defenders), younger (22.4 against 23.7) and have a **much higher mean
  +1y target (+0.282 against +0.120)**. Any construction using both economic inputs is therefore
  defined on a systematically different, lower-growth subpopulation.
- **An injury zero means "nothing documented", not "no injury".** 50.4% of in-scope player-seasons are
  all-zero, and of those only 1.55% belong to a player with no Transfermarkt identity.
- **"Movement with no documented positive fee" is one bucket** covering 38.29% of spells. The source
  cannot separate a free transfer, an undisclosed fee, a loan, a loan return, a youth move or an
  unrecorded fee.
- **Most availability indicators are constant** — 60–64 of the 68–71 per cell, and 20 of 21 on both
  goalkeeper cells.

### B.2 Career classification — the single-season representation

#### B.2.1 How the original predictors were determined

The professional metric sets (GK 21 · DEF 71 · MID 71 · FWD 68) are the approved sets, carried
unchanged and verified preserved in all 16 enriched cells. The non-professional candidate inputs were
settled block by block in the preparatory study: demographic and physical (`age`, `height`, `foot`),
playing exposure (`minutes`, `matches`), positional (`pos_primary`, outfield only — it is constant on
goalkeepers), competitive context (`tier`), market value (`mv_start_eur`, `mv_end_eur`), injuries
(three fields) and, in the multi-season setting only, six historical transfer fields.

The resulting candidate input counts were verified against the implementation and all 16 match:
single **GK 32 · DEF 83 · MID 83 · FWD 80**; depth 5 **GK 182 · DEF 437 · MID 437 · FWD 422**.

#### B.2.2 The five-part EDA, and why the parts disagree

The single-season EDA ran as five parts over 58 scripts, 201 evidence files and 27 figures. **The
parts disagree with one another systematically, and that disagreement is itself a result.**

| | Part I | Part II | Part III | Part IV | Part V |
|---|---|---|---|---|---|
| stage | marginal description | conditional / incremental | construction | review | narrowing |
| pool | 10 proposals | 10 tested | **105 constructions** | 44 reviewed, 278 cells | 15 agreed |
| the comparison | none | against a block | against the best component | against **all** components | duplication against the source volume |
| rejects for weak signal? | no | **yes — the error** | no, by rule | no — validity only | no |
| raw inputs dropped | none | none | none | none | none |
| verifier | `f07`, 35 claims | `g09`, 176 | `h16`, 156 | `j08` | `k10` |

**Part II's error is kept in the record because it is instructive.** Part II rejected candidates on
ΔAUC. Those verdicts were later **demoted to recorded measurements rather than deleted**, because a
construction stage must not reject on effect size. The decisive case: `progression_share`, the one
Part II candidate that actually *improved* the model, has a marginal association **0.227 worse** than
its best component. A pool curated on marginal effect size would have deleted the one thing that
worked. This is the origin of the standing rule in B's preamble.

**The findings that shaped every later decision:**

1. **Marginal strength does not predict conditional contribution.** `AGE` is the weakest marginal
   block (AUC 0.569) yet the largest contributor when entered last (+0.0364); `PERFORMANCE` is third
   strongest alone (0.748) and **−0.0077** entered last.
2. **The largest axis of variation is role, not quality.** η²(sub-position) on PC1 is **0.551–0.845**
   in all six outfield cells — raw per-90 volumes largely measure what job a player is given.
3. **Most metrics are ELITE-STEP** — 98 of 462 separate Regular from Elite and then go flat. *The
   vocabulary finds a good professional and is largely blind to a great one.*
4. **Club Tier is orthogonal to League Tier** (ρ −0.078 to +0.029) with twice the spread; League Tier
   is near-binary in this objective.
5. **Age x club strength is the clearest conditional relationship** — club strength separates outcomes
   **6.79x** for players aged 26 or over against **1.98x** for those 21 or under, in 8 of 8 cells.

#### B.2.3 The families *not* built, and the evidence

Four construction families were investigated and declined. Each is a negative result with a number
attached:

| not supported | evidence |
|---|---|
| binned / threshold / top-band features | the quartile form predicts **worse in 58 of 64** metric-cells |
| raw `metric x context` products | helps in **2 of 8** cells, mean ΔAUC **−0.0013**; and all four interaction products are dominated by whichever factor varies more in relative terms, in **32 of 32** cells |
| player-type clusters, profile distinctiveness | silhouette **0.195–0.281**; **0 of 24** established |
| `performance / age` — Part I's own top candidate | improves on its ingredients in **0 of 8** cells |

#### B.2.4 The duplication test, and a correction that belongs in the paper

Part V decided the final inventory with a **duplication test**: a construction that multiplies a
volume by a success rate reorders players only insofar as the rate varies, and passing accuracy
barely does (CV 0.075). Six of eleven successful-action constructions proved close to the volume they
were built from.

The specification then records a **methodological self-correction** that is worth carrying into the
paper. The earlier round described `(1 − ρ) / 2` as "the share of player pairs the two quantities
order differently". **That identity belongs to Kendall's tau, not to Spearman's rho**, which is
Pearson's correlation on ranks and does not decompose into pair concordance. The discordance was
re-measured properly with Kendall's tau:

| id | feature | ρ with its volume | τ | as previously stated | correct discordance |
|---|---|---:|---:|---:|---:|
| `F029` **(retained)** | accurate through passes | 0.8143 | 0.6269 | 9.28% | **18.65%** |
| `F027` **(retained)** | shots on target | 0.8304 | 0.6436 | 8.48% | **17.82%** |
| `F034` **(retained)** | accurate smart passes | 0.9070 | 0.7478 | 4.65% | **12.61%** |
| `F006` **(retained, FWD)** | offensive duels won | 0.9518 | 0.8137 | 2.41% | **9.31%** |
| `F036` (excluded) | accurate passes | 0.9789 | 0.8788 | 1.05% | **6.06%** |
| `F037` (excluded) | accurate progressive passes | 0.9787 | 0.8770 | 1.07% | **6.15%** |
| `F028` (excluded) | successful dribbles | 0.9702 | 0.8538 | 1.49% | **7.31%** |
| `F099` (excluded) | accurate forward passes | 0.9658 | 0.8474 | 1.71% | **7.63%** |
| `F096` (excluded) | accurate passes to final third | 0.9529 | 0.8176 | 2.35% | **9.12%** |

**What changed and what did not.** The true discordance is 2.0 to 5.8 times the figure originally
quoted, so the verbal claim that the excluded constructions "are" their own volume was overstated:
`F036` disagrees with `Passes per 90` about **6.06%** of pairs, roughly one pair in sixteen rather
than one in a hundred. **The inventory is unchanged** — the two measures rank the eleven
constructions almost identically (rank agreement 0.991) and the boundary falls between the same
constructions: every retained construction is above **10.78%** at its weakest position and every
excluded one below **9.12%**. The correction changes the strength of the claim, not the decision, and
the corrected form is the one that belongs in the paper.

#### B.2.5 The resulting single-season candidate vector

**15 engineered definitions** (GK 3 · DEF 11 · MID 11 · FWD 14), identical between Versions A and B,
with every approved raw input preserved beside them:

| id | feature | definition | scope |
|---|---|---|---|
| `F041` | valuation change | `mv_end_eur − mv_start_eur` | all |
| `F042` | valuation growth factor | `mv_end_eur / mv_start_eur` | all |
| `F024` | forward pass share | `Forward passes per 90 / Passes per 90` | GK |
| `F001` | expected involvement | `xG per 90 + xA per 90` | outfield |
| `F009` | goal involvement | `Goals per 90 + Assists per 90` | outfield |
| `F005` | offensive duel share | `Offensive duels per 90 / Duels per 90` | outfield |
| `F086` | smart pass share | `Smart passes per 90 / Passes per 90` | outfield |
| `F087` | through pass share | `Through passes per 90 / Passes per 90` | outfield |
| `F027` | shots on target | `Shots per 90 x Shots on target, % / 100` | outfield |
| `F029` | accurate through passes | `Through passes per 90 x Accurate through passes, % / 100` | outfield |
| `F034` | accurate smart passes | `Smart passes per 90 x Accurate smart passes, % / 100` | outfield |
| `F046` | chance quality | `xG per 90 / Shots per 90` | outfield |
| `F006` | offensive duels won | `Offensive duels per 90 x Offensive duels won, % / 100` | FWD |
| `Q_XG` | chance volume squared | `(xG per 90) ^ 2` | FWD |
| `Q_SH` | shot volume squared | `(Shots per 90) ^ 2` | FWD |

Candidate dimensions: single **GK 36 · DEF 95 · MID 95 · FWD 95**.

### B.3 Career classification — the multi-season extension

#### B.3.1 The slot convention and the representation rule

The enriched panel stores each window as per-season slots `_s1` … `_s5`, with **`_s1` the most recent
observed season** for every column family. This was re-verified from source records rather than
assumed: matching every occupied slot's stored minutes against the panel gives **36,670 agreements
and 0 disagreements**, with `_s1` holding the most recent season in **12,261 of 12,261** rows; across
all four objectives **295,061 rows are strictly newest-first, 0 violations**. The build then reverses
the occupied prefix so every construction sees time running forwards — reading slots in file order
would silently invert the sign of every directional feature while leaving peaks and totals untouched.

Windows exist at depths **2, 3 and 5** (there is no depth-4 window in this objective). At depth 2
the `vs_prev`, `vs_mean_prior` and `slope` operators evaluate to the same number exactly — verified
for every metric and position — and separate at depth 5. **This structural equivalence is documented
rather than repaired**, and it does not justify a depth-specific schema.

#### B.3.2 The four historical operators

| operator | definition | professional concept |
|---|---|---|
| `vs_prev` | `m_t − m_{t−1}` | change since the previous observed season |
| `vs_mean_prior` | `m_t − mean(m over the earlier observed seasons)` | the current season against his own normal level |
| `vs_peak` | `dir x (m_t − best)`, best = max if higher is better, min if lower is better | how far short of his own best season he is; 0 means at it |
| `slope` | OLS slope of `m` on the observed-season index | direction and strength of development |

The slope is closed-form: **nothing is fitted.** `vs_peak` respects metric direction — for
`Conceded goals per 90` the peak is the *minimum* and the construction is negated, so 0 always means
"at his own best" whichever way the metric runs. Every registry row carries a `higher_is_better` flag
so no downstream reader has to infer it.

#### B.3.3 The five historical blocks

| block | content | features |
|---|---|---:|
| **A** economic development | `A1_mv_vs_peak`, `A2_mv_log_change`, `A3_mv_log_slope`, `A4_seasons_since_peak`, `A5_max_fee_log`, `A6_years_since_max_fee` | 6, all positions |
| **B** professional development | position metric groups x operators: group A and B take all four operators, group C takes `vs_prev` and `slope` only, group D (`F001`, `F009`) takes `vs_peak` only | GK 20 · DEF 44 · MID 46 · FWD 46 |
| **C** competitive-level development | `C1_league_at_best`, `C2_league_step_vs_prev`, `C3_league_net_progression` | 3 |
| **D** playing-time development | `D1_minutes_vs_prev` | 1 |
| **E** historical-window information | `E1_observed_seasons`, `E2_calendar_span` | 2 |

**Group D is not redundant with the component peaks.** `BD_F001_vs_peak` and `BD_F009_vs_peak` sum
their components *within each season first* and then take the maximum over seasons. Because `max()`
is not linear, the aggregate's peak-relative value differs from the sum of its components' in about
half of all rows — a player's best *combined* season is usually not the season of both component
bests. The linear operators on these aggregates *are* exactly redundant, which is why group D carries
only the peak.

**The honest report on block B.** It is a large, uniformly weak block: 82 features, median |ρ|
**0.035**, with 89 of 312 cells reaching p < 0.05. *Its value is professional coverage, not individual
strength, and no selection decision was taken from these figures.* The strongest constructions are
`BA_key_passes_slope` (ρ 0.105), `BC_fwd_passes_slope` (0.099) and
`BA_key_passes_vs_mean_prior` (0.089). The newly approved `vs_prev` family is the weakest operator
family in the representation — 22 constructions, median |ρ| 0.026, 9 of 80 cells significant — and was
**retained deliberately**: a single-season change is a distinct professional statement from a
trajectory, and at a pre-selection stage weak association is not grounds for exclusion.

Two further checks were run on the block and both support its construction. A development feature
that merely tracks the current level is not carrying development: only **1 of 80** constructions
exceeds |ρ| 0.7 against the cutoff level of its own source metric, and the median is 0.412 — the
closest trackers are bounded percentage metrics, where a player near a ceiling has little room to
move. And the operators overlap less than they might: pooled across depths (an upper bound, since
depth 2 makes three of the four identical by construction), `vs_prev` and `slope` are the most
distinct pair at median |ρ| 0.677, `vs_mean_prior` and `vs_peak` the least at 0.872. Both were
retained by explicit decision, on the ground that **correlation measures how often two features order
players alike, not whether they mean the same thing** — a player above his own normal level but short
of his best season falls precisely between them.

Candidate dimensions: multi **GK 68 · DEF 151 · MID 153 · FWD 153**. Validation: **314 checks, 0
failed.**

### B.4 Market value

#### B.4.1 The approved representation

| component | GK | DEF | MID | FWD |
|---|---:|---:|---:|---:|
| original raw inputs | 33 | 84 | 84 | 81 |
| single-season engineered | 7 | 17 | 17 | 17 |
| **single-season vector** | **40** | **101** | **101** | **98** |
| economic development (A) | 5 | 5 | 5 | 5 |
| professional development (B), with combined peaks | 8 | 46 | 46 | 46 |
| league-level development (C) | 3 | 3 | 3 | 3 |
| playing-time development (E) | 5 | 5 | 5 | 5 |
| **multi-season vector** | **61** | **160** | **160** | **157** |

One consistent representation across history depths **and across prediction horizons**: the column
set is identical at depths 2, 3, 4 and 5 and identical for the +1y, +2y and +3y targets.

#### B.4.2 The 17 single-season constructions

Each was proposed with an explicit professional motivation and measured with both a direct and a
partial association against all three horizons. The partial is the informative one, because the
objective's dominant structural relationship is mean reversion against a baseline the model already
sees.

| id | construction | formula | positions |
|---|---|---|---|
| `A1` | log season-end market value | `log(mv_season_end_eur)` | all |
| `A2` | within-season log change in market value | `log(mv_end) − log(mv_start)` | all |
| `A5` | value relative to the player's own league | `log(mv_end) − median log(mv_end)` over development rows of the same league in seasons ≤ Y; **undefined** where that league has fewer than 10 such rows | all |
| `B1` | minutes per appearance | `minutes / matches` | all |
| `C2` | value relative to the Club Tier median | `log(mv_end) − median log(mv_end)` within `club_tier`, seasons ≤ Y | all |
| `D2` | goals and assists per 90 | `Goals per 90 + Assists per 90` | outfield |
| `D3` | finishing over expectation | `Goals per 90 − xG per 90` | outfield |
| `D7` | successful duels per 90 | `Duels per 90 x Duels won, % / 100` | outfield |
| `E4` | log value interacted with age | `log(mv_end) x age` | all |
| `R2` | progressive-run share of progression | `Progressive runs / (Progressive passes + Progressive runs)` | outfield |
| `R3` | successful dribbles per 90 | `Dribbles per 90 x Successful dribbles, % / 100` | outfield |
| `R6` | successful through passes per 90 | `Through passes per 90 x Accurate through passes, % / 100` | outfield |
| `S1` | shots on target per 90 | `Shots per 90 x Shots on target, % / 100` | outfield |
| `U1` | aerial duels won per 90 | `Aerial duels per 90 x Aerial duels won, % / 100` | all |
| `U2` | offensive duels won per 90 | `Offensive duels per 90 x Offensive duels won, % / 100` | outfield |
| `U3` | defensive duels won per 90 | `Defensive duels per 90 x Defensive duels won, % / 100` | outfield |
| `T1` | expected involvement per 90 | `xG per 90 + xA per 90` | outfield |

The professional reasoning is recorded one line per construction. Three carry the objective's
central ideas: **`A5`** prices the player against his own league's normal, because the league is the
market a selling club actually sells into; **`C2`** separates "well paid for this club" from "at a
well-paying club"; and **`E4`** encodes that the same price means something different at 19 and at 31,
the single most important interaction in valuation. The largest single association in the
single-season vector is `E4` (ρ −0.4137 to −0.2555 across positions), and it falls to −0.1793 to
−0.1019 once age is controlled — which is the correct reading of an interaction built from age.

#### B.4.3 The historical operators and blocks

The same four operators as classification, with definitions restated for the log-valuation context:
`vs_prev` (`v_k − v_{k−1}`), `vs_mean_prior` (`v_k − mean(v_1…v_{k−1})`), `vs_peak`
(`v_k − max(v_1…v_k)`, bounded above at zero) and `slope` (OLS on the observed-season index). **All
four are applied to every approved professional source metric, and the decision is taken at the
source-metric level**: a metric is either in the historical representation with all four operators or
out of it. No operator is selected independently and no construction has to clear a statistical
threshold of its own — *that is what the selection stage is for.*

Block A (economic development) is the one to read carefully, because it demonstrates the method:

| id | construction | ρ (direct) | partial ρ |
|---|---|---|---|
| `HA1` | value against its own historical peak | +0.1875 to +0.2436 | +0.0091 to +0.0779 |
| `HA3` | trajectory of the valuation across the window | +0.1203 to +0.2013 | −0.1076 to +0.0214 |
| `HA4` | observed seasons since the valuation peak | −0.2635 to −0.2018 | −0.0810 to −0.0314 |
| `HA5` | value against the mean of prior seasons | +0.1310 to +0.2125 | −0.0961 to +0.0405 |
| `HA7` | largest transfer fee ever paid, log units | −0.2398 to −0.0854 | −0.0171 to +0.0481 |

**The economic block carries by far the largest raw associations in the representation (|ρ| around
0.20) and much the smallest once age and current value are controlled (|partial| around 0.035). That
gap is the point**: most of what these columns know is the current price level, which the vector
already carries in `A1`. What survives the control is the part about the trajectory, and that is what
they are carried for. `HA7` is included on a professional argument that measurement supports — *a
valuation is an estimate; a fee is a realised price* — and in the classification study the equivalent
construction was the single strongest feature in the entire historical representation.

### B.5 Destination performance

#### B.5.1 What the EDA established

Five findings drive the whole proposal, and each is a measurement:

1. **Persistence is strong but uneven, and the pattern is professional.** Style and volume metrics
   travel with the player (FWD `Dribbles per 90` 0.78, DEF `Aerial duels per 90` 0.74); team outcomes
   do not (GK `Shots against per 90` 0.13, `Conceded goals per 90` 0.145).
2. **League tier is preserved across a transfer (ρ 0.71–0.75); club tier is not (ρ −0.02 to +0.07).**
   The standing of the club a player joins is close to genuinely new information.
3. **The environment effect is signed by metric family.** 28 of 36 metrics are suppressed by moving up
   a division and inflated by moving down; the eight exceptions are all defensive-workload or
   goals-against metrics.
4. **Playing time moderates persistence on 35 of 36 (position, target) pairs** — and the single
   exception, GK `Conceded goals per 90`, gets *worse* with more minutes, because the extra
   observations are of the team rather than the player.
5. **Rescaling a metric by a league norm destroys information; the destination norm as a separate
   feature carries it.** The intuitive construction is the wrong one, and only measurement separates
   them.

#### B.5.2 Four proposal rounds, then approval

Round one proposed 18 constructions, of which six were approved. Round two measured 35 further
economic, composition and contextual constructions and proposed eight. Round three recomputed the
norm construction under per-position norms and reconsidered two combined measures. Round four rebuilt
the norm from the full player-season resource and re-read every measured construction under a
multi-output summary, reinstating six. **Approval closed the stage at 17 constructions, with 17
excluded** — an unusually clean 50/50 split that is itself worth reporting.

| approved | column |
|---|---|
| league tier change | `fe_league_tier_change` |
| club tier change | `fe_club_tier_change` |
| destination-league positional norm | `fe_norm__<metric>` |
| minutes per match | `fe_minutes_per_match` |
| valuation relative to the destination league | `fe_valuation_vs_dest_league` |
| possession involvement | `fe_possession_involvement` |
| defensive action volume | `fe_defensive_action_volume` |
| within-season market-value change | `fe_mv_within_season_change` |
| xG per shot | `fe_xg_per_shot` |
| progressive share of passing | `fe_progressive_pass_share` |
| progressive-run share of progression | `fe_progressive_run_share` |
| goals and assists per 90 | `fe_goals_assists` |
| expected involvement (xG + xA) | `fe_expected_involvement` |
| aerial duels won per 90 | `fe_aerial_duels_won` |
| successful dribbles per 90 | `fe_successful_dribbles` |
| offensive duels won per 90 | `fe_offensive_duels_won` |
| defensive share of successful actions | `fe_defensive_action_share` |

The 17 excluded were: upward-move and downward-move indicators, league norm gap, shrunk source
value, age distance from peak, mid-season arrival, calendar-format change, return to a former club,
destination not a first team, days between season starts, total duel volume, forward-pass share,
box-touch share of involvement, long-pass share, fouls per defensive duel, total progression per 90,
and accurate long passes per 90.

#### B.5.3 The historical extension — where this objective departs from the template

The market-value operators were applied first, unchanged, and **returned near-zero direct
correlations with large negative partials.** That is a signpost rather than a puzzle: with the cutoff
value controlled, the only variation left in `v_cut − mean(prior)` is minus the variation in
`mean(prior)`, so a large negative partial on a difference feature says *the level is what predicts.*
Measured directly:

| position | multi-season mean, direct ρ | cutoff season alone | gain | partial, controlling the cutoff |
|---|---:|---:|---:|---:|
| GK | **+0.4213** | +0.3656 | +0.0557 | **+0.2338** |
| DEF | **+0.5922** | +0.5099 | +0.0616 | **+0.3492** |
| MID | **+0.7229** | +0.6702 | +0.0568 | **+0.3775** |
| FWD | **+0.6217** | +0.5292 | +0.0858 | **+0.3448** |
| **all** | **+0.6058** | +0.5186 | +0.0616 | **+0.3495** |

**The multi-season mean beats the cutoff season on 36 of 36 (position, metric) pairs — every one —
and its partial of +0.35 exceeds any association measured in the single-season stage**, where the
strongest engineered partial was +0.3202.

Professionally this is the expected answer: one season is a noisy estimate of how good a player is at
something, his observed history is a better one, and in an objective dominated by same-metric
persistence a better estimate of the quantity being persisted is worth more than any new
construction. **It is also the exact opposite of the market-value answer, for a principled reason.**
There the target *is* a change in valuation, so change features are the natural parameterisation and
the level is already carried by the current price; here the target is the **level** of a metric in a
new environment. The approved operator set therefore keeps the four-operator structure of the other
two objectives and **substitutes the multi-season `mean` for their `vs_mean_prior`** — the adaptation
the evidence calls for, at the same width.

| operator | definition |
|---|---|
| `mean` | `mean(v_s1 … v_s<depth>)` — the best available estimate of the level |
| `vs_prev` | `v_s1 − v_s2` — the most recent step, in full, including its noise |
| `vs_peak` | `min(v_s1 − max(v_s1 … v_s<depth>), 0)` — 0 means at his own best |
| `slope` | OLS slope on the chronological observed-season index |

| block | constructions | GK | DEF | MID | FWD |
|---|---|---:|---:|---:|---:|
| **A** economic | `HA1`–`HA5`, `HA7`, `HA9` | 7 | 7 | 7 | 7 |
| **B1** scoring metrics | the position's target metrics x 4 operators | 24 | 40 | 40 | 40 |
| **B2** shared vocabulary | the shared vocabulary x 4 operators | 12 | 16 | 16 | 4 |
| **B3** combined peaks | `HG_T1_vs_peak`, `HG_D2_vs_peak` | 0 | 2 | 2 | 2 |
| **C** league level | `HC1`, `HC2`, `HC3` | 3 | 3 | 3 | 3 |
| **D** playing time | `HD1`, `HD2`, `HD3` | 3 | 3 | 3 | 3 |
| **historical additions** | | **49** | **71** | **71** | **59** |

Candidate dimensions: single **GK 46 · DEF 109 · MID 112 · FWD 107**; multi **GK 95 · DEF 180 ·
MID 183 · FWD 166**. Validation: **84 checks** (single) and **128 checks** (multi), all passing.

#### B.5.4 The historical exclusions, with their evidence

This register is the clearest demonstration in the whole study that exclusions were measured:

| excluded | the evidence |
|---|---|
| `vs_mean_prior` from block B | measured at a primary partial of 0.0090–0.2708, comparable to the other change operators — but it is an **exact linear combination** of the cutoff value, the mean and the depth, so excluding it keeps the four-operator width at no informational cost the mean does not already cover |
| `HA8` seasons since the largest prior fee | coverage **0.2326** here against near-complete coverage in career classification (a player-level panel rather than a transfer-level one), *and* it was classification's weakest economic feature (partial 0.002). **Low coverage and no association together; either alone would not have been sufficient** |
| `HA10` fee-record growth | needs a fee at the oldest slot as well as the cutoff; coverage 0.3648 |
| the most-recent-fee construction | duplicates `HA7` to within **0.0006** at every position — for most players the largest prior fee *is* the most recent |
| the window mean of log valuation | the level of the market's assessment is already carried by `mv_pre_transfer_eur` and the single-season valuation construction. The one block where the level adds nothing and the change forms carry everything |
| the recorded `tier_best` constructions | inert, 0.0023–0.0039 |
| all club-tier historical constructions | review instruction; neither of the other objectives carries a club-tier level-share construction either |
| block E (`HE1`, `HE2`) | withdrawn at approval; both were proposed with the caveat that they are confounded with league coverage rather than measuring the player |
| the window peak in block B beyond `vs_peak` | once the cutoff value and the mean are both controlled it carries 0.0265 and is positive on only **12 of 36** pairs |

**One published formula was caught as degenerate by the review and withdrawn.** The published `HC1`,
`min(tier_cut − min(tier), 0)`, is **constant on every row** — a smaller tier number is a stronger
division, so the clamp always returns zero; verified as 1 distinct value at all four positions.
Separately, the measurement reported for it had used `nanmax`, so it had evaluated the cutoff against
the *weakest* level — a third different quantity. Both the formula and the quantity measured for it
were withdrawn. This is recorded because it is the kind of error that survives into publication
unless something explicitly checks for constancy.

### B.6 The three historical representations, compared

| | career classification | market value | destination performance |
|---|---|---|---|
| A economic | 6 | 5 | **7** |
| B professional | 18 / 48 / 46 / 48 | 8 / 46 / 46 / 46 | **36 / 58 / 58 / 46** |
| C competitive level | 4 | 3 | **3** |
| D playing time | 4 | 5 | **3** |
| other | 2 | — | **0** |
| **historical total** | **34 / 64 / 62 / 64** | **21 / 59 / 59 / 59** | **49 / 71 / 71 / 59** |
| operators per metric | 4 | 4 | **4** |
| of which the LEVEL | 0 | 0 | **1 (`mean`)** |
| metrics in block B | 3 / 6 / 6 / 7 | 2 / 11 / 11 / 11 | **9 / 14 / 14 / 11** |

The three representations are deliberately the same **width** — four operators per source metric,
decided at the source-metric level — while differing in **content** exactly where the target demands
it. The destination-performance representation is larger at goalkeeper for a structural reason: that
objective scores keepers on six metrics where market value prices them on two, so the goalkeeper
block is three times as wide before any choice is made.

**The single most transferable methodological finding in this section** is that the *same* operator
family, applied to three different targets, gives three different answers about which operator
matters — change operators for a change target, the level operator for a level target — and that this
was discovered by measurement after the template was applied unchanged, not anticipated. A study that
had fixed its operator set from the first objective would have carried the wrong parameterisation
into the third.
