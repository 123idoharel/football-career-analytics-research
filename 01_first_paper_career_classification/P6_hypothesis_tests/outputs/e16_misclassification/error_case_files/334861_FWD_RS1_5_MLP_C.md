# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `334861` |
| player | M. Ødegaard |
| position | FWD |
| horizon | RS1_5 |
| algorithm | MLP |
| true class | **Superstar** |
| predicted class | **Regular** |
| p(Regular) | 0.998109340668 |
| p(Elite) | 0.00189061625861 |
| p(Superstar) | 4.25846219398e-10 |
| SHAP drivers | `PAdj Interceptions(+0.0157018); Passes to penalty area per 90(+0.0122353); minutes_share_trend_horizon(-0.0100702)` |

## Feature values, that dataset's final selected set (35 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 17.538672 |
| `minutes_share_horizon` | 0.586453 |
| `minutes_per_appearance_horizon` | 82.25 |
| `weakest_season_minutes_share_horizon` | 0.273392 |
| `mv_log_last_horizon` | 17.50439 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 14.84513 |
| `tier1_minutes_share_horizon` | 0.368794 |
| `Non-penalty goals per 90` | 0.145432624113 |
| `Shots per 90` | 1.98047922999 |
| `Shots on target, %` | 37.3309729513 |
| `Touches in box per 90` | 1.71341134752 |
| `Offensive duels per 90` | 11.4163363728 |
| `xA per 90` | 0.271582573455 |
| `Assists per 90` | 0.199988855117 |
| `Passes to penalty area per 90` | 4.34766058764 |
| `Crosses per 90` | 1.00590881459 |
| `Dribbles per 90` | 5.6175177305 |
| `Successful dribbles, %` | 47.2456175248 |
| `Progressive runs per 90` | 2.02472847011 |
| `Aerial duels per 90` | 1.59651165147 |
| `Passes per 90` | 43.9859017224 |
| `Accurate passes, %` | 84.9109517314 |
| `Defensive duels per 90` | 5.98273657548 |
| `Defensive duels won, %` | 58.3845104295 |
| `PAdj Interceptions` | 3.41602026342 |
| `Fouls suffered per 90` | 1.31311854103 |
| `trend_xg` | -0.03 |
| `trend_touches_in_box` | 0.295 |
| `trend_xa` | -0.0625 |
| `trend_dribbles` | -4.3075 |
| `minutes_share_trend_horizon` | -0.387697675746 |
| `mv_recent_change_horizon` | -0.117783035656 |
| `mv_vs_prior_peak_horizon` | -0.117783035656 |
| `tier_direction_horizon` | 1 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

