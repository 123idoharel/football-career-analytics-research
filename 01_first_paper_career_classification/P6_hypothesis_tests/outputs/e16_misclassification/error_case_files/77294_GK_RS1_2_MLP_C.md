# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `77294` |
| player | T. Courtois |
| position | GK |
| horizon | RS1_2 |
| algorithm | MLP |
| true class | **Superstar** |
| predicted class | **Regular** |
| p(Regular) | 0.800552427769 |
| p(Elite) | 0.190012022853 |
| p(Superstar) | 0.00943548046052 |
| SHAP drivers | `height_cm(-0.208823); Long passes per 90(-0.10194); mv_log_last_horizon(+0.097619)` |

## Feature values, that dataset's final selected set (22 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 23.137577 |
| `height_cm` | 200 |
| `minutes_per_appearance_horizon` | 95.5085 |
| `weakest_season_minutes_share_horizon` | 0.635965 |
| `mv_log_last_horizon` | 17.50439 |
| `prior_paid_transfers_horizon` | 1 |
| `inj_days_out_horizon` | 93 |
| `tier1_minutes_share_horizon` | 1 |
| `Save rate, %` | 72.1981942194 |
| `Prevented goals per 90` | -0.0574578527063 |
| `Conceded goals per 90` | 0.9114108252 |
| `clean_sheet_rate` | 0.35593220339 |
| `Long passes per 90` | 6.24530612245 |
| `Accurate long passes, %` | 63.172784558 |
| `Exits per 90` | 1.5777284827 |
| `Aerial duels won, %` | 96.8635439651 |
| `trend_save_rate` | 1.25 |
| `trend_clean_sheet_rate` | 0.227053140097 |
| `trend_avg_long_pass_length` | -4.38 |
| `minutes_share_trend_horizon` | 0.375730994152 |
| `mv_recent_change_horizon` | 0.133531392625 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

