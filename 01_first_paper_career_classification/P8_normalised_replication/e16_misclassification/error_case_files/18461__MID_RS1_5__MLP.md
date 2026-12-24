# Case 18461 - R. Nainggolan - MID_RS1_5 - MLP

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: B  (y_true == Regular AND y_pred == Superstar)
- true class: Regular · predicted: Superstar
- probabilities: Regular 0.0416 · Elite 0.3291 · Superstar 0.6293
- top SHAP drivers for the true class: minutes_per_appearance_horizon(-0.165699); Accurate long passes, %(-0.131690); Assists per 90(-0.122593)

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 27.156742 |
| height_cm | 176.0 |
| minutes_share_horizon | 0.775731 |
| minutes_per_appearance_horizon | 83.9557 |
| weakest_season_minutes_share_horizon | 0.604678 |
| mv_log_last_horizon | 16.523561 |
| prior_paid_transfers_horizon | 4.0 |
| prior_max_paid_transfer_fee_log_horizon | 17.453097 |
| inj_days_out_horizon | 185.0 |
| tier1_minutes_share_horizon | 1.0 |
| Passes per 90 | 44.581468526196765 |
| Accurate passes, % | 0.0148722669889464 |
| Progressive passes per 90 | 0.3772171768574452 |
| Long passes per 90 | 4.31604297022239 |
| Accurate long passes, % | 1.2433746668288388 |
| Passes to penalty area per 90 | 1.374926080794323 |
| Crosses per 90 | 1.4046591842322007 |
| xA per 90 | 0.8953035381786878 |
| Assists per 90 | 0.8225970535640557 |
| Smart passes per 90 | 1.0066901637812395 |
| Dribbles per 90 | 3.309610252544289 |
| Successful dribbles, % | 0.4443980487907077 |
| Progressive runs per 90 | 0.381265457295949 |
| Non-penalty goals per 90 | 1.2499795734612853 |
| Shots per 90 | 1.571621217530139 |
| Defensive duels per 90 | 5.250530719939691 |
| Defensive duels won, % | 0.2028366106049534 |
| PAdj Interceptions | -0.5324540747828593 |
| PAdj Sliding tackles | 1.8004082241829975 |
| Aerial duels per 90 | 1.899434602336977 |
| Aerial duels won, % | -0.2318239287096122 |
| Yellow cards per 90 | -0.082789886885716 |
| trend_progressive_passes | 0.2911974474272199 |
| trend_xa | 0.5047432035026095 |
| trend_xg | -0.3285456594352975 |
| trend_padj_interceptions | 0.2684428538110466 |
| minutes_share_trend_horizon | -0.1600877192982456 |
| mv_recent_change_horizon | -0.6241543090729955 |
| mv_vs_prior_peak_horizon | -1.098612288668111 |
