# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `397869` |
| player | F. Valverde |
| position | MID |
| horizon | RS1 |
| algorithm | MLP |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.170149594545 |
| p(Elite) | 0.801203370094 |
| p(Superstar) | 0.0286470092833 |
| SHAP drivers | `prior_max_paid_transfer_fee_log_horizon(-0.0621632); xA per 90(+0.0365747); minutes_per_appearance_horizon(+0.0322779)` |

## Feature values, that dataset's final selected set (23 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 18.94319 |
| `height_cm` | 182 |
| `minutes_per_appearance_horizon` | 54.4583 |
| `mv_log_last_horizon` | 15.60727 |
| `prior_max_paid_transfer_fee_log_horizon` | 15.424949 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 38.08 |
| `Accurate passes, %` | 81.19 |
| `Long passes per 90` | 4.27 |
| `Accurate long passes, %` | 69.35 |
| `Passes to penalty area per 90` | 1.31 |
| `xA per 90` | 0.02 |
| `Assists per 90` | 0 |
| `Smart passes per 90` | 0.76 |
| `Dribbles per 90` | 1.72 |
| `Progressive runs per 90` | 0.83 |
| `xG per 90` | 0.09 |
| `Non-penalty goals per 90` | 0 |
| `Shots per 90` | 1.24 |
| `PAdj Sliding tackles` | 0.7 |
| `Aerial duels per 90` | 2.2 |
| `Aerial duels won, %` | 53.13 |
| `Yellow cards per 90` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

