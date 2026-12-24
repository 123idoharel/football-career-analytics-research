# Case 215632 - M. Maignan - GK_RS1 - LOGREG

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: C  (y_true == Superstar AND y_pred != Superstar)
- true class: Superstar · predicted: Elite
- probabilities: Regular 0.4748 · Elite 0.5101 · Superstar 0.0151
- top SHAP drivers for the true class: SHAP = N/A

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 20.996578 |
| height_cm | 191.0 |
| minutes_share_horizon | 0.173392 |
| minutes_per_appearance_horizon | 84.7143 |
| mv_log_last_horizon | 13.592367 |
| prior_paid_transfers_horizon | 1.0 |
| prior_max_paid_transfer_fee_log_horizon | 13.815512 |
| inj_days_out_horizon | 0.0 |
| tier1_minutes_share_horizon | 1.0 |
| Prevented goals per 90 | 0.6907922705314009 |
| Conceded goals per 90 | -0.6573807106598984 |
| xG against per 90 | -0.3332823529411766 |
| clean_sheet_rate | 1.449139277087647 |
| Accurate short / medium passes, % | 0.1409077573036966 |
| Long passes per 90 | 5.01 |
| Accurate long passes, % | 0.4481875000000003 |
| Exits per 90 | -0.5565781106354988 |
| Aerial duels won, % | -3.6284699842655126 |
