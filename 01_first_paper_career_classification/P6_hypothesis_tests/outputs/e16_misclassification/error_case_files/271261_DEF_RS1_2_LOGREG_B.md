# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `271261` |
| player | A. Diallo |
| position | DEF |
| horizon | RS1_2 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.100088388249 |
| p(Elite) | 0.397868618482 |
| p(Superstar) | 0.502042993269 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (30 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 21.158111 |
| `height_cm` | 186 |
| `minutes_share_horizon` | 0.825327 |
| `mv_log_last_horizon` | 17.370859 |
| `prior_paid_transfers_horizon` | 2 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.147715 |
| `inj_days_out_horizon` | 157 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 5.44156008711 |
| `PAdj Sliding tackles` | 0.271088893288 |
| `Defensive duels per 90` | 6.96712730152 |
| `Defensive duels won, %` | 65.7282288633 |
| `Aerial duels won, %` | 53.906187354 |
| `Passes per 90` | 50.2149138784 |
| `Accurate passes, %` | 86.4096521351 |
| `Progressive passes per 90` | 10.5824509998 |
| `Accurate progressive passes, %` | 75.9265804622 |
| `Long passes per 90` | 5.70032072857 |
| `Accurate long passes, %` | 52.1860440909 |
| `Goals per 90` | 0.0550742427242 |
| `xG per 90` | 0.0749752524253 |
| `xA per 90` | 0.0199505048505 |
| `Crosses per 90` | 0.945222728173 |
| `Yellow cards per 90` | 0.110346466046 |
| `trend_padj_interceptions` | 1.39 |
| `trend_aerial_won_pct` | -4.74 |
| `trend_progressive_passes` | 1.03 |
| `trend_defensive_duels_won_pct` | 5.12 |
| `mv_recent_change_horizon` | 1.0704414117 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

