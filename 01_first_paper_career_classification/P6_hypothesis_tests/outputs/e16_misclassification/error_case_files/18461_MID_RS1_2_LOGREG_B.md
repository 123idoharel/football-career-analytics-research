# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `18461` |
| player | R. Nainggolan |
| position | MID |
| horizon | RS1_2 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.241371764064 |
| p(Elite) | 0.260570709534 |
| p(Superstar) | 0.498057526402 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (35 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 27.156742 |
| `height_cm` | 176 |
| `minutes_share_horizon` | 0.91345 |
| `mv_log_last_horizon` | 17.50439 |
| `prior_paid_transfers_horizon` | 3 |
| `prior_max_paid_transfer_fee_log_horizon` | 16.523561 |
| `inj_days_out_horizon` | 37 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 46.6126824584 |
| `Accurate passes, %` | 82.814406261 |
| `Progressive passes per 90` | 8.33981434059 |
| `Long passes per 90` | 4.71147887324 |
| `Accurate long passes, %` | 67.2762736282 |
| `Passes to penalty area per 90` | 3.55607554417 |
| `xA per 90` | 0.130384122919 |
| `Assists per 90` | 0.0853201024328 |
| `Smart passes per 90` | 2.28756722151 |
| `Dribbles per 90` | 2.99338668374 |
| `Successful dribbles, %` | 61.0589891288 |
| `Progressive runs per 90` | 0.604551856594 |
| `xG per 90` | 0.165448143406 |
| `Non-penalty goals per 90` | 0.245832266325 |
| `Shots per 90` | 2.13409731114 |
| `Defensive duels per 90` | 5.99231754161 |
| `Defensive duels won, %` | 60.5735788462 |
| `PAdj Interceptions` | 4.53007042254 |
| `PAdj Sliding tackles` | 2.57718309859 |
| `Aerial duels per 90` | 2.14480793854 |
| `Aerial duels won, %` | 37.585730481 |
| `Yellow cards per 90` | 0.18833546735 |
| `trend_progressive_passes` | -0.81 |
| `trend_xa` | 0.06 |
| `trend_xg` | 0.07 |
| `minutes_share_trend_horizon` | 0.0233918128655 |
| `mv_recent_change_horizon` | 0.192371892647 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

