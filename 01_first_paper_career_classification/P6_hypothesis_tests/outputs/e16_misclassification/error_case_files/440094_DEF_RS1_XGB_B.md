# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `440094` |
| player | E. Ampadu |
| position | DEF |
| horizon | RS1 |
| algorithm | XGB |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.180407583714 |
| p(Elite) | 0.0353091731668 |
| p(Superstar) | 0.784283220768 |
| SHAP drivers | `mv_log_last_horizon(-0.279059); age_at_first_observed_rs(-0.24791); Shots blocked per 90(+0.0870165)` |

## Feature values, that dataset's final selected set (26 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 19.794661 |
| `height_cm` | 180 |
| `minutes_share_horizon` | 0.654678 |
| `minutes_per_appearance_horizon` | 89.56 |
| `mv_log_last_horizon` | 16.523561 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 14.84513 |
| `inj_days_out_horizon` | 41 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 7.03 |
| `PAdj Sliding tackles` | 0.52 |
| `Defensive duels per 90` | 7.92 |
| `Defensive duels won, %` | 66.5 |
| `Shots blocked per 90` | 0.8 |
| `Passes per 90` | 38.63 |
| `Accurate passes, %` | 83.98 |
| `Progressive passes per 90` | 7.07 |
| `Accurate progressive passes, %` | 69.89 |
| `Accurate long passes, %` | 48.31 |
| `Progressive runs per 90` | 1.61 |
| `Goals per 90` | 0 |
| `xG per 90` | 0.01 |
| `xA per 90` | 0.05 |
| `Accurate crosses, %` | 30.77 |
| `Touches in box per 90` | 0.2 |
| `Yellow cards per 90` | 0.12 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

