# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `77294` |
| player | T. Courtois |
| position | GK |
| horizon | RS1_3 |
| algorithm | XGB |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.101722687483 |
| p(Elite) | 0.875473618507 |
| p(Superstar) | 0.0228037182242 |
| SHAP drivers | `mv_log_last_horizon(+0.0606964); inj_days_out_horizon(-0.0473644); trend_clean_sheet_rate(-0.0316115)` |

## Feature values, that dataset's final selected set (23 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 23.137577 |
| `height_cm` | 200 |
| `minutes_share_horizon` | 0.876218 |
| `minutes_per_appearance_horizon` | 95.6383 |
| `weakest_season_minutes_share_horizon` | 0.635965 |
| `mv_log_last_horizon` | 17.989898 |
| `prior_max_paid_transfer_fee_log_horizon` | 16.007164 |
| `inj_days_out_horizon` | 127 |
| `tier1_minutes_share_horizon` | 1 |
| `Save rate, %` | 72.0031420231 |
| `Prevented goals per 90` | -0.0203409343715 |
| `Conceded goals per 90` | 0.910884315907 |
| `clean_sheet_rate` | 0.382978723404 |
| `Long passes per 90` | 6.32542825362 |
| `Accurate long passes, %` | 62.3446668285 |
| `Exits per 90` | 1.48901001112 |
| `Aerial duels won, %` | 90.6101394056 |
| `trend_clean_sheet_rate` | 0.0976535541753 |
| `trend_avg_long_pass_length` | -0.43 |
| `trend_exits` | -0.305 |
| `minutes_share_trend_horizon` | 0.15716374269 |
| `mv_recent_change_horizon` | 0.485507815782 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

