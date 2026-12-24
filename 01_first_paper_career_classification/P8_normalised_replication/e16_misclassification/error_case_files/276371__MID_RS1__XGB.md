# Case 276371 - Bruno Fernandes - MID_RS1 - XGB

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: C  (y_true == Superstar AND y_pred != Superstar)
- true class: Superstar · predicted: Elite
- probabilities: Regular 0.4455 · Elite 0.5167 · Superstar 0.0378
- top SHAP drivers for the true class: Long passes per 90(-0.024560); age_at_first_observed_rs(+0.019536); Dribbles per 90(-0.019454)

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 20.810404 |
| height_cm | 179.0 |
| minutes_per_appearance_horizon | 71.1613 |
| mv_log_last_horizon | 15.687313 |
| prior_max_paid_transfer_fee_log_horizon | 14.731802 |
| tier1_minutes_share_horizon | 1.0 |
| Passes per 90 | 40.47 |
| Accurate passes, % | -0.8066887786949303 |
| Long passes per 90 | 5.83 |
| Accurate long passes, % | -0.1682634963944644 |
| Passes to penalty area per 90 | 1.2732973285006828 |
| xA per 90 | 0.8090605841607412 |
| Assists per 90 | 0.831477637820294 |
| Smart passes per 90 | 1.193040295263302 |
| Dribbles per 90 | 3.83 |
| Progressive runs per 90 | 0.6170497631982155 |
| xG per 90 | 0.5080672192327004 |
| Non-penalty goals per 90 | 0.0 |
| Shots per 90 | 1.171418013856813 |
| PAdj Sliding tackles | -0.6468483251983111 |
| Aerial duels per 90 | 2.28 |
| Aerial duels won, % | -0.8065341426403642 |
| Yellow cards per 90 | 0.8781701359965921 |
