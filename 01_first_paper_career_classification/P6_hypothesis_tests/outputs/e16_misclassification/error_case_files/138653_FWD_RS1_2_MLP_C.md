# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `138653` |
| player | Mohamed Salah |
| position | FWD |
| horizon | RS1_2 |
| algorithm | MLP |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.000628626788966 |
| p(Elite) | 0.999367177486 |
| p(Superstar) | 4.18053787143e-06 |
| SHAP drivers | `prior_paid_transfers_horizon(-0.167623); prior_max_paid_transfer_fee_log_horizon(+0.0601578); mv_log_last_horizon(+0.0490527)` |

## Feature values, that dataset's final selected set (33 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 23.041752 |
| `minutes_share_horizon` | 0.789181 |
| `minutes_per_appearance_horizon` | 83.0462 |
| `mv_log_last_horizon` | 17.370859 |
| `prior_paid_transfers_horizon` | 3 |
| `prior_max_paid_transfer_fee_log_horizon` | 16.618871 |
| `tier1_minutes_share_horizon` | 1 |
| `Non-penalty goals per 90` | 0.483404964802 |
| `xG per 90` | 0.37112634309 |
| `Shots per 90` | 2.53201185624 |
| `Shots on target, %` | 42.7639278889 |
| `Touches in box per 90` | 4.93359392368 |
| `Offensive duels per 90` | 12.3570174139 |
| `xA per 90` | 0.252037791775 |
| `Assists per 90` | 0.280670618748 |
| `Passes to penalty area per 90` | 3.52193404965 |
| `Crosses per 90` | 2.36512412004 |
| `Dribbles per 90` | 5.10482400889 |
| `Successful dribbles, %` | 51.3071875 |
| `Progressive runs per 90` | 1.87112634309 |
| `Aerial duels per 90` | 1.28042978881 |
| `Aerial duels won, %` | 23.3728785722 |
| `Passes per 90` | 35.2110151908 |
| `Accurate passes, %` | 81.1065215685 |
| `Defensive duels per 90` | 3.75160800296 |
| `PAdj Interceptions` | 1.87294924046 |
| `Fouls suffered per 90` | 1.11707669507 |
| `trend_touches_in_box` | 0.72 |
| `trend_xa` | 0.13 |
| `trend_dribbles` | -0.87 |
| `minutes_share_trend_horizon` | -0.0719298245614 |
| `mv_recent_change_horizon` | 0.259511195485 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

