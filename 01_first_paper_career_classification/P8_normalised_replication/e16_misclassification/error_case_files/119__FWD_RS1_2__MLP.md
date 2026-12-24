# Case 119 - L. Messi - FWD_RS1_2 - MLP

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: A, C  (y_true == Superstar AND y_pred == Regular; y_true == Superstar AND y_pred != Superstar)
- true class: Superstar · predicted: Regular
- probabilities: Regular 1.0000 · Elite 0.0000 · Superstar 0.0000
- top SHAP drivers for the true class: mv_log_last_horizon(+0.109041); Shots per 90(+0.102945); prior_max_paid_transfer_fee_log_horizon(-0.089370)

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 28.019165 |
| minutes_share_horizon | 0.84386 |
| minutes_per_appearance_horizon | 86.1493 |
| mv_log_last_horizon | 18.603002 |
| prior_paid_transfers_horizon | 0.0 |
| prior_max_paid_transfer_fee_log_horizon | 0.0 |
| tier1_minutes_share_horizon | 1.0 |
| Non-penalty goals per 90 | 2.8572092266508515 |
| xG per 90 | 2.344860807509212 |
| Shots per 90 | 5.143617463617463 |
| Shots on target, % | 0.5508677595121729 |
| Touches in box per 90 | 1.9806777381358855 |
| Offensive duels per 90 | 1.6206622141580849 |
| xA per 90 | 2.5722229287939715 |
| Assists per 90 | 2.246339278073112 |
| Passes to penalty area per 90 | 2.846253814804103 |
| Crosses per 90 | -0.5858214319861678 |
| Dribbles per 90 | 11.588142758142755 |
| Successful dribbles, % | 0.6609409752833437 |
| Progressive runs per 90 | 2.1472591513312524 |
| Aerial duels per 90 | 0.7477893277893277 |
| Aerial duels won, % | -0.6623377329314054 |
| Passes per 90 | 52.08250173250173 |
| Accurate passes, % | 1.0791433875017913 |
| Defensive duels per 90 | 1.9948232848232847 |
| PAdj Interceptions | -1.7373934115325689 |
| Fouls suffered per 90 | 0.8743460077039588 |
| trend_touches_in_box | 0.7038190398632957 |
| trend_xa | -0.9783876766423956 |
| trend_dribbles | -1.1799999999999995 |
| minutes_share_trend_horizon | 0.0339181286549706 |
| mv_recent_change_horizon | 0.0 |
| tier_direction_horizon | 0 |
