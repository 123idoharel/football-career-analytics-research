# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `463703` |
| player | Z. Aboukhlal |
| position | MID |
| horizon | RS1_3 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.259710960611 |
| p(Elite) | 0.220656604637 |
| p(Superstar) | 0.519632434751 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (38 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 20.366872 |
| `height_cm` | 179 |
| `minutes_share_horizon` | 0.44127 |
| `minutes_per_appearance_horizon` | 46.8211 |
| `weakest_season_minutes_share_horizon` | 0.255556 |
| `mv_log_last_horizon` | 16.012735 |
| `prior_max_paid_transfer_fee_log_horizon` | 14.508658 |
| `tier1_minutes_share_horizon` | 0.592851 |
| `Passes per 90` | 22.925334982 |
| `Accurate passes, %` | 77.5805592659 |
| `Progressive passes per 90` | 2.8731227518 |
| `Long passes per 90` | 0.501940197842 |
| `Accurate long passes, %` | 48.0406288548 |
| `Passes to penalty area per 90` | 1.53869379496 |
| `Crosses per 90` | 1.59642086331 |
| `xA per 90` | 0.067428057554 |
| `Assists per 90` | 0.102888938849 |
| `Smart passes per 90` | 0.466369154676 |
| `Dribbles per 90` | 5.76602742806 |
| `Successful dribbles, %` | 44.2100273284 |
| `Progressive runs per 90` | 2.28386465827 |
| `xG per 90` | 0.420224820144 |
| `Non-penalty goals per 90` | 0.383273381295 |
| `Shots per 90` | 2.95462904676 |
| `Defensive duels per 90` | 4.73794514388 |
| `Defensive duels won, %` | 51.2854165864 |
| `PAdj Interceptions` | 3.60904001799 |
| `PAdj Sliding tackles` | 0.763199190647 |
| `Aerial duels per 90` | 2.51017760791 |
| `Aerial duels won, %` | 35.4838123574 |
| `Yellow cards per 90` | 0.163732014388 |
| `trend_progressive_passes` | 0.075 |
| `trend_xa` | 0.08 |
| `trend_xg` | 0.03 |
| `trend_padj_interceptions` | -0.475 |
| `minutes_share_trend_horizon` | 0.499561403509 |
| `mv_vs_prior_peak_horizon` | 1.28093384546 |
| `tier_direction_horizon` | 1 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

