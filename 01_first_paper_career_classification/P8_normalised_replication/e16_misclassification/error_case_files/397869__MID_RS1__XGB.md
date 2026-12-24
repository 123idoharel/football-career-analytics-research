# Case 397869 - F. Valverde - MID_RS1 - XGB

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: A, C  (y_true == Superstar AND y_pred == Regular; y_true == Superstar AND y_pred != Superstar)
- true class: Superstar · predicted: Regular
- probabilities: Regular 0.6941 · Elite 0.3036 · Superstar 0.0023
- top SHAP drivers for the true class: Assists per 90(-0.027080); Long passes per 90(-0.008680); Progressive runs per 90(-0.007121)

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 18.94319 |
| height_cm | 182.0 |
| minutes_per_appearance_horizon | 54.4583 |
| mv_log_last_horizon | 15.60727 |
| prior_max_paid_transfer_fee_log_horizon | 15.424949 |
| tier1_minutes_share_horizon | 1.0 |
| Passes per 90 | 38.08 |
| Accurate passes, % | -0.2650276486840265 |
| Long passes per 90 | 4.27 |
| Accurate long passes, % | 1.4515030504714352 |
| Passes to penalty area per 90 | -0.4856396570889609 |
| xA per 90 | -0.8867595452758852 |
| Assists per 90 | -0.6431539811983883 |
| Smart passes per 90 | -0.0675840976466473 |
| Dribbles per 90 | 1.72 |
| Progressive runs per 90 | -0.2329726862836348 |
| xG per 90 | 0.0 |
| Non-penalty goals per 90 | -0.6530498592111638 |
| Shots per 90 | 0.1686249999999998 |
| PAdj Sliding tackles | 0.0 |
| Aerial duels per 90 | 2.2 |
| Aerial duels won, % | 0.884497512437811 |
| Yellow cards per 90 | -1.566869329184666 |
