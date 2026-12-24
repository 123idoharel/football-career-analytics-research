# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `-61091` |
| player | Antony |
| position | MID |
| horizon | RS1_3 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.0622059879561 |
| p(Elite) | 0.267225038735 |
| p(Superstar) | 0.670568973309 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (38 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 20.350445 |
| `height_cm` | 174 |
| `minutes_share_horizon` | 0.555853 |
| `minutes_per_appearance_horizon` | 70.0375 |
| `weakest_season_minutes_share_horizon` | 0.535965 |
| `mv_log_last_horizon` | 17.909855 |
| `prior_max_paid_transfer_fee_log_horizon` | 18.369387 |
| `tier1_minutes_share_horizon` | 0.340353 |
| `Passes per 90` | 45.2817347849 |
| `Accurate passes, %` | 80.738500641 |
| `Progressive passes per 90` | 6.31624308406 |
| `Long passes per 90` | 1.34917722649 |
| `Accurate long passes, %` | 55.947060523 |
| `Passes to penalty area per 90` | 5.7657808317 |
| `Crosses per 90` | 3.95064965197 |
| `xA per 90` | 0.195568445476 |
| `Assists per 90` | 0.225736212743 |
| `Smart passes per 90` | 1.22121006604 |
| `Dribbles per 90` | 7.30822416563 |
| `Successful dribbles, %` | 54.9425722221 |
| `Progressive runs per 90` | 3.27883276816 |
| `xG per 90` | 0.276646439407 |
| `Non-penalty goals per 90` | 0.335229341424 |
| `Shots per 90` | 3.27760485454 |
| `Defensive duels per 90` | 4.16193824737 |
| `Defensive duels won, %` | 50.1913040421 |
| `PAdj Interceptions` | 3.07664822417 |
| `PAdj Sliding tackles` | 0.43168302695 |
| `Aerial duels per 90` | 1.36633767624 |
| `Aerial duels won, %` | 36.4526356819 |
| `Yellow cards per 90` | 0.180364090666 |
| `trend_progressive_passes` | -2.57 |
| `trend_xa` | -0.145 |
| `trend_xg` | 0.02 |
| `trend_padj_interceptions` | -0.405 |
| `minutes_share_trend_horizon` | 0.00211988304094 |
| `mv_vs_prior_peak_horizon` | 0.538996500733 |
| `tier_direction_horizon` | 1 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

