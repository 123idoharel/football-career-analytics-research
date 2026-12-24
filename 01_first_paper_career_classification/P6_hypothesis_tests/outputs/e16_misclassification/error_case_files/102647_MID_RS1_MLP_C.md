# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `102647` |
| player | G. Xhaka |
| position | MID |
| horizon | RS1 |
| algorithm | MLP |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.000180218135938 |
| p(Elite) | 0.970945715904 |
| p(Superstar) | 0.0288740601391 |
| SHAP drivers | `mv_log_last_horizon(+0.128154); Aerial duels per 90(-0.089422); Passes per 90(-0.0710445)` |

## Feature values, that dataset's final selected set (23 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 22.757016 |
| `height_cm` | 186 |
| `minutes_per_appearance_horizon` | 86.7857 |
| `mv_log_last_horizon` | 17.370859 |
| `prior_max_paid_transfer_fee_log_horizon` | 15.955577 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 76.63 |
| `Accurate passes, %` | 87.1 |
| `Long passes per 90` | 9.15 |
| `Accurate long passes, %` | 58.3 |
| `Passes to penalty area per 90` | 1.74 |
| `xA per 90` | 0.06 |
| `Assists per 90` | 0.04 |
| `Smart passes per 90` | 2.81 |
| `Dribbles per 90` | 2.07 |
| `Progressive runs per 90` | 0.41 |
| `xG per 90` | 0.09 |
| `Non-penalty goals per 90` | 0.07 |
| `Shots per 90` | 1.15 |
| `PAdj Sliding tackles` | 1.72 |
| `Aerial duels per 90` | 5.96 |
| `Aerial duels won, %` | 60.25 |
| `Yellow cards per 90` | 0.26 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

