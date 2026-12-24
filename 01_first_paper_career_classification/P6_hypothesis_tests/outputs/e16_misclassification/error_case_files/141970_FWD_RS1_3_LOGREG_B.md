# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `141970` |
| player | Lucas Moura |
| position | FWD |
| horizon | RS1_3 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.182753044246 |
| p(Elite) | 0.373176942429 |
| p(Superstar) | 0.444070013326 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (35 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 22.880219 |
| `minutes_share_horizon` | 0.699025 |
| `minutes_per_appearance_horizon` | 68.3048 |
| `weakest_season_minutes_share_horizon` | 0.657602 |
| `mv_log_last_horizon` | 17.50439 |
| `prior_paid_transfers_horizon` | 2 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.50439 |
| `tier1_minutes_share_horizon` | 1 |
| `Non-penalty goals per 90` | 0.366271611824 |
| `xG per 90` | 0.33165923034 |
| `Shots per 90` | 2.14403931958 |
| `Shots on target, %` | 46.1999323407 |
| `Touches in box per 90` | 3.07175822644 |
| `Offensive duels per 90` | 14.472374512 |
| `xA per 90` | 0.165743167875 |
| `Assists per 90` | 0.0859802007808 |
| `Passes to penalty area per 90` | 3.14928332404 |
| `Crosses per 90` | 2.04376742889 |
| `Dribbles per 90` | 7.50282905745 |
| `Successful dribbles, %` | 52.0084418631 |
| `Progressive runs per 90` | 1.98237032906 |
| `Aerial duels per 90` | 2.97244004462 |
| `Aerial duels won, %` | 42.1899909374 |
| `Passes per 90` | 39.164305633 |
| `Accurate passes, %` | 83.3357314405 |
| `Defensive duels per 90` | 4.8706469604 |
| `Defensive duels won, %` | 58.7651159901 |
| `PAdj Interceptions` | 3.96124930284 |
| `Fouls suffered per 90` | 1.72087423313 |
| `trend_xg` | -0.09 |
| `trend_touches_in_box` | 0.655 |
| `trend_xa` | -0.125 |
| `trend_dribbles` | -2.505 |
| `mv_recent_change_horizon` | 0.0512932943876 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

