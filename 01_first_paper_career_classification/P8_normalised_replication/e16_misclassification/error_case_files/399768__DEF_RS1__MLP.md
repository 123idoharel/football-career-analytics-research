# Case 399768 - M. de Ligt - DEF_RS1 - MLP

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: A, C  (y_true == Superstar AND y_pred == Regular; y_true == Superstar AND y_pred != Superstar)
- true class: Superstar · predicted: Regular
- probabilities: Regular 0.9916 · Elite 0.0084 · Superstar 0.0000
- top SHAP drivers for the true class: PAdj Sliding tackles(-0.093010); age_at_first_observed_rs(+0.070970); tier1_minutes_share_horizon(-0.052722)

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 16.887064 |
| height_cm | 189.0 |
| minutes_share_horizon | 0.18642 |
| minutes_per_appearance_horizon | 54.9091 |
| mv_log_last_horizon | 15.424948 |
| prior_paid_transfers_horizon | 0.0 |
| prior_max_paid_transfer_fee_log_horizon | 0.0 |
| inj_days_out_horizon | 12.0 |
| tier1_minutes_share_horizon | 0.0 |
| PAdj Interceptions | 1.4547716434774445 |
| PAdj Sliding tackles | 1.662078376476372 |
| Defensive duels per 90 | 9.09 |
| Defensive duels won, % | 2.2684436493738795 |
| Shots blocked per 90 | 1.7380468337498092 |
| Passes per 90 | 58.71000000000001 |
| Accurate passes, % | 1.280183603188706 |
| Progressive passes per 90 | 13.71 |
| Accurate progressive passes, % | -0.2986969896784744 |
| Accurate long passes, % | 0.6713744207599631 |
| Progressive runs per 90 | 2.4447776003337247 |
| Goals per 90 | 6.074069416464917 |
| xG per 90 | 1.7436150505885717 |
| xA per 90 | -1.6119717652668664 |
| Accurate crosses, % | nan |
| Touches in box per 90 | 1.93768478920896 |
| Yellow cards per 90 | -1.5596145326227389 |
