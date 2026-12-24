# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `290180` |
| player | A. Golovin |
| position | MID |
| horizon | RS1_3 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.113803538165 |
| p(Elite) | 0.392875948817 |
| p(Superstar) | 0.493320513019 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (38 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 22.086242 |
| `height_cm` | 178 |
| `minutes_share_horizon` | 0.611218 |
| `minutes_per_appearance_horizon` | 75.2763 |
| `weakest_season_minutes_share_horizon` | 0.330117 |
| `mv_log_last_horizon` | 17.147715 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.216708 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 39.3284303443 |
| `Accurate passes, %` | 81.7175578426 |
| `Progressive passes per 90` | 5.5380423003 |
| `Long passes per 90` | 2.48343121832 |
| `Accurate long passes, %` | 62.0199556508 |
| `Passes to penalty area per 90` | 3.257629785 |
| `Crosses per 90` | 2.11018877819 |
| `xA per 90` | 0.199959797238 |
| `Assists per 90` | 0.237454990386 |
| `Smart passes per 90` | 1.54119734312 |
| `Dribbles per 90` | 4.20194196819 |
| `Successful dribbles, %` | 54.3074527347 |
| `Progressive runs per 90` | 2.24916448173 |
| `xG per 90` | 0.172113266911 |
| `Non-penalty goals per 90` | 0.171040027967 |
| `Shots per 90` | 1.77775738507 |
| `Defensive duels per 90` | 7.77026568782 |
| `Defensive duels won, %` | 55.2639277819 |
| `PAdj Interceptions` | 4.35090368817 |
| `PAdj Sliding tackles` | 0.482020625765 |
| `Aerial duels per 90` | 1.47599895123 |
| `Aerial duels won, %` | 28.713123781 |
| `Yellow cards per 90` | 0.221213074637 |
| `trend_progressive_passes` | -1.275 |
| `trend_xa` | 0.31 |
| `trend_xg` | 0.11 |
| `trend_padj_interceptions` | 1.065 |
| `minutes_share_trend_horizon` | -0.455054302423 |
| `mv_vs_prior_peak_horizon` | 0.113328685307 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

