# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `448432` |
| player | J. Schouten |
| position | MID |
| horizon | RS1_3 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.307970137992 |
| p(Elite) | 0.13860855949 |
| p(Superstar) | 0.553421302518 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (38 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 21.46475 |
| `height_cm` | 185 |
| `minutes_share_horizon` | 0.67076 |
| `minutes_per_appearance_horizon` | 80.0233 |
| `weakest_season_minutes_share_horizon` | 0.342398 |
| `mv_log_last_horizon` | 16.012735 |
| `prior_max_paid_transfer_fee_log_horizon` | 14.580979 |
| `tier1_minutes_share_horizon` | 0.554054 |
| `Passes per 90` | 45.1711159547 |
| `Accurate passes, %` | 87.0031699651 |
| `Progressive passes per 90` | 6.5125065388 |
| `Long passes per 90` | 2.60530078466 |
| `Accurate long passes, %` | 66.832906488 |
| `Passes to penalty area per 90` | 1.10155913978 |
| `Crosses per 90` | 0.249931705899 |
| `xA per 90` | 0.0376780005812 |
| `Assists per 90` | 0.0115170008718 |
| `Smart passes per 90` | 0.631165358907 |
| `Dribbles per 90` | 2.58948706771 |
| `Successful dribbles, %` | 59.5941351619 |
| `Progressive runs per 90` | 0.588199651264 |
| `xG per 90` | 0.0189189189189 |
| `Non-penalty goals per 90` | 0.0248953792502 |
| `Shots per 90` | 0.460621912235 |
| `Defensive duels per 90` | 7.21648939262 |
| `Defensive duels won, %` | 62.6834463356 |
| `PAdj Interceptions` | 8.07327230456 |
| `PAdj Sliding tackles` | 1.26579046789 |
| `Aerial duels per 90` | 2.92661145016 |
| `Aerial duels won, %` | 56.2493616981 |
| `Yellow cards per 90` | 0.222058994478 |
| `trend_progressive_passes` | -0.115 |
| `trend_xa` | 0.02 |
| `trend_xg` | -0.01 |
| `trend_padj_interceptions` | -0.95 |
| `minutes_share_trend_horizon` | 0.152631578947 |
| `mv_vs_prior_peak_horizon` | 0.944461608841 |
| `tier_direction_horizon` | 1 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

