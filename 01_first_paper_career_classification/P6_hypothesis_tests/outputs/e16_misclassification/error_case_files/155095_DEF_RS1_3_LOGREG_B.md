# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `155095` |
| player | L. Kurzawa |
| position | DEF |
| horizon | RS1_3 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.183907211402 |
| p(Elite) | 0.379505996563 |
| p(Superstar) | 0.436586792035 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (36 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 22.819986 |
| `height_cm` | 182 |
| `minutes_share_horizon` | 0.484113 |
| `weakest_season_minutes_share_horizon` | 0.466374 |
| `mv_log_last_horizon` | 16.811243 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.034386 |
| `inj_days_out_horizon` | 135 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 8.08248641031 |
| `PAdj Sliding tackles` | 0.45577410912 |
| `Defensive duels per 90` | 6.93836118381 |
| `Defensive duels won, %` | 65.7984620652 |
| `Aerial duels per 90` | 3.89781155627 |
| `Aerial duels won, %` | 57.6711463795 |
| `Passes per 90` | 50.1931830079 |
| `Accurate passes, %` | 87.1116308522 |
| `Progressive passes per 90` | 7.86493456815 |
| `Accurate progressive passes, %` | 83.6401894375 |
| `Long passes per 90` | 1.6700161063 |
| `Accurate long passes, %` | 48.9152122069 |
| `Progressive runs per 90` | 1.48328769881 |
| `Goals per 90` | 0.144958727602 |
| `xG per 90` | 0.121753573586 |
| `xA per 90` | 0.117080732837 |
| `Crosses per 90` | 2.93874572176 |
| `Accurate crosses, %` | 35.1866832274 |
| `Touches in box per 90` | 2.26424602376 |
| `Yellow cards per 90` | 0.125703644051 |
| `trend_padj_interceptions` | -0.845 |
| `trend_progressive_passes` | -2.14 |
| `trend_xa` | -0.12 |
| `trend_defensive_duels_won_pct` | -4.275 |
| `minutes_share_trend_horizon` | 0.0527777777778 |
| `mv_vs_prior_peak_horizon` | -0.0953101798043 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

