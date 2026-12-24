# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `427647` |
| player | C. Baumgartner |
| position | MID |
| horizon | RS1 |
| algorithm | MLP |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.00193651695736 |
| p(Elite) | 0.351186662912 |
| p(Superstar) | 0.646876811981 |
| SHAP drivers | `Shots per 90(-0.196895); age_at_first_observed_rs(-0.179447); mv_log_last_horizon(-0.131687)` |

## Feature values, that dataset's final selected set (23 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 19.915127 |
| `height_cm` | 180 |
| `minutes_per_appearance_horizon` | 60.7308 |
| `mv_log_last_horizon` | 16.300417 |
| `prior_max_paid_transfer_fee_log_horizon` | 0 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 24.4 |
| `Accurate passes, %` | 77.57 |
| `Long passes per 90` | 0.97 |
| `Accurate long passes, %` | 23.53 |
| `Passes to penalty area per 90` | 1.31 |
| `xA per 90` | 0.07 |
| `Assists per 90` | 0.11 |
| `Smart passes per 90` | 0.74 |
| `Dribbles per 90` | 3.76 |
| `Progressive runs per 90` | 1.65 |
| `xG per 90` | 0.49 |
| `Non-penalty goals per 90` | 0.4 |
| `Shots per 90` | 2.79 |
| `PAdj Sliding tackles` | 1.07 |
| `Aerial duels per 90` | 6.33 |
| `Aerial duels won, %` | 37.84 |
| `Yellow cards per 90` | 0.17 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

