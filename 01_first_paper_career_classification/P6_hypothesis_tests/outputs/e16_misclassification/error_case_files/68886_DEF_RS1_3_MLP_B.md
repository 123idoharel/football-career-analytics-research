# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `68886` |
| player | D. Blind |
| position | DEF |
| horizon | RS1_3 |
| algorithm | MLP |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.000192932217033 |
| p(Elite) | 0.165354341269 |
| p(Superstar) | 0.834452629089 |
| SHAP drivers | `mv_log_last_horizon(-0.212109); Accurate progressive passes, %(-0.182483); minutes_share_horizon(-0.108507)` |

## Feature values, that dataset's final selected set (36 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 25.311431 |
| `height_cm` | 180 |
| `minutes_share_horizon` | 0.816862 |
| `weakest_season_minutes_share_horizon` | 0.573392 |
| `mv_log_last_horizon` | 16.993564 |
| `prior_paid_transfers_horizon` | 2 |
| `prior_max_paid_transfer_fee_log_horizon` | 16.677711 |
| `inj_days_out_horizon` | 0 |
| `tier1_minutes_share_horizon` | 0.627729 |
| `PAdj Interceptions` | 8.60804438611 |
| `PAdj Sliding tackles` | 0.448047965637 |
| `Defensive duels per 90` | 8.88165016108 |
| `Defensive duels won, %` | 71.5847019209 |
| `Aerial duels per 90` | 3.39408781768 |
| `Aerial duels won, %` | 44.9374496807 |
| `Passes per 90` | 60.2841224198 |
| `Accurate passes, %` | 87.9734249103 |
| `Progressive passes per 90` | 16.8930056079 |
| `Accurate progressive passes, %` | 85.4380734972 |
| `Long passes per 90` | 7.45248657678 |
| `Accurate long passes, %` | 54.8995104587 |
| `Progressive runs per 90` | 1.027600525 |
| `Goals per 90` | 0.075629399833 |
| `xG per 90` | 0.0530748120749 |
| `xA per 90` | 0.0824412361293 |
| `Crosses per 90` | 1.21422861234 |
| `Accurate crosses, %` | 30.094777501 |
| `Touches in box per 90` | 0.504714234578 |
| `Yellow cards per 90` | 0.0407457343992 |
| `trend_padj_interceptions` | 0.94 |
| `trend_progressive_passes` | 3.445 |
| `trend_xa` | -0.03 |
| `trend_defensive_duels_won_pct` | -0.57 |
| `minutes_share_trend_horizon` | 0.143128654971 |
| `mv_vs_prior_peak_horizon` | 0.0870113769896 |
| `tier_direction_horizon` | -1 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

