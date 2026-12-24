# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `33245` |
| player | M. Schneiderlin |
| position | MID |
| horizon | RS1 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.298743187235 |
| p(Elite) | 0.265353365812 |
| p(Superstar) | 0.435903446953 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (23 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 25.64271 |
| `height_cm` | 186 |
| `minutes_per_appearance_horizon` | 81.0345 |
| `mv_log_last_horizon` | 17.216708 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.370859 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 54 |
| `Accurate passes, %` | 91.13 |
| `Long passes per 90` | 3.68 |
| `Accurate long passes, %` | 66.67 |
| `Passes to penalty area per 90` | 0.92 |
| `xA per 90` | 0.02 |
| `Assists per 90` | 0 |
| `Smart passes per 90` | 1.07 |
| `Dribbles per 90` | 0.84 |
| `Progressive runs per 90` | 0.27 |
| `xG per 90` | 0.04 |
| `Non-penalty goals per 90` | 0.04 |
| `Shots per 90` | 0.42 |
| `PAdj Sliding tackles` | 2.39 |
| `Aerial duels per 90` | 3.49 |
| `Aerial duels won, %` | 43.96 |
| `Yellow cards per 90` | 0.11 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

