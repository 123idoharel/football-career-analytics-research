# Case 35795 - D. Alaba - DEF_RS1_5 - XGB

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: C  (y_true == Superstar AND y_pred != Superstar)
- true class: Superstar · predicted: Elite
- probabilities: Regular 0.0215 · Elite 0.8494 · Superstar 0.1291
- top SHAP drivers for the true class: mv_log_last_horizon(+0.098103); prior_max_paid_transfer_fee_log_horizon(-0.085250); Passes per 90(+0.048050)

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 23.017112 |
| height_cm | 180.0 |
| minutes_share_horizon | 0.788235 |
| minutes_per_appearance_horizon | 83.75 |
| weakest_season_minutes_share_horizon | 0.528431 |
| mv_log_last_horizon | 17.989898 |
| prior_paid_transfers_horizon | 1.0 |
| prior_max_paid_transfer_fee_log_horizon | 11.918397 |
| inj_days_out_horizon | 216.0 |
| tier1_minutes_share_horizon | 1.0 |
| PAdj Interceptions | -0.1549527737205017 |
| PAdj Sliding tackles | -0.6925801023745197 |
| Defensive duels per 90 | 4.0151102819237146 |
| Defensive duels won, % | 0.3773187656363644 |
| Shots blocked per 90 | -0.574968740935787 |
| Aerial duels per 90 | 2.060946102819237 |
| Aerial duels won, % | -0.5931852360064668 |
| Passes per 90 | 70.69574212271972 |
| Accurate passes, % | 1.453559401670924 |
| Progressive passes per 90 | 12.575132669983416 |
| Accurate progressive passes, % | 2.4043460895479423 |
| Accurate long passes, % | 0.8442931530699256 |
| Progressive runs per 90 | 1.104712814677367 |
| Goals per 90 | 1.704831335930039 |
| xG per 90 | 0.4107715899609589 |
| xA per 90 | 1.1471433054623588 |
| Accurate crosses, % | -0.0460669175370413 |
| Touches in box per 90 | 0.912996239035659 |
| Yellow cards per 90 | -1.1336479907608084 |
| trend_padj_interceptions | -0.0656731428522764 |
| trend_aerial_won_pct | -0.6075393518129681 |
| trend_progressive_passes | 2.4200000000000017 |
| trend_xa | -0.9586176540086012 |
| trend_defensive_duels_won_pct | -0.1867786723893292 |
| minutes_share_trend_horizon | 0.0878267973856208 |
| mv_recent_change_horizon | 0.1670540846631638 |
| mv_vs_prior_peak_horizon | 0.1670540846631638 |
| tier_direction_horizon | 0 |
