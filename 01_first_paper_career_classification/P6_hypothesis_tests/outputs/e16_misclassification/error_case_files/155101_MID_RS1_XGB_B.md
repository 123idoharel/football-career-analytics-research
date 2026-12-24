# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `155101` |
| player | D. Praet |
| position | MID |
| horizon | RS1 |
| algorithm | XGB |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.364352792501 |
| p(Elite) | 0.107996463776 |
| p(Superstar) | 0.527650773525 |
| SHAP drivers | `Assists per 90(-0.0806578); tier1_minutes_share_horizon(-0.0805608); Progressive runs per 90(-0.079108)` |

## Feature values, that dataset's final selected set (23 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 22.132786 |
| `height_cm` | 181 |
| `minutes_per_appearance_horizon` | 59.75 |
| `mv_log_last_horizon` | 15.955577 |
| `prior_max_paid_transfer_fee_log_horizon` | 15.894952 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 36.62 |
| `Accurate passes, %` | 80.21 |
| `Long passes per 90` | 2.78 |
| `Accurate long passes, %` | 57.63 |
| `Passes to penalty area per 90` | 2.92 |
| `xA per 90` | 0.11 |
| `Assists per 90` | 0.05 |
| `Smart passes per 90` | 0.94 |
| `Dribbles per 90` | 4.14 |
| `Progressive runs per 90` | 1.22 |
| `xG per 90` | 0.1 |
| `Non-penalty goals per 90` | 0.05 |
| `Shots per 90` | 1.46 |
| `PAdj Sliding tackles` | 1.26 |
| `Aerial duels per 90` | 2.97 |
| `Aerial duels won, %` | 36.51 |
| `Yellow cards per 90` | 0.19 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

