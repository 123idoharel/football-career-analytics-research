# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `459986` |
| player | João Félix |
| position | FWD |
| horizon | RS1_2 |
| algorithm | MLP |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 3.07517402689e-05 |
| p(Elite) | 0.0167680624872 |
| p(Superstar) | 0.98320120573 |
| SHAP drivers | `mv_log_last_horizon(-0.404007); Shots per 90(-0.139594); age_at_first_observed_rs(-0.126163)` |

## Feature values, that dataset's final selected set (33 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 18.639288 |
| `minutes_share_horizon` | 0.562191 |
| `minutes_per_appearance_horizon` | 68.7358 |
| `mv_log_last_horizon` | 18.20996 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 18.661271 |
| `tier1_minutes_share_horizon` | 0.502333 |
| `Non-penalty goals per 90` | 0.518973373593 |
| `xG per 90` | 0.46972001098 |
| `Shots per 90` | 3.13981334065 |
| `Shots on target, %` | 36.2212729295 |
| `Touches in box per 90` | 4.37449354927 |
| `Offensive duels per 90` | 9.36353005764 |
| `xA per 90` | 0.144743343398 |
| `Assists per 90` | 0.174416689542 |
| `Passes to penalty area per 90` | 2.52147680483 |
| `Crosses per 90` | 1.70161679934 |
| `Dribbles per 90` | 3.65721657974 |
| `Successful dribbles, %` | 47.9791709224 |
| `Progressive runs per 90` | 1.28205325281 |
| `Aerial duels per 90` | 3.4094866868 |
| `Aerial duels won, %` | 40.5626855362 |
| `Passes per 90` | 28.3367307164 |
| `Accurate passes, %` | 76.4608872302 |
| `Defensive duels per 90` | 3.30832006588 |
| `PAdj Interceptions` | 1.73460334889 |
| `Fouls suffered per 90` | 2.22357672248 |
| `trend_touches_in_box` | -2.36 |
| `trend_xa` | -0.11 |
| `trend_dribbles` | 0.95 |
| `minutes_share_trend_horizon` | -0.0573959408325 |
| `mv_recent_change_horizon` | 0.145953912623 |
| `tier_direction_horizon` | 1 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

