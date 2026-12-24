# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `318347` |
| player | B. Sosa |
| position | DEF |
| horizon | RS1_2 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.0881982608372 |
| p(Elite) | 0.325126376835 |
| p(Superstar) | 0.586675362328 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (30 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 20.440794 |
| `height_cm` | 187 |
| `minutes_share_horizon` | 0.45817 |
| `mv_log_last_horizon` | 16.588099 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 15.60727 |
| `inj_days_out_horizon` | 182 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 5.87036733238 |
| `PAdj Sliding tackles` | 0.654172610556 |
| `Defensive duels per 90` | 4.68369828816 |
| `Defensive duels won, %` | 55.4773218945 |
| `Aerial duels won, %` | 44.8782228121 |
| `Passes per 90` | 42.7226248217 |
| `Accurate passes, %` | 74.3813147176 |
| `Progressive passes per 90` | 9.82191155492 |
| `Accurate progressive passes, %` | 75.4926536202 |
| `Long passes per 90` | 3.94595577746 |
| `Accurate long passes, %` | 43.0882571495 |
| `Goals per 90` | 0 |
| `xG per 90` | 0.04 |
| `xA per 90` | 0.241312410842 |
| `Crosses per 90` | 6.70687945792 |
| `Yellow cards per 90` | 0.157086305278 |
| `trend_padj_interceptions` | -0.13 |
| `trend_aerial_won_pct` | 10.53 |
| `trend_progressive_passes` | -4.76 |
| `trend_defensive_duels_won_pct` | 9.78 |
| `mv_recent_change_horizon` | 1.38629436112 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

