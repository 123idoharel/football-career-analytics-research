# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `459567` |
| player | T. Lamptey |
| position | DEF |
| horizon | RS1_2 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.252422869997 |
| p(Elite) | 0.0620720380061 |
| p(Superstar) | 0.685505091997 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (30 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 18.748802 |
| `height_cm` | 163 |
| `minutes_share_horizon` | 0.237281 |
| `mv_log_last_horizon` | 16.705882 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 13.997833 |
| `inj_days_out_horizon` | 213 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 5.63441158349 |
| `PAdj Sliding tackles` | 1.01366605052 |
| `Defensive duels per 90` | 7.64918052988 |
| `Defensive duels won, %` | 51.4497404512 |
| `Aerial duels won, %` | 31.4386326524 |
| `Passes per 90` | 33.2712322859 |
| `Accurate passes, %` | 78.1644815452 |
| `Progressive passes per 90` | 5.93298213185 |
| `Accurate progressive passes, %` | 66.3533472666 |
| `Long passes per 90` | 2.27341343192 |
| `Accurate long passes, %` | 34.148527136 |
| `Goals per 90` | 0.0528465804067 |
| `xG per 90` | 0.0628465804067 |
| `xA per 90` | 0.11651263093 |
| `Crosses per 90` | 3.54882316697 |
| `Yellow cards per 90` | 0.275871842267 |
| `trend_padj_interceptions` | 0.28 |
| `trend_aerial_won_pct` | 26.79 |
| `trend_progressive_passes` | 1.64 |
| `trend_defensive_duels_won_pct` | 2.44 |
| `mv_recent_change_horizon` | 0.810930216216 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

