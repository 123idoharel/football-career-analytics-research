# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `290180` |
| player | A. Golovin |
| position | MID |
| horizon | RS1 |
| algorithm | XGB |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.209451809525 |
| p(Elite) | 0.287187486887 |
| p(Superstar) | 0.503360688686 |
| SHAP drivers | `mv_log_last_horizon(-0.271522); tier1_minutes_share_horizon(-0.122556); Aerial duels per 90(+0.102186)` |

## Feature values, that dataset's final selected set (23 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 22.086242 |
| `height_cm` | 178 |
| `minutes_per_appearance_horizon` | 80.4 |
| `mv_log_last_horizon` | 17.034386 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.216708 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 39.51 |
| `Accurate passes, %` | 82.34 |
| `Long passes per 90` | 2.09 |
| `Accurate long passes, %` | 58.93 |
| `Passes to penalty area per 90` | 3.51 |
| `xA per 90` | 0.11 |
| `Assists per 90` | 0.11 |
| `Smart passes per 90` | 1.42 |
| `Dribbles per 90` | 4.29 |
| `Progressive runs per 90` | 1.83 |
| `xG per 90` | 0.16 |
| `Non-penalty goals per 90` | 0.11 |
| `Shots per 90` | 1.79 |
| `PAdj Sliding tackles` | 0.55 |
| `Aerial duels per 90` | 1.49 |
| `Aerial duels won, %` | 22.5 |
| `Yellow cards per 90` | 0.26 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

