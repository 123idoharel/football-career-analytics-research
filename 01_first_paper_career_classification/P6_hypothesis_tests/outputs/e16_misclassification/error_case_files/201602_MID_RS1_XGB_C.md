# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `201602` |
| player | S. Mané |
| position | MID |
| horizon | RS1 |
| algorithm | XGB |
| true class | **Superstar** |
| predicted class | **Regular** |
| p(Regular) | 0.743243575096 |
| p(Elite) | 0.0303283967078 |
| p(Superstar) | 0.226428076625 |
| SHAP drivers | `mv_log_last_horizon(+0.115428); Progressive runs per 90(-0.114902); Accurate long passes, %(-0.0762748)` |

## Feature values, that dataset's final selected set (23 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 23.22245 |
| `height_cm` | 174 |
| `minutes_per_appearance_horizon` | 74.4324 |
| `mv_log_last_horizon` | 17.216708 |
| `prior_max_paid_transfer_fee_log_horizon` | 16.951005 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 31.14 |
| `Accurate passes, %` | 80.27 |
| `Long passes per 90` | 1.05 |
| `Accurate long passes, %` | 59.38 |
| `Passes to penalty area per 90` | 2.94 |
| `xA per 90` | 0.14 |
| `Assists per 90` | 0.2 |
| `Smart passes per 90` | 2.29 |
| `Dribbles per 90` | 8.37 |
| `Progressive runs per 90` | 2.12 |
| `xG per 90` | 0.43 |
| `Non-penalty goals per 90` | 0.36 |
| `Shots per 90` | 2.78 |
| `PAdj Sliding tackles` | 0.69 |
| `Aerial duels per 90` | 3.14 |
| `Aerial duels won, %` | 33.33 |
| `Yellow cards per 90` | 0.16 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

