# Case 165184 - Sergio Rico - GK_RS1_5 - LOGREG

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: B  (y_true == Regular AND y_pred == Superstar)
- true class: Regular · predicted: Superstar
- probabilities: Regular 0.1925 · Elite 0.1693 · Superstar 0.6382
- top SHAP drivers for the true class: SHAP = N/A

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 21.828884 |
| height_cm | 195.0 |
| minutes_share_horizon | 0.725205 |
| minutes_per_appearance_horizon | 93.947 |
| weakest_season_minutes_share_horizon | 0.250877 |
| mv_log_last_horizon | 15.761421 |
| prior_max_paid_transfer_fee_log_horizon | 0.0 |
| inj_days_out_horizon | 0.0 |
| tier1_minutes_share_horizon | 1.0 |
| Save rate, % | -0.0584985116372848 |
| Prevented goals per 90 | 0.1850175280969042 |
| Conceded goals per 90 | 0.2905571584559269 |
| clean_sheet_rate | 0.4313138187687253 |
| Passes per 90 | -0.018221468705832 |
| Long passes per 90 | 7.945391500685428 |
| Average long pass length, m | -0.7626572298362889 |
| Accurate long passes, % | 0.2191238215894113 |
| Exits per 90 | 0.0844105654551476 |
| Aerial duels won, % | 0.8524443062471795 |
| trend_save_rate | 1.7951896041739754 |
| trend_avg_long_pass_length | -3.595539754475425 |
| trend_exits | -1.7272599460179492 |
| minutes_share_trend_horizon | -0.5929093567251462 |
| mv_recent_change_horizon | -0.5389965007326882 |
| mv_vs_prior_peak_horizon | -1.049822124498677 |
| tier_direction_horizon | 0 |
