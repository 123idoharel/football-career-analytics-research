# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `102647` |
| player | G. Xhaka |
| position | MID |
| horizon | RS1_5 |
| algorithm | XGB |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.248128145933 |
| p(Elite) | 0.739469766617 |
| p(Superstar) | 0.0124020893127 |
| SHAP drivers | `mv_log_last_horizon(-0.0188346); trend_xg(-0.00980504); Defensive duels per 90(-0.00902667)` |

## Feature values, that dataset's final selected set (38 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 22.757016 |
| `height_cm` | 186 |
| `minutes_share_horizon` | 0.835603 |
| `minutes_per_appearance_horizon` | 88.5316 |
| `weakest_season_minutes_share_horizon` | 0.773099 |
| `mv_log_last_horizon` | 16.993564 |
| `prior_paid_transfers_horizon` | 2 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.622173 |
| `inj_days_out_horizon` | 103 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 71.7651444095 |
| `Accurate passes, %` | 88.4809083088 |
| `Progressive passes per 90` | 13.0947683729 |
| `Long passes per 90` | 7.5008507292 |
| `Accurate long passes, %` | 61.8364871471 |
| `Passes to penalty area per 90` | 2.3244323706 |
| `Crosses per 90` | 0.543172719474 |
| `xA per 90` | 0.0724249356591 |
| `Assists per 90` | 0.0899585358879 |
| `Smart passes per 90` | 1.23389905633 |
| `Dribbles per 90` | 1.11990849299 |
| `Successful dribbles, %` | 63.7772015821 |
| `Progressive runs per 90` | 0.778071203889 |
| `Non-penalty goals per 90` | 0.063625965113 |
| `Shots per 90` | 1.11993565914 |
| `Defensive duels per 90` | 7.00583929082 |
| `PAdj Interceptions` | 6.84865885044 |
| `PAdj Sliding tackles` | 1.12939805548 |
| `Aerial duels per 90` | 3.57134114956 |
| `Aerial duels won, %` | 49.546387235 |
| `Yellow cards per 90` | 0.270231627109 |
| `trend_progressive_passes` | -6.0125 |
| `trend_xa` | -0.04 |
| `trend_xg` | -0.0425 |
| `trend_padj_interceptions` | -0.5875 |
| `minutes_share_trend_horizon` | -0.0251375988992 |
| `mv_recent_change_horizon` | -0.628608659422 |
| `mv_vs_prior_peak_horizon` | -0.628608659422 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

