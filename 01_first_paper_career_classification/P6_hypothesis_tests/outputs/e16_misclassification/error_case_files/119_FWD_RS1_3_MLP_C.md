# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `119` |
| player | L. Messi |
| position | FWD |
| horizon | RS1_3 |
| algorithm | MLP |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.0536600388587 |
| p(Elite) | 0.722430229187 |
| p(Superstar) | 0.223909705877 |
| SHAP drivers | `Shots per 90(+0.295706); Passes to penalty area per 90(+0.178276); Dribbles per 90(-0.172197)` |

## Feature values, that dataset's final selected set (35 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 28.019165 |
| `minutes_share_horizon` | 0.868421 |
| `minutes_per_appearance_horizon` | 86.5049 |
| `weakest_season_minutes_share_horizon` | 0.826901 |
| `mv_log_last_horizon` | 19.008467 |
| `prior_paid_transfers_horizon` | 0 |
| `prior_max_paid_transfer_fee_log_horizon` | 0 |
| `tier1_minutes_share_horizon` | 1 |
| `Non-penalty goals per 90` | 0.869607182941 |
| `xG per 90` | 0.759912457912 |
| `Shots per 90` | 5.28321885522 |
| `Shots on target, %` | 46.8450212051 |
| `Touches in box per 90` | 4.93778675645 |
| `Offensive duels per 90` | 20.5441144781 |
| `xA per 90` | 0.366392817059 |
| `Assists per 90` | 0.371481481481 |
| `Passes to penalty area per 90` | 8.029335578 |
| `Crosses per 90` | 0.911784511785 |
| `Dribbles per 90` | 11.990291807 |
| `Successful dribbles, %` | 53.8309364385 |
| `Progressive runs per 90` | 3.2440650954 |
| `Aerial duels per 90` | 0.738002244669 |
| `Aerial duels won, %` | 28.7742911369 |
| `Passes per 90` | 51.7893041526 |
| `Accurate passes, %` | 82.0550854024 |
| `Defensive duels per 90` | 1.92973063973 |
| `Defensive duels won, %` | 56.0194962748 |
| `PAdj Interceptions` | 1.28618630752 |
| `Fouls suffered per 90` | 2.1327362514 |
| `trend_xg` | -0.015 |
| `trend_touches_in_box` | 0.75 |
| `trend_xa` | 0.02 |
| `trend_dribbles` | 1.13 |
| `mv_recent_change_horizon` | 0.405465108108 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

