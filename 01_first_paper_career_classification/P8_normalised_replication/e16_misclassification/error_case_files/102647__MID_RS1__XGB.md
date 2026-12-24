# Case 102647 - G. Xhaka - MID_RS1 - XGB

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: C  (y_true == Superstar AND y_pred != Superstar)
- true class: Superstar · predicted: Elite
- probabilities: Regular 0.0159 · Elite 0.9027 · Superstar 0.0814
- top SHAP drivers for the true class: mv_log_last_horizon(+0.154023); Aerial duels per 90(-0.109742); Assists per 90(-0.040365)

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 22.757016 |
| height_cm | 186.0 |
| minutes_per_appearance_horizon | 86.7857 |
| mv_log_last_horizon | 17.370859 |
| prior_max_paid_transfer_fee_log_horizon | 15.955577 |
| tier1_minutes_share_horizon | 1.0 |
| Passes per 90 | 76.63 |
| Accurate passes, % | 0.9406803766409992 |
| Long passes per 90 | 9.15 |
| Accurate long passes, % | 0.4469499122977976 |
| Passes to penalty area per 90 | -0.153791781374525 |
| xA per 90 | -0.2935057906049881 |
| Assists per 90 | -0.2927824428321557 |
| Smart passes per 90 | 1.2252376154121998 |
| Dribbles per 90 | 2.07 |
| Progressive runs per 90 | -0.3379561600631069 |
| xG per 90 | -0.1160085829689127 |
| Non-penalty goals per 90 | -0.0845501096126557 |
| Shots per 90 | -0.0872332563510393 |
| PAdj Sliding tackles | 1.039856761938552 |
| Aerial duels per 90 | 5.96 |
| Aerial duels won, % | 1.355141122913505 |
| Yellow cards per 90 | 0.4165579838608805 |
