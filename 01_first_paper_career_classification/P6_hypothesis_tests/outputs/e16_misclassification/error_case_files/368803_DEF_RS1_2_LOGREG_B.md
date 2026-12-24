# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `368803` |
| player | N. Mukiele |
| position | DEF |
| horizon | RS1_2 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.0215419707204 |
| p(Elite) | 0.181181445686 |
| p(Superstar) | 0.797276583593 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (30 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 18.663929 |
| `height_cm` | 187 |
| `minutes_share_horizon` | 0.65117 |
| `mv_log_last_horizon` | 16.454568 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 14.220976 |
| `inj_days_out_horizon` | 0 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 7.35702290076 |
| `PAdj Sliding tackles` | 1.27770094297 |
| `Defensive duels per 90` | 8.46359227661 |
| `Defensive duels won, %` | 66.1114205647 |
| `Aerial duels won, %` | 60.2201520273 |
| `Passes per 90` | 45.0418679838 |
| `Accurate passes, %` | 78.7357726623 |
| `Progressive passes per 90` | 12.4063493489 |
| `Accurate progressive passes, %` | 81.2726587701 |
| `Long passes per 90` | 5.09080377189 |
| `Accurate long passes, %` | 54.7681977416 |
| `Goals per 90` | 0 |
| `xG per 90` | 0.03 |
| `xA per 90` | 0.0467624607095 |
| `Crosses per 90` | 3.13259541985 |
| `Yellow cards per 90` | 0.139856308936 |
| `trend_padj_interceptions` | -4.25 |
| `trend_aerial_won_pct` | 6.62 |
| `trend_progressive_passes` | 2.85 |
| `trend_defensive_duels_won_pct` | -0.87 |
| `mv_recent_change_horizon` | 2.23359222151 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

