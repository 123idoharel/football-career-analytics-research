# Case 427647 - C. Baumgartner - MID_RS1 - XGB

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: B  (y_true == Regular AND y_pred == Superstar)
- true class: Regular · predicted: Superstar
- probabilities: Regular 0.1808 · Elite 0.3390 · Superstar 0.4802
- top SHAP drivers for the true class: age_at_first_observed_rs(-0.287720); Aerial duels per 90(-0.158414); Non-penalty goals per 90(-0.125416)

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 19.915127 |
| height_cm | 180.0 |
| minutes_per_appearance_horizon | 60.7308 |
| mv_log_last_horizon | 16.300417 |
| prior_max_paid_transfer_fee_log_horizon | 0.0 |
| tier1_minutes_share_horizon | 1.0 |
| Passes per 90 | 24.4 |
| Accurate passes, % | -0.8934271782194395 |
| Long passes per 90 | 0.97 |
| Accurate long passes, % | -3.165455677655678 |
| Passes to penalty area per 90 | -0.515488235916429 |
| xA per 90 | 0.0 |
| Assists per 90 | 0.5087392238519742 |
| Smart passes per 90 | 0.344388824219501 |
| Dribbles per 90 | 3.76 |
| Progressive runs per 90 | 0.5856508157902712 |
| xG per 90 | 3.0590748005989865 |
| Non-penalty goals per 90 | 2.8642392354920685 |
| Shots per 90 | 2.4540319148936165 |
| PAdj Sliding tackles | 0.822887454812235 |
| Aerial duels per 90 | 6.33 |
| Aerial duels won, % | -0.3816341968911911 |
| Yellow cards per 90 | -0.3042817575727817 |
