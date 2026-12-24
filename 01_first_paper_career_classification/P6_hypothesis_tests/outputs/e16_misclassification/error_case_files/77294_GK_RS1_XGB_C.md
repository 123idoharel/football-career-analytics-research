# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `77294` |
| player | T. Courtois |
| position | GK |
| horizon | RS1 |
| algorithm | XGB |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.32793700695 |
| p(Elite) | 0.493238687515 |
| p(Superstar) | 0.178824290633 |
| SHAP drivers | `age_at_first_observed_rs(+0.118766); prior_max_paid_transfer_fee_log_horizon(+0.0519621); minutes_share_horizon(-0.0341644)` |

## Feature values, that dataset's final selected set (17 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 23.137577 |
| `height_cm` | 200 |
| `minutes_share_horizon` | 0.635965 |
| `minutes_per_appearance_horizon` | 94.5652 |
| `mv_log_last_horizon` | 17.370859 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 16.007164 |
| `inj_days_out_horizon` | 85 |
| `tier1_minutes_share_horizon` | 1 |
| `Save rate, %` | 71.57 |
| `Conceded goals per 90` | 1.2 |
| `xG against per 90` | 1.07 |
| `clean_sheet_rate` | 0.217391304348 |
| `Long passes per 90` | 7.94 |
| `Accurate long passes, %` | 63.02 |
| `Exits per 90` | 1.94 |
| `Aerial duels won, %` | 95 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

