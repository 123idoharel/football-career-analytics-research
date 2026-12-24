# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `170341` |
| player | J. Draxler |
| position | MID |
| horizon | RS1_5 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.114031645299 |
| p(Elite) | 0.333040654399 |
| p(Superstar) | 0.552927700302 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (38 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 21.776865 |
| `height_cm` | 185 |
| `minutes_share_horizon` | 0.456561 |
| `minutes_per_appearance_horizon` | 68.4841 |
| `weakest_season_minutes_share_horizon` | 0.291667 |
| `mv_log_last_horizon` | 16.993564 |
| `prior_paid_transfers_horizon` | 2 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.576711 |
| `inj_days_out_horizon` | 239 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 51.8577262719 |
| `Accurate passes, %` | 88.8787945727 |
| `Progressive passes per 90` | 6.68323212423 |
| `Long passes per 90` | 2.54263529957 |
| `Accurate long passes, %` | 69.6720792602 |
| `Passes to penalty area per 90` | 3.3182106849 |
| `Crosses per 90` | 1.13899524858 |
| `xA per 90` | 0.203951790474 |
| `Assists per 90` | 0.261236527987 |
| `Smart passes per 90` | 2.21031637501 |
| `Dribbles per 90` | 4.44147525785 |
| `Successful dribbles, %` | 56.1006912997 |
| `Progressive runs per 90` | 2.02357978908 |
| `Non-penalty goals per 90` | 0.176833932089 |
| `Shots per 90` | 1.62713987716 |
| `Defensive duels per 90` | 4.06639935103 |
| `PAdj Interceptions` | 3.52283462742 |
| `PAdj Sliding tackles` | 0.391840305945 |
| `Aerial duels per 90` | 1.82426700661 |
| `Aerial duels won, %` | 43.9974026401 |
| `Yellow cards per 90` | 0.198407694982 |
| `trend_progressive_passes` | -0.489261176471 |
| `trend_xa` | -0.0375 |
| `trend_xg` | -0.0276152941176 |
| `trend_padj_interceptions` | 1.48052352941 |
| `minutes_share_trend_horizon` | -0.22771315885 |
| `mv_recent_change_horizon` | -0.377294231141 |
| `mv_vs_prior_peak_horizon` | -0.377294231141 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

