# Case 433194 - David Neres - FWD_RS1 - XGB

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: B  (y_true == Regular AND y_pred == Superstar)
- true class: Regular · predicted: Superstar
- probabilities: Regular 0.2939 · Elite 0.2429 · Superstar 0.4631
- top SHAP drivers for the true class: age_at_first_observed_rs(-0.126689); Assists per 90(-0.065847); Shots per 90(-0.061216)

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 19.329227 |
| height_cm | 175.0 |
| minutes_share_horizon | 0.160185 |
| minutes_per_appearance_horizon | 64.875 |
| mv_log_last_horizon | 15.761421 |
| prior_paid_transfers_horizon | 0.0 |
| prior_max_paid_transfer_fee_log_horizon | 0.0 |
| inj_days_out_horizon | 5.0 |
| tier1_minutes_share_horizon | 0.0 |
| Non-penalty goals per 90 | 1.5151910598545228 |
| xG per 90 | 0.9249609033096852 |
| Shots per 90 | 3.99 |
| Shots on target, % | 0.7693131828113617 |
| Touches in box per 90 | 3.1006865671641792 |
| Offensive duels per 90 | 0.9373237057326806 |
| xA per 90 | 3.5226240859823714 |
| Assists per 90 | 2.090835739187051 |
| Passes to penalty area per 90 | 0.3871576652912729 |
| Crosses per 90 | 0.6436939492383679 |
| Dribbles per 90 | 9.36 |
| Progressive runs per 90 | 1.1366247717998987 |
| Aerial duels per 90 | 1.56 |
| Aerial duels won, % | 0.1588660834454912 |
| Passes per 90 | 30.87 |
| Accurate passes, % | 1.1323722627737214 |
| Defensive duels per 90 | 4.86 |
| Defensive duels won, % | -2.65683011190234 |
| PAdj Interceptions | 0.1875714001673496 |
| Fouls suffered per 90 | -0.2720179632660327 |
