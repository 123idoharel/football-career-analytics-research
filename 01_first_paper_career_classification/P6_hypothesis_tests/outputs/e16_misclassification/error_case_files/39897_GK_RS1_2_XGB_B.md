# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `39897` |
| player | E. Berisha |
| position | GK |
| horizon | RS1_2 |
| algorithm | XGB |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.384808391333 |
| p(Elite) | 0.173789083958 |
| p(Superstar) | 0.44140252471 |
| SHAP drivers | `minutes_per_appearance_horizon(-0.114377); age_at_first_observed_rs(+0.0592076); Prevented goals per 90(-0.0584738)` |

## Feature values, that dataset's final selected set (22 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 26.308008 |
| `height_cm` | 194 |
| `minutes_per_appearance_horizon` | 92.1081 |
| `weakest_season_minutes_share_horizon` | 0.273977 |
| `mv_log_last_horizon` | 15.520259 |
| `prior_paid_transfers_horizon` | 1 |
| `inj_days_out_horizon` | 68 |
| `tier1_minutes_share_horizon` | 1 |
| `Save rate, %` | 75.3111311872 |
| `Prevented goals per 90` | -0.0206851525822 |
| `Conceded goals per 90` | 1.03248239437 |
| `clean_sheet_rate` | 0.351351351351 |
| `Long passes per 90` | 5.54384096244 |
| `Accurate long passes, %` | 59.528008332 |
| `Exits per 90` | 1.29498826291 |
| `Aerial duels won, %` | 100 |
| `trend_save_rate` | 6.74 |
| `trend_clean_sheet_rate` | 0.241258741259 |
| `trend_avg_long_pass_length` | -0.25 |
| `minutes_share_trend_horizon` | 0.448538011696 |
| `mv_recent_change_horizon` | 0.451985123743 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

