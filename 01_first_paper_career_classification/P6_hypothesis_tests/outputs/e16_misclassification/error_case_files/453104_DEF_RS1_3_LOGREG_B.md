# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `453104` |
| player | J. Frimpong |
| position | DEF |
| horizon | RS1_3 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.143777972179 |
| p(Elite) | 0.276522481428 |
| p(Superstar) | 0.579699546393 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (36 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 19.556468 |
| `height_cm` | 172 |
| `minutes_share_horizon` | 0.597821 |
| `weakest_season_minutes_share_horizon` | 0.151961 |
| `mv_log_last_horizon` | 17.50439 |
| `prior_paid_transfers_horizon` | 2 |
| `prior_max_paid_transfer_fee_log_horizon` | 16.213406 |
| `inj_days_out_horizon` | 53 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 4.7014595481 |
| `PAdj Sliding tackles` | 0.168451166181 |
| `Defensive duels per 90` | 6.03528425656 |
| `Defensive duels won, %` | 62.7719290591 |
| `Aerial duels per 90` | 1.74018768222 |
| `Aerial duels won, %` | 39.6274387837 |
| `Passes per 90` | 35.9474526239 |
| `Accurate passes, %` | 80.7041086322 |
| `Progressive passes per 90` | 5.82399963557 |
| `Accurate progressive passes, %` | 61.1250083239 |
| `Long passes per 90` | 2.09806851312 |
| `Accurate long passes, %` | 41.401727493 |
| `Progressive runs per 90` | 4.52475765306 |
| `Goals per 90` | 0.146087827988 |
| `xG per 90` | 0.131716472303 |
| `xA per 90` | 0.161273688047 |
| `Crosses per 90` | 2.9047048105 |
| `Accurate crosses, %` | 37.8550259582 |
| `Touches in box per 90` | 2.86691144315 |
| `Yellow cards per 90` | 0.18235787172 |
| `trend_padj_interceptions` | -0.455 |
| `trend_progressive_passes` | -3.66 |
| `trend_xa` | 0.015 |
| `trend_defensive_duels_won_pct` | 0.37 |
| `minutes_share_trend_horizon` | 0.505718954248 |
| `mv_vs_prior_peak_horizon` | 0.69314718056 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

