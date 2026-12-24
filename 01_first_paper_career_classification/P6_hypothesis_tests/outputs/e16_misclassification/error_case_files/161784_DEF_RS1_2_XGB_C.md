# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `161784` |
| player | João Cancelo |
| position | DEF |
| horizon | RS1_2 |
| algorithm | XGB |
| true class | **Superstar** |
| predicted class | **Regular** |
| p(Regular) | 0.662038505077 |
| p(Elite) | 0.328089147806 |
| p(Superstar) | 0.00987236294895 |
| SHAP drivers | `mv_log_last_horizon(+0.017008); Accurate passes, %(-0.0141066); age_at_first_observed_rs(+0.0105549)` |

## Feature values, that dataset's final selected set (30 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 21.09514 |
| `height_cm` | 182 |
| `minutes_share_horizon` | 0.698392 |
| `mv_log_last_horizon` | 16.811243 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 16.523561 |
| `inj_days_out_horizon` | 45 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 5.62703998325 |
| `PAdj Sliding tackles` | 1.37039355244 |
| `Defensive duels per 90` | 8.31128113879 |
| `Defensive duels won, %` | 59.6382461447 |
| `Aerial duels won, %` | 50.7085271156 |
| `Passes per 90` | 36.2645300398 |
| `Accurate passes, %` | 75.1162274869 |
| `Progressive passes per 90` | 8.74388737701 |
| `Accurate progressive passes, %` | 78.6675337537 |
| `Long passes per 90` | 4.50768264601 |
| `Accurate long passes, %` | 57.3231894934 |
| `Goals per 90` | 0.04 |
| `xG per 90` | 0.0353694787524 |
| `xA per 90` | 0.0892610424953 |
| `Crosses per 90` | 3.78645384132 |
| `Yellow cards per 90` | 0.223891563743 |
| `trend_padj_interceptions` | -2.11 |
| `trend_aerial_won_pct` | -8.55 |
| `trend_progressive_passes` | -2.06 |
| `trend_defensive_duels_won_pct` | 3.17 |
| `mv_recent_change_horizon` | 0.287682072452 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

