# Case 419549 - D. Zagadou - DEF_RS1 - XGB

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: B  (y_true == Regular AND y_pred == Superstar)
- true class: Regular · predicted: Superstar
- probabilities: Regular 0.1238 · Elite 0.0154 · Superstar 0.8608
- top SHAP drivers for the true class: age_at_first_observed_rs(-0.370324); PAdj Sliding tackles(-0.156112); PAdj Interceptions(-0.122200)

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 18.078029 |
| height_cm | 196.0 |
| minutes_share_horizon | 0.226797 |
| minutes_per_appearance_horizon | 63.0909 |
| mv_log_last_horizon | 15.424948 |
| prior_paid_transfers_horizon | 0.0 |
| prior_max_paid_transfer_fee_log_horizon | 0.0 |
| inj_days_out_horizon | 62.0 |
| tier1_minutes_share_horizon | 1.0 |
| PAdj Interceptions | 5.092441210946401 |
| PAdj Sliding tackles | -1.79441417802032 |
| Defensive duels per 90 | 7.39 |
| Defensive duels won, % | -0.097462155963303 |
| Shots blocked per 90 | -1.4632751495396583 |
| Passes per 90 | 52.13 |
| Accurate passes, % | 0.7282841912844213 |
| Progressive passes per 90 | 9.73 |
| Accurate progressive passes, % | 0.2157045910845164 |
| Accurate long passes, % | -1.6402168441432716 |
| Progressive runs per 90 | -0.2026741509125226 |
| Goals per 90 | 2.829495040377681 |
| xG per 90 | 1.4747191647418028 |
| xA per 90 | -0.6812994326639648 |
| Accurate crosses, % | -0.0464778746725313 |
| Touches in box per 90 | 1.7037117642428596 |
| Yellow cards per 90 | -1.6568291569143212 |
