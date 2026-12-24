# Case 78657 - Alex Sandro - DEF_RS1 - RF

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: B  (y_true == Regular AND y_pred == Superstar)
- true class: Regular · predicted: Superstar
- probabilities: Regular 0.1905 · Elite 0.3436 · Superstar 0.4659
- top SHAP drivers for the true class: mv_log_last_horizon(-0.127938); tier1_minutes_share_horizon(-0.054867); prior_max_paid_transfer_fee_log_horizon(-0.045351)

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 24.427105 |
| height_cm | 180.0 |
| minutes_share_horizon | 0.466959 |
| minutes_per_appearance_horizon | 72.5909 |
| mv_log_last_horizon | 17.073607 |
| prior_paid_transfers_horizon | 3.0 |
| prior_max_paid_transfer_fee_log_horizon | 17.147715 |
| inj_days_out_horizon | 10.0 |
| tier1_minutes_share_horizon | 1.0 |
| PAdj Interceptions | 0.1804697998114746 |
| PAdj Sliding tackles | 0.2007711790926549 |
| Defensive duels per 90 | 8.45 |
| Defensive duels won, % | -0.8668883878241262 |
| Shots blocked per 90 | -0.311714001891077 |
| Passes per 90 | 46.89 |
| Accurate passes, % | 0.4037025121623829 |
| Progressive passes per 90 | 9.58 |
| Accurate progressive passes, % | 2.677606361366009 |
| Accurate long passes, % | 0.8263439613526564 |
| Progressive runs per 90 | 2.287294843386413 |
| Goals per 90 | 2.416068280752225 |
| xG per 90 | 0.4690748352115151 |
| xA per 90 | 2.336536539410416 |
| Accurate crosses, % | 0.7241635866915033 |
| Touches in box per 90 | 2.4450435275810047 |
| Yellow cards per 90 | 1.1238472109846025 |
