# Case 77294 - T. Courtois - GK_RS1 - MLP

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: A, C  (y_true == Superstar AND y_pred == Regular; y_true == Superstar AND y_pred != Superstar)
- true class: Superstar · predicted: Regular
- probabilities: Regular 0.9941 · Elite 0.0059 · Superstar 0.0000
- top SHAP drivers for the true class: height_cm(-0.273387); mv_log_last_horizon(+0.171169); inj_days_out_horizon(-0.138105)

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 23.137577 |
| height_cm | 200.0 |
| minutes_share_horizon | 0.635965 |
| minutes_per_appearance_horizon | 94.5652 |
| mv_log_last_horizon | 17.370859 |
| prior_paid_transfers_horizon | 1.0 |
| prior_max_paid_transfer_fee_log_horizon | 16.007164 |
| inj_days_out_horizon | 85.0 |
| tier1_minutes_share_horizon | 1.0 |
| Prevented goals per 90 | -0.2674741379310345 |
| Conceded goals per 90 | -0.2581818181818184 |
| xG against per 90 | -0.702219178082192 |
| clean_sheet_rate | -0.126792199488491 |
| Accurate short / medium passes, % | -1.5453860310835503 |
| Long passes per 90 | 7.94 |
| Accurate long passes, % | -0.3165343980343989 |
| Exits per 90 | 0.7285786758001389 |
| Aerial duels won, % | 0.6353981621913601 |
