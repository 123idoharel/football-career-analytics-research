# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `276371` |
| player | Bruno Fernandes |
| position | MID |
| horizon | RS1_3 |
| algorithm | MLP |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.174140170217 |
| p(Elite) | 0.818415820599 |
| p(Superstar) | 0.00744409952313 |
| SHAP drivers | `Passes to penalty area per 90(-0.158061); Smart passes per 90(+0.109253); Crosses per 90(+0.0647831)` |

## Feature values, that dataset's final selected set (38 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 20.810404 |
| `height_cm` | 179 |
| `minutes_share_horizon` | 0.70899 |
| `minutes_per_appearance_horizon` | 72.3608 |
| `weakest_season_minutes_share_horizon` | 0.532749 |
| `mv_log_last_horizon` | 17.216708 |
| `prior_max_paid_transfer_fee_log_horizon` | 16.087637 |
| `tier1_minutes_share_horizon` | 0.573871 |
| `Passes per 90` | 44.0564268414 |
| `Accurate passes, %` | 74.8279887079 |
| `Progressive passes per 90` | 8.36339791993 |
| `Long passes per 90` | 5.24470009973 |
| `Accurate long passes, %` | 51.3445424264 |
| `Passes to penalty area per 90` | 5.14152585838 |
| `Crosses per 90` | 4.01275680296 |
| `xA per 90` | 0.193738424277 |
| `Assists per 90` | 0.178515458042 |
| `Smart passes per 90` | 2.56409175096 |
| `Dribbles per 90` | 4.22820629719 |
| `Successful dribbles, %` | 49.0902890513 |
| `Progressive runs per 90` | 1.41156147599 |
| `xG per 90` | 0.234145889728 |
| `Non-penalty goals per 90` | 0.205093318136 |
| `Shots per 90` | 2.62779883174 |
| `Defensive duels per 90` | 6.11780025645 |
| `Defensive duels won, %` | 57.443455489 |
| `PAdj Interceptions` | 4.39499358883 |
| `PAdj Sliding tackles` | 0.587486821485 |
| `Aerial duels per 90` | 1.97530132498 |
| `Aerial duels won, %` | 38.3346392838 |
| `Yellow cards per 90` | 0.206376976777 |
| `trend_progressive_passes` | 0.475 |
| `trend_xa` | 0.025 |
| `trend_xg` | 0.02 |
| `trend_padj_interceptions` | 0.095 |
| `minutes_share_trend_horizon` | 0.388562091503 |
| `mv_vs_prior_peak_horizon` | 1.38629436112 |
| `tier_direction_horizon` | -1 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

