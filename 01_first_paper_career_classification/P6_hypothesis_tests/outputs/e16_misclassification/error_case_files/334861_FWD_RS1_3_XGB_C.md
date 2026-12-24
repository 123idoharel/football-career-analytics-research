# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `334861` |
| player | M. Ødegaard |
| position | FWD |
| horizon | RS1_3 |
| algorithm | XGB |
| true class | **Superstar** |
| predicted class | **Regular** |
| p(Regular) | 0.663730859756 |
| p(Elite) | 0.331926941872 |
| p(Superstar) | 0.00434223888442 |
| SHAP drivers | `mv_log_last_horizon(-0.0222745); mv_recent_change_horizon(-0.00410762); Progressive runs per 90(-0.00325192)` |

## Feature values, that dataset's final selected set (35 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 17.538672 |
| `minutes_share_horizon` | 0.623624 |
| `minutes_per_appearance_horizon` | 83.0667 |
| `weakest_season_minutes_share_horizon` | 0.278086 |
| `mv_log_last_horizon` | 16.523561 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 14.84513 |
| `tier1_minutes_share_horizon` | 0 |
| `Non-penalty goals per 90` | 0.158951845907 |
| `xG per 90` | 0.148121990369 |
| `Shots per 90` | 2.24030176565 |
| `Shots on target, %` | 39.3616050062 |
| `Touches in box per 90` | 1.76252327448 |
| `Offensive duels per 90` | 13.3066677368 |
| `xA per 90` | 0.313406099518 |
| `Assists per 90` | 0.21450882825 |
| `Passes to penalty area per 90` | 4.34585232745 |
| `Crosses per 90` | 1.17225842697 |
| `Dribbles per 90` | 6.53034510433 |
| `Successful dribbles, %` | 47.5705506236 |
| `Progressive runs per 90` | 2.02196147673 |
| `Aerial duels per 90` | 1.82067736758 |
| `Aerial duels won, %` | 37.2950708554 |
| `Passes per 90` | 42.7020626003 |
| `Accurate passes, %` | 83.6630528653 |
| `Defensive duels per 90` | 7.16637399679 |
| `Defensive duels won, %` | 59.07310999 |
| `PAdj Interceptions` | 4.07739486356 |
| `Fouls suffered per 90` | 1.40220385233 |
| `trend_xg` | 0.075 |
| `trend_touches_in_box` | 0.83 |
| `trend_xa` | 0.22 |
| `trend_dribbles` | 0.81 |
| `mv_recent_change_horizon` | 1.32175583998 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

