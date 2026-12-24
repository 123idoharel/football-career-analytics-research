# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `161784` |
| player | João Cancelo |
| position | DEF |
| horizon | RS1_5 |
| algorithm | XGB |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.403016477823 |
| p(Elite) | 0.442130297422 |
| p(Superstar) | 0.154853194952 |
| SHAP drivers | `mv_log_last_horizon(+0.0500218); prior_max_paid_transfer_fee_log_horizon(+0.0431292); Passes per 90(+0.0317885)` |

## Feature values, that dataset's final selected set (39 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 21.09514 |
| `height_cm` | 182 |
| `minutes_share_horizon` | 0.594094 |
| `minutes_per_appearance_horizon` | 77.5496 |
| `weakest_season_minutes_share_horizon` | 0.383626 |
| `mv_log_last_horizon` | 17.399029 |
| `prior_paid_transfers_horizon` | 3 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.989898 |
| `inj_days_out_horizon` | 137 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 5.5115414903 |
| `PAdj Sliding tackles` | 0.94139875972 |
| `Defensive duels per 90` | 7.86705285953 |
| `Defensive duels won, %` | 59.1226018754 |
| `Shots blocked per 90` | 0.159181021754 |
| `Aerial duels per 90` | 2.47271877153 |
| `Aerial duels won, %` | 44.8015045212 |
| `Passes per 90` | 49.8125780096 |
| `Accurate passes, %` | 81.3640201703 |
| `Progressive passes per 90` | 10.2421547396 |
| `Accurate progressive passes, %` | 80.1929983186 |
| `Accurate long passes, %` | 60.5071802512 |
| `Progressive runs per 90` | 2.17865144207 |
| `Goals per 90` | 0.0367772418545 |
| `xG per 90` | 0.0441322964859 |
| `xA per 90` | 0.119919283394 |
| `Crosses per 90` | 4.39504183483 |
| `Accurate crosses, %` | 31.8542100569 |
| `Touches in box per 90` | 1.29187813761 |
| `Yellow cards per 90` | 0.228767595236 |
| `trend_padj_interceptions` | 1.055 |
| `trend_aerial_won_pct` | 3.325 |
| `trend_progressive_passes` | 0.03 |
| `trend_xa` | -0.015 |
| `trend_defensive_duels_won_pct` | 0.9525 |
| `minutes_share_trend_horizon` | -0.263084795322 |
| `mv_recent_change_horizon` | -0.423814246776 |
| `mv_vs_prior_peak_horizon` | -0.423814246776 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

