# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `419549` |
| player | D. Zagadou |
| position | DEF |
| horizon | RS1_2 |
| algorithm | XGB |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.0305446647108 |
| p(Elite) | 0.063137345016 |
| p(Superstar) | 0.906317949295 |
| SHAP drivers | `mv_log_last_horizon(-0.222497); age_at_first_observed_rs(-0.147933); Progressive passes per 90(-0.125537)` |

## Feature values, that dataset's final selected set (30 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 18.078029 |
| `height_cm` | 196 |
| `minutes_share_horizon` | 0.33366 |
| `mv_log_last_horizon` | 17.147715 |
| `prior_paid_transfers_horizon` | 0 |
| `prior_max_paid_transfer_fee_log_horizon` | 0 |
| `inj_days_out_horizon` | 167 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 11.7472771792 |
| `PAdj Sliding tackles` | 0.118824681685 |
| `Defensive duels per 90` | 5.33037218413 |
| `Defensive duels won, %` | 67.7712745507 |
| `Aerial duels won, %` | 62.2073063965 |
| `Passes per 90` | 61.7944074437 |
| `Accurate passes, %` | 89.3725343969 |
| `Progressive passes per 90` | 10.5815768854 |
| `Accurate progressive passes, %` | 74.9999944186 |
| `Long passes per 90` | 3.52536728697 |
| `Accurate long passes, %` | 42.5045377563 |
| `Goals per 90` | 0.13 |
| `xG per 90` | 0.123202742409 |
| `xA per 90` | 0.0033986287953 |
| `Crosses per 90` | 0.574368266405 |
| `Yellow cards per 90` | 0.178237022527 |
| `trend_padj_interceptions` | -6.73 |
| `trend_aerial_won_pct` | 6.6 |
| `trend_progressive_passes` | 1.29 |
| `trend_defensive_duels_won_pct` | 8.72 |
| `mv_recent_change_horizon` | 1.72276659774 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

