# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `439051` |
| player | L. Openda |
| position | FWD |
| horizon | RS1_5 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.000165129017614 |
| p(Elite) | 0.0272442821739 |
| p(Superstar) | 0.972590588809 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (35 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 20.372348 |
| `minutes_share_horizon` | 0.857407 |
| `minutes_per_appearance_horizon` | 79.8276 |
| `weakest_season_minutes_share_horizon` | 0.770988 |
| `mv_log_last_horizon` | 17.727534 |
| `prior_paid_transfers_horizon` | 3 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.50439 |
| `tier1_minutes_share_horizon` | 0.584017 |
| `Non-penalty goals per 90` | 0.505607631389 |
| `Shots per 90` | 2.93849532037 |
| `Shots on target, %` | 48.1258149487 |
| `Touches in box per 90` | 5.28644780418 |
| `Offensive duels per 90` | 10.419 |
| `xA per 90` | 0.118704103672 |
| `Assists per 90` | 0.142522678186 |
| `Passes to penalty area per 90` | 1.96337508999 |
| `Crosses per 90` | 1.91017062635 |
| `Dribbles per 90` | 3.83553851692 |
| `Successful dribbles, %` | 48.4825132805 |
| `Progressive runs per 90` | 1.72965154788 |
| `Aerial duels per 90` | 2.52087832973 |
| `Passes per 90` | 17.5983081353 |
| `Accurate passes, %` | 69.6231669531 |
| `Defensive duels per 90` | 3.11295536357 |
| `Defensive duels won, %` | 55.6250747856 |
| `PAdj Interceptions` | 1.55961411087 |
| `Fouls suffered per 90` | 2.03667098632 |
| `trend_xg` | -0.1725 |
| `trend_touches_in_box` | -0.925 |
| `trend_xa` | -0.0375 |
| `trend_dribbles` | 0.1625 |
| `minutes_share_trend_horizon` | -0.00955117914612 |
| `mv_recent_change_horizon` | -0.182321556794 |
| `mv_vs_prior_peak_horizon` | -0.182321556794 |
| `tier_direction_horizon` | 1 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

