# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `19106` |
| player | Juan Mata |
| position | MID |
| horizon | RS1_3 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.279318610245 |
| p(Elite) | 0.12070020562 |
| p(Superstar) | 0.599981184135 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (38 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 27.173169 |
| `height_cm` | 170 |
| `minutes_share_horizon` | 0.658285 |
| `minutes_per_appearance_horizon` | 74.2198 |
| `weakest_season_minutes_share_horizon` | 0.49386 |
| `mv_log_last_horizon` | 17.216708 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.616155 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 53.0217441516 |
| `Accurate passes, %` | 88.0885724969 |
| `Progressive passes per 90` | 6.95474829731 |
| `Long passes per 90` | 3.10560260586 |
| `Accurate long passes, %` | 63.5197844506 |
| `Passes to penalty area per 90` | 3.79639176784 |
| `Crosses per 90` | 2.61166419899 |
| `xA per 90` | 0.172429671306 |
| `Assists per 90` | 0.148973941368 |
| `Smart passes per 90` | 1.92988747409 |
| `Dribbles per 90` | 2.23612673971 |
| `Successful dribbles, %` | 50.5980877453 |
| `Progressive runs per 90` | 0.828165531537 |
| `xG per 90` | 0.235538939887 |
| `Non-penalty goals per 90` | 0.186527983417 |
| `Shots per 90` | 1.58892508143 |
| `Defensive duels per 90` | 4.40028131478 |
| `Defensive duels won, %` | 51.5175429466 |
| `PAdj Interceptions` | 3.20259253776 |
| `PAdj Sliding tackles` | 0.266421379923 |
| `Aerial duels per 90` | 0.864431448031 |
| `Aerial duels won, %` | 21.53521512 |
| `Yellow cards per 90` | 0.119585430856 |
| `trend_progressive_passes` | 0.255 |
| `trend_xa` | 0.055 |
| `trend_xg` | -0.095 |
| `trend_padj_interceptions` | -0.205 |
| `minutes_share_trend_horizon` | -0.101023391813 |
| `mv_vs_prior_peak_horizon` | -0.032789822823 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

