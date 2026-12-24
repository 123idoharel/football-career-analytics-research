# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `453104` |
| player | J. Frimpong |
| position | DEF |
| horizon | RS1_5 |
| algorithm | XGB |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.185428857803 |
| p(Elite) | 0.295753240585 |
| p(Superstar) | 0.518817901611 |
| SHAP drivers | `mv_log_last_horizon(-0.650639); PAdj Sliding tackles(+0.0534212); Progressive runs per 90(-0.0506501)` |

## Feature values, that dataset's final selected set (39 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 19.556468 |
| `height_cm` | 172 |
| `minutes_share_horizon` | 0.678562 |
| `minutes_per_appearance_horizon` | 78.0602 |
| `weakest_season_minutes_share_horizon` | 0.151961 |
| `mv_log_last_horizon` | 17.727534 |
| `prior_paid_transfers_horizon` | 2 |
| `prior_max_paid_transfer_fee_log_horizon` | 16.213406 |
| `inj_days_out_horizon` | 61 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 3.97567520709 |
| `PAdj Sliding tackles` | 0.114356578694 |
| `Defensive duels per 90` | 5.27981506453 |
| `Defensive duels won, %` | 60.0975367326 |
| `Shots blocked per 90` | 0.0851926411096 |
| `Aerial duels per 90` | 1.69092756694 |
| `Aerial duels won, %` | 35.9025075348 |
| `Passes per 90` | 34.3896994799 |
| `Accurate passes, %` | 79.4809524901 |
| `Progressive passes per 90` | 4.72439414371 |
| `Accurate progressive passes, %` | 66.4189299524 |
| `Accurate long passes, %` | 45.5499111988 |
| `Progressive runs per 90` | 4.00469562705 |
| `Goals per 90` | 0.198891350414 |
| `xG per 90` | 0.193707378154 |
| `xA per 90` | 0.155512425352 |
| `Crosses per 90` | 3.7373444423 |
| `Accurate crosses, %` | 33.4134773876 |
| `Touches in box per 90` | 3.77737044885 |
| `Yellow cards per 90` | 0.183100558659 |
| `trend_padj_interceptions` | -1.18 |
| `trend_aerial_won_pct` | -5.375 |
| `trend_progressive_passes` | -2.7325 |
| `trend_xa` | -0.0575 |
| `trend_defensive_duels_won_pct` | -2.78 |
| `minutes_share_trend_horizon` | 0.175081699346 |
| `mv_recent_change_horizon` | 0 |
| `mv_vs_prior_peak_horizon` | 0 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

