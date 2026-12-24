# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `276371` |
| player | Bruno Fernandes |
| position | MID |
| horizon | RS1 |
| algorithm | RF |
| true class | **Superstar** |
| predicted class | **Regular** |
| p(Regular) | 0.546268638923 |
| p(Elite) | 0.396023947544 |
| p(Superstar) | 0.0577074135333 |
| SHAP drivers | `Long passes per 90(-0.0117578); Passes to penalty area per 90(+0.0101072); Progressive runs per 90(+0.00895948)` |

## Feature values, that dataset's final selected set (23 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 20.810404 |
| `height_cm` | 179 |
| `minutes_per_appearance_horizon` | 71.1613 |
| `mv_log_last_horizon` | 15.687313 |
| `prior_max_paid_transfer_fee_log_horizon` | 14.731802 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 40.47 |
| `Accurate passes, %` | 76.01 |
| `Long passes per 90` | 5.83 |
| `Accurate long passes, %` | 52.45 |
| `Passes to penalty area per 90` | 3.79 |
| `xA per 90` | 0.15 |
| `Assists per 90` | 0.16 |
| `Smart passes per 90` | 2.77 |
| `Dribbles per 90` | 3.83 |
| `Progressive runs per 90` | 0.98 |
| `xG per 90` | 0.15 |
| `Non-penalty goals per 90` | 0.08 |
| `Shots per 90` | 2.16 |
| `PAdj Sliding tackles` | 0.45 |
| `Aerial duels per 90` | 2.28 |
| `Aerial duels won, %` | 28.57 |
| `Yellow cards per 90` | 0.33 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

