# Case 201602 - S. Mané - FWD_RS1_3 - LOGREG

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: C  (y_true == Superstar AND y_pred != Superstar)
- true class: Superstar · predicted: Elite
- probabilities: Regular 0.0846 · Elite 0.4688 · Superstar 0.4466
- top SHAP drivers for the true class: SHAP = N/A

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 23.22245 |
| minutes_share_horizon | 0.723489 |
| minutes_per_appearance_horizon | 79.8172 |
| weakest_season_minutes_share_horizon | 0.673392 |
| mv_log_last_horizon | 18.064006 |
| prior_paid_transfers_horizon | 3.0 |
| prior_max_paid_transfer_fee_log_horizon | 17.533949 |
| tier1_minutes_share_horizon | 1.0 |
| Non-penalty goals per 90 | 1.0526309555822335 |
| xG per 90 | 0.8887108146245936 |
| Shots per 90 | 2.475368449413984 |
| Shots on target, % | 0.1481127135790549 |
| Touches in box per 90 | 1.650065619525378 |
| Offensive duels per 90 | 0.8810649238156181 |
| xA per 90 | 0.9810515994523376 |
| Assists per 90 | 0.7202173373934975 |
| Passes to penalty area per 90 | 0.9585948723303652 |
| Crosses per 90 | 0.5275427084319002 |
| Dribbles per 90 | 7.178858951906237 |
| Successful dribbles, % | 0.3812901440828076 |
| Progressive runs per 90 | 1.1870998025202135 |
| Aerial duels per 90 | 3.856785666172706 |
| Aerial duels won, % | -0.1526001912509617 |
| Passes per 90 | 34.70934931968207 |
| Accurate passes, % | 0.8602510043531112 |
| Defensive duels per 90 | 4.241791728411694 |
| Defensive duels won, % | 0.6366325218915567 |
| PAdj Interceptions | 0.0216921025713168 |
| Fouls suffered per 90 | 0.839049774893126 |
| trend_xg | 0.0793159317585846 |
| trend_touches_in_box | 0.088342681008682 |
| trend_xa | 0.2003264338615455 |
| trend_dribbles | -2.204999999999999 |
| mv_recent_change_horizon | 0.5596157879354209 |
| tier_direction_horizon | 0 |
