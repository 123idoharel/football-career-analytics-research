# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `-61091` |
| player | Antony |
| position | MID |
| horizon | RS1_2 |
| algorithm | MLP |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.00646850839257 |
| p(Elite) | 0.00551879871637 |
| p(Superstar) | 0.988012671471 |
| SHAP drivers | `mv_log_last_horizon(-0.300924); trend_progressive_passes(-0.21811); Defensive duels per 90(-0.134149)` |

## Feature values, that dataset's final selected set (35 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 20.350445 |
| `height_cm` | 174 |
| `minutes_share_horizon` | 0.554955 |
| `mv_log_last_horizon` | 17.370859 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 16.572351 |
| `inj_days_out_horizon` | 138 |
| `tier1_minutes_share_horizon` | 0 |
| `Passes per 90` | 49.2607061688 |
| `Accurate passes, %` | 80.3286569074 |
| `Progressive passes per 90` | 7.18628246753 |
| `Long passes per 90` | 1.5087012987 |
| `Accurate long passes, %` | 58.0622591891 |
| `Passes to penalty area per 90` | 6.98643668831 |
| `xA per 90` | 0.244878246753 |
| `Assists per 90` | 0.295771103896 |
| `Smart passes per 90` | 1.43853896104 |
| `Dribbles per 90` | 8.13284902597 |
| `Successful dribbles, %` | 56.5845106276 |
| `Progressive runs per 90` | 3.51041396104 |
| `xG per 90` | 0.269756493506 |
| `Non-penalty goals per 90` | 0.410162337662 |
| `Shots per 90` | 3.24025162338 |
| `Defensive duels per 90` | 4.11650162338 |
| `Defensive duels won, %` | 48.5193335147 |
| `PAdj Interceptions` | 3.2142288961 |
| `PAdj Sliding tackles` | 0.484147727273 |
| `Aerial duels per 90` | 1.53471590909 |
| `Aerial duels won, %` | 42.8415236121 |
| `Yellow cards per 90` | 0.149594155844 |
| `trend_progressive_passes` | 3.38 |
| `trend_xa` | 0.03 |
| `trend_xg` | 0.06 |
| `minutes_share_trend_horizon` | -0.0390350877193 |
| `mv_recent_change_horizon` | 0.336472236621 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

