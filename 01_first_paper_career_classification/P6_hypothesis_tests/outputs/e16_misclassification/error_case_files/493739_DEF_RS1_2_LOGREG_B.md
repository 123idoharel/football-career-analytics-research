# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `493739` |
| player | M. Bard |
| position | DEF |
| horizon | RS1_2 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.106325463711 |
| p(Elite) | 0.183817980785 |
| p(Superstar) | 0.709856555504 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (30 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 19.649555 |
| `height_cm` | 173 |
| `minutes_share_horizon` | 0.475146 |
| `mv_log_last_horizon` | 16.012735 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 14.914123 |
| `inj_days_out_horizon` | 62 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 7.27384 |
| `PAdj Sliding tackles` | 0.178144615385 |
| `Defensive duels per 90` | 7.47485538462 |
| `Defensive duels won, %` | 63.7042325409 |
| `Aerial duels won, %` | 54.9519691187 |
| `Passes per 90` | 51.8112276923 |
| `Accurate passes, %` | 82.2010178085 |
| `Progressive passes per 90` | 9.33544923077 |
| `Accurate progressive passes, %` | 72.9981842018 |
| `Long passes per 90` | 3.65848307692 |
| `Accurate long passes, %` | 42.4243740197 |
| `Goals per 90` | 0.0593815384615 |
| `xG per 90` | 0.0284830769231 |
| `xA per 90` | 0.0539323076923 |
| `Crosses per 90` | 3.07175076923 |
| `Yellow cards per 90` | 0.0848307692308 |
| `trend_padj_interceptions` | -2.86 |
| `trend_aerial_won_pct` | 4.1 |
| `trend_progressive_passes` | 0.03 |
| `trend_defensive_duels_won_pct` | 0.69 |
| `mv_recent_change_horizon` | 0.587786664902 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

