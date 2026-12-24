# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `19106` |
| player | Juan Mata |
| position | MID |
| horizon | RS1_2 |
| algorithm | RF |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.261640977079 |
| p(Elite) | 0.319920179374 |
| p(Superstar) | 0.418438843547 |
| SHAP drivers | `mv_log_last_horizon(-0.124697); prior_max_paid_transfer_fee_log_horizon(-0.0591986); tier1_minutes_share_horizon(-0.0584649)` |

## Feature values, that dataset's final selected set (35 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 27.173169 |
| `height_cm` | 170 |
| `minutes_share_horizon` | 0.691959 |
| `mv_log_last_horizon` | 17.216708 |
| `prior_paid_transfers_horizon` | 2 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.616155 |
| `inj_days_out_horizon` | 30 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 52.557056835 |
| `Accurate passes, %` | 88.8572779274 |
| `Progressive passes per 90` | 6.93969575322 |
| `Long passes per 90` | 3.09945489119 |
| `Accurate long passes, %` | 63.8033811416 |
| `Passes to penalty area per 90` | 3.70518064652 |
| `xA per 90` | 0.152117050497 |
| `Assists per 90` | 0.135725755335 |
| `Smart passes per 90` | 1.99388971054 |
| `Dribbles per 90` | 2.56326431439 |
| `Successful dribbles, %` | 50.3723296458 |
| `Progressive runs per 90` | 0.686471582506 |
| `xG per 90` | 0.259254172829 |
| `Non-penalty goals per 90` | 0.210665539827 |
| `Shots per 90` | 1.77207690682 |
| `Defensive duels per 90` | 4.85302345236 |
| `Defensive duels won, %` | 52.5512638402 |
| `PAdj Interceptions` | 3.25493978449 |
| `PAdj Sliding tackles` | 0.217923093176 |
| `Aerial duels per 90` | 1.02431438834 |
| `Aerial duels won, %` | 20.3638029075 |
| `Yellow cards per 90` | 0.153568561166 |
| `trend_progressive_passes` | -1.43 |
| `trend_xa` | 0.09 |
| `trend_xg` | 0.11 |
| `minutes_share_trend_horizon` | -0.396198830409 |
| `mv_recent_change_horizon` | -0.032789822823 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

