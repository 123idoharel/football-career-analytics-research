# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `84284` |
| player | N. Maksimović |
| position | DEF |
| horizon | RS1_5 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.330850359282 |
| p(Elite) | 0.242018886114 |
| p(Superstar) | 0.427130754604 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (39 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 23.597536 |
| `height_cm` | 193 |
| `minutes_share_horizon` | 0.407719 |
| `minutes_per_appearance_horizon` | 87.15 |
| `weakest_season_minutes_share_horizon` | 0.211988 |
| `mv_log_last_horizon` | 16.118096 |
| `prior_paid_transfers_horizon` | 4 |
| `prior_max_paid_transfer_fee_log_horizon` | 16.860033 |
| `inj_days_out_horizon` | 266 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 7.60187177281 |
| `PAdj Sliding tackles` | 0.534493689042 |
| `Defensive duels per 90` | 5.6647188755 |
| `Defensive duels won, %` | 69.0227323202 |
| `Shots blocked per 90` | 0.530448938612 |
| `Aerial duels per 90` | 3.41894291452 |
| `Aerial duels won, %` | 58.4940633523 |
| `Passes per 90` | 55.8323995984 |
| `Accurate passes, %` | 92.0691873088 |
| `Progressive passes per 90` | 9.63049913941 |
| `Accurate progressive passes, %` | 80.8300963156 |
| `Accurate long passes, %` | 58.7607638346 |
| `Progressive runs per 90` | 1.15985800344 |
| `Goals per 90` | 0.0264486517499 |
| `xG per 90` | 0.0340734366036 |
| `xA per 90` | 0.0237837062536 |
| `Crosses per 90` | 0.438786574871 |
| `Accurate crosses, %` | 38.1755270951 |
| `Touches in box per 90` | 0.492563109581 |
| `Yellow cards per 90` | 0.141068559954 |
| `trend_padj_interceptions` | -2.0525 |
| `trend_aerial_won_pct` | 8.78 |
| `trend_progressive_passes` | -3.605 |
| `trend_xa` | -0.0175 |
| `trend_defensive_duels_won_pct` | 2.1175 |
| `minutes_share_trend_horizon` | -0.039985380117 |
| `mv_recent_change_horizon` | -0.587786664902 |
| `mv_vs_prior_peak_horizon` | -0.587786664902 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

