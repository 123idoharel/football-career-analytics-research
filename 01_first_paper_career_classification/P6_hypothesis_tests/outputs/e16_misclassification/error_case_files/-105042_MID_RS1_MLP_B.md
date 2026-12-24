# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `-105042` |
| player | Ilaix Moriba |
| position | MID |
| horizon | RS1 |
| algorithm | MLP |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.30021739006 |
| p(Elite) | 0.0756550356746 |
| p(Superstar) | 0.624127566814 |
| SHAP drivers | `age_at_first_observed_rs(-0.380837); mv_log_last_horizon(-0.196799); xG per 90(+0.156327)` |

## Feature values, that dataset's final selected set (23 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 17.448323 |
| `height_cm` | 185 |
| `minutes_per_appearance_horizon` | 42.0714 |
| `mv_log_last_horizon` | 17.034386 |
| `prior_max_paid_transfer_fee_log_horizon` | 0 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 54.55 |
| `Accurate passes, %` | 92.72 |
| `Long passes per 90` | 0.76 |
| `Accurate long passes, %` | 80 |
| `Passes to penalty area per 90` | 1.38 |
| `xA per 90` | 0.03 |
| `Assists per 90` | 0.15 |
| `Smart passes per 90` | 0.31 |
| `Dribbles per 90` | 3.82 |
| `Progressive runs per 90` | 1.68 |
| `xG per 90` | 0.3 |
| `Non-penalty goals per 90` | 0.15 |
| `Shots per 90` | 1.99 |
| `PAdj Sliding tackles` | 0.8 |
| `Aerial duels per 90` | 3.82 |
| `Aerial duels won, %` | 52 |
| `Yellow cards per 90` | 0.15 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

