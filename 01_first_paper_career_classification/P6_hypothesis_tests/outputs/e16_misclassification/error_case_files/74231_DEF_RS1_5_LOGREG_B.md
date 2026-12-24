# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `74231` |
| player | K. Vogt |
| position | DEF |
| horizon | RS1_5 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.295721121012 |
| p(Elite) | 0.321267707728 |
| p(Superstar) | 0.383011171259 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (39 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 23.770021 |
| `height_cm` | 194 |
| `minutes_share_horizon` | 0.776928 |
| `minutes_per_appearance_horizon` | 86.1377 |
| `weakest_season_minutes_share_horizon` | 0.500654 |
| `mv_log_last_horizon` | 15.761421 |
| `prior_paid_transfers_horizon` | 3 |
| `prior_max_paid_transfer_fee_log_horizon` | 14.914123 |
| `inj_days_out_horizon` | 129 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 7.64573567763 |
| `PAdj Sliding tackles` | 0.303029359805 |
| `Defensive duels per 90` | 5.4577302936 |
| `Defensive duels won, %` | 62.2740435575 |
| `Shots blocked per 90` | 0.561178598469 |
| `Aerial duels per 90` | 2.51550264995 |
| `Aerial duels won, %` | 55.1218991578 |
| `Passes per 90` | 63.0088567342 |
| `Accurate passes, %` | 90.7345922214 |
| `Progressive passes per 90` | 11.8655665853 |
| `Accurate progressive passes, %` | 81.877093107 |
| `Accurate long passes, %` | 63.2382655444 |
| `Progressive runs per 90` | 0.606057037099 |
| `Goals per 90` | 0 |
| `xG per 90` | 0.0145007150669 |
| `xA per 90` | 0.0140598973669 |
| `Crosses per 90` | 0.179490199377 |
| `Accurate crosses, %` | 53.7828297713 |
| `Touches in box per 90` | 0.257258349457 |
| `Yellow cards per 90` | 0.221202994868 |
| `trend_padj_interceptions` | 1.2475 |
| `trend_aerial_won_pct` | 2.135 |
| `trend_progressive_passes` | -2.41 |
| `trend_xa` | -0.0075 |
| `trend_defensive_duels_won_pct` | 1.3575 |
| `minutes_share_trend_horizon` | -0.0798202614379 |
| `mv_recent_change_horizon` | -0.538996500733 |
| `mv_vs_prior_peak_horizon` | -0.538996500733 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

