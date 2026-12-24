# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `453104` |
| player | J. Frimpong |
| position | DEF |
| horizon | RS1_2 |
| algorithm | MLP |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.212089627981 |
| p(Elite) | 0.183560937643 |
| p(Superstar) | 0.604349434376 |
| SHAP drivers | `xA per 90(-0.282021); age_at_first_observed_rs(-0.21728); trend_aerial_won_pct(-0.163888)` |

## Feature values, that dataset's final selected set (30 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 19.556468 |
| `height_cm` | 172 |
| `minutes_share_horizon` | 0.429248 |
| `mv_log_last_horizon` | 16.811243 |
| `prior_paid_transfers_horizon` | 2 |
| `prior_max_paid_transfer_fee_log_horizon` | 16.213406 |
| `inj_days_out_horizon` | 53 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 5.23669585078 |
| `PAdj Sliding tackles` | 0.09052912067 |
| `Defensive duels per 90` | 6.4439969547 |
| `Defensive duels won, %` | 63.2998904325 |
| `Aerial duels won, %` | 40.0094666494 |
| `Passes per 90` | 41.3138180434 |
| `Accurate passes, %` | 81.2635174613 |
| `Progressive passes per 90` | 7.3312790255 |
| `Accurate progressive passes, %` | 61.6823506083 |
| `Long passes per 90` | 2.67317472402 |
| `Accurate long passes, %` | 35.9019984108 |
| `Goals per 90` | 0.0329196802436 |
| `xG per 90` | 0.0464598401218 |
| `xA per 90` | 0.151770079939 |
| `Crosses per 90` | 3.11675295013 |
| `Yellow cards per 90` | 0.239379520365 |
| `trend_padj_interceptions` | 1.77 |
| `trend_aerial_won_pct` | 17.46 |
| `trend_progressive_passes` | -2.38 |
| `trend_defensive_duels_won_pct` | 4.78 |
| `mv_recent_change_horizon` | 0.69314718056 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

