# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `74231` |
| player | K. Vogt |
| position | DEF |
| horizon | RS1_3 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.20385849649 |
| p(Elite) | 0.374367898835 |
| p(Superstar) | 0.421773604676 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (36 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 23.770021 |
| `height_cm` | 194 |
| `minutes_share_horizon` | 0.781481 |
| `weakest_season_minutes_share_horizon` | 0.500654 |
| `mv_log_last_horizon` | 16.300417 |
| `prior_paid_transfers_horizon` | 3 |
| `prior_max_paid_transfer_fee_log_horizon` | 14.914123 |
| `inj_days_out_horizon` | 44 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 7.48549763033 |
| `PAdj Sliding tackles` | 0.386409255645 |
| `Defensive duels per 90` | 5.24127125732 |
| `Defensive duels won, %` | 62.9167969686 |
| `Aerial duels per 90` | 2.80063562866 |
| `Aerial duels won, %` | 53.8145154431 |
| `Passes per 90` | 62.2507666574 |
| `Accurate passes, %` | 90.2868287523 |
| `Progressive passes per 90` | 12.2101338166 |
| `Accurate progressive passes, %` | 83.3527770125 |
| `Long passes per 90` | 6.81332868693 |
| `Accurate long passes, %` | 61.3266833365 |
| `Progressive runs per 90` | 0.579261221076 |
| `Goals per 90` | 0 |
| `xG per 90` | 0.0204990242543 |
| `xA per 90` | 0.0167270699749 |
| `Crosses per 90` | 0.211516587678 |
| `Accurate crosses, %` | 40.7666781774 |
| `Touches in box per 90` | 0.263972679119 |
| `Yellow cards per 90` | 0.239146919431 |
| `trend_padj_interceptions` | 0.24 |
| `trend_progressive_passes` | 1.585 |
| `trend_xa` | 0 |
| `trend_defensive_duels_won_pct` | 6.465 |
| `minutes_share_trend_horizon` | 0.266993464052 |
| `mv_vs_prior_peak_horizon` | 0.69314718056 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

