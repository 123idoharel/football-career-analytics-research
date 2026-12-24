# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `35795` |
| player | D. Alaba |
| position | DEF |
| horizon | RS1_3 |
| algorithm | XGB |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.00724934786558 |
| p(Elite) | 0.988706827164 |
| p(Superstar) | 0.00404377421364 |
| SHAP drivers | `Yellow cards per 90(+0.0185195); minutes_share_trend_horizon(-0.0171483); mv_log_last_horizon(+0.011646)` |

## Feature values, that dataset's final selected set (36 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 23.017112 |
| `height_cm` | 180 |
| `minutes_share_horizon` | 0.738344 |
| `weakest_season_minutes_share_horizon` | 0.528431 |
| `mv_log_last_horizon` | 17.727534 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 11.918397 |
| `inj_days_out_horizon` | 139 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 7.30969902626 |
| `PAdj Sliding tackles` | 0.274241664208 |
| `Defensive duels per 90` | 4.02412511065 |
| `Defensive duels won, %` | 68.9807511351 |
| `Aerial duels per 90` | 2.31109619357 |
| `Aerial duels won, %` | 48.8522855022 |
| `Passes per 90` | 69.9397639422 |
| `Accurate passes, %` | 89.8409110322 |
| `Progressive passes per 90` | 11.9400427855 |
| `Accurate progressive passes, %` | 86.8770932369 |
| `Long passes per 90` | 3.97228828563 |
| `Accurate long passes, %` | 59.8665689824 |
| `Progressive runs per 90` | 0.983878725288 |
| `Goals per 90` | 0.0950737680732 |
| `xG per 90` | 0.0577353201534 |
| `xA per 90` | 0.101236352906 |
| `Crosses per 90` | 3.38731484214 |
| `Accurate crosses, %` | 30.9824877587 |
| `Touches in box per 90` | 1.04561965181 |
| `Yellow cards per 90` | 0.0522646798466 |
| `trend_padj_interceptions` | -2.385 |
| `trend_progressive_passes` | -2.535 |
| `trend_xa` | 0.025 |
| `trend_defensive_duels_won_pct` | -0.13 |
| `minutes_share_trend_horizon` | -0.314869281046 |
| `mv_vs_prior_peak_horizon` | 0.105360515658 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

