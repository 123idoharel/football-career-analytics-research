# Case 334861 - M. Ødegaard - FWD_RS1_5 - LOGREG

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: A, C  (y_true == Superstar AND y_pred == Regular; y_true == Superstar AND y_pred != Superstar)
- true class: Superstar · predicted: Regular
- probabilities: Regular 0.9250 · Elite 0.0750 · Superstar 0.0000
- top SHAP drivers for the true class: SHAP = N/A

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 17.538672 |
| minutes_share_horizon | 0.586453 |
| minutes_per_appearance_horizon | 82.25 |
| weakest_season_minutes_share_horizon | 0.273392 |
| mv_log_last_horizon | 17.50439 |
| prior_paid_transfers_horizon | 1.0 |
| prior_max_paid_transfer_fee_log_horizon | 14.84513 |
| tier1_minutes_share_horizon | 0.368794 |
| Non-penalty goals per 90 | -0.3784965604039039 |
| xG per 90 | -0.8661622366684189 |
| Shots per 90 | 1.9804792299898684 |
| Shots on target, % | -0.223312499260384 |
| Touches in box per 90 | -1.1026465733908726 |
| Offensive duels per 90 | 0.2333798833150458 |
| xA per 90 | 1.7724529197728325 |
| Assists per 90 | 0.8992507694218065 |
| Passes to penalty area per 90 | 1.4634687045439605 |
| Crosses per 90 | -0.4151419651699327 |
| Dribbles per 90 | 5.617517730496454 |
| Successful dribbles, % | -0.1829849024760597 |
| Progressive runs per 90 | 0.7337345095422658 |
| Aerial duels per 90 | 1.5965116514690982 |
| Passes per 90 | 43.98590172239109 |
| Accurate passes, % | 1.5976259160955557 |
| Defensive duels per 90 | 5.9827365754812565 |
| Defensive duels won, % | 0.6244954440276782 |
| PAdj Interceptions | 0.4674768897933531 |
| Fouls suffered per 90 | -0.1379255297372495 |
| trend_xg | -0.1765143941526039 |
| trend_touches_in_box | 0.2136984232328032 |
| trend_xa | -0.4827589172269901 |
| trend_dribbles | -4.3075 |
| minutes_share_trend_horizon | -0.3876976757459214 |
| mv_recent_change_horizon | -0.1177830356563838 |
| mv_vs_prior_peak_horizon | -0.1177830356563838 |
| tier_direction_horizon | 1 |
