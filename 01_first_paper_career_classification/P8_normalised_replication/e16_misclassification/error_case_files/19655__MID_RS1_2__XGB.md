# Case 19655 - Fernandinho - MID_RS1_2 - XGB

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: B  (y_true == Regular AND y_pred == Superstar)
- true class: Regular · predicted: Superstar
- probabilities: Regular 0.3189 · Elite 0.2073 · Superstar 0.4737
- top SHAP drivers for the true class: mv_log_last_horizon(-0.234335); age_at_first_observed_rs(+0.063024); tier1_minutes_share_horizon(-0.053816)

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 30.157426 |
| height_cm | 179.0 |
| minutes_share_horizon | 0.859064 |
| mv_log_last_horizon | 16.705882 |
| prior_paid_transfers_horizon | 2.0 |
| prior_max_paid_transfer_fee_log_horizon | 17.50439 |
| inj_days_out_horizon | 18.0 |
| tier1_minutes_share_horizon | 1.0 |
| Passes per 90 | 59.34798672566372 |
| Accurate passes, % | 1.3981073171822118 |
| Progressive passes per 90 | 1.68061176461452 |
| Long passes per 90 | 4.042898230088496 |
| Accurate long passes, % | 0.4115914819525986 |
| Passes to penalty area per 90 | 0.263448642687927 |
| xA per 90 | -0.2277660367246081 |
| Assists per 90 | -0.3435750627504484 |
| Smart passes per 90 | 0.5589142023890565 |
| Dribbles per 90 | 1.7630343771272976 |
| Successful dribbles, % | 0.163911925990987 |
| Progressive runs per 90 | 0.37311532380983 |
| xG per 90 | -0.4399434254266289 |
| Non-penalty goals per 90 | -0.127316903538404 |
| Shots per 90 | -0.2960403735339095 |
| Defensive duels per 90 | 8.809389040163376 |
| Defensive duels won, % | 0.7186529272709292 |
| PAdj Interceptions | 1.4155972031342017 |
| PAdj Sliding tackles | 0.2146421483341412 |
| Aerial duels per 90 | 3.626894145677331 |
| Aerial duels won, % | 0.691633441762969 |
| Yellow cards per 90 | -0.1184158312343699 |
| trend_progressive_passes | 0.5481188752479098 |
| trend_xa | 0.4588115295830639 |
| trend_xg | 0.1382365902445985 |
| minutes_share_trend_horizon | 0.012280701754386 |
| mv_recent_change_horizon | -0.4418327522790406 |
