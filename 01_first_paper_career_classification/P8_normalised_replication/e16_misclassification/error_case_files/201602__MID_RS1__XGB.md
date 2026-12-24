# Case 201602 - S. Mané - MID_RS1 - XGB

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: A, C  (y_true == Superstar AND y_pred == Regular; y_true == Superstar AND y_pred != Superstar)
- true class: Superstar · predicted: Regular
- probabilities: Regular 0.7413 · Elite 0.0669 · Superstar 0.1918
- top SHAP drivers for the true class: mv_log_last_horizon(+0.184703); Long passes per 90(-0.093606); Progressive runs per 90(-0.084847)

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 23.22245 |
| height_cm | 174.0 |
| minutes_per_appearance_horizon | 74.4324 |
| mv_log_last_horizon | 17.216708 |
| prior_max_paid_transfer_fee_log_horizon | 16.951005 |
| tier1_minutes_share_horizon | 1.0 |
| Passes per 90 | 31.14 |
| Accurate passes, % | -0.2292504244244696 |
| Long passes per 90 | 1.05 |
| Accurate long passes, % | 0.5605277723640619 |
| Passes to penalty area per 90 | 0.7742011198545036 |
| xA per 90 | 0.7073421172446344 |
| Assists per 90 | 1.180510681307093 |
| Smart passes per 90 | 0.786849392283489 |
| Dribbles per 90 | 8.37 |
| Progressive runs per 90 | 1.89618552205498 |
| xG per 90 | 2.4271227499273333 |
| Non-penalty goals per 90 | 2.095245955688723 |
| Shots per 90 | 1.9440554272517316 |
| PAdj Sliding tackles | -0.2260272564222228 |
| Aerial duels per 90 | 3.14 |
| Aerial duels won, % | -0.4817369752149723 |
| Yellow cards per 90 | -0.2894428058642394 |
