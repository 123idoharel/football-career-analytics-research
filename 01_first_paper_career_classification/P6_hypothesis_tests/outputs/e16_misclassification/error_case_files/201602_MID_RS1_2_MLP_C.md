# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `201602` |
| player | S. Mané |
| position | MID |
| horizon | RS1_2 |
| algorithm | MLP |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.00326358224265 |
| p(Elite) | 0.712795257568 |
| p(Superstar) | 0.283941119909 |
| SHAP drivers | `PAdj Interceptions(-0.144039); Defensive duels per 90(+0.107932); mv_log_last_horizon(+0.101003)` |

## Feature values, that dataset's final selected set (35 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 23.22245 |
| `height_cm` | 174 |
| `minutes_share_horizon` | 0.748538 |
| `mv_log_last_horizon` | 17.50439 |
| `prior_paid_transfers_horizon` | 3 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.533949 |
| `inj_days_out_horizon` | 96 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 33.9218984375 |
| `Accurate passes, %` | 79.9966405482 |
| `Progressive passes per 90` | 4.5911875 |
| `Long passes per 90` | 1.11007421875 |
| `Accurate long passes, %` | 60.3182274552 |
| `Passes to penalty area per 90` | 3.24961328125 |
| `xA per 90` | 0.17696875 |
| `Assists per 90` | 0.19537890625 |
| `Smart passes per 90` | 2.34083203125 |
| `Dribbles per 90` | 7.87554296875 |
| `Successful dribbles, %` | 52.2360441567 |
| `Progressive runs per 90` | 1.7041015625 |
| `xG per 90` | 0.411515625 |
| `Non-penalty goals per 90` | 0.42007421875 |
| `Shots per 90` | 2.4103125 |
| `Defensive duels per 90` | 4.63842578125 |
| `Defensive duels won, %` | 59.4702010717 |
| `PAdj Interceptions` | 2.74826171875 |
| `PAdj Sliding tackles` | 0.63916796875 |
| `Aerial duels per 90` | 3.99028125 |
| `Aerial duels won, %` | 31.276850316 |
| `Yellow cards per 90` | 0.15537890625 |
| `trend_progressive_passes` | 2.08 |
| `trend_xa` | 0.08 |
| `trend_xg` | -0.04 |
| `minutes_share_trend_horizon` | -0.113450292398 |
| `mv_recent_change_horizon` | 0.287682072452 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

