# Case 164611 - Paco Alcácer - FWD_RS1 - MLP

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: B  (y_true == Regular AND y_pred == Superstar)
- true class: Regular · predicted: Superstar
- probabilities: Regular 0.2509 · Elite 0.0085 · Superstar 0.7406
- top SHAP drivers for the true class: mv_log_last_horizon(-0.175939); Fouls suffered per 90(-0.111421); prior_max_paid_transfer_fee_log_horizon(+0.095032)

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 21.83436 |
| height_cm | 175.0 |
| minutes_share_horizon | 0.741813 |
| minutes_per_appearance_horizon | 74.6176 |
| mv_log_last_horizon | 17.034386 |
| prior_paid_transfers_horizon | 0.0 |
| prior_max_paid_transfer_fee_log_horizon | 0.0 |
| inj_days_out_horizon | 22.0 |
| tier1_minutes_share_horizon | 1.0 |
| Non-penalty goals per 90 | 0.9570156251232736 |
| xG per 90 | 1.2684432889556003 |
| Shots per 90 | 2.09 |
| Shots on target, % | 0.7046737783895384 |
| Touches in box per 90 | 0.328200357781753 |
| Offensive duels per 90 | -2.0902160263764564 |
| xA per 90 | 0.5490598969400292 |
| Assists per 90 | 1.0088546938760783 |
| Passes to penalty area per 90 | -0.5100326843250687 |
| Crosses per 90 | -1.0735287799251447 |
| Dribbles per 90 | 1.24 |
| Progressive runs per 90 | -1.2070477445598558 |
| Aerial duels per 90 | 3.37 |
| Aerial duels won, % | -1.2647737973387927 |
| Passes per 90 | 15.22 |
| Accurate passes, % | 0.2505591125198103 |
| Defensive duels per 90 | 2.41 |
| Defensive duels won, % | 0.1827726757369615 |
| PAdj Interceptions | -0.506100328491555 |
| Fouls suffered per 90 | -1.6515611638471408 |
