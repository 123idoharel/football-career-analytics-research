# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `19655` |
| player | Fernandinho |
| position | MID |
| horizon | RS1_3 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.359746079854 |
| p(Elite) | 0.210206751777 |
| p(Superstar) | 0.43004716837 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (38 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 30.157426 |
| `height_cm` | 179 |
| `minutes_share_horizon` | 0.873294 |
| `minutes_per_appearance_horizon` | 90.5051 |
| `weakest_season_minutes_share_horizon` | 0.852924 |
| `mv_log_last_horizon` | 16.523561 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.50439 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 67.4579475446 |
| `Accurate passes, %` | 90.2484668446 |
| `Progressive passes per 90` | 12.2949654018 |
| `Long passes per 90` | 4.1967890625 |
| `Accurate long passes, %` | 58.8495919739 |
| `Passes to penalty area per 90` | 2.44840401786 |
| `Crosses per 90` | 0.631308035714 |
| `xA per 90` | 0.0634888392857 |
| `Assists per 90` | 0.0506517857143 |
| `Smart passes per 90` | 1.5460859375 |
| `Dribbles per 90` | 1.66905691964 |
| `Successful dribbles, %` | 58.4295972383 |
| `Progressive runs per 90` | 1.15564620536 |
| `xG per 90` | 0.0703258928571 |
| `Non-penalty goals per 90` | 0.0909776785714 |
| `Shots per 90` | 1.1018671875 |
| `Defensive duels per 90` | 8.01794754464 |
| `Defensive duels won, %` | 62.0277225688 |
| `PAdj Interceptions` | 8.597125 |
| `PAdj Sliding tackles` | 0.817440848214 |
| `Aerial duels per 90` | 4.29570424107 |
| `Aerial duels won, %` | 52.1038312881 |
| `Yellow cards per 90` | 0.189858258929 |
| `trend_progressive_passes` | 0.045 |
| `trend_xa` | 0.01 |
| `trend_xg` | 0.03 |
| `trend_padj_interceptions` | 0.7 |
| `minutes_share_trend_horizon` | 0.0426900584795 |
| `mv_vs_prior_peak_horizon` | -0.624154309073 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

