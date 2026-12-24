# Case 215632 - M. Maignan - GK_RS1_5 - LOGREG

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: C  (y_true == Superstar AND y_pred != Superstar)
- true class: Superstar · predicted: Elite
- probabilities: Regular 0.0000 · Elite 0.9223 · Superstar 0.0777
- top SHAP drivers for the true class: SHAP = N/A

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 20.996578 |
| height_cm | 191.0 |
| minutes_share_horizon | 0.849938 |
| minutes_per_appearance_horizon | 94.9586 |
| weakest_season_minutes_share_horizon | 0.173392 |
| mv_log_last_horizon | 17.034386 |
| prior_max_paid_transfer_fee_log_horizon | 13.815512 |
| inj_days_out_horizon | 0.0 |
| tier1_minutes_share_horizon | 1.0 |
| Save rate, % | 0.7436972913120371 |
| Prevented goals per 90 | 0.4074173241277317 |
| Conceded goals per 90 | -1.032592078458926 |
| clean_sheet_rate | 1.1345378408524698 |
| Passes per 90 | -0.2248635084063791 |
| Long passes per 90 | 5.425385285786913 |
| Average long pass length, m | 0.2884398930287504 |
| Accurate long passes, % | -0.9221834140487852 |
| Exits per 90 | -0.0639425470140201 |
| Aerial duels won, % | 0.3786935793505897 |
| trend_save_rate | 1.9524024507907531 |
| trend_avg_long_pass_length | 0.9971386545716668 |
| trend_exits | 0.3668539431447058 |
| minutes_share_trend_horizon | 0.2485380116959064 |
| mv_recent_change_horizon | 0.3566749439387351 |
| mv_vs_prior_peak_horizon | 0.3566749439387351 |
| tier_direction_horizon | 0 |
