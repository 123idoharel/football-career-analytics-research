# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `-105042` |
| player | Ilaix Moriba |
| position | MID |
| horizon | RS1_2 |
| algorithm | XGB |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.203025579453 |
| p(Elite) | 0.226364135742 |
| p(Superstar) | 0.570610284805 |
| SHAP drivers | `age_at_first_observed_rs(-0.315005); mv_log_last_horizon(-0.106496); trend_progressive_passes(-0.0890507)` |

## Feature values, that dataset's final selected set (35 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 17.448323 |
| `height_cm` | 185 |
| `minutes_share_horizon` | 0.216082 |
| `mv_log_last_horizon` | 16.012735 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 16.624913 |
| `inj_days_out_horizon` | 45 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 38.1774830853 |
| `Accurate passes, %` | 88.3581662299 |
| `Progressive passes per 90` | 4.62599458728 |
| `Long passes per 90` | 1.51787550744 |
| `Accurate long passes, %` | 75.9976731954 |
| `Passes to penalty area per 90` | 1.64465493911 |
| `xA per 90` | 0.0239851150203 |
| `Assists per 90` | 0.0597767253045 |
| `Smart passes per 90` | 0.490446549391 |
| `Dribbles per 90` | 3.89819350474 |
| `Successful dribbles, %` | 57.8112543022 |
| `Progressive runs per 90` | 1.15670500677 |
| `xG per 90` | 0.155642760487 |
| `Non-penalty goals per 90` | 0.0597767253045 |
| `Shots per 90` | 1.58700270636 |
| `Defensive duels per 90` | 8.58433694181 |
| `Defensive duels won, %` | 55.319560486 |
| `PAdj Interceptions` | 4.82599458728 |
| `PAdj Sliding tackles` | 1.10074424899 |
| `Aerial duels per 90` | 4.32525033829 |
| `Aerial duels won, %` | 43.6597217147 |
| `Yellow cards per 90` | 0.54698240866 |
| `trend_progressive_passes` | 1.34 |
| `trend_xa` | -0.01 |
| `trend_xg` | -0.24 |
| `minutes_share_trend_horizon` | 0.0877192982456 |
| `mv_recent_change_horizon` | -1.02165124753 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

