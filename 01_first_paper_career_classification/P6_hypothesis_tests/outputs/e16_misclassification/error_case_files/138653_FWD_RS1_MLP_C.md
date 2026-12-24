# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `138653` |
| player | Mohamed Salah |
| position | FWD |
| horizon | RS1 |
| algorithm | MLP |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.0730164796114 |
| p(Elite) | 0.842227160931 |
| p(Superstar) | 0.0847562998533 |
| SHAP drivers | `prior_paid_transfers_horizon(-0.0663407); minutes_share_horizon(-0.0655791); mv_log_last_horizon(+0.0550608)` |

## Feature values, that dataset's final selected set (29 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 23.041752 |
| `height_cm` | 175 |
| `minutes_share_horizon` | 0.825146 |
| `minutes_per_appearance_horizon` | 83 |
| `mv_log_last_horizon` | 17.111347 |
| `prior_paid_transfers_horizon` | 2 |
| `prior_max_paid_transfer_fee_log_horizon` | 16.618871 |
| `inj_days_out_horizon` | 29 |
| `tier1_minutes_share_horizon` | 1 |
| `Non-penalty goals per 90` | 0.45 |
| `xG per 90` | 0.29 |
| `Shots per 90` | 2.26 |
| `Shots on target, %` | 43.66 |
| `Touches in box per 90` | 4.59 |
| `Offensive duels per 90` | 13.97 |
| `xA per 90` | 0.19 |
| `Assists per 90` | 0.19 |
| `Passes to penalty area per 90` | 2.62 |
| `Crosses per 90` | 1.53 |
| `Dribbles per 90` | 5.52 |
| `Progressive runs per 90` | 1.79 |
| `Aerial duels per 90` | 1.08 |
| `Aerial duels won, %` | 26.47 |
| `Passes per 90` | 36.07 |
| `Accurate passes, %` | 82.76 |
| `Defensive duels per 90` | 3.89 |
| `Defensive duels won, %` | 54.92 |
| `PAdj Interceptions` | 1.83 |
| `Fouls suffered per 90` | 1.37 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

