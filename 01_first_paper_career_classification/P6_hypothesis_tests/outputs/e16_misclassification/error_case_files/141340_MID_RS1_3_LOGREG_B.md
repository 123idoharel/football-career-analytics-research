# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `141340` |
| player | M. Lanzini |
| position | MID |
| horizon | RS1_3 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.134450917894 |
| p(Elite) | 0.353976811605 |
| p(Superstar) | 0.511572270501 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (38 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 22.370979 |
| `height_cm` | 170 |
| `minutes_share_horizon` | 0.694347 |
| `minutes_per_appearance_horizon` | 80.9545 |
| `weakest_season_minutes_share_horizon` | 0.59152 |
| `mv_log_last_horizon` | 16.811243 |
| `prior_max_paid_transfer_fee_log_horizon` | 16.300417 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 47.755692027 |
| `Accurate passes, %` | 88.0958609389 |
| `Progressive passes per 90` | 7.01406232454 |
| `Long passes per 90` | 1.61671392476 |
| `Accurate long passes, %` | 64.8476301219 |
| `Passes to penalty area per 90` | 2.16212099944 |
| `Crosses per 90` | 0.963717012914 |
| `xA per 90` | 0.145736945536 |
| `Assists per 90` | 0.0992883211679 |
| `Smart passes per 90` | 1.46525547445 |
| `Dribbles per 90` | 5.21892897249 |
| `Successful dribbles, %` | 56.172252337 |
| `Progressive runs per 90` | 1.72064710837 |
| `xG per 90` | 0.209173217294 |
| `Non-penalty goals per 90` | 0.21887142055 |
| `Shots per 90` | 1.99757018529 |
| `Defensive duels per 90` | 4.29643599102 |
| `Defensive duels won, %` | 57.9380565744 |
| `PAdj Interceptions` | 3.5744651881 |
| `PAdj Sliding tackles` | 0.522005895564 |
| `Aerial duels per 90` | 0.944357102751 |
| `Aerial duels won, %` | 18.6672513229 |
| `Yellow cards per 90` | 0.200481471084 |
| `trend_progressive_passes` | 0.22 |
| `trend_xa` | 0.045 |
| `trend_xg` | -0.025 |
| `trend_padj_interceptions` | -1.085 |
| `minutes_share_trend_horizon` | -0.0801169590643 |
| `mv_vs_prior_peak_horizon` | 0.287682072452 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

