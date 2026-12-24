# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `154068` |
| player | R. Barkley |
| position | MID |
| horizon | RS1 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.0946334528862 |
| p(Elite) | 0.327444661116 |
| p(Superstar) | 0.577921885998 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (23 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 21.568789 |
| `height_cm` | 189 |
| `minutes_per_appearance_horizon` | 86.0263 |
| `mv_log_last_horizon` | 16.906553 |
| `prior_max_paid_transfer_fee_log_horizon` | 0 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 47.3 |
| `Accurate passes, %` | 87.31 |
| `Long passes per 90` | 2.48 |
| `Accurate long passes, %` | 56.67 |
| `Passes to penalty area per 90` | 2.89 |
| `xA per 90` | 0.15 |
| `Assists per 90` | 0.22 |
| `Smart passes per 90` | 3.14 |
| `Dribbles per 90` | 7.98 |
| `Progressive runs per 90` | 1.87 |
| `xG per 90` | 0.24 |
| `Non-penalty goals per 90` | 0.17 |
| `Shots per 90` | 2.56 |
| `PAdj Sliding tackles` | 0.38 |
| `Aerial duels per 90` | 2.17 |
| `Aerial duels won, %` | 41.77 |
| `Yellow cards per 90` | 0.11 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

