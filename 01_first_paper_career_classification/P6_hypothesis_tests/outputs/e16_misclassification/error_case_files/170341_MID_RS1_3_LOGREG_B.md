# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `170341` |
| player | J. Draxler |
| position | MID |
| horizon | RS1_3 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.133387301656 |
| p(Elite) | 0.140972226173 |
| p(Superstar) | 0.725640472171 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (38 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 21.776865 |
| `height_cm` | 185 |
| `minutes_share_horizon` | 0.441667 |
| `minutes_per_appearance_horizon` | 68.1429 |
| `weakest_season_minutes_share_horizon` | 0.327932 |
| `mv_log_last_horizon` | 17.216708 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.576711 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 46.9350489168 |
| `Accurate passes, %` | 88.007615843 |
| `Progressive passes per 90` | 6.46083333333 |
| `Long passes per 90` | 3.03191823899 |
| `Accurate long passes, %` | 70.4695441465 |
| `Passes to penalty area per 90` | 3.16089098532 |
| `Crosses per 90` | 1.36980083857 |
| `xA per 90` | 0.206018518519 |
| `Assists per 90` | 0.205793151642 |
| `Smart passes per 90` | 2.32549266247 |
| `Dribbles per 90` | 5.15445317959 |
| `Successful dribbles, %` | 55.4844519319 |
| `Progressive runs per 90` | 1.49581062194 |
| `xG per 90` | 0.229516072676 |
| `Non-penalty goals per 90` | 0.22108665269 |
| `Shots per 90` | 1.77867575122 |
| `Defensive duels per 90` | 3.58371942697 |
| `Defensive duels won, %` | 55.2611270835 |
| `PAdj Interceptions` | 3.3458490566 |
| `PAdj Sliding tackles` | 0.337192522711 |
| `Aerial duels per 90` | 2.08997204752 |
| `Aerial duels won, %` | 42.1025840007 |
| `Yellow cards per 90` | 0.125997554158 |
| `trend_progressive_passes` | 1.05147764706 |
| `trend_xa` | -0.04 |
| `trend_xg` | -0.0702305882353 |
| `trend_padj_interceptions` | 1.79104705882 |
| `minutes_share_trend_horizon` | 0.0570005828842 |
| `mv_vs_prior_peak_horizon` | -0.154150679827 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

