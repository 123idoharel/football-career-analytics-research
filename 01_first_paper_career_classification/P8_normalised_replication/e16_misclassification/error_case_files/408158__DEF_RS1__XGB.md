# Case 408158 - D. Rice - DEF_RS1 - XGB

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: A, C  (y_true == Superstar AND y_pred == Regular; y_true == Superstar AND y_pred != Superstar)
- true class: Superstar · predicted: Regular
- probabilities: Regular 0.9058 · Elite 0.0407 · Superstar 0.0535
- top SHAP drivers for the true class: PAdj Sliding tackles(-0.053649); age_at_first_observed_rs(+0.047047); Defensive duels won, %(+0.020678)

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 18.461328 |
| height_cm | 185.0 |
| minutes_share_horizon | 0.460234 |
| minutes_per_appearance_horizon | 60.5385 |
| mv_log_last_horizon | 16.118096 |
| prior_paid_transfers_horizon | 0.0 |
| prior_max_paid_transfer_fee_log_horizon | 0.0 |
| inj_days_out_horizon | 0.0 |
| tier1_minutes_share_horizon | 1.0 |
| PAdj Interceptions | -0.7123309231993838 |
| PAdj Sliding tackles | 0.2471155386032098 |
| Defensive duels per 90 | 5.719999999999999 |
| Defensive duels won, % | 1.4248038990825678 |
| Shots blocked per 90 | 0.3376490347326022 |
| Passes per 90 | 31.39 |
| Accurate passes, % | 0.2314466175796523 |
| Progressive passes per 90 | 6.799999999999999 |
| Accurate progressive passes, % | -0.6242423781142424 |
| Accurate long passes, % | -0.4622904162633107 |
| Progressive runs per 90 | 0.0 |
| Goals per 90 | 0.0 |
| xG per 90 | -0.6812994326639648 |
| xA per 90 | -1.6119717652668664 |
| Accurate crosses, % | -3.113388262457336 |
| Touches in box per 90 | -1.6946996725462482 |
| Yellow cards per 90 | -1.041929024571609 |
