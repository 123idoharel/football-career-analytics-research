# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `161784` |
| player | João Cancelo |
| position | DEF |
| horizon | RS1 |
| algorithm | RF |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.307080190145 |
| p(Elite) | 0.552821189374 |
| p(Superstar) | 0.140098620481 |
| SHAP drivers | `mv_log_last_horizon(+0.0694843); Defensive duels won, %(-0.0211269); prior_max_paid_transfer_fee_log_horizon(+0.0178965)` |

## Feature values, that dataset's final selected set (26 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 21.09514 |
| `height_cm` | 182 |
| `minutes_share_horizon` | 0.646784 |
| `minutes_per_appearance_horizon` | 79 |
| `mv_log_last_horizon` | 16.523561 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 16.523561 |
| `inj_days_out_horizon` | 34 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 6.76 |
| `PAdj Sliding tackles` | 1.51 |
| `Defensive duels per 90` | 8.22 |
| `Defensive duels won, %` | 57.92 |
| `Shots blocked per 90` | 0.16 |
| `Passes per 90` | 36.78 |
| `Accurate passes, %` | 77.54 |
| `Progressive passes per 90` | 9.85 |
| `Accurate progressive passes, %` | 81.82 |
| `Accurate long passes, %` | 54.84 |
| `Progressive runs per 90` | 1.34 |
| `Goals per 90` | 0.04 |
| `xG per 90` | 0.03 |
| `xA per 90` | 0.1 |
| `Accurate crosses, %` | 29.21 |
| `Touches in box per 90` | 1.22 |
| `Yellow cards per 90` | 0.24 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

