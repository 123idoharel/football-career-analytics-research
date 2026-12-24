# Case 97835 - D. Sidibé - DEF_RS1_3 - XGB

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: B  (y_true == Regular AND y_pred == Superstar)
- true class: Regular · predicted: Superstar
- probabilities: Regular 0.1898 · Elite 0.3872 · Superstar 0.4230
- top SHAP drivers for the true class: mv_log_last_horizon(-0.268253); Touches in box per 90(-0.053275); Progressive runs per 90(+0.050523)

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 22.921287 |
| height_cm | 183.0 |
| minutes_share_horizon | 0.794055 |
| weakest_season_minutes_share_horizon | 0.658187 |
| mv_log_last_horizon | 16.951005 |
| prior_paid_transfers_horizon | 2.0 |
| prior_max_paid_transfer_fee_log_horizon | 16.523561 |
| inj_days_out_horizon | 101.0 |
| tier1_minutes_share_horizon | 1.0 |
| PAdj Interceptions | -0.3709720097499159 |
| PAdj Sliding tackles | 0.4567353918870882 |
| Defensive duels per 90 | 8.87303547318031 |
| Defensive duels won, % | -0.0055083702272242 |
| Aerial duels per 90 | 3.160526574199092 |
| Aerial duels won, % | 0.1259315302644888 |
| Passes per 90 | 46.94881306002209 |
| Accurate passes, % | 0.1330044117193649 |
| Progressive passes per 90 | 11.696279612127164 |
| Accurate progressive passes, % | 1.7427780559279642 |
| Long passes per 90 | 3.5661151344053024 |
| Accurate long passes, % | 0.0162575570626345 |
| Progressive runs per 90 | 1.2409079240332406 |
| Goals per 90 | 1.8984730260444032 |
| xG per 90 | 0.7956551630896685 |
| xA per 90 | 1.3310725610600849 |
| Crosses per 90 | 3.167712041242175 |
| Accurate crosses, % | 0.1011352386953098 |
| Touches in box per 90 | 1.8159049086903116 |
| Yellow cards per 90 | -0.196692375560802 |
| trend_padj_interceptions | -0.3240837618738686 |
| trend_progressive_passes | 2.3100000000000005 |
| trend_xa | 0.0 |
| trend_defensive_duels_won_pct | 0.0784069144258968 |
| minutes_share_trend_horizon | -0.2038011695906432 |
| mv_vs_prior_peak_horizon | 0.2451224580329842 |
| tier_direction_horizon | 0 |
