# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `209521` |
| player | R. Jiménez |
| position | FWD |
| horizon | RS1_5 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.00529395492653 |
| p(Elite) | 0.378436647166 |
| p(Superstar) | 0.616269397907 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (35 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 24.156057 |
| `minutes_share_horizon` | 0.608302 |
| `minutes_per_appearance_horizon` | 62.4679 |
| `weakest_season_minutes_share_horizon` | 0.280392 |
| `mv_log_last_horizon` | 17.50439 |
| `prior_paid_transfers_horizon` | 3 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.453097 |
| `tier1_minutes_share_horizon` | 0.692663 |
| `Non-penalty goals per 90` | 0.360636223704 |
| `Shots per 90` | 2.90767060031 |
| `Shots on target, %` | 39.6804653709 |
| `Touches in box per 90` | 4.13621549513 |
| `Offensive duels per 90` | 9.70706618779 |
| `xA per 90` | 0.137702411493 |
| `Assists per 90` | 0.148002052335 |
| `Passes to penalty area per 90` | 1.91999179066 |
| `Crosses per 90` | 1.32300974859 |
| `Dribbles per 90` | 3.28801231401 |
| `Successful dribbles, %` | 49.9998574731 |
| `Progressive runs per 90` | 1.28363776296 |
| `Aerial duels per 90` | 6.28004822986 |
| `Passes per 90` | 25.2754376603 |
| `Accurate passes, %` | 75.7728984535 |
| `Defensive duels per 90` | 3.18801231401 |
| `Defensive duels won, %` | 53.9149494289 |
| `PAdj Interceptions` | 2.89646998461 |
| `Fouls suffered per 90` | 1.11834684454 |
| `trend_xg` | -0.035 |
| `trend_touches_in_box` | 0.0475 |
| `trend_xa` | 0.0075 |
| `trend_dribbles` | 0.1875 |
| `minutes_share_trend_horizon` | 0.525047299622 |
| `mv_recent_change_horizon` | 0.133531392625 |
| `mv_vs_prior_peak_horizon` | 0.133531392625 |
| `tier_direction_horizon` | 1 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

