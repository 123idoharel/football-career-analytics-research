# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `405620` |
| player | N. Aguerd |
| position | DEF |
| horizon | RS1_3 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.170844896384 |
| p(Elite) | 0.369838977709 |
| p(Superstar) | 0.459316125908 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (36 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 22.253251 |
| `height_cm` | 190 |
| `minutes_share_horizon` | 0.585043 |
| `weakest_season_minutes_share_horizon` | 0.325731 |
| `mv_log_last_horizon` | 15.894952 |
| `prior_paid_transfers_horizon` | 3 |
| `prior_max_paid_transfer_fee_log_horizon` | 15.201805 |
| `inj_days_out_horizon` | 172 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 6.90984295106 |
| `PAdj Sliding tackles` | 0.47811358656 |
| `Defensive duels per 90` | 5.55240321402 |
| `Defensive duels won, %` | 66.2721508925 |
| `Aerial duels per 90` | 6.08060810811 |
| `Aerial duels won, %` | 61.6227082377 |
| `Passes per 90` | 60.4042184076 |
| `Accurate passes, %` | 90.9620015285 |
| `Progressive passes per 90` | 11.224284149 |
| `Accurate progressive passes, %` | 80.0870793038 |
| `Long passes per 90` | 6.54007669832 |
| `Accurate long passes, %` | 60.5591518552 |
| `Progressive runs per 90` | 0.741959459459 |
| `Goals per 90` | 0.114395544193 |
| `xG per 90` | 0.103179327977 |
| `xA per 90` | 0.0122388604821 |
| `Crosses per 90` | 0.0675237399562 |
| `Accurate crosses, %` | 48.7099740372 |
| `Touches in box per 90` | 0.822746530314 |
| `Yellow cards per 90` | 0.196241782323 |
| `trend_padj_interceptions` | 1 |
| `trend_progressive_passes` | 0.365 |
| `trend_xa` | 0.02 |
| `trend_defensive_duels_won_pct` | 4.705 |
| `minutes_share_trend_horizon` | 0.616363826232 |
| `mv_vs_prior_peak_horizon` | 0.69314718056 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

