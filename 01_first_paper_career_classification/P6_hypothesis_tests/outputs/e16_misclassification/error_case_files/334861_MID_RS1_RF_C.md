# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `334861` |
| player | M. Ødegaard |
| position | MID |
| horizon | RS1 |
| algorithm | RF |
| true class | **Superstar** |
| predicted class | **Regular** |
| p(Regular) | 0.647116219137 |
| p(Elite) | 0.283105052174 |
| p(Superstar) | 0.0697787286892 |
| SHAP drivers | `age_at_first_observed_rs(+0.0345844); mv_log_last_horizon(-0.0182715); Smart passes per 90(+0.0161578)` |

## Feature values, that dataset's final selected set (23 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 17.538672 |
| `height_cm` | 178 |
| `minutes_per_appearance_horizon` | 56.3125 |
| `mv_log_last_horizon` | 14.220976 |
| `prior_max_paid_transfer_fee_log_horizon` | 14.84513 |
| `tier1_minutes_share_horizon` | 0 |
| `Passes per 90` | 55.84 |
| `Accurate passes, %` | 86.94 |
| `Long passes per 90` | 3.1 |
| `Accurate long passes, %` | 61.29 |
| `Passes to penalty area per 90` | 3.5 |
| `xA per 90` | 0.25 |
| `Assists per 90` | 0.3 |
| `Smart passes per 90` | 3.9 |
| `Dribbles per 90` | 5.59 |
| `Progressive runs per 90` | 1.7 |
| `xG per 90` | 0.08 |
| `Non-penalty goals per 90` | 0.1 |
| `Shots per 90` | 1.9 |
| `PAdj Sliding tackles` | 0.14 |
| `Aerial duels per 90` | 2.8 |
| `Aerial duels won, %` | 35.71 |
| `Yellow cards per 90` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

