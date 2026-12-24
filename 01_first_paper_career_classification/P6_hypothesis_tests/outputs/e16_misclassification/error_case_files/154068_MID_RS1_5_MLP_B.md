# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `154068` |
| player | R. Barkley |
| position | MID |
| horizon | RS1_5 |
| algorithm | MLP |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 4.41170304839e-05 |
| p(Elite) | 0.000370833993657 |
| p(Superstar) | 0.999585092068 |
| SHAP drivers | `Shots per 90(-0.165677); tier1_minutes_share_horizon(-0.132311); mv_log_last_horizon(-0.129683)` |

## Feature values, that dataset's final selected set (38 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 21.568789 |
| `height_cm` | 189 |
| `minutes_share_horizon` | 0.617251 |
| `minutes_per_appearance_horizon` | 71.3176 |
| `weakest_season_minutes_share_horizon` | 0.347953 |
| `mv_log_last_horizon` | 16.811243 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 16.63689 |
| `inj_days_out_horizon` | 138 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 46.9411046897 |
| `Accurate passes, %` | 87.4113284873 |
| `Progressive passes per 90` | 6.26649360493 |
| `Long passes per 90` | 2.41288204642 |
| `Accurate long passes, %` | 66.784034609 |
| `Passes to penalty area per 90` | 2.72115585031 |
| `Crosses per 90` | 1.00714542871 |
| `xA per 90` | 0.178804358124 |
| `Assists per 90` | 0.197584083373 |
| `Smart passes per 90` | 1.89491899574 |
| `Dribbles per 90` | 5.46232401705 |
| `Successful dribbles, %` | 53.9790451711 |
| `Progressive runs per 90` | 1.69659971577 |
| `Non-penalty goals per 90` | 0.156282330649 |
| `Shots per 90` | 2.50559734723 |
| `Defensive duels per 90` | 3.89644623401 |
| `PAdj Interceptions` | 3.22070772146 |
| `PAdj Sliding tackles` | 0.530284225486 |
| `Aerial duels per 90` | 2.48751681667 |
| `Aerial duels won, %` | 45.8899144073 |
| `Yellow cards per 90` | 0.0866290857414 |
| `trend_progressive_passes` | -2.06 |
| `trend_xa` | 0.035 |
| `trend_xg` | -0.02 |
| `trend_padj_interceptions` | -1.2225 |
| `minutes_share_trend_horizon` | -0.158260233918 |
| `mv_recent_change_horizon` | -0.0723206615796 |
| `mv_vs_prior_peak_horizon` | -0.405465108108 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

