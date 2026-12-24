# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `138653` |
| player | Mohamed Salah |
| position | FWD |
| horizon | RS1_3 |
| algorithm | MLP |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.0226606484503 |
| p(Elite) | 0.868174016476 |
| p(Superstar) | 0.109165348113 |
| SHAP drivers | `prior_paid_transfers_horizon(-0.138082); mv_recent_change_horizon(-0.0971515); trend_xg(+0.0897151)` |

## Feature values, that dataset's final selected set (35 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 23.041752 |
| `minutes_share_horizon` | 0.824464 |
| `minutes_per_appearance_horizon` | 83.7525 |
| `weakest_season_minutes_share_horizon` | 0.753216 |
| `mv_log_last_horizon` | 18.826146 |
| `prior_paid_transfers_horizon` | 4 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.55318 |
| `tier1_minutes_share_horizon` | 1 |
| `Non-penalty goals per 90` | 0.637773968554 |
| `xG per 90` | 0.479277692399 |
| `Shots per 90` | 3.13559522402 |
| `Shots on target, %` | 45.4230305987 |
| `Touches in box per 90` | 5.30863104386 |
| `Offensive duels per 90` | 13.0999160657 |
| `xA per 90` | 0.240444496985 |
| `Assists per 90` | 0.26595342239 |
| `Passes to penalty area per 90` | 3.44886156756 |
| `Crosses per 90` | 1.9869322615 |
| `Dribbles per 90` | 5.36361981322 |
| `Successful dribbles, %` | 49.6041763149 |
| `Progressive runs per 90` | 1.98289632344 |
| `Aerial duels per 90` | 1.40330771959 |
| `Aerial duels won, %` | 21.2036037666 |
| `Passes per 90` | 32.2035654333 |
| `Accurate passes, %` | 80.2098360882 |
| `Defensive duels per 90` | 3.3204090318 |
| `Defensive duels won, %` | 58.3345285385 |
| `PAdj Interceptions` | 1.73437403948 |
| `Fouls suffered per 90` | 1.02043149308 |
| `trend_xg` | 0.295 |
| `trend_touches_in_box` | 1.02 |
| `trend_xa` | -0.035 |
| `trend_dribbles` | 0.735 |
| `mv_recent_change_horizon` | 1.45528723261 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

