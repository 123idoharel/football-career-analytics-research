# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `408158` |
| player | D. Rice |
| position | MID |
| horizon | RS1_3 |
| algorithm | XGB |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.0362337306142 |
| p(Elite) | 0.839636147022 |
| p(Superstar) | 0.124130122364 |
| SHAP drivers | `mv_log_last_horizon(+0.133071); age_at_first_observed_rs(-0.0384124); Defensive duels won, %(-0.0362832)` |

## Feature values, that dataset's final selected set (38 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 18.461328 |
| `height_cm` | 185 |
| `minutes_share_horizon` | 0.826608 |
| `minutes_per_appearance_horizon` | 86.5408 |
| `weakest_season_minutes_share_horizon` | 0.460234 |
| `mv_log_last_horizon` | 17.717483 |
| `prior_max_paid_transfer_fee_log_horizon` | 0 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 38.9561679047 |
| `Accurate passes, %` | 87.8524213119 |
| `Progressive passes per 90` | 6.10077113548 |
| `Long passes per 90` | 3.91861101285 |
| `Accurate long passes, %` | 57.4546088884 |
| `Passes to penalty area per 90` | 0.776797547459 |
| `Crosses per 90` | 0.405168022639 |
| `xA per 90` | 0.0293762528004 |
| `Assists per 90` | 0.0305388515505 |
| `Smart passes per 90` | 0.177641787525 |
| `Dribbles per 90` | 1.0514361514 |
| `Successful dribbles, %` | 57.5940972701 |
| `Progressive runs per 90` | 0.798595684471 |
| `xG per 90` | 0.0382136540502 |
| `Non-penalty goals per 90` | 0.0314137483787 |
| `Shots per 90` | 0.562451361868 |
| `Defensive duels per 90` | 7.15219077939 |
| `Defensive duels won, %` | 65.8737253356 |
| `PAdj Interceptions` | 6.05015682113 |
| `PAdj Sliding tackles` | 0.872203749558 |
| `Aerial duels per 90` | 2.95227921236 |
| `Aerial duels won, %` | 52.158644875 |
| `Yellow cards per 90` | 0.118171206226 |
| `trend_progressive_passes` | -0.4 |
| `trend_xa` | 0.04 |
| `trend_xg` | 0.01 |
| `trend_padj_interceptions` | -0.02 |
| `minutes_share_trend_horizon` | 0.351023391813 |
| `mv_vs_prior_peak_horizon` | 0.0953101798043 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

