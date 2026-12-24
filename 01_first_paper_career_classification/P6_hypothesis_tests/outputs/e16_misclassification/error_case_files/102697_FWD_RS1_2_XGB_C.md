# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `102697` |
| player | Neymar |
| position | FWD |
| horizon | RS1_2 |
| algorithm | XGB |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.295361667871 |
| p(Elite) | 0.387476891279 |
| p(Superstar) | 0.317161411047 |
| SHAP drivers | `mv_log_last_horizon(+0.142284); Passes per 90(-0.0617241); Touches in box per 90(+0.0387844)` |

## Feature values, that dataset's final selected set (33 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 23.400411 |
| `minutes_share_horizon` | 0.865205 |
| `minutes_per_appearance_horizon` | 92.4688 |
| `mv_log_last_horizon` | 18.420681 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 18.292847 |
| `tier1_minutes_share_horizon` | 1 |
| `Non-penalty goals per 90` | 0.470069280162 |
| `xG per 90` | 0.544800608314 |
| `Shots per 90` | 3.49939337614 |
| `Shots on target, %` | 43.9095685246 |
| `Touches in box per 90` | 6.58216627239 |
| `Offensive duels per 90` | 26.0037783035 |
| `xA per 90` | 0.392703616087 |
| `Assists per 90` | 0.365337952011 |
| `Passes to penalty area per 90` | 4.87965359919 |
| `Crosses per 90` | 2.72478371071 |
| `Dribbles per 90` | 15.4199831024 |
| `Successful dribbles, %` | 54.1432252854 |
| `Progressive runs per 90` | 3.33032950321 |
| `Aerial duels per 90` | 1.59622169652 |
| `Aerial duels won, %` | 36.1840286499 |
| `Passes per 90` | 48.4803464008 |
| `Accurate passes, %` | 80.6167195917 |
| `Defensive duels per 90` | 4.21331023995 |
| `PAdj Interceptions` | 2.7024957756 |
| `Fouls suffered per 90` | 3.73979215951 |
| `trend_touches_in_box` | -0.36 |
| `trend_xa` | -0.08 |
| `trend_dribbles` | 1.48 |
| `minutes_share_trend_horizon` | -0.116959064327 |
| `mv_recent_change_horizon` | 0 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

