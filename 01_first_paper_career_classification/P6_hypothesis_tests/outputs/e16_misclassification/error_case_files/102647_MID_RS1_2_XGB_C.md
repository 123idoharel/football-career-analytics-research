# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `102647` |
| player | G. Xhaka |
| position | MID |
| horizon | RS1_2 |
| algorithm | XGB |
| true class | **Superstar** |
| predicted class | **Regular** |
| p(Regular) | 0.35117161274 |
| p(Elite) | 0.320385962725 |
| p(Superstar) | 0.328442394733 |
| SHAP drivers | `prior_max_paid_transfer_fee_log_horizon(+0.0880287); mv_log_last_horizon(+0.0871289); Defensive duels per 90(-0.0468252)` |

## Feature values, that dataset's final selected set (35 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 22.757016 |
| `height_cm` | 186 |
| `minutes_share_horizon` | 0.783025 |
| `mv_log_last_horizon` | 17.370859 |
| `prior_paid_transfers_horizon` | 2 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.622173 |
| `inj_days_out_horizon` | 15 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 75.9161095782 |
| `Accurate passes, %` | 88.7427382818 |
| `Progressive passes per 90` | 15.770748916 |
| `Long passes per 90` | 9.15521087899 |
| `Accurate long passes, %` | 64.1496646068 |
| `Passes to penalty area per 90` | 2.23503350414 |
| `xA per 90` | 0.06 |
| `Assists per 90` | 0.0556326369728 |
| `Smart passes per 90` | 2.05442254631 |
| `Dribbles per 90` | 1.6114426488 |
| `Successful dribbles, %` | 64.8354160603 |
| `Progressive runs per 90` | 0.550693732755 |
| `xG per 90` | 0.0587347260544 |
| `Non-penalty goals per 90` | 0.07 |
| `Shots per 90` | 1.17084351596 |
| `Defensive duels per 90` | 7.50382341348 |
| `Defensive duels won, %` | 57.9151619986 |
| `PAdj Interceptions` | 7.15772960189 |
| `PAdj Sliding tackles` | 1.6053606622 |
| `Aerial duels per 90` | 4.16745762712 |
| `Aerial duels won, %` | 55.7441536995 |
| `Yellow cards per 90` | 0.213102089082 |
| `trend_progressive_passes` | -1.15 |
| `trend_xa` | 6.93889390391e-18 |
| `trend_xg` | -0.06 |
| `minutes_share_trend_horizon` | -0.0210182318541 |
| `mv_recent_change_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

