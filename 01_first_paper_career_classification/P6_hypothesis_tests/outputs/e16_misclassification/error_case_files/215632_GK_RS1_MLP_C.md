# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `215632` |
| player | M. Maignan |
| position | GK |
| horizon | RS1 |
| algorithm | MLP |
| true class | **Superstar** |
| predicted class | **Regular** |
| p(Regular) | 0.519762217999 |
| p(Elite) | 0.479831635952 |
| p(Superstar) | 0.000406067119911 |
| SHAP drivers | `Aerial duels won, %(-0.112586); minutes_share_horizon(+0.0799928); mv_log_last_horizon(-0.0772552)` |

## Feature values, that dataset's final selected set (17 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 20.996578 |
| `height_cm` | 191 |
| `minutes_share_horizon` | 0.173392 |
| `minutes_per_appearance_horizon` | 84.7143 |
| `mv_log_last_horizon` | 13.592367 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 13.815512 |
| `inj_days_out_horizon` | 0 |
| `tier1_minutes_share_horizon` | 1 |
| `Save rate, %` | 77.42 |
| `Conceded goals per 90` | 1.06 |
| `xG against per 90` | 1.12 |
| `clean_sheet_rate` | 0.428571428571 |
| `Long passes per 90` | 5.01 |
| `Accurate long passes, %` | 69.7 |
| `Exits per 90` | 1.21 |
| `Aerial duels won, %` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

