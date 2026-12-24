# Case 138653 - Mohamed Salah - FWD_RS1 - XGB

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: C  (y_true == Superstar AND y_pred != Superstar)
- true class: Superstar · predicted: Elite
- probabilities: Regular 0.1850 · Elite 0.8088 · Superstar 0.0062
- top SHAP drivers for the true class: Shots per 90(-0.036746); mv_log_last_horizon(+0.014908); Passes to penalty area per 90(+0.014852)

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 23.041752 |
| height_cm | 175.0 |
| minutes_share_horizon | 0.825146 |
| minutes_per_appearance_horizon | 83.0 |
| mv_log_last_horizon | 17.111347 |
| prior_paid_transfers_horizon | 2.0 |
| prior_max_paid_transfer_fee_log_horizon | 16.618871 |
| inj_days_out_horizon | 29.0 |
| tier1_minutes_share_horizon | 1.0 |
| Non-penalty goals per 90 | 1.2486388579004983 |
| xG per 90 | 0.2442798573758197 |
| Shots per 90 | 2.26 |
| Shots on target, % | 0.3518726772195449 |
| Touches in box per 90 | 1.8147549194991053 |
| Offensive duels per 90 | 0.4779511254038713 |
| xA per 90 | 1.13400025640167 |
| Assists per 90 | 0.8324345657501445 |
| Passes to penalty area per 90 | 0.5992342879965198 |
| Crosses per 90 | 0.026871536809897 |
| Dribbles per 90 | 5.52 |
| Progressive runs per 90 | 1.38659561249616 |
| Aerial duels per 90 | 1.08 |
| Aerial duels won, % | -0.5725540771067896 |
| Passes per 90 | 36.07 |
| Accurate passes, % | 1.2493749603803492 |
| Defensive duels per 90 | 3.89 |
| Defensive duels won, % | 0.0359427437641722 |
| PAdj Interceptions | -0.7590572995307734 |
| Fouls suffered per 90 | 0.0 |
