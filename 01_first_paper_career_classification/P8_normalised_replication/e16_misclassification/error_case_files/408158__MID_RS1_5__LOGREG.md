# Case 408158 - D. Rice - MID_RS1_5 - LOGREG

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: C  (y_true == Superstar AND y_pred != Superstar)
- true class: Superstar · predicted: Elite
- probabilities: Regular 0.0717 · Elite 0.5928 · Superstar 0.3356
- top SHAP drivers for the true class: SHAP = N/A

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 18.461328 |
| height_cm | 185.0 |
| minutes_share_horizon | 0.877895 |
| minutes_per_appearance_horizon | 90.4337 |
| weakest_season_minutes_share_horizon | 0.460234 |
| mv_log_last_horizon | 18.197537 |
| prior_paid_transfers_horizon | 0.0 |
| prior_max_paid_transfer_fee_log_horizon | 0.0 |
| inj_days_out_horizon | 57.0 |
| tier1_minutes_share_horizon | 1.0 |
| Passes per 90 | 43.41212763122835 |
| Accurate passes, % | 1.3067175950674093 |
| Progressive passes per 90 | 0.2296122954667755 |
| Long passes per 90 | 3.593519850786038 |
| Accurate long passes, % | 0.5567746323552654 |
| Passes to penalty area per 90 | -0.9031641874185766 |
| Crosses per 90 | -0.3960726717839265 |
| xA per 90 | -0.6920047481360927 |
| Assists per 90 | -0.2222316502177168 |
| Smart passes per 90 | -1.2104508336916129 |
| Dribbles per 90 | 1.3683892885691449 |
| Successful dribbles, % | 0.6029974028853066 |
| Progressive runs per 90 | 0.3635460159326609 |
| Non-penalty goals per 90 | -0.3404960450165574 |
| Shots per 90 | -0.6644458104496391 |
| Defensive duels per 90 | 6.560420330402343 |
| Defensive duels won, % | 1.2886317384592014 |
| PAdj Interceptions | 0.6097583805903288 |
| PAdj Sliding tackles | 0.4049305690324414 |
| Aerial duels per 90 | 2.657606581401545 |
| Aerial duels won, % | 0.892863427144775 |
| Yellow cards per 90 | -0.5164140956639383 |
| trend_progressive_passes | 0.8454922129045868 |
| trend_xa | 0.2092092972721241 |
| trend_xg | -0.0869974828412004 |
| trend_padj_interceptions | 0.2522486154077981 |
| minutes_share_trend_horizon | 0.1726608187134503 |
| mv_recent_change_horizon | 0.1335313926245227 |
| mv_vs_prior_peak_horizon | 0.1335313926245227 |
