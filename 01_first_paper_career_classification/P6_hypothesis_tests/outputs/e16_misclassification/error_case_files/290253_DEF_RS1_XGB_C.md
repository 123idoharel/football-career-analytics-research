# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `290253` |
| player | Rúben Dias |
| position | DEF |
| horizon | RS1 |
| algorithm | XGB |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.0421019084752 |
| p(Elite) | 0.95753455162 |
| p(Superstar) | 0.000363472878234 |
| SHAP drivers | `Defensive duels per 90(-0.0360492); Defensive duels won, %(+0.0284413); mv_log_last_horizon(+0.0226397)` |

## Feature values, that dataset's final selected set (26 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 20.131417 |
| `height_cm` | 187 |
| `minutes_share_horizon` | 0.747386 |
| `minutes_per_appearance_horizon` | 95.2917 |
| `mv_log_last_horizon` | 16.906553 |
| `prior_paid_transfers_horizon` | 0 |
| `prior_max_paid_transfer_fee_log_horizon` | 0 |
| `inj_days_out_horizon` | 40 |
| `tier1_minutes_share_horizon` | 0 |
| `PAdj Interceptions` | 5.8 |
| `PAdj Sliding tackles` | 0.74 |
| `Defensive duels per 90` | 5.27 |
| `Defensive duels won, %` | 73.88 |
| `Shots blocked per 90` | 0.51 |
| `Passes per 90` | 51.59 |
| `Accurate passes, %` | 88.33 |
| `Progressive passes per 90` | 9.37 |
| `Accurate progressive passes, %` | 78.99 |
| `Accurate long passes, %` | 45.34 |
| `Progressive runs per 90` | 1.38 |
| `Goals per 90` | 0.12 |
| `xG per 90` | 0.08 |
| `xA per 90` | 0.01 |
| `Accurate crosses, %` | 33.33 |
| `Touches in box per 90` | 0.67 |
| `Yellow cards per 90` | 0.16 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

