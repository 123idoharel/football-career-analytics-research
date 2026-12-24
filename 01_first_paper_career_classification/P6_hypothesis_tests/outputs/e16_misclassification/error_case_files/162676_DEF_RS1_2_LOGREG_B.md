# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `162676` |
| player | D. Rugani |
| position | DEF |
| horizon | RS1_2 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.136294150182 |
| p(Elite) | 0.182221327943 |
| p(Superstar) | 0.681484521875 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (30 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 20.922656 |
| `height_cm` | 190 |
| `minutes_share_horizon` | 0.35 |
| `mv_log_last_horizon` | 16.648724 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 15.201805 |
| `inj_days_out_horizon` | 55 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 6.75549707602 |
| `PAdj Sliding tackles` | 0.313274853801 |
| `Defensive duels per 90` | 7.02964912281 |
| `Defensive duels won, %` | 68.4486079014 |
| `Aerial duels won, %` | 65.6557667651 |
| `Passes per 90` | 58.0416374269 |
| `Accurate passes, %` | 91.70788061 |
| `Progressive passes per 90` | 10.7902339181 |
| `Accurate progressive passes, %` | 81.8805387696 |
| `Long passes per 90` | 4.69988304094 |
| `Accurate long passes, %` | 55.1940822218 |
| `Goals per 90` | 0.0767251461988 |
| `xG per 90` | 0.0339766081871 |
| `xA per 90` | 0 |
| `Crosses per 90` | 0.113157894737 |
| `Yellow cards per 90` | 0.221520467836 |
| `trend_padj_interceptions` | 1.93 |
| `trend_aerial_won_pct` | 3.63 |
| `trend_progressive_passes` | 2.92 |
| `trend_defensive_duels_won_pct` | -5.15 |
| `mv_recent_change_horizon` | 0.268263986595 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

