# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `74539` |
| player | J. Iličić |
| position | MID |
| horizon | RS1_3 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.123842963809 |
| p(Elite) | 0.408839396084 |
| p(Superstar) | 0.467317640108 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (38 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 27.419576 |
| `height_cm` | 190 |
| `minutes_share_horizon` | 0.597563 |
| `minutes_per_appearance_horizon` | 68.1222 |
| `weakest_season_minutes_share_horizon` | 0.579532 |
| `mv_log_last_horizon` | 16.38046 |
| `prior_max_paid_transfer_fee_log_horizon` | 16.012735 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 41.8345261784 |
| `Accurate passes, %` | 82.069482225 |
| `Progressive passes per 90` | 7.04878649486 |
| `Long passes per 90` | 3.38843418692 |
| `Accurate long passes, %` | 67.5318394001 |
| `Passes to penalty area per 90` | 4.28769368782 |
| `Crosses per 90` | 1.86450660577 |
| `xA per 90` | 0.228398303702 |
| `Assists per 90` | 0.191052030664 |
| `Smart passes per 90` | 2.90749143696 |
| `Dribbles per 90` | 7.67870820421 |
| `Successful dribbles, %` | 51.4328186998 |
| `Progressive runs per 90` | 1.84941445115 |
| `xG per 90` | 0.373346925461 |
| `Non-penalty goals per 90` | 0.278153645409 |
| `Shots per 90` | 3.77182351982 |
| `Defensive duels per 90` | 4.36036046322 |
| `Defensive duels won, %` | 53.8739388824 |
| `PAdj Interceptions` | 2.76912249225 |
| `PAdj Sliding tackles` | 0.746478551623 |
| `Aerial duels per 90` | 1.15892513456 |
| `Aerial duels won, %` | 17.7314897606 |
| `Yellow cards per 90` | 0.103811776219 |
| `trend_progressive_passes` | 0.79 |
| `trend_xa` | 0.155 |
| `trend_xg` | 0.025 |
| `trend_padj_interceptions` | -0.035 |
| `minutes_share_trend_horizon` | 0.0321637426901 |
| `mv_vs_prior_peak_horizon` | -0.143100843641 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

