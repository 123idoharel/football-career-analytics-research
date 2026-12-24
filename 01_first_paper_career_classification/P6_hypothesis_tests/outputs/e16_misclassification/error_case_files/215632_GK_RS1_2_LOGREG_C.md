# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `215632` |
| player | M. Maignan |
| position | GK |
| horizon | RS1_2 |
| algorithm | LOGREG |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.345601518242 |
| p(Elite) | 0.654398465229 |
| p(Superstar) | 1.65291894321e-08 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (22 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 20.996578 |
| `height_cm` | 191 |
| `minutes_per_appearance_horizon` | 92.2439 |
| `weakest_season_minutes_share_horizon` | 0.173392 |
| `mv_log_last_horizon` | 15.201805 |
| `prior_paid_transfers_horizon` | 1 |
| `inj_days_out_horizon` | 0 |
| `tier1_minutes_share_horizon` | 1 |
| `Save rate, %` | 69.9995889243 |
| `Prevented goals per 90` | -0.0339093072448 |
| `Conceded goals per 90` | 1.43101004759 |
| `clean_sheet_rate` | 0.19512195122 |
| `Long passes per 90` | 4.78233474352 |
| `Accurate long passes, %` | 66.1731757708 |
| `Exits per 90` | 1.57257800106 |
| `Aerial duels won, %` | 79.0088721186 |
| `trend_save_rate` | -8.78 |
| `trend_clean_sheet_rate` | -0.281512605042 |
| `trend_avg_long_pass_length` | 0.55 |
| `minutes_share_trend_horizon` | 0.759064327485 |
| `mv_recent_change_horizon` | 1.60943791243 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

