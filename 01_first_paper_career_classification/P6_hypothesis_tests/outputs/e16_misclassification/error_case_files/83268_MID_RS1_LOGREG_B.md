# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `83268` |
| player | X. Shaqiri |
| position | MID |
| horizon | RS1 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.314009977412 |
| p(Elite) | 0.338964240491 |
| p(Superstar) | 0.347025782098 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (23 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 23.723477 |
| `height_cm` | 169 |
| `minutes_per_appearance_horizon` | 78.5556 |
| `mv_log_last_horizon` | 16.523561 |
| `prior_max_paid_transfer_fee_log_horizon` | 16.648724 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 29.96 |
| `Accurate passes, %` | 76.49 |
| `Long passes per 90` | 2.76 |
| `Accurate long passes, %` | 49.23 |
| `Passes to penalty area per 90` | 4.2 |
| `xA per 90` | 0.22 |
| `Assists per 90` | 0.25 |
| `Smart passes per 90` | 1.57 |
| `Dribbles per 90` | 6.96 |
| `Progressive runs per 90` | 1.36 |
| `xG per 90` | 0.1 |
| `Non-penalty goals per 90` | 0.13 |
| `Shots per 90` | 1.61 |
| `PAdj Sliding tackles` | 0.22 |
| `Aerial duels per 90` | 1.19 |
| `Aerial duels won, %` | 14.29 |
| `Yellow cards per 90` | 0.13 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

