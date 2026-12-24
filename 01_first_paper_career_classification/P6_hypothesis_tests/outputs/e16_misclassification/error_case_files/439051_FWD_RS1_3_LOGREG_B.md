# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `439051` |
| player | L. Openda |
| position | FWD |
| horizon | RS1_3 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.160440215928 |
| p(Elite) | 0.409549145561 |
| p(Superstar) | 0.430010638511 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (35 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 20.372348 |
| `minutes_share_horizon` | 0.83621 |
| `minutes_per_appearance_horizon` | 78.0463 |
| `weakest_season_minutes_share_horizon` | 0.770988 |
| `mv_log_last_horizon` | 17.370859 |
| `prior_paid_transfers_horizon` | 2 |
| `prior_max_paid_transfer_fee_log_horizon` | 16.549229 |
| `tier1_minutes_share_horizon` | 0.314509 |
| `Non-penalty goals per 90` | 0.503447621307 |
| `xG per 90` | 0.493105943766 |
| `Shots per 90` | 2.9077174042 |
| `Shots on target, %` | 48.1629112556 |
| `Touches in box per 90` | 5.43304425199 |
| `Offensive duels per 90` | 10.7958013999 |
| `xA per 90` | 0.120341677542 |
| `Assists per 90` | 0.107761300273 |
| `Passes to penalty area per 90` | 2.19849448333 |
| `Crosses per 90` | 2.04942341915 |
| `Dribbles per 90` | 3.89675050421 |
| `Successful dribbles, %` | 46.3047692804 |
| `Progressive runs per 90` | 1.79333728793 |
| `Aerial duels per 90` | 2.81939731878 |
| `Aerial duels won, %` | 38.6335148771 |
| `Passes per 90` | 17.9279012932 |
| `Accurate passes, %` | 70.5159347561 |
| `Defensive duels per 90` | 3.31354134536 |
| `Defensive duels won, %` | 57.4176375375 |
| `PAdj Interceptions` | 1.52380709455 |
| `Fouls suffered per 90` | 1.8930857753 |
| `trend_xg` | 0.18 |
| `trend_touches_in_box` | -0.58 |
| `trend_xa` | 0.085 |
| `trend_dribbles` | -1.35 |
| `mv_recent_change_horizon` | 1.54044504095 |
| `tier_direction_horizon` | 1 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

