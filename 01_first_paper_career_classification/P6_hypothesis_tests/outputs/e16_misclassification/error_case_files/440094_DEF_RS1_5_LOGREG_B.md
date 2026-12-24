# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `440094` |
| player | E. Ampadu |
| position | DEF |
| horizon | RS1_5 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.337549941934 |
| p(Elite) | 0.228032807603 |
| p(Superstar) | 0.434417250463 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (39 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 19.794661 |
| `height_cm` | 180 |
| `minutes_share_horizon` | 0.789047 |
| `minutes_per_appearance_horizon` | 91.3659 |
| `weakest_season_minutes_share_horizon` | 0.578935 |
| `mv_log_last_horizon` | 16.811243 |
| `prior_paid_transfers_horizon` | 2 |
| `prior_max_paid_transfer_fee_log_horizon` | 15.907375 |
| `inj_days_out_horizon` | 159 |
| `tier1_minutes_share_horizon` | 0.507742 |
| `PAdj Interceptions` | 7.03712626802 |
| `PAdj Sliding tackles` | 0.58486785905 |
| `Defensive duels per 90` | 6.44679391351 |
| `Defensive duels won, %` | 64.1198429949 |
| `Shots blocked per 90` | 0.660452482648 |
| `Aerial duels per 90` | 3.27271089162 |
| `Aerial duels won, %` | 62.3895721671 |
| `Passes per 90` | 54.3127849706 |
| `Accurate passes, %` | 88.1900967354 |
| `Progressive passes per 90` | 8.25260010678 |
| `Accurate progressive passes, %` | 73.9438193588 |
| `Accurate long passes, %` | 51.2298375574 |
| `Progressive runs per 90` | 1.33293913508 |
| `Goals per 90` | 0.00587426588361 |
| `xG per 90` | 0.0328450347037 |
| `xA per 90` | 0.0290723438334 |
| `Crosses per 90` | 0.351709823812 |
| `Accurate crosses, %` | 45.7904506245 |
| `Touches in box per 90` | 0.429462092899 |
| `Yellow cards per 90` | 0.244550854245 |
| `trend_padj_interceptions` | -1.0975 |
| `trend_aerial_won_pct` | 4.03 |
| `trend_progressive_passes` | 1.765 |
| `trend_xa` | 0 |
| `trend_defensive_duels_won_pct` | -2.98 |
| `minutes_share_trend_horizon` | -0.239705165692 |
| `mv_recent_change_horizon` | 0.223143551314 |
| `mv_vs_prior_peak_horizon` | 0.223143551314 |
| `tier_direction_horizon` | -1 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

