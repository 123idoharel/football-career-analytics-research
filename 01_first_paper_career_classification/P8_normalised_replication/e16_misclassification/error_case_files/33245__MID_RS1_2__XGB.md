# Case 33245 - M. Schneiderlin - MID_RS1_2 - XGB

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: B  (y_true == Regular AND y_pred == Superstar)
- true class: Regular · predicted: Superstar
- probabilities: Regular 0.3871 · Elite 0.2098 · Superstar 0.4030
- top SHAP drivers for the true class: mv_log_last_horizon(-0.242668); age_at_first_observed_rs(+0.069370); tier1_minutes_share_horizon(-0.044351)

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 25.64271 |
| height_cm | 186.0 |
| minutes_share_horizon | 0.512135 |
| mv_log_last_horizon | 16.906553 |
| prior_paid_transfers_horizon | 2.0 |
| prior_max_paid_transfer_fee_log_horizon | 17.370859 |
| inj_days_out_horizon | 9.0 |
| tier1_minutes_share_horizon | 1.0 |
| Passes per 90 | 57.600862118184416 |
| Accurate passes, % | 2.0338217851689224 |
| Progressive passes per 90 | 0.9135202268699618 |
| Long passes per 90 | 4.163845275478161 |
| Accurate long passes, % | 1.314506133327779 |
| Passes to penalty area per 90 | -1.1565045485839591 |
| xA per 90 | -1.0267123278357952 |
| Assists per 90 | -0.6647596193723132 |
| Smart passes per 90 | -0.8697354645416443 |
| Dribbles per 90 | 0.9222866114758778 |
| Successful dribbles, % | 0.5732141970133551 |
| Progressive runs per 90 | -0.546733451396271 |
| xG per 90 | -0.7270026095168587 |
| Non-penalty goals per 90 | -0.2022898567895857 |
| Shots per 90 | -0.9219204846318344 |
| Defensive duels per 90 | 8.835700827861832 |
| Defensive duels won, % | 0.9531773211898444 |
| PAdj Interceptions | 1.4966980280051378 |
| PAdj Sliding tackles | 1.7287428736042518 |
| Aerial duels per 90 | 3.8059805880673703 |
| Aerial duels won, % | 0.2822838955996792 |
| Yellow cards per 90 | -0.5267584037558185 |
| trend_progressive_passes | 0.0686544128340206 |
| trend_xa | 0.2086189775776021 |
| trend_xg | 0.3156135330096407 |
| minutes_share_trend_horizon | -0.35 |
| mv_recent_change_horizon | -0.310154928303838 |
