# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `102647` |
| player | G. Xhaka |
| position | MID |
| horizon | RS1_3 |
| algorithm | XGB |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.250015228987 |
| p(Elite) | 0.523677587509 |
| p(Superstar) | 0.226307183504 |
| SHAP drivers | `mv_log_last_horizon(+0.148456); trend_progressive_passes(-0.0467458); prior_max_paid_transfer_fee_log_horizon(+0.0398383)` |

## Feature values, that dataset's final selected set (38 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 22.757016 |
| `height_cm` | 186 |
| `minutes_share_horizon` | 0.861414 |
| `minutes_per_appearance_horizon` | 87.0204 |
| `weakest_season_minutes_share_horizon` | 0.773099 |
| `mv_log_last_horizon` | 17.50439 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.622173 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 76.5333137899 |
| `Accurate passes, %` | 88.6965362176 |
| `Progressive passes per 90` | 14.6080417448 |
| `Long passes per 90` | 8.37951454034 |
| `Accurate long passes, %` | 61.8401712666 |
| `Passes to penalty area per 90` | 2.40715290807 |
| `Crosses per 90` | 0.287957317073 |
| `xA per 90` | 0.0681003752345 |
| `Assists per 90` | 0.106003752345 |
| `Smart passes per 90` | 1.59090994371 |
| `Dribbles per 90` | 1.31924484053 |
| `Successful dribbles, %` | 61.5851464999 |
| `Progressive runs per 90` | 0.643567073171 |
| `xG per 90` | 0.0632973733583 |
| `Non-penalty goals per 90` | 0.053799249531 |
| `Shots per 90` | 1.39326219512 |
| `Defensive duels per 90` | 7.16610928705 |
| `Defensive duels won, %` | 58.4673756598 |
| `PAdj Interceptions` | 6.72122889306 |
| `PAdj Sliding tackles` | 1.50598499062 |
| `Aerial duels per 90` | 3.53665806754 |
| `Aerial duels won, %` | 50.44046694 |
| `Yellow cards per 90` | 0.232096622889 |
| `trend_progressive_passes` | -2.895 |
| `trend_xa` | 0.02 |
| `trend_xg` | 0.01 |
| `trend_padj_interceptions` | -1.145 |
| `minutes_share_trend_horizon` | 0.226332989336 |
| `mv_vs_prior_peak_horizon` | 0.133531392625 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

