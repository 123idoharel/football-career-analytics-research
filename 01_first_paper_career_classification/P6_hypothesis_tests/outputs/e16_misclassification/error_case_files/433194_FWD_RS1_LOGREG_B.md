# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `433194` |
| player | David Neres |
| position | FWD |
| horizon | RS1 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.107859547658 |
| p(Elite) | 0.269192394021 |
| p(Superstar) | 0.622948058321 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (29 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 19.329227 |
| `height_cm` | 175 |
| `minutes_share_horizon` | 0.160185 |
| `minutes_per_appearance_horizon` | 64.875 |
| `mv_log_last_horizon` | 15.761421 |
| `prior_paid_transfers_horizon` | 0 |
| `prior_max_paid_transfer_fee_log_horizon` | 0 |
| `inj_days_out_horizon` | 5 |
| `tier1_minutes_share_horizon` | 0 |
| `Non-penalty goals per 90` | 0.52 |
| `xG per 90` | 0.43 |
| `Shots per 90` | 3.99 |
| `Shots on target, %` | 47.83 |
| `Touches in box per 90` | 5.72 |
| `Offensive duels per 90` | 15.09 |
| `xA per 90` | 0.52 |
| `Assists per 90` | 0.35 |
| `Passes to penalty area per 90` | 2.43 |
| `Crosses per 90` | 2.43 |
| `Dribbles per 90` | 9.36 |
| `Progressive runs per 90` | 1.73 |
| `Aerial duels per 90` | 1.56 |
| `Aerial duels won, %` | 33.33 |
| `Passes per 90` | 30.87 |
| `Accurate passes, %` | 82.58 |
| `Defensive duels per 90` | 4.86 |
| `Defensive duels won, %` | 35.71 |
| `PAdj Interceptions` | 2.86 |
| `Fouls suffered per 90` | 1.21 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

