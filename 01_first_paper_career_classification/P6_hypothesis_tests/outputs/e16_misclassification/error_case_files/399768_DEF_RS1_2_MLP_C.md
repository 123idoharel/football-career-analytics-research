# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `399768` |
| player | M. de Ligt |
| position | DEF |
| horizon | RS1_2 |
| algorithm | MLP |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.0282659828663 |
| p(Elite) | 0.970862030983 |
| p(Superstar) | 0.000871953554451 |
| SHAP drivers | `trend_progressive_passes(-0.0646555); mv_recent_change_horizon(+0.0538768); prior_max_paid_transfer_fee_log_horizon(-0.049283)` |

## Feature values, that dataset's final selected set (30 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 16.887064 |
| `height_cm` | 189 |
| `minutes_share_horizon` | 0.555708 |
| `mv_log_last_horizon` | 17.50439 |
| `prior_paid_transfers_horizon` | 0 |
| `prior_max_paid_transfer_fee_log_horizon` | 0 |
| `inj_days_out_horizon` | 12 |
| `tier1_minutes_share_horizon` | 0 |
| `PAdj Interceptions` | 8.56587784169 |
| `PAdj Sliding tackles` | 0.968890714873 |
| `Defensive duels per 90` | 5.56813201863 |
| `Defensive duels won, %` | 76.10605467 |
| `Aerial duels won, %` | 59.6951650783 |
| `Passes per 90` | 58.3010627225 |
| `Accurate passes, %` | 90.9118910389 |
| `Progressive passes per 90` | 10.3550451931 |
| `Accurate progressive passes, %` | 77.8594241987 |
| `Long passes per 90` | 5.20353053958 |
| `Accurate long passes, %` | 60.1914893866 |
| `Goals per 90` | 0.124741166804 |
| `xG per 90` | 0.121654341276 |
| `xA per 90` | 0.00834565872364 |
| `Crosses per 90` | 0.0500739523418 |
| `Yellow cards per 90` | 0.200295809367 |
| `trend_padj_interceptions` | -0.64 |
| `trend_aerial_won_pct` | -14.91 |
| `trend_progressive_passes` | -4.02 |
| `trend_defensive_duels_won_pct` | -3.54 |
| `mv_recent_change_horizon` | 2.07944154168 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

