# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `31967` |
| player | G. Bonaventura |
| position | MID |
| horizon | RS1_5 |
| algorithm | MLP |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.133909806609 |
| p(Elite) | 4.70501217933e-05 |
| p(Superstar) | 0.866043150425 |
| SHAP drivers | `mv_recent_change_horizon(+0.22989); inj_days_out_horizon(-0.151666); Shots per 90(-0.128511)` |

## Feature values, that dataset's final selected set (38 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 25.856263 |
| `height_cm` | 180 |
| `minutes_share_horizon` | 0.552807 |
| `minutes_per_appearance_horizon` | 77.4836 |
| `weakest_season_minutes_share_horizon` | 0.197076 |
| `mv_log_last_horizon` | 15.761421 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 15.483218 |
| `inj_days_out_horizon` | 463 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 43.4900401989 |
| `Accurate passes, %` | 85.4397880105 |
| `Progressive passes per 90` | 5.94208928383 |
| `Long passes per 90` | 2.40876758701 |
| `Accurate long passes, %` | 62.452322012 |
| `Passes to penalty area per 90` | 3.04732360097 |
| `Crosses per 90` | 1.79910716175 |
| `xA per 90` | 0.138553898233 |
| `Assists per 90` | 0.170851581509 |
| `Smart passes per 90` | 1.60775838358 |
| `Dribbles per 90` | 5.64699143129 |
| `Successful dribbles, %` | 57.3390155338 |
| `Progressive runs per 90` | 1.71609753517 |
| `Non-penalty goals per 90` | 0.219183328044 |
| `Shots per 90` | 2.66687612398 |
| `Defensive duels per 90` | 4.78882788533 |
| `PAdj Interceptions` | 4.31589125145 |
| `PAdj Sliding tackles` | 0.102373849572 |
| `Aerial duels per 90` | 2.23567650481 |
| `Aerial duels won, %` | 37.4465796436 |
| `Yellow cards per 90` | 0.150965830953 |
| `trend_progressive_passes` | -2.7375 |
| `trend_xa` | 0.0225 |
| `trend_xg` | 0.0575 |
| `trend_padj_interceptions` | -1.42 |
| `minutes_share_trend_horizon` | -0.1625 |
| `mv_recent_change_horizon` | -1.0498221245 |
| `mv_vs_prior_peak_horizon` | -1.23214368129 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

