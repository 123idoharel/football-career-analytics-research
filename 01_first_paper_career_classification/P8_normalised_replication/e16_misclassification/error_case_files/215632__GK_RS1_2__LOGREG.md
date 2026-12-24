# Case 215632 - M. Maignan - GK_RS1_2 - LOGREG

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: A, C  (y_true == Superstar AND y_pred == Regular; y_true == Superstar AND y_pred != Superstar)
- true class: Superstar · predicted: Regular
- probabilities: Regular 0.5164 · Elite 0.4836 · Superstar 0.0000
- top SHAP drivers for the true class: SHAP = N/A

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 20.996578 |
| height_cm | 191.0 |
| minutes_per_appearance_horizon | 92.2439 |
| weakest_season_minutes_share_horizon | 0.173392 |
| mv_log_last_horizon | 15.201805 |
| prior_paid_transfers_horizon | 1.0 |
| inj_days_out_horizon | 0.0 |
| tier1_minutes_share_horizon | 1.0 |
| Save rate, % | 0.0235681252073266 |
| Prevented goals per 90 | -0.0703624258690708 |
| Conceded goals per 90 | 0.2969198130841284 |
| xG against per 90 | 0.3560701367037477 |
| clean_sheet_rate | -0.4952991779878019 |
| Passes per 90 | 0.7303830581850067 |
| Accurate short / medium passes, % | -0.2795524108368099 |
| Long passes per 90 | 4.782334743521946 |
| Accurate long passes, % | 0.0276825960088669 |
| Exits per 90 | 0.0295453001020417 |
| Aerial duels won, % | -0.4689106770234884 |
| trend_save_rate | -1.7828515965318414 |
| trend_clean_sheet_rate | -2.344764019355688 |
| trend_avg_long_pass_length | 0.4975214559711893 |
| minutes_share_trend_horizon | 0.7590643274853801 |
| mv_recent_change_horizon | 1.6094379124340996 |
| tier_direction_horizon | 0 |
