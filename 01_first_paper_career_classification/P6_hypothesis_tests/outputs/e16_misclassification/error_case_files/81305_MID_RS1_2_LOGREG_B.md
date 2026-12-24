# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `81305` |
| player | K. Kampl |
| position | MID |
| horizon | RS1_2 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.38197220321 |
| p(Elite) | 0.215779049448 |
| p(Superstar) | 0.402248747342 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (35 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 24.72553 |
| `height_cm` | 178 |
| `minutes_share_horizon` | 0.736111 |
| `mv_log_last_horizon` | 16.523561 |
| `prior_paid_transfers_horizon` | 4 |
| `prior_max_paid_transfer_fee_log_horizon` | 16.300417 |
| `inj_days_out_horizon` | 112 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 53.1600199778 |
| `Accurate passes, %` | 84.7797710909 |
| `Progressive passes per 90` | 9.18990233074 |
| `Long passes per 90` | 4.49644839068 |
| `Accurate long passes, %` | 54.6677801792 |
| `Passes to penalty area per 90` | 3.03381576027 |
| `xA per 90` | 0.1 |
| `Assists per 90` | 0.0618357380688 |
| `Smart passes per 90` | 2.88024195339 |
| `Dribbles per 90` | 3.60043507214 |
| `Successful dribbles, %` | 51.1111161803 |
| `Progressive runs per 90` | 1.51852608213 |
| `xG per 90` | 0.102246392897 |
| `Non-penalty goals per 90` | 0.0789855715871 |
| `Shots per 90` | 1.17857491676 |
| `Defensive duels per 90` | 6.11500110988 |
| `Defensive duels won, %` | 53.2689849819 |
| `PAdj Interceptions` | 6.14031520533 |
| `PAdj Sliding tackles` | 0.924710321865 |
| `Aerial duels per 90` | 1.75942064373 |
| `Aerial duels won, %` | 36.359692942 |
| `Yellow cards per 90` | 0.164492785794 |
| `trend_progressive_passes` | 1.96 |
| `trend_xa` | 0 |
| `trend_xg` | -0.03 |
| `minutes_share_trend_horizon` | 0.270261437908 |
| `mv_recent_change_horizon` | 0.223143551314 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

