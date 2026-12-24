# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `419550` |
| player | B. Soumaré |
| position | MID |
| horizon | RS1_2 |
| algorithm | MLP |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.00892043486238 |
| p(Elite) | 0.00238037575036 |
| p(Superstar) | 0.988699257374 |
| SHAP drivers | `age_at_first_observed_rs(-0.292695); trend_xg(-0.0935951); trend_progressive_passes(-0.0890421)` |

## Feature values, that dataset's final selected set (35 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 18.340862 |
| `height_cm` | 188 |
| `minutes_share_horizon` | 0.176754 |
| `mv_log_last_horizon` | 15.830414 |
| `prior_paid_transfers_horizon` | 0 |
| `prior_max_paid_transfer_fee_log_horizon` | 0 |
| `inj_days_out_horizon` | 0 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 50.9145905707 |
| `Accurate passes, %` | 88.3042108567 |
| `Progressive passes per 90` | 8.33563275434 |
| `Long passes per 90` | 2.23245657568 |
| `Accurate long passes, %` | 46.6743731104 |
| `Passes to penalty area per 90` | 1.11543424318 |
| `xA per 90` | 0.0546401985112 |
| `Assists per 90` | 0.0750372208437 |
| `Smart passes per 90` | 1.11225806452 |
| `Dribbles per 90` | 1.93833746898 |
| `Successful dribbles, %` | 57.6942763874 |
| `Progressive runs per 90` | 1.8640942928 |
| `xG per 90` | 0.0482382133995 |
| `Non-penalty goals per 90` | 0.0750372208437 |
| `Shots per 90` | 0.300148883375 |
| `Defensive duels per 90` | 7.66545905707 |
| `Defensive duels won, %` | 58.2495951676 |
| `PAdj Interceptions` | 4.44548387097 |
| `PAdj Sliding tackles` | 0.506476426799 |
| `Aerial duels per 90` | 2.00960297767 |
| `Aerial duels won, %` | 44.4974972526 |
| `Yellow cards per 90` | 0.224317617866 |
| `trend_progressive_passes` | 2.38 |
| `trend_xa` | -0.01 |
| `trend_xg` | 0.09 |
| `minutes_share_trend_horizon` | 0.0254385964912 |
| `mv_recent_change_horizon` | 0.405465108108 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

