# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `273833` |
| player | F. Bonazzoli |
| position | FWD |
| horizon | RS1 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.252240212532 |
| p(Elite) | 0.33145664516 |
| p(Superstar) | 0.416303142308 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (29 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 22.110883 |
| `height_cm` | 182 |
| `minutes_share_horizon` | 0.237719 |
| `minutes_per_appearance_horizon` | 42.7895 |
| `mv_log_last_horizon` | 15.424948 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 15.341567 |
| `inj_days_out_horizon` | 50 |
| `tier1_minutes_share_horizon` | 1 |
| `Non-penalty goals per 90` | 0.66 |
| `xG per 90` | 0.45 |
| `Shots per 90` | 4.32 |
| `Shots on target, %` | 35.9 |
| `Touches in box per 90` | 4.21 |
| `Offensive duels per 90` | 11.62 |
| `xA per 90` | 0.07 |
| `Assists per 90` | 0 |
| `Passes to penalty area per 90` | 1.55 |
| `Crosses per 90` | 1.66 |
| `Dribbles per 90` | 4.32 |
| `Progressive runs per 90` | 1.77 |
| `Aerial duels per 90` | 0.89 |
| `Aerial duels won, %` | 50 |
| `Passes per 90` | 21.7 |
| `Accurate passes, %` | 75 |
| `Defensive duels per 90` | 4.1 |
| `Defensive duels won, %` | 56.76 |
| `PAdj Interceptions` | 1.59 |
| `Fouls suffered per 90` | 3.87 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

