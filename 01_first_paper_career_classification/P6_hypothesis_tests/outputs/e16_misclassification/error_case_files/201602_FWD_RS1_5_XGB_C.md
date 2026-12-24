# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `201602` |
| player | S. Mané |
| position | FWD |
| horizon | RS1_5 |
| algorithm | XGB |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.0268978569657 |
| p(Elite) | 0.539453208447 |
| p(Superstar) | 0.433648943901 |
| SHAP drivers | `mv_log_last_horizon(+0.341824); Successful dribbles, %(-0.15662); trend_xg(+0.06445)` |

## Feature values, that dataset's final selected set (35 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 23.22245 |
| `minutes_share_horizon` | 0.795789 |
| `minutes_per_appearance_horizon` | 82.9756 |
| `weakest_season_minutes_share_horizon` | 0.673392 |
| `mv_log_last_horizon` | 18.603002 |
| `prior_paid_transfers_horizon` | 3 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.533949 |
| `tier1_minutes_share_horizon` | 1 |
| `Non-penalty goals per 90` | 0.488349500294 |
| `Shots per 90` | 2.39701499118 |
| `Shots on target, %` | 43.9257304947 |
| `Touches in box per 90` | 4.66794826573 |
| `Offensive duels per 90` | 13.4138051146 |
| `xA per 90` | 0.170091857731 |
| `Assists per 90` | 0.153100382128 |
| `Passes to penalty area per 90` | 3.45205173427 |
| `Crosses per 90` | 2.06483906526 |
| `Dribbles per 90` | 6.15840094062 |
| `Successful dribbles, %` | 51.9901125657 |
| `Progressive runs per 90` | 2.42690035273 |
| `Aerial duels per 90` | 3.57180776014 |
| `Passes per 90` | 34.0341005291 |
| `Accurate passes, %` | 80.5264351109 |
| `Defensive duels per 90` | 4.26676513815 |
| `Defensive duels won, %` | 57.9843140677 |
| `PAdj Interceptions` | 2.77635728983 |
| `Fouls suffered per 90` | 1.86460978836 |
| `trend_xg` | -0.04 |
| `trend_touches_in_box` | 0.9275 |
| `trend_xa` | 0.02 |
| `trend_dribbles` | -1.85 |
| `minutes_share_trend_horizon` | 0.0794590643275 |
| `mv_recent_change_horizon` | 0 |
| `mv_vs_prior_peak_horizon` | 0 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

