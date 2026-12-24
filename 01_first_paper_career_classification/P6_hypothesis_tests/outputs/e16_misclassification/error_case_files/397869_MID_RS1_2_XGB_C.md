# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `397869` |
| player | F. Valverde |
| position | MID |
| horizon | RS1_2 |
| algorithm | XGB |
| true class | **Superstar** |
| predicted class | **Regular** |
| p(Regular) | 0.742212176323 |
| p(Elite) | 0.174541667104 |
| p(Superstar) | 0.0832462012768 |
| SHAP drivers | `mv_log_last_horizon(+0.0342945); trend_progressive_passes(-0.0249578); Accurate long passes, %(+0.0235927)` |

## Feature values, that dataset's final selected set (35 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 18.94319 |
| `height_cm` | 182 |
| `minutes_share_horizon` | 0.293275 |
| `mv_log_last_horizon` | 16.811243 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 15.424949 |
| `inj_days_out_horizon` | 57 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 41.3659272183 |
| `Accurate passes, %` | 84.2716211005 |
| `Progressive passes per 90` | 6.81876370887 |
| `Long passes per 90` | 3.76822532403 |
| `Accurate long passes, %` | 71.4226262789 |
| `Passes to penalty area per 90` | 1.57134097707 |
| `xA per 90` | 0.02 |
| `Assists per 90` | 0 |
| `Smart passes per 90` | 0.763484546361 |
| `Dribbles per 90` | 1.7025772682 |
| `Successful dribbles, %` | 42.1019917315 |
| `Progressive runs per 90` | 1.16800099701 |
| `xG per 90` | 0.0725772681954 |
| `Non-penalty goals per 90` | 0 |
| `Shots per 90` | 1.03092721834 |
| `Defensive duels per 90` | 4.30391824526 |
| `Defensive duels won, %` | 51.0397061733 |
| `PAdj Interceptions` | 5.79020937188 |
| `PAdj Sliding tackles` | 0.828928215354 |
| `Aerial duels per 90` | 2.15121635095 |
| `Aerial duels won, %` | 56.2565758434 |
| `Yellow cards per 90` | 0.181196410768 |
| `trend_progressive_passes` | 0.8 |
| `trend_xa` | 0 |
| `trend_xg` | -0.05 |
| `minutes_share_trend_horizon` | -0.177777777778 |
| `mv_recent_change_horizon` | 1.20397280433 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

