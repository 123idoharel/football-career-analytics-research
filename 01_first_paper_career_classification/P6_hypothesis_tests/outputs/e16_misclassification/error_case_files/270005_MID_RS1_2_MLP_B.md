# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `270005` |
| player | M. Grujić |
| position | MID |
| horizon | RS1_2 |
| algorithm | MLP |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.00195253139827 |
| p(Elite) | 0.304169237614 |
| p(Superstar) | 0.693878233433 |
| SHAP drivers | `mv_log_last_horizon(-0.231025); Aerial duels per 90(-0.177882); trend_xg(-0.132295)` |

## Feature values, that dataset's final selected set (35 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 21.215606 |
| `height_cm` | 191 |
| `minutes_share_horizon` | 0.393574 |
| `mv_log_last_horizon` | 16.811243 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 15.761421 |
| `inj_days_out_horizon` | 91 |
| `tier1_minutes_share_horizon` | 0.641156 |
| `Passes per 90` | 37.9278231293 |
| `Accurate passes, %` | 81.8447331577 |
| `Progressive passes per 90` | 6.3387585034 |
| `Long passes per 90` | 4.34792517007 |
| `Accurate long passes, %` | 49.9905471372 |
| `Passes to penalty area per 90` | 1.25411564626 |
| `xA per 90` | 0.0628231292517 |
| `Assists per 90` | 0 |
| `Smart passes per 90` | 0.522636054422 |
| `Dribbles per 90` | 2.54015306122 |
| `Successful dribbles, %` | 71.0822207939 |
| `Progressive runs per 90` | 1.19292517007 |
| `xG per 90` | 0.181819727891 |
| `Non-penalty goals per 90` | 0.186173469388 |
| `Shots per 90` | 1.68704081633 |
| `Defensive duels per 90` | 7.16316326531 |
| `Defensive duels won, %` | 56.8343490648 |
| `PAdj Interceptions` | 7.29806122449 |
| `PAdj Sliding tackles` | 0.475595238095 |
| `Aerial duels per 90` | 6.7056292517 |
| `Aerial duels won, %` | 57.5321743078 |
| `Yellow cards per 90` | 0.275884353741 |
| `trend_progressive_passes` | 0.31 |
| `trend_xa` | 0.02 |
| `trend_xg` | 0.19 |
| `minutes_share_trend_horizon` | 0.376784046952 |
| `mv_recent_change_horizon` | 1.38629436112 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

