# Case 162676 - D. Rugani - DEF_RS1 - XGB

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: B  (y_true == Regular AND y_pred == Superstar)
- true class: Regular · predicted: Superstar
- probabilities: Regular 0.1532 · Elite 0.2142 · Superstar 0.6326
- top SHAP drivers for the true class: mv_log_last_horizon(-0.244483); age_at_first_observed_rs(-0.150723); prior_max_paid_transfer_fee_log_horizon(-0.109736)

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 20.922656 |
| height_cm | 190.0 |
| minutes_share_horizon | 0.364327 |
| minutes_per_appearance_horizon | 73.2941 |
| mv_log_last_horizon | 16.38046 |
| prior_paid_transfers_horizon | 1.0 |
| prior_max_paid_transfer_fee_log_horizon | 15.201805 |
| inj_days_out_horizon | 0.0 |
| tier1_minutes_share_horizon | 1.0 |
| PAdj Interceptions | -1.2901690100574907 |
| PAdj Sliding tackles | -0.8984698219592658 |
| Defensive duels per 90 | 8.31 |
| Defensive duels won, % | 0.8212626832018041 |
| Shots blocked per 90 | -0.9072871812664668 |
| Passes per 90 | 53.16 |
| Accurate passes, % | 2.284193422614613 |
| Progressive passes per 90 | 9.39 |
| Accurate progressive passes, % | 1.4250899733262363 |
| Accurate long passes, % | 0.0742927536231884 |
| Progressive runs per 90 | -0.0813201321249568 |
| Goals per 90 | 0.0 |
| xG per 90 | -0.6812994326639648 |
| xA per 90 | -1.6119717652668664 |
| Accurate crosses, % | -0.6314327277405424 |
| Touches in box per 90 | -3.1791965487532954 |
| Yellow cards per 90 | -0.4063569114552746 |
