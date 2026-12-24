# Case 35795 - D. Alaba - DEF_RS1_2 - MLP

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: C  (y_true == Superstar AND y_pred != Superstar)
- true class: Superstar · predicted: Elite
- probabilities: Regular 0.0002 · Elite 0.9998 · Superstar 0.0000
- top SHAP drivers for the true class: Defensive duels per 90(-0.038067); Accurate progressive passes, %(+0.033628); PAdj Sliding tackles(+0.030182)

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 23.017112 |
| height_cm | 180.0 |
| minutes_share_horizon | 0.843301 |
| mv_log_last_horizon | 17.453097 |
| prior_paid_transfers_horizon | 1.0 |
| prior_max_paid_transfer_fee_log_horizon | 11.918397 |
| inj_days_out_horizon | 65.0 |
| tier1_minutes_share_horizon | 1.0 |
| PAdj Interceptions | 0.3118587599717248 |
| PAdj Sliding tackles | -1.007834968363894 |
| Defensive duels per 90 | 3.994086417360976 |
| Defensive duels won, % | 0.6660581314244867 |
| Aerial duels won, % | -0.5984766435694219 |
| Passes per 90 | 71.60650649099011 |
| Accurate passes, % | 2.0340355311005136 |
| Progressive passes per 90 | 12.541614028289093 |
| Accurate progressive passes, % | 2.445801587212745 |
| Long passes per 90 | 4.239319899244332 |
| Accurate long passes, % | 1.1252100792168338 |
| Progressive runs per 90 | 0.6804786410244442 |
| Goals per 90 | 1.9791836795897968 |
| xG per 90 | 0.6379324670984239 |
| Crosses per 90 | 2.756717690370083 |
| Accurate crosses, % | -0.2004237523343581 |
| Touches in box per 90 | 0.8730605996377071 |
| Yellow cards per 90 | -1.137153925846267 |
| trend_padj_interceptions | -0.6856042561546775 |
| trend_aerial_won_pct | -0.6592853855774918 |
| trend_progressive_passes | -3.370000000000001 |
| trend_defensive_duels_won_pct | 0.8510159751367898 |
| mv_recent_change_horizon | -0.1690763300439357 |
| tier_direction_horizon | 0 |
