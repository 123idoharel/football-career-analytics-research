# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `19655` |
| player | Fernandinho |
| position | MID |
| horizon | RS1_5 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.296871819055 |
| p(Elite) | 0.249899261398 |
| p(Superstar) | 0.453228919547 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (38 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 30.157426 |
| `height_cm` | 179 |
| `minutes_share_horizon` | 0.82345 |
| `minutes_per_appearance_horizon` | 89.1203 |
| `weakest_season_minutes_share_horizon` | 0.738889 |
| `mv_log_last_horizon` | 15.894952 |
| `prior_paid_transfers_horizon` | 2 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.50439 |
| `inj_days_out_horizon` | 159 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 68.9567828989 |
| `Accurate passes, %` | 90.3797330065 |
| `Progressive passes per 90` | 11.8573261842 |
| `Long passes per 90` | 4.88802712876 |
| `Accurate long passes, %` | 58.5608715135 |
| `Passes to penalty area per 90` | 2.29870605781 |
| `Crosses per 90` | 0.52881116398 |
| `xA per 90` | 0.0584404516725 |
| `Assists per 90` | 0.0447929834529 |
| `Smart passes per 90` | 1.2200397699 |
| `Dribbles per 90` | 1.35006036503 |
| `Successful dribbles, %` | 58.771924914 |
| `Progressive runs per 90` | 1.58700589447 |
| `Non-penalty goals per 90` | 0.0650692422413 |
| `Shots per 90` | 0.996325545061 |
| `Defensive duels per 90` | 7.01282579362 |
| `PAdj Interceptions` | 8.37840494283 |
| `PAdj Sliding tackles` | 0.682109935374 |
| `Aerial duels per 90` | 4.5158767133 |
| `Aerial duels won, %` | 51.7687215053 |
| `Yellow cards per 90` | 0.20469497905 |
| `trend_progressive_passes` | -0.2725 |
| `trend_xa` | -0.0475 |
| `trend_xg` | -0.0225 |
| `trend_padj_interceptions` | -0.3725 |
| `minutes_share_trend_horizon` | -0.0812134502924 |
| `mv_recent_change_horizon` | -0.405465108108 |
| `mv_vs_prior_peak_horizon` | -1.2527629685 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

