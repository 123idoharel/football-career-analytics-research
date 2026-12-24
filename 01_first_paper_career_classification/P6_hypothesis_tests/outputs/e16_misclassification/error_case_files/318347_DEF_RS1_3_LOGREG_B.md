# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `318347` |
| player | B. Sosa |
| position | DEF |
| horizon | RS1_3 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.119314973281 |
| p(Elite) | 0.180398486626 |
| p(Superstar) | 0.700286540093 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (36 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 20.440794 |
| `height_cm` | 187 |
| `minutes_share_horizon` | 0.596078 |
| `weakest_season_minutes_share_horizon` | 0.214052 |
| `mv_log_last_horizon` | 16.951005 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 15.60727 |
| `inj_days_out_horizon` | 228 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 5.75804641813 |
| `PAdj Sliding tackles` | 0.569250730994 |
| `Defensive duels per 90` | 4.40885416667 |
| `Defensive duels won, %` | 59.7022215894 |
| `Aerial duels per 90` | 2.0062244152 |
| `Aerial duels won, %` | 45.0838823071 |
| `Passes per 90` | 44.58875 |
| `Accurate passes, %` | 76.3912711573 |
| `Progressive passes per 90` | 9.91849415205 |
| `Accurate progressive passes, %` | 78.6092698382 |
| `Long passes per 90` | 3.81628289474 |
| `Accurate long passes, %` | 49.572602628 |
| `Progressive runs per 90` | 2.3836750731 |
| `Goals per 90` | 0.0146271929825 |
| `xG per 90` | 0.0351242690058 |
| `xA per 90` | 0.250423976608 |
| `Crosses per 90` | 6.02092288012 |
| `Accurate crosses, %` | 40.4384800778 |
| `Touches in box per 90` | 1.25038377193 |
| `Yellow cards per 90` | 0.143879751462 |
| `trend_padj_interceptions` | -0.265 |
| `trend_progressive_passes` | -1.07 |
| `trend_xa` | 0.04 |
| `trend_defensive_duels_won_pct` | 10.88 |
| `minutes_share_trend_horizon` | 0.413725490196 |
| `mv_vs_prior_peak_horizon` | 0.362905493689 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

