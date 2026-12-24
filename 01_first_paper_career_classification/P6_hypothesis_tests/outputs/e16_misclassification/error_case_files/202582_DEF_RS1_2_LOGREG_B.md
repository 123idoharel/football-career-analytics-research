# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `202582` |
| player | A. Masuaku |
| position | DEF |
| horizon | RS1_2 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.248667368273 |
| p(Elite) | 0.0652873819533 |
| p(Superstar) | 0.686045249773 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (30 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 22.647502 |
| `height_cm` | 179 |
| `minutes_share_horizon` | 0.447953 |
| `mv_log_last_horizon` | 15.761421 |
| `prior_paid_transfers_horizon` | 2 |
| `prior_max_paid_transfer_fee_log_horizon` | 15.775605 |
| `inj_days_out_horizon` | 163 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 4.75569190601 |
| `PAdj Sliding tackles` | 0.134334203655 |
| `Defensive duels per 90` | 9.1959921671 |
| `Defensive duels won, %` | 61.0171683373 |
| `Aerial duels won, %` | 51.2471210705 |
| `Passes per 90` | 36.3325718016 |
| `Accurate passes, %` | 78.9021193284 |
| `Progressive passes per 90` | 7.22770234987 |
| `Accurate progressive passes, %` | 74.3872064619 |
| `Long passes per 90` | 3.05251958225 |
| `Accurate long passes, %` | 46.1529780218 |
| `Goals per 90` | 0 |
| `xG per 90` | 0.0131331592689 |
| `xA per 90` | 0.0890992167102 |
| `Crosses per 90` | 3.99541775457 |
| `Yellow cards per 90` | 0.175365535248 |
| `trend_padj_interceptions` | -2.9 |
| `trend_aerial_won_pct` | 4.71 |
| `trend_progressive_passes` | -4.1 |
| `trend_defensive_duels_won_pct` | -11.41 |
| `mv_recent_change_horizon` | 0 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

