# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `323155` |
| player | N. Keïta |
| position | MID |
| horizon | RS1 |
| algorithm | XGB |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.0224553439766 |
| p(Elite) | 0.276958435774 |
| p(Superstar) | 0.700586259365 |
| SHAP drivers | `mv_log_last_horizon(-0.286374); tier1_minutes_share_horizon(-0.141853); age_at_first_observed_rs(-0.0644336)` |

## Feature values, that dataset's final selected set (23 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 21.38809 |
| `height_cm` | 172 |
| `minutes_per_appearance_horizon` | 81.1935 |
| `mv_log_last_horizon` | 17.111347 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.20834 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 49.2 |
| `Accurate passes, %` | 83.28 |
| `Long passes per 90` | 2.43 |
| `Accurate long passes, %` | 51.47 |
| `Passes to penalty area per 90` | 2.75 |
| `xA per 90` | 0.16 |
| `Assists per 90` | 0.21 |
| `Smart passes per 90` | 2.54 |
| `Dribbles per 90` | 6.04 |
| `Progressive runs per 90` | 1.64 |
| `xG per 90` | 0.17 |
| `Non-penalty goals per 90` | 0.29 |
| `Shots per 90` | 1.36 |
| `PAdj Sliding tackles` | 0.73 |
| `Aerial duels per 90` | 2.93 |
| `Aerial duels won, %` | 20.73 |
| `Yellow cards per 90` | 0.29 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

