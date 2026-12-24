# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `155095` |
| player | L. Kurzawa |
| position | DEF |
| horizon | RS1_2 |
| algorithm | MLP |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.00669916206971 |
| p(Elite) | 0.0279882531613 |
| p(Superstar) | 0.965312600136 |
| SHAP drivers | `xA per 90(-0.309034); mv_log_last_horizon(-0.26069); trend_aerial_won_pct(+0.112414)` |

## Feature values, that dataset's final selected set (30 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 22.819986 |
| `height_cm` | 182 |
| `minutes_share_horizon` | 0.46652 |
| `mv_log_last_horizon` | 16.906553 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.034386 |
| `inj_days_out_horizon` | 109 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 8.38441554372 |
| `PAdj Sliding tackles` | 0.369937323723 |
| `Defensive duels per 90` | 6.51445941711 |
| `Defensive duels won, %` | 67.5341808113 |
| `Aerial duels won, %` | 58.7821634165 |
| `Passes per 90` | 52.2097210906 |
| `Accurate passes, %` | 87.4649163337 |
| `Progressive passes per 90` | 8.63017549358 |
| `Accurate progressive passes, %` | 84.3141247305 |
| `Long passes per 90` | 1.86482293952 |
| `Accurate long passes, %` | 43.9415467218 |
| `Goals per 90` | 0.169981197117 |
| `xG per 90` | 0.144992165465 |
| `xA per 90` | 0.159981197117 |
| `Crosses per 90` | 3.10501723598 |
| `Yellow cards per 90` | 0.140009401442 |
| `trend_padj_interceptions` | -3.73 |
| `trend_aerial_won_pct` | -14.68 |
| `trend_progressive_passes` | 1.12 |
| `trend_defensive_duels_won_pct` | -0.75 |
| `mv_recent_change_horizon` | 0.0953101798043 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

