# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `33245` |
| player | M. Schneiderlin |
| position | MID |
| horizon | RS1_2 |
| algorithm | RF |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.330521715703 |
| p(Elite) | 0.208989451391 |
| p(Superstar) | 0.460488832906 |
| SHAP drivers | `mv_log_last_horizon(-0.107432); prior_max_paid_transfer_fee_log_horizon(-0.0587284); tier1_minutes_share_horizon(-0.0513075)` |

## Feature values, that dataset's final selected set (35 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 25.64271 |
| `height_cm` | 186 |
| `minutes_share_horizon` | 0.512135 |
| `mv_log_last_horizon` | 16.906553 |
| `prior_paid_transfers_horizon` | 2 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.370859 |
| `inj_days_out_horizon` | 9 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 57.6008621182 |
| `Accurate passes, %` | 91.4342890491 |
| `Progressive passes per 90` | 9.45341707108 |
| `Long passes per 90` | 4.16384527548 |
| `Accurate long passes, %` | 67.2847220099 |
| `Passes to penalty area per 90` | 0.847587781901 |
| `xA per 90` | 0.02 |
| `Assists per 90` | 0 |
| `Smart passes per 90` | 0.770476734228 |
| `Dribbles per 90` | 0.922286611476 |
| `Successful dribbles, %` | 58.3340380157 |
| `Progressive runs per 90` | 0.309497573508 |
| `xG per 90` | 0.043291464459 |
| `Non-penalty goals per 90` | 0.0531658578361 |
| `Shots per 90` | 0.462789037967 |
| `Defensive duels per 90` | 8.83570082786 |
| `Defensive duels won, %` | 63.0814410435 |
| `PAdj Interceptions` | 8.74851841279 |
| `PAdj Sliding tackles` | 2.33075363974 |
| `Aerial duels per 90` | 3.80598058807 |
| `Aerial duels won, %` | 44.594989518 |
| `Yellow cards per 90` | 0.126457322295 |
| `trend_progressive_passes` | -0.02 |
| `trend_xa` | 0 |
| `trend_xg` | 0.01 |
| `minutes_share_trend_horizon` | -0.35 |
| `mv_recent_change_horizon` | -0.310154928304 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

