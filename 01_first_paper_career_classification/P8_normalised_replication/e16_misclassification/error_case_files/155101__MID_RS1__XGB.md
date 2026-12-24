# Case 155101 - D. Praet - MID_RS1 - XGB

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: B  (y_true == Regular AND y_pred == Superstar)
- true class: Regular · predicted: Superstar
- probabilities: Regular 0.0755 · Elite 0.1092 · Superstar 0.8152
- top SHAP drivers for the true class: mv_log_last_horizon(-0.154983); Assists per 90(-0.106834); age_at_first_observed_rs(-0.104823)

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 22.132786 |
| height_cm | 181.0 |
| minutes_per_appearance_horizon | 59.75 |
| mv_log_last_horizon | 15.955577 |
| prior_max_paid_transfer_fee_log_horizon | 15.894952 |
| tier1_minutes_share_horizon | 1.0 |
| Passes per 90 | 36.620000000000005 |
| Accurate passes, % | -0.2833770074865531 |
| Long passes per 90 | 2.78 |
| Accurate long passes, % | 0.2710630176449406 |
| Passes to penalty area per 90 | 0.7885405561378109 |
| xA per 90 | 0.4830574313013558 |
| Assists per 90 | -0.0975883016369343 |
| Smart passes per 90 | 0.0300732838884138 |
| Dribbles per 90 | 4.14 |
| Progressive runs per 90 | 1.060360660262368 |
| xG per 90 | 0.1094562817835719 |
| Non-penalty goals per 90 | -0.171496998038296 |
| Shots per 90 | 0.4170821256038645 |
| PAdj Sliding tackles | 0.8244342896454168 |
| Aerial duels per 90 | 2.97 |
| Aerial duels won, % | -0.2735330817610064 |
| Yellow cards per 90 | 0.0 |
