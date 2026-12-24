# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `439051` |
| player | L. Openda |
| position | FWD |
| horizon | RS1_2 |
| algorithm | MLP |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.296862959862 |
| p(Elite) | 0.170803770423 |
| p(Superstar) | 0.532333314419 |
| SHAP drivers | `Shots per 90(-0.156714); minutes_per_appearance_horizon(-0.131719); age_at_first_observed_rs(-0.111295)` |

## Feature values, that dataset's final selected set (33 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 20.372348 |
| `minutes_share_horizon` | 0.867568 |
| `minutes_per_appearance_horizon` | 82.5429 |
| `mv_log_last_horizon` | 15.830414 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 12.154785 |
| `tier1_minutes_share_horizon` | 0 |
| `Non-penalty goals per 90` | 0.422443752163 |
| `xG per 90` | 0.43947386639 |
| `Shots per 90` | 2.75985115957 |
| `Shots on target, %` | 46.3280412155 |
| `Touches in box per 90` | 5.63631706473 |
| `Offensive duels per 90` | 12.0556005538 |
| `xA per 90` | 0.0929698857736 |
| `Assists per 90` | 0.0929698857736 |
| `Passes to penalty area per 90` | 2.34921079958 |
| `Crosses per 90` | 2.19597784701 |
| `Dribbles per 90` | 4.33112841814 |
| `Successful dribbles, %` | 47.1250155803 |
| `Progressive runs per 90` | 1.74439944618 |
| `Aerial duels per 90` | 3.28710626514 |
| `Aerial duels won, %` | 39.3328486434 |
| `Passes per 90` | 19.454773278 |
| `Accurate passes, %` | 70.6143870457 |
| `Defensive duels per 90` | 3.58586362063 |
| `PAdj Interceptions` | 1.86966078228 |
| `Fouls suffered per 90` | 2.02755624784 |
| `trend_touches_in_box` | 0.98 |
| `trend_xa` | -0.03 |
| `trend_dribbles` | 0.46 |
| `minutes_share_trend_horizon` | 0.188076673164 |
| `mv_recent_change_horizon` | 0.916290731874 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

