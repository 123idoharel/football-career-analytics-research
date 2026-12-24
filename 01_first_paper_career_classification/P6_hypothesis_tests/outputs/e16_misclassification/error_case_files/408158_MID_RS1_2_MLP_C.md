# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `408158` |
| player | D. Rice |
| position | MID |
| horizon | RS1_2 |
| algorithm | MLP |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.000250729790423 |
| p(Elite) | 0.999294638634 |
| p(Superstar) | 0.000454635621281 |
| SHAP drivers | `trend_progressive_passes(-0.0212386); mv_log_last_horizon(+0.0211008); Defensive duels won, %(-0.019969)` |

## Feature values, that dataset's final selected set (35 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 18.461328 |
| `height_cm` | 185 |
| `minutes_share_horizon` | 0.698977 |
| `mv_log_last_horizon` | 17.622173 |
| `prior_paid_transfers_horizon` | 0 |
| `prior_max_paid_transfer_fee_log_horizon` | 0 |
| `inj_days_out_horizon` | 14 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 37.9703534825 |
| `Accurate passes, %` | 88.0019980119 |
| `Progressive passes per 90` | 6.20971344907 |
| `Long passes per 90` | 3.91753608032 |
| `Accurate long passes, %` | 54.3296689436 |
| `Passes to penalty area per 90` | 0.511194310814 |
| `xA per 90` | 0.0134156034302 |
| `Assists per 90` | 0 |
| `Smart passes per 90` | 0.129382974273 |
| `Dribbles per 90` | 0.789422714913 |
| `Successful dribbles, %` | 52.407938043 |
| `Progressive runs per 90` | 0.735597155407 |
| `xG per 90` | 0.0368312068605 |
| `Non-penalty goals per 90` | 0.0402468102907 |
| `Shots per 90` | 0.471480861744 |
| `Defensive duels per 90` | 6.81337167956 |
| `Defensive duels won, %` | 68.5063724396 |
| `PAdj Interceptions` | 6.08123405145 |
| `PAdj Sliding tackles` | 0.873909224012 |
| `Aerial duels per 90` | 3.33325245764 |
| `Aerial duels won, %` | 52.5405411301 |
| `Yellow cards per 90` | 0.0935390085756 |
| `trend_progressive_passes` | -0.88 |
| `trend_xa` | 0.02 |
| `trend_xg` | 0.04 |
| `minutes_share_trend_horizon` | 0.477485380117 |
| `mv_recent_change_horizon` | 1.50407739678 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

