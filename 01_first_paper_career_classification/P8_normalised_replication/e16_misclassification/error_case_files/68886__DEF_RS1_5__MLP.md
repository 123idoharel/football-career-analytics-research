# Case 68886 - D. Blind - DEF_RS1_5 - MLP

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: B  (y_true == Regular AND y_pred == Superstar)
- true class: Regular · predicted: Superstar
- probabilities: Regular 0.0004 · Elite 0.1603 · Superstar 0.8393
- top SHAP drivers for the true class: Progressive passes per 90(-0.717872); minutes_share_horizon(-0.100866); Accurate passes, %(-0.096062)

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 25.311431 |
| height_cm | 180.0 |
| minutes_share_horizon | 0.776578 |
| minutes_per_appearance_horizon | 91.1185 |
| weakest_season_minutes_share_horizon | 0.573392 |
| mv_log_last_horizon | 16.523561 |
| prior_paid_transfers_horizon | 2.0 |
| prior_max_paid_transfer_fee_log_horizon | 16.677711 |
| inj_days_out_horizon | 155.0 |
| tier1_minutes_share_horizon | 0.427689 |
| PAdj Interceptions | 0.908624070480616 |
| PAdj Sliding tackles | -0.5028269083390451 |
| Defensive duels per 90 | 8.187309974798797 |
| Defensive duels won, % | 1.0437067856018984 |
| Shots blocked per 90 | 0.1213109984552425 |
| Aerial duels per 90 | 3.3444646776684817 |
| Aerial duels won, % | -0.6455637415452022 |
| Passes per 90 | 67.57326883993171 |
| Accurate passes, % | 1.0663091805227445 |
| Progressive passes per 90 | 18.671949435005285 |
| Accurate progressive passes, % | 2.489325217867803 |
| Accurate long passes, % | 0.7807838296216089 |
| Progressive runs per 90 | 0.5875524035772022 |
| Goals per 90 | 1.169797737940868 |
| xG per 90 | 0.1285509259015758 |
| xA per 90 | 0.9536300296031216 |
| Accurate crosses, % | -0.0828544578765956 |
| Touches in box per 90 | -0.1941935782640166 |
| Yellow cards per 90 | -0.9797850378121308 |
| trend_padj_interceptions | 0.3208605310499285 |
| trend_aerial_won_pct | 0.4945724410984883 |
| trend_progressive_passes | 2.4450000000000003 |
| trend_xa | -0.1477198425064753 |
| trend_defensive_duels_won_pct | -0.5088475963090112 |
| minutes_share_trend_horizon | -0.1701604438446542 |
| mv_recent_change_horizon | -0.2876820724517799 |
| mv_vs_prior_peak_horizon | -0.4700036292457348 |
| tier_direction_horizon | -1 |
