# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `141340` |
| player | M. Lanzini |
| position | MID |
| horizon | RS1_5 |
| algorithm | MLP |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.0207237303257 |
| p(Elite) | 0.000267390831141 |
| p(Superstar) | 0.979008853436 |
| SHAP drivers | `Shots per 90(-0.12269); inj_days_out_horizon(-0.121958); Accurate long passes, %(-0.097601)` |

## Feature values, that dataset's final selected set (38 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 22.370979 |
| `height_cm` | 170 |
| `minutes_share_horizon` | 0.545789 |
| `minutes_per_appearance_horizon` | 76.5 |
| `weakest_season_minutes_share_horizon` | 0.211988 |
| `mv_log_last_horizon` | 16.588099 |
| `prior_paid_transfers_horizon` | 2 |
| `prior_max_paid_transfer_fee_log_horizon` | 16.300417 |
| `inj_days_out_horizon` | 557 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 47.8214604093 |
| `Accurate passes, %` | 88.3654148869 |
| `Progressive passes per 90` | 6.87760527162 |
| `Long passes per 90` | 1.57082181506 |
| `Accurate long passes, %` | 64.4222496944 |
| `Passes to penalty area per 90` | 1.95829851066 |
| `Crosses per 90` | 0.919056037716 |
| `xA per 90` | 0.140458587807 |
| `Assists per 90` | 0.104190506804 |
| `Smart passes per 90` | 1.33118718526 |
| `Dribbles per 90` | 4.61096967749 |
| `Successful dribbles, %` | 56.4831544925 |
| `Progressive runs per 90` | 1.76601092896 |
| `Non-penalty goals per 90` | 0.176389156756 |
| `Shots per 90` | 1.84245365906 |
| `Defensive duels per 90` | 4.58183756563 |
| `PAdj Interceptions` | 3.31834458374 |
| `PAdj Sliding tackles` | 0.532115075538 |
| `Aerial duels per 90` | 0.99048108861 |
| `Aerial duels won, %` | 17.4735165986 |
| `Yellow cards per 90` | 0.181990785385 |
| `trend_progressive_passes` | -1.66 |
| `trend_xa` | -0.01 |
| `trend_xg` | -0.0625 |
| `trend_padj_interceptions` | -0.9125 |
| `minutes_share_trend_horizon` | -0.139839181287 |
| `mv_recent_change_horizon` | -0.223143551314 |
| `mv_vs_prior_peak_horizon` | -0.223143551314 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

