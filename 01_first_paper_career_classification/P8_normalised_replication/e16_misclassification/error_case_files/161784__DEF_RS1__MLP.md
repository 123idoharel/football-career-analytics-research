# Case 161784 - João Cancelo - DEF_RS1 - MLP

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: A, C  (y_true == Superstar AND y_pred == Regular; y_true == Superstar AND y_pred != Superstar)
- true class: Superstar · predicted: Regular
- probabilities: Regular 0.9806 · Elite 0.0189 · Superstar 0.0005
- top SHAP drivers for the true class: Defensive duels won, %(-0.117414); Accurate passes, %(-0.049843); Progressive runs per 90(+0.040539)

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 21.09514 |
| height_cm | 182.0 |
| minutes_share_horizon | 0.646784 |
| minutes_per_appearance_horizon | 79.0 |
| mv_log_last_horizon | 16.523561 |
| prior_paid_transfers_horizon | 1.0 |
| prior_max_paid_transfer_fee_log_horizon | 16.523561 |
| inj_days_out_horizon | 34.0 |
| tier1_minutes_share_horizon | 1.0 |
| PAdj Interceptions | -0.6606592887948771 |
| PAdj Sliding tackles | 1.112629987314608 |
| Defensive duels per 90 | 8.22 |
| Defensive duels won, % | -1.0813291995490408 |
| Shots blocked per 90 | -0.8178639476339052 |
| Passes per 90 | 36.78 |
| Accurate passes, % | -0.4250811734830331 |
| Progressive passes per 90 | 9.85 |
| Accurate progressive passes, % | 1.0042930574933504 |
| Accurate long passes, % | 0.4548801932367152 |
| Progressive runs per 90 | 2.0251549399682225 |
| Goals per 90 | 0.9080098417359262 |
| xG per 90 | 0.0 |
| xA per 90 | 1.3310725610600849 |
| Accurate crosses, % | -0.260696678449185 |
| Touches in box per 90 | 1.599400535127103 |
| Yellow cards per 90 | 0.3896295817550319 |
