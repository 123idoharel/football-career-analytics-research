# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `290253` |
| player | Rúben Dias |
| position | DEF |
| horizon | RS1_2 |
| algorithm | MLP |
| true class | **Superstar** |
| predicted class | **Regular** |
| p(Regular) | 0.694392263889 |
| p(Elite) | 0.305417567492 |
| p(Superstar) | 0.000190148697584 |
| SHAP drivers | `prior_max_paid_transfer_fee_log_horizon(-0.0258413); trend_defensive_duels_won_pct(+0.0205857); mv_log_last_horizon(+0.0193587)` |

## Feature values, that dataset's final selected set (30 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 20.131417 |
| `height_cm` | 187 |
| `minutes_share_horizon` | 0.871242 |
| `mv_log_last_horizon` | 17.281246 |
| `prior_paid_transfers_horizon` | 0 |
| `prior_max_paid_transfer_fee_log_horizon` | 0 |
| `inj_days_out_horizon` | 40 |
| `tier1_minutes_share_horizon` | 0 |
| `PAdj Interceptions` | 5.7600243811 |
| `PAdj Sliding tackles` | 0.808529632408 |
| `Defensive duels per 90` | 5.43561327832 |
| `Defensive duels won, %` | 65.8362727269 |
| `Aerial duels won, %` | 53.4333666997 |
| `Passes per 90` | 51.4300975244 |
| `Accurate passes, %` | 89.0364859155 |
| `Progressive passes per 90` | 10.266596024 |
| `Accurate progressive passes, %` | 80.7547614268 |
| `Long passes per 90` | 6.24862715679 |
| `Accurate long passes, %` | 49.7285599778 |
| `Goals per 90` | 0.102867591898 |
| `xG per 90` | 0.08 |
| `xA per 90` | 0.01 |
| `Crosses per 90` | 0.222867591898 |
| `Yellow cards per 90` | 0.239951237809 |
| `trend_padj_interceptions` | -0.07 |
| `trend_aerial_won_pct` | 5.3 |
| `trend_progressive_passes` | 1.57 |
| `trend_defensive_duels_won_pct` | -13.77 |
| `mv_recent_change_horizon` | 0.374693449441 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

