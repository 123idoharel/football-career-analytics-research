# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `408158` |
| player | D. Rice |
| position | DEF |
| horizon | RS1 |
| algorithm | RF |
| true class | **Superstar** |
| predicted class | **Regular** |
| p(Regular) | 0.505942735472 |
| p(Elite) | 0.278980313173 |
| p(Superstar) | 0.215076951356 |
| SHAP drivers | `age_at_first_observed_rs(+0.0641585); mv_log_last_horizon(+0.0508555); Defensive duels won, %(+0.022425)` |

## Feature values, that dataset's final selected set (26 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 18.461328 |
| `height_cm` | 185 |
| `minutes_share_horizon` | 0.460234 |
| `minutes_per_appearance_horizon` | 60.5385 |
| `mv_log_last_horizon` | 16.118096 |
| `prior_paid_transfers_horizon` | 0 |
| `prior_max_paid_transfer_fee_log_horizon` | 0 |
| `inj_days_out_horizon` | 0 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 5.88 |
| `PAdj Sliding tackles` | 0.78 |
| `Defensive duels per 90` | 5.72 |
| `Defensive duels won, %` | 73 |
| `Shots blocked per 90` | 0.46 |
| `Passes per 90` | 31.39 |
| `Accurate passes, %` | 83.06 |
| `Progressive passes per 90` | 6.8 |
| `Accurate progressive passes, %` | 68.91 |
| `Accurate long passes, %` | 47.12 |
| `Progressive runs per 90` | 0.91 |
| `Goals per 90` | 0 |
| `xG per 90` | 0.01 |
| `xA per 90` | 0 |
| `Accurate crosses, %` | 0 |
| `Touches in box per 90` | 0.11 |
| `Yellow cards per 90` | 0.06 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

