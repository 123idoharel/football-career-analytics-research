# Case 459986 - João Félix - FWD_RS1 - XGB

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: B  (y_true == Regular AND y_pred == Superstar)
- true class: Regular · predicted: Superstar
- probabilities: Regular 0.0086 · Elite 0.0497 · Superstar 0.9417
- top SHAP drivers for the true class: mv_log_last_horizon(-0.382680); Shots per 90(-0.207445); age_at_first_observed_rs(-0.093055)

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 18.639288 |
| height_cm | 181.0 |
| minutes_share_horizon | 0.592484 |
| minutes_per_appearance_horizon | 69.7308 |
| mv_log_last_horizon | 18.064006 |
| prior_paid_transfers_horizon | 0.0 |
| prior_max_paid_transfer_fee_log_horizon | 0.0 |
| inj_days_out_horizon | 27.0 |
| tier1_minutes_share_horizon | 0.0 |
| Non-penalty goals per 90 | 2.732472483015112 |
| xG per 90 | 1.324882759592571 |
| Shots per 90 | 3.18 |
| Shots on target, % | 0.3817090313182816 |
| Touches in box per 90 | 2.6226368715083805 |
| Offensive duels per 90 | -0.1638110622340729 |
| xA per 90 | 1.1396240892330922 |
| Assists per 90 | 1.700575110064514 |
| Passes to penalty area per 90 | 0.9489173889573966 |
| Crosses per 90 | 0.6579236057794995 |
| Dribbles per 90 | 3.18 |
| Progressive runs per 90 | -0.3701683924688224 |
| Aerial duels per 90 | 3.52 |
| Aerial duels won, % | 1.8081298984034837 |
| Passes per 90 | 32.27 |
| Accurate passes, % | -0.2128148631029975 |
| Defensive duels per 90 | 3.67 |
| Defensive duels won, % | -0.3822514167954661 |
| PAdj Interceptions | -0.929198486094924 |
| Fouls suffered per 90 | 1.4647212362006792 |
