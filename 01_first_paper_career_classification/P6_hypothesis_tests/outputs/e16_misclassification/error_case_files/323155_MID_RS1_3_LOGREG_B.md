# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `323155` |
| player | N. Keïta |
| position | MID |
| horizon | RS1_3 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.101114004638 |
| p(Elite) | 0.446563986275 |
| p(Superstar) | 0.452322009087 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (38 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 21.38809 |
| `height_cm` | 172 |
| `minutes_share_horizon` | 0.631761 |
| `minutes_per_appearance_horizon` | 72.6145 |
| `weakest_season_minutes_share_horizon` | 0.430994 |
| `mv_log_last_horizon` | 17.909855 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.909855 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 52.8774182844 |
| `Accurate passes, %` | 84.8323934492 |
| `Progressive passes per 90` | 8.75363696698 |
| `Long passes per 90` | 2.38903766385 |
| `Accurate long passes, %` | 52.4992453571 |
| `Passes to penalty area per 90` | 3.25355400697 |
| `Crosses per 90` | 0.702264808362 |
| `xA per 90` | 0.134610917538 |
| `Assists per 90` | 0.148506719761 |
| `Smart passes per 90` | 2.3593894143 |
| `Dribbles per 90` | 5.92527625684 |
| `Successful dribbles, %` | 53.6537980558 |
| `Progressive runs per 90` | 2.53663514186 |
| `xG per 90` | 0.192943421271 |
| `Non-penalty goals per 90` | 0.224776837564 |
| `Shots per 90` | 1.59761407002 |
| `Defensive duels per 90` | 8.07986726398 |
| `Defensive duels won, %` | 58.4134448931 |
| `PAdj Interceptions` | 7.09004479841 |
| `PAdj Sliding tackles` | 0.434041811847 |
| `Aerial duels per 90` | 2.26795254687 |
| `Aerial duels won, %` | 25.6561684914 |
| `Yellow cards per 90` | 0.239344615895 |
| `trend_progressive_passes` | -0.265 |
| `trend_xa` | -0.085 |
| `trend_xg` | 0.075 |
| `trend_padj_interceptions` | -0.855 |
| `minutes_share_trend_horizon` | -0.312960096319 |
| `mv_vs_prior_peak_horizon` | -0.0800427076735 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

