# Case 102697 - Neymar - FWD_RS1 - MLP

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: A, C  (y_true == Superstar AND y_pred == Regular; y_true == Superstar AND y_pred != Superstar)
- true class: Superstar · predicted: Regular
- probabilities: Regular 0.6637 · Elite 0.0658 · Superstar 0.2705
- top SHAP drivers for the true class: Dribbles per 90(-0.279788); xA per 90(+0.217731); Touches in box per 90(+0.172243)

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 23.400411 |
| height_cm | 175.0 |
| minutes_share_horizon | 0.923684 |
| minutes_per_appearance_horizon | 92.9118 |
| mv_log_last_horizon | 18.420681 |
| prior_paid_transfers_horizon | 1.0 |
| prior_max_paid_transfer_fee_log_horizon | 18.292847 |
| inj_days_out_horizon | 38.0 |
| tier1_minutes_share_horizon | 1.0 |
| Non-penalty goals per 90 | 1.6641925227282763 |
| xG per 90 | 2.0588174380808035 |
| Shots per 90 | 3.5600000000000005 |
| Shots on target, % | 0.606260839642119 |
| Touches in box per 90 | 3.899792486583185 |
| Offensive duels per 90 | 2.1326332751476462 |
| xA per 90 | 3.2174868890866883 |
| Assists per 90 | 2.323405230743297 |
| Passes to penalty area per 90 | 1.6159185912629868 |
| Crosses per 90 | 0.4618133057585094 |
| Dribbles per 90 | 14.73 |
| Progressive runs per 90 | 2.4972628115702573 |
| Aerial duels per 90 | 1.82 |
| Aerial duels won, % | 0.7308809280109184 |
| Passes per 90 | 48.83 |
| Accurate passes, % | 1.2750294770206014 |
| Defensive duels per 90 | 4.19 |
| Defensive duels won, % | -1.2885856009070304 |
| PAdj Interceptions | -0.1455198764825545 |
| Fouls suffered per 90 | 2.20853828724987 |
