# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `201602` |
| player | S. Mané |
| position | FWD |
| horizon | RS1_3 |
| algorithm | MLP |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.0647247731686 |
| p(Elite) | 0.876439750195 |
| p(Superstar) | 0.0588354468346 |
| SHAP drivers | `prior_paid_transfers_horizon(-0.0537633); mv_log_last_horizon(+0.0478669); Passes to penalty area per 90(+0.0352901)` |

## Feature values, that dataset's final selected set (35 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 23.22245 |
| `minutes_share_horizon` | 0.723489 |
| `minutes_per_appearance_horizon` | 79.8172 |
| `weakest_season_minutes_share_horizon` | 0.673392 |
| `mv_log_last_horizon` | 18.064006 |
| `prior_paid_transfers_horizon` | 3 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.533949 |
| `tier1_minutes_share_horizon` | 1 |
| `Non-penalty goals per 90` | 0.410743634649 |
| `xG per 90` | 0.420352957025 |
| `Shots per 90` | 2.47536844941 |
| `Shots on target, %` | 41.1771912297 |
| `Touches in box per 90` | 4.3986595716 |
| `Offensive duels per 90` | 15.3152970497 |
| `xA per 90` | 0.184114239526 |
| `Assists per 90` | 0.184402532669 |
| `Passes to penalty area per 90` | 3.32109120302 |
| `Crosses per 90` | 2.28089855853 |
| `Dribbles per 90` | 7.17885895191 |
| `Successful dribbles, %` | 52.0301896013 |
| `Progressive runs per 90` | 1.9758507342 |
| `Aerial duels per 90` | 3.85678566617 |
| `Aerial duels won, %` | 29.8716385389 |
| `Passes per 90` | 34.7093493197 |
| `Accurate passes, %` | 80.7179749068 |
| `Defensive duels per 90` | 4.24179172841 |
| `Defensive duels won, %` | 58.8582188166 |
| `PAdj Interceptions` | 2.71777583187 |
| `Fouls suffered per 90` | 2.06032870807 |
| `trend_xg` | 0.03 |
| `trend_touches_in_box` | 0.245 |
| `trend_xa` | 0.02 |
| `trend_dribbles` | -2.205 |
| `mv_recent_change_horizon` | 0.559615787935 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

