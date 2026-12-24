# Case 81305 - K. Kampl - MID_RS1_3 - MLP

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: B  (y_true == Regular AND y_pred == Superstar)
- true class: Regular · predicted: Superstar
- probabilities: Regular 0.4544 · Elite 0.0124 · Superstar 0.5332
- top SHAP drivers for the true class: age_at_first_observed_rs(+0.178645); Progressive runs per 90(-0.086704); weakest_season_minutes_share_horizon(-0.067428)

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 24.72553 |
| height_cm | 178.0 |
| minutes_share_horizon | 0.724401 |
| minutes_per_appearance_horizon | 83.125 |
| weakest_season_minutes_share_horizon | 0.60098 |
| mv_log_last_horizon | 16.705882 |
| prior_max_paid_transfer_fee_log_horizon | 16.811243 |
| tier1_minutes_share_horizon | 1.0 |
| Passes per 90 | 51.71173533834587 |
| Accurate passes, % | 0.5246130939619307 |
| Progressive passes per 90 | 0.7528460427126823 |
| Long passes per 90 | 4.033112781954888 |
| Accurate long passes, % | -0.0690805377173944 |
| Passes to penalty area per 90 | 0.7473027435395918 |
| Crosses per 90 | 0.4849109840493065 |
| xA per 90 | 0.4751419705539088 |
| Assists per 90 | 0.0515841746870644 |
| Smart passes per 90 | 1.504082819596193 |
| Dribbles per 90 | 3.0487233082706764 |
| Successful dribbles, % | -0.1610838322423009 |
| Progressive runs per 90 | 1.0979392048706038 |
| xG per 90 | -0.0262193858118511 |
| Non-penalty goals per 90 | -0.0695164045034772 |
| Shots per 90 | 0.0512485006901309 |
| Defensive duels per 90 | 6.132741353383459 |
| Defensive duels won, % | -0.4604927932942106 |
| PAdj Interceptions | 0.5345753578616829 |
| PAdj Sliding tackles | 0.1518310263305837 |
| Aerial duels per 90 | 1.6660661654135338 |
| Aerial duels won, % | -0.3266457954373751 |
| Yellow cards per 90 | -0.2964854634083215 |
| trend_progressive_passes | -0.2084114708951349 |
| trend_xa | 0.4738466100047534 |
| trend_xg | -0.3741560062475075 |
| trend_padj_interceptions | 0.1475043058204531 |
| minutes_share_trend_horizon | -0.0351307189542484 |
| mv_vs_prior_peak_horizon | 0.1823215567939549 |
| tier_direction_horizon | 0 |
