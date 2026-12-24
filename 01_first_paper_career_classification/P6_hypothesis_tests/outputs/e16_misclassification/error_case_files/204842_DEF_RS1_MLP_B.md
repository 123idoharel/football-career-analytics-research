# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `204842` |
| player | Juan Bernat |
| position | DEF |
| horizon | RS1 |
| algorithm | MLP |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.00201595877297 |
| p(Elite) | 1.12102412686e-07 |
| p(Superstar) | 0.997983932495 |
| SHAP drivers | `Accurate progressive passes, %(-0.350803); mv_log_last_horizon(-0.24724); PAdj Sliding tackles(+0.187795)` |

## Feature values, that dataset's final selected set (26 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 22.332649 |
| `height_cm` | 170 |
| `minutes_share_horizon` | 0.387582 |
| `minutes_per_appearance_horizon` | 74.125 |
| `mv_log_last_horizon` | 16.705882 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 16.118096 |
| `inj_days_out_horizon` | 97 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 9.85 |
| `PAdj Sliding tackles` | 2 |
| `Defensive duels per 90` | 5.31 |
| `Defensive duels won, %` | 54.29 |
| `Shots blocked per 90` | 0.15 |
| `Passes per 90` | 60.78 |
| `Accurate passes, %` | 91.14 |
| `Progressive passes per 90` | 9.33 |
| `Accurate progressive passes, %` | 88.62 |
| `Accurate long passes, %` | 60.71 |
| `Progressive runs per 90` | 0.99 |
| `Goals per 90` | 0 |
| `xG per 90` | 0.03 |
| `xA per 90` | 0.05 |
| `Accurate crosses, %` | 25.81 |
| `Touches in box per 90` | 0.91 |
| `Yellow cards per 90` | 0.15 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

