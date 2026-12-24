# Case 35795 - D. Alaba - DEF_RS1_3 - MLP

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: C  (y_true == Superstar AND y_pred != Superstar)
- true class: Superstar · predicted: Elite
- probabilities: Regular 0.0024 · Elite 0.9966 · Superstar 0.0010
- top SHAP drivers for the true class: Defensive duels per 90(-0.098982); mv_log_last_horizon(+0.061161); minutes_share_trend_horizon(-0.057295)

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 23.017112 |
| height_cm | 180.0 |
| minutes_share_horizon | 0.738344 |
| weakest_season_minutes_share_horizon | 0.528431 |
| mv_log_last_horizon | 17.727534 |
| prior_paid_transfers_horizon | 1.0 |
| prior_max_paid_transfer_fee_log_horizon | 11.918397 |
| inj_days_out_horizon | 139.0 |
| tier1_minutes_share_horizon | 1.0 |
| PAdj Interceptions | -0.0014789831991748 |
| PAdj Sliding tackles | -1.0485554191928776 |
| Defensive duels per 90 | 4.024125110652109 |
| Defensive duels won, % | 0.6972151917228162 |
| Aerial duels per 90 | 2.311096193567424 |
| Aerial duels won, % | -0.6117433205922608 |
| Passes per 90 | 69.93976394216583 |
| Accurate passes, % | 1.7765423018996302 |
| Progressive passes per 90 | 11.940042785482444 |
| Accurate progressive passes, % | 2.4109974457801786 |
| Long passes per 90 | 3.972288285629979 |
| Accurate long passes, % | 1.1602921441634328 |
| Progressive runs per 90 | 0.8278433960719621 |
| Goals per 90 | 2.0834094689199305 |
| xG per 90 | 0.5976487859592778 |
| xA per 90 | 1.279433732486908 |
| Crosses per 90 | 3.387314842136324 |
| Accurate crosses, % | -0.1417602006726094 |
| Touches in box per 90 | 1.1560286250535834 |
| Yellow cards per 90 | -1.114436506937869 |
| trend_padj_interceptions | -1.316145194338362 |
| trend_progressive_passes | -2.535 |
| trend_xa | 0.4422917263196513 |
| trend_defensive_duels_won_pct | 0.1186919066736121 |
| minutes_share_trend_horizon | -0.3148692810457516 |
| mv_vs_prior_peak_horizon | 0.105360515657825 |
| tier_direction_horizon | 0 |
