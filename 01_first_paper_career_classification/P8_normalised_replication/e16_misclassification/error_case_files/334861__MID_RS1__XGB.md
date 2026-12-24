# Case 334861 - M. Ødegaard - MID_RS1 - XGB

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: A, C  (y_true == Superstar AND y_pred == Regular; y_true == Superstar AND y_pred != Superstar)
- true class: Superstar · predicted: Regular
- probabilities: Regular 0.9118 · Elite 0.0881 · Superstar 0.0001
- top SHAP drivers for the true class: mv_log_last_horizon(-0.015627); PAdj Sliding tackles(-0.012687); Progressive runs per 90(-0.006312)

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 17.538672 |
| height_cm | 178.0 |
| minutes_per_appearance_horizon | 56.3125 |
| mv_log_last_horizon | 14.220976 |
| prior_max_paid_transfer_fee_log_horizon | 14.84513 |
| tier1_minutes_share_horizon | 0.0 |
| Passes per 90 | 55.84 |
| Accurate passes, % | 0.9267019390939716 |
| Long passes per 90 | 3.1 |
| Accurate long passes, % | 0.6266510622974429 |
| Passes to penalty area per 90 | 1.1414658712439798 |
| xA per 90 | 1.695159161044666 |
| Assists per 90 | 2.1012614427675214 |
| Smart passes per 90 | 2.945581281419772 |
| Dribbles per 90 | 5.59 |
| Progressive runs per 90 | 1.6594972953428664 |
| xG per 90 | -0.1157259043586947 |
| Non-penalty goals per 90 | 0.2513267381653357 |
| Shots per 90 | 0.9905700483091784 |
| PAdj Sliding tackles | -1.3339627021371598 |
| Aerial duels per 90 | 2.8 |
| Aerial duels won, % | -0.3278324528301886 |
| Yellow cards per 90 | -1.6605841366867558 |
