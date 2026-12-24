# Case 119 - L. Messi - FWD_RS1_3 - MLP

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: A, C  (y_true == Superstar AND y_pred == Regular; y_true == Superstar AND y_pred != Superstar)
- true class: Superstar · predicted: Regular
- probabilities: Regular 0.9993 · Elite 0.0007 · Superstar 0.0000
- top SHAP drivers for the true class: Shots per 90(+0.113125); Successful dribbles, %(-0.069077); prior_max_paid_transfer_fee_log_horizon(-0.049220)

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 28.019165 |
| minutes_share_horizon | 0.868421 |
| minutes_per_appearance_horizon | 86.5049 |
| weakest_season_minutes_share_horizon | 0.826901 |
| mv_log_last_horizon | 19.008467 |
| prior_paid_transfers_horizon | 0.0 |
| prior_max_paid_transfer_fee_log_horizon | 0.0 |
| tier1_minutes_share_horizon | 1.0 |
| Non-penalty goals per 90 | 2.991704331217834 |
| xG per 90 | 2.2846928271178983 |
| Shots per 90 | 5.283218855218855 |
| Shots on target, % | 0.7164471625644578 |
| Touches in box per 90 | 2.170184939014392 |
| Offensive duels per 90 | 1.7651624320123451 |
| xA per 90 | 2.586220404157137 |
| Assists per 90 | 2.119425595387328 |
| Passes to penalty area per 90 | 2.6842143071611506 |
| Crosses per 90 | -0.5311012379938772 |
| Dribbles per 90 | 11.990291806958474 |
| Successful dribbles, % | 0.5938937759239599 |
| Progressive runs per 90 | 2.1241416485190525 |
| Aerial duels per 90 | 0.7380022446689114 |
| Aerial duels won, % | -0.2691554407024445 |
| Passes per 90 | 51.78930415263749 |
| Accurate passes, % | 1.086685596758744 |
| Defensive duels per 90 | 1.9297306397306395 |
| Defensive duels won, % | 0.2276499261720616 |
| PAdj Interceptions | -1.4480554675989274 |
| Fouls suffered per 90 | 0.9222847024972533 |
| trend_xg | -0.1703782898565062 |
| trend_touches_in_box | 0.5451568323207505 |
| trend_xa | 0.0299129272104377 |
| trend_dribbles | 1.129999999999999 |
| mv_recent_change_horizon | 0.4054651081081672 |
| tier_direction_horizon | 0 |
