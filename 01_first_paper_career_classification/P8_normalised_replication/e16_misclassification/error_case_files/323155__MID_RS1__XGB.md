# Case 323155 - N. Keïta - MID_RS1 - XGB

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: B  (y_true == Regular AND y_pred == Superstar)
- true class: Regular · predicted: Superstar
- probabilities: Regular 0.1472 · Elite 0.0281 · Superstar 0.8246
- top SHAP drivers for the true class: mv_log_last_horizon(-0.323202); tier1_minutes_share_horizon(-0.105188); Progressive runs per 90(+0.103642)

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 21.38809 |
| height_cm | 172.0 |
| minutes_per_appearance_horizon | 81.1935 |
| mv_log_last_horizon | 17.111347 |
| prior_max_paid_transfer_fee_log_horizon | 17.20834 |
| tier1_minutes_share_horizon | 1.0 |
| Passes per 90 | 49.2 |
| Accurate passes, % | 0.2193213622342444 |
| Long passes per 90 | 2.43 |
| Accurate long passes, % | -0.3274130356499825 |
| Passes to penalty area per 90 | 0.6751431085051995 |
| xA per 90 | 0.9751166400435322 |
| Assists per 90 | 1.3626228782539274 |
| Smart passes per 90 | 1.840333677466316 |
| Dribbles per 90 | 6.04 |
| Progressive runs per 90 | 1.590712190623577 |
| xG per 90 | 0.7575347444791122 |
| Non-penalty goals per 90 | 1.6995069875774351 |
| Shots per 90 | 0.2867439613526569 |
| PAdj Sliding tackles | 0.0511681185545124 |
| Aerial duels per 90 | 2.93 |
| Aerial duels won, % | -1.3445881761006289 |
| Yellow cards per 90 | 0.7702683452487165 |
