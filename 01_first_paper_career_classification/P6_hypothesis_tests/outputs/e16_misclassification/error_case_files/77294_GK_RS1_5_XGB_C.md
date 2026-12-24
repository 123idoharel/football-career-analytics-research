# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `77294` |
| player | T. Courtois |
| position | GK |
| horizon | RS1_5 |
| algorithm | XGB |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.0683457478881 |
| p(Elite) | 0.723095059395 |
| p(Superstar) | 0.208559200168 |
| SHAP drivers | `mv_log_last_horizon(+0.298317); trend_save_rate(-0.173673); mv_vs_prior_peak_horizon(+0.0916359)` |

## Feature values, that dataset's final selected set (25 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 23.137577 |
| `height_cm` | 200 |
| `minutes_share_horizon` | 0.867544 |
| `minutes_per_appearance_horizon` | 95.7097 |
| `weakest_season_minutes_share_horizon` | 0.635965 |
| `mv_log_last_horizon` | 17.909855 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.370859 |
| `inj_days_out_horizon` | 198 |
| `tier1_minutes_share_horizon` | 1 |
| `Save rate, %` | 72.5780139984 |
| `Prevented goals per 90` | -0.00168102460398 |
| `Conceded goals per 90` | 0.891647455342 |
| `clean_sheet_rate` | 0.4 |
| `Passes per 90` | 18.8308911358 |
| `Long passes per 90` | 5.66036804853 |
| `Average long pass length, m` | 50.785101451 |
| `Accurate long passes, %` | 57.9824634722 |
| `Exits per 90` | 1.37561644759 |
| `trend_save_rate` | 9.0925 |
| `trend_avg_long_pass_length` | 3.35 |
| `trend_exits` | -0.245 |
| `minutes_share_trend_horizon` | 0.112938596491 |
| `mv_recent_change_horizon` | 0.0870113769896 |
| `mv_vs_prior_peak_horizon` | -0.0800427076735 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

