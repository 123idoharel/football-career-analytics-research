# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `334861` |
| player | M. Ødegaard |
| position | FWD |
| horizon | RS1_2 |
| algorithm | MLP |
| true class | **Superstar** |
| predicted class | **Regular** |
| p(Regular) | 0.99085098505 |
| p(Elite) | 0.00914716441184 |
| p(Superstar) | 1.87419777831e-06 |
| SHAP drivers | `mv_log_last_horizon(-0.0581116); xG per 90(+0.0307001); Non-penalty goals per 90(-0.0283509)` |

## Feature values, that dataset's final selected set (33 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 17.538672 |
| `minutes_share_horizon` | 0.467428 |
| `minutes_per_appearance_horizon` | 76.775 |
| `mv_log_last_horizon` | 15.201805 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 14.84513 |
| `tier1_minutes_share_horizon` | 0 |
| `Non-penalty goals per 90` | 0.0858677955063 |
| `xG per 90` | 0.115330511234 |
| `Shots per 90` | 2.05545424943 |
| `Shots on target, %` | 41.4345172124 |
| `Touches in box per 90` | 1.43594920221 |
| `Offensive duels per 90` | 12.7477661999 |
| `xA per 90` | 0.193471182025 |
| `Assists per 90` | 0.116281341583 |
| `Passes to penalty area per 90` | 4.24900683816 |
| `Crosses per 90` | 1.31859329209 |
| `Dribbles per 90` | 6.21181699772 |
| `Successful dribbles, %` | 44.3430361088 |
| `Progressive runs per 90` | 1.75652881797 |
| `Aerial duels per 90` | 2.17111690003 |
| `Aerial duels won, %` | 35.1318866142 |
| `Passes per 90` | 47.2405535656 |
| `Accurate passes, %` | 84.3075921488 |
| `Defensive duels per 90` | 6.53516444155 |
| `PAdj Interceptions` | 3.46780853142 |
| `Fouls suffered per 90` | 1.43533051123 |
| `trend_touches_in_box` | 0.9 |
| `trend_xa` | -0.08 |
| `trend_dribbles` | 0.88 |
| `minutes_share_trend_horizon` | 0.373565231899 |
| `mv_recent_change_horizon` | 0.980829253012 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

