# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `271261` |
| player | A. Diallo |
| position | DEF |
| horizon | RS1_5 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.254097859869 |
| p(Elite) | 0.217314856471 |
| p(Superstar) | 0.52858728366 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (39 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 21.158111 |
| `height_cm` | 186 |
| `minutes_share_horizon` | 0.570736 |
| `minutes_per_appearance_horizon` | 84.1429 |
| `weakest_season_minutes_share_horizon` | 0.272222 |
| `mv_log_last_horizon` | 16.705882 |
| `prior_paid_transfers_horizon` | 3 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.281246 |
| `inj_days_out_horizon` | 299 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 5.510270515 |
| `PAdj Sliding tackles` | 0.29866893039 |
| `Defensive duels per 90` | 6.89733220147 |
| `Defensive duels won, %` | 65.1411209012 |
| `Shots blocked per 90` | 0.378162988115 |
| `Aerial duels per 90` | 3.49363214488 |
| `Aerial duels won, %` | 52.475918071 |
| `Passes per 90` | 56.6725093379 |
| `Accurate passes, %` | 89.3059762493 |
| `Progressive passes per 90` | 10.4495415959 |
| `Accurate progressive passes, %` | 78.1680031585 |
| `Accurate long passes, %` | 53.9637117301 |
| `Progressive runs per 90` | 1.68833616299 |
| `Goals per 90` | 0.0314861346916 |
| `xG per 90` | 0.065558573854 |
| `xA per 90` | 0.0216864742501 |
| `Crosses per 90` | 0.905876627051 |
| `Accurate crosses, %` | 41.5708574584 |
| `Touches in box per 90` | 0.570516129032 |
| `Yellow cards per 90` | 0.133735144312 |
| `trend_padj_interceptions` | -1.3875 |
| `trend_aerial_won_pct` | 10.455 |
| `trend_progressive_passes` | -1.49 |
| `trend_xa` | 0.0325 |
| `trend_defensive_duels_won_pct` | -6.5275 |
| `minutes_share_trend_horizon` | -0.382358469704 |
| `mv_recent_change_horizon` | -0.328504066972 |
| `mv_vs_prior_peak_horizon` | -0.664976303593 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

