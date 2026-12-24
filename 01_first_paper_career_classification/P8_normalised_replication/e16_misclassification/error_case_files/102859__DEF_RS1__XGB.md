# Case 102859 - J. Murillo - DEF_RS1 - XGB

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: B  (y_true == Regular AND y_pred == Superstar)
- true class: Regular · predicted: Superstar
- probabilities: Regular 0.2316 · Elite 0.3683 · Superstar 0.4001
- top SHAP drivers for the true class: mv_log_last_horizon(-0.312117); Accurate long passes, %(+0.128711); Defensive duels won, %(-0.084163)

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 23.093771 |
| height_cm | 182.0 |
| minutes_share_horizon | 0.878363 |
| minutes_per_appearance_horizon | 88.3529 |
| mv_log_last_horizon | 16.705882 |
| prior_paid_transfers_horizon | 1.0 |
| prior_max_paid_transfer_fee_log_horizon | 15.894952 |
| inj_days_out_horizon | 13.0 |
| tier1_minutes_share_horizon | 1.0 |
| PAdj Interceptions | -0.1345578172985871 |
| PAdj Sliding tackles | 0.2709385524505979 |
| Defensive duels per 90 | 7.73 |
| Defensive duels won, % | 0.7801995490417125 |
| Shots blocked per 90 | 1.0249112476533997 |
| Passes per 90 | 41.85 |
| Accurate passes, % | 1.9751733693052171 |
| Progressive passes per 90 | 7.970000000000001 |
| Accurate progressive passes, % | 0.9570265264666992 |
| Accurate long passes, % | 1.2629768115942024 |
| Progressive runs per 90 | -0.0540051704761674 |
| Goals per 90 | 1.349 |
| xG per 90 | 0.4690748352115151 |
| xA per 90 | -0.295802330374439 |
| Accurate crosses, % | 2.8719224579302507 |
| Touches in box per 90 | 0.1719708590490239 |
| Yellow cards per 90 | -0.0798879214154786 |
