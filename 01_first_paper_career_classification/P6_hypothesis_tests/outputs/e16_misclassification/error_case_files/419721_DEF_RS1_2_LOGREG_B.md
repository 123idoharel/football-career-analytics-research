# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `419721` |
| player | L. Pellegrini |
| position | DEF |
| horizon | RS1_2 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.308284117254 |
| p(Elite) | 0.22528124747 |
| p(Superstar) | 0.466434635276 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (30 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 19.318275 |
| `height_cm` | 178 |
| `minutes_share_horizon` | 0.468567 |
| `mv_log_last_horizon` | 16.4182 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 16.942271 |
| `inj_days_out_horizon` | 48 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 4.80052418097 |
| `PAdj Sliding tackles` | 0.586879875195 |
| `Defensive duels per 90` | 7.74894851794 |
| `Defensive duels won, %` | 56.1616997847 |
| `Aerial duels won, %` | 43.7405218567 |
| `Passes per 90` | 38.3065897036 |
| `Accurate passes, %` | 72.4335622992 |
| `Progressive passes per 90` | 9.09865834633 |
| `Accurate progressive passes, %` | 68.2097098062 |
| `Long passes per 90` | 6.12273946958 |
| `Accurate long passes, %` | 51.8379217648 |
| `Goals per 90` | 0 |
| `xG per 90` | 0.0163556942278 |
| `xA per 90` | 0.12 |
| `Crosses per 90` | 5.14227457098 |
| `Yellow cards per 90` | 0.421778471139 |
| `trend_padj_interceptions` | -0.66 |
| `trend_aerial_won_pct` | 19.82 |
| `trend_progressive_passes` | -0.6 |
| `trend_defensive_duels_won_pct` | -1.08 |
| `mv_recent_change_horizon` | 0.99325177301 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

