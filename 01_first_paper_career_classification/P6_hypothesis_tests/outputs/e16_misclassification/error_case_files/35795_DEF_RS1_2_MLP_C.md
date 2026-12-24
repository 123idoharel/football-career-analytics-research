# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `35795` |
| player | D. Alaba |
| position | DEF |
| horizon | RS1_2 |
| algorithm | MLP |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.17626298964 |
| p(Elite) | 0.823721766472 |
| p(Superstar) | 1.52514203364e-05 |
| SHAP drivers | `Defensive duels per 90(-0.0244465); trend_progressive_passes(-0.0241835); Accurate progressive passes, %(+0.0201903)` |

## Feature values, that dataset's final selected set (30 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 23.017112 |
| `height_cm` | 180 |
| `minutes_share_horizon` | 0.843301 |
| `mv_log_last_horizon` | 17.453097 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 11.918397 |
| `inj_days_out_horizon` | 65 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 7.87669831428 |
| `PAdj Sliding tackles` | 0.300635535749 |
| `Defensive duels per 90` | 3.99408641736 |
| `Defensive duels won, %` | 69.0003852042 |
| `Aerial duels won, %` | 49.2566590926 |
| `Passes per 90` | 71.606506491 |
| `Accurate passes, %` | 90.6950500548 |
| `Progressive passes per 90` | 12.5416140283 |
| `Accurate progressive passes, %` | 87.2067841452 |
| `Long passes per 90` | 4.23931989924 |
| `Accurate long passes, %` | 59.6720848681 |
| `Goals per 90` | 0.0903972098431 |
| `xG per 90` | 0.0601588839372 |
| `xA per 90` | 0.0953574888587 |
| `Crosses per 90` | 2.75671769037 |
| `Yellow cards per 90` | 0.0498411160628 |
| `trend_padj_interceptions` | -2.09 |
| `trend_aerial_won_pct` | -6.45 |
| `trend_progressive_passes` | -3.37 |
| `trend_defensive_duels_won_pct` | 4.76 |
| `mv_recent_change_horizon` | -0.169076330044 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

