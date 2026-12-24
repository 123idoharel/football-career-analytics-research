# Case 78657 - Alex Sandro - DEF_RS1_3 - XGB

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: B  (y_true == Regular AND y_pred == Superstar)
- true class: Regular · predicted: Superstar
- probabilities: Regular 0.0473 · Elite 0.1233 · Superstar 0.8294
- top SHAP drivers for the true class: mv_log_last_horizon(-0.362228); inj_days_out_horizon(-0.056000); Touches in box per 90(-0.045132)

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 24.427105 |
| height_cm | 180.0 |
| minutes_share_horizon | 0.614425 |
| weakest_season_minutes_share_horizon | 0.466959 |
| mv_log_last_horizon | 17.622173 |
| prior_paid_transfers_horizon | 3.0 |
| prior_max_paid_transfer_fee_log_horizon | 17.147715 |
| inj_days_out_horizon | 42.0 |
| tier1_minutes_share_horizon | 1.0 |
| PAdj Interceptions | -0.4770090491535541 |
| PAdj Sliding tackles | 0.7502779852446847 |
| Defensive duels per 90 | 7.936808375634517 |
| Defensive duels won, % | -0.4676170563066439 |
| Aerial duels per 90 | 3.469137055837564 |
| Aerial duels won, % | 0.4488155016751682 |
| Passes per 90 | 51.93815196700508 |
| Accurate passes, % | 0.5033638360556199 |
| Progressive passes per 90 | 9.835913705583756 |
| Accurate progressive passes, % | 1.5112271254423373 |
| Long passes per 90 | 4.466700507614213 |
| Accurate long passes, % | 1.770002310416191 |
| Progressive runs per 90 | 2.0663548406423176 |
| Goals per 90 | 2.779491782947096 |
| xG per 90 | 0.4540727621857944 |
| xA per 90 | 1.6855909505755853 |
| Crosses per 90 | 4.470256979695432 |
| Accurate crosses, % | 0.8156739770887403 |
| Touches in box per 90 | 2.0234590039976013 |
| Yellow cards per 90 | 0.7712431108811616 |
| trend_padj_interceptions | -1.4445836368346114 |
| trend_progressive_passes | 0.0799999999999983 |
| trend_xa | -1.0830437865286768 |
| trend_defensive_duels_won_pct | -0.9023032923155264 |
| minutes_share_trend_horizon | 0.0634502923976607 |
| mv_vs_prior_peak_horizon | 0.2513144282809065 |
| tier_direction_horizon | 0 |
