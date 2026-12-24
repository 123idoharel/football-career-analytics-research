# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `154068` |
| player | R. Barkley |
| position | MID |
| horizon | RS1_3 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.107217670233 |
| p(Elite) | 0.439714794879 |
| p(Superstar) | 0.453067534888 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (38 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 21.568789 |
| `height_cm` | 189 |
| `minutes_share_horizon` | 0.74922 |
| `minutes_per_appearance_horizon` | 76.1089 |
| `weakest_season_minutes_share_horizon` | 0.394444 |
| `mv_log_last_horizon` | 17.216708 |
| `prior_max_paid_transfer_fee_log_horizon` | 16.63689 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 49.3267412515 |
| `Accurate passes, %` | 87.3009269538 |
| `Progressive passes per 90` | 6.8599479641 |
| `Long passes per 90` | 2.52900611422 |
| `Accurate long passes, %` | 65.7382648105 |
| `Passes to penalty area per 90` | 2.94036685313 |
| `Crosses per 90` | 1.08923116951 |
| `xA per 90` | 0.180184727462 |
| `Assists per 90` | 0.224782099649 |
| `Smart passes per 90` | 2.47330688175 |
| `Dribbles per 90` | 6.20143489007 |
| `Successful dribbles, %` | 53.2070072978 |
| `Progressive runs per 90` | 1.60272538051 |
| `xG per 90` | 0.228812280474 |
| `Non-penalty goals per 90` | 0.167279823078 |
| `Shots per 90` | 2.53990633537 |
| `Defensive duels per 90` | 4.13258878626 |
| `Defensive duels won, %` | 53.5422011596 |
| `PAdj Interceptions` | 3.22115129439 |
| `PAdj Sliding tackles` | 0.638544295564 |
| `Aerial duels per 90` | 2.52629374268 |
| `Aerial duels won, %` | 45.8352225481 |
| `Yellow cards per 90` | 0.118950175621 |
| `trend_progressive_passes` | -0.79 |
| `trend_xa` | -0.05 |
| `trend_xg` | 0.075 |
| `trend_padj_interceptions` | 2.145 |
| `minutes_share_trend_horizon` | -0.53216374269 |
| `mv_vs_prior_peak_horizon` | 0.182321556794 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

