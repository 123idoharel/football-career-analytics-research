# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `102697` |
| player | Neymar |
| position | FWD |
| horizon | RS1_3 |
| algorithm | MLP |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.0833418518305 |
| p(Elite) | 0.89777380228 |
| p(Superstar) | 0.0188843328506 |
| SHAP drivers | `Dribbles per 90(-0.202504); Offensive duels per 90(-0.177105); Passes to penalty area per 90(+0.112902)` |

## Feature values, that dataset's final selected set (35 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 23.400411 |
| `minutes_share_horizon` | 0.75692 |
| `minutes_per_appearance_horizon` | 92.4524 |
| `weakest_season_minutes_share_horizon` | 0.540351 |
| `mv_log_last_horizon` | 19.008467 |
| `prior_paid_transfers_horizon` | 2 |
| `prior_max_paid_transfer_fee_log_horizon` | 19.218188 |
| `tier1_minutes_share_horizon` | 1 |
| `Non-penalty goals per 90` | 0.543820499614 |
| `xG per 90` | 0.593629925315 |
| `Shots per 90` | 3.68752639712 |
| `Shots on target, %` | 44.3360195067 |
| `Touches in box per 90` | 6.21995106876 |
| `Offensive duels per 90` | 26.0266752511 |
| `xA per 90` | 0.415856296678 |
| `Assists per 90` | 0.416419005923 |
| `Passes to penalty area per 90` | 5.81492016482 |
| `Crosses per 90` | 2.59752639712 |
| `Dribbles per 90` | 15.3200437806 |
| `Successful dribbles, %` | 53.783670425 |
| `Progressive runs per 90` | 3.60390548545 |
| `Aerial duels per 90` | 1.30918877157 |
| `Aerial duels won, %` | 38.0494902805 |
| `Passes per 90` | 51.7545982488 |
| `Accurate passes, %` | 80.2284661453 |
| `Defensive duels per 90` | 4.21966134432 |
| `Defensive duels won, %` | 53.0200641687 |
| `PAdj Interceptions` | 2.47108035024 |
| `Fouls suffered per 90` | 4.00873680144 |
| `trend_xg` | 0.215 |
| `trend_touches_in_box` | -1.51 |
| `trend_xa` | 0.1 |
| `trend_dribbles` | -0.47 |
| `mv_recent_change_horizon` | 0.587786664902 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

