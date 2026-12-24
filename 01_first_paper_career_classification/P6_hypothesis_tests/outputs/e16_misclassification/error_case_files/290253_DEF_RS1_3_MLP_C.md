# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `290253` |
| player | Rúben Dias |
| position | DEF |
| horizon | RS1_3 |
| algorithm | MLP |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.0636817440391 |
| p(Elite) | 0.935003876686 |
| p(Superstar) | 0.00131442991551 |
| SHAP drivers | `prior_max_paid_transfer_fee_log_horizon(-0.0562761); Defensive duels per 90(-0.046596); Accurate progressive passes, %(+0.0429599)` |

## Feature values, that dataset's final selected set (36 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 20.131417 |
| `height_cm` | 187 |
| `minutes_share_horizon` | 0.930828 |
| `weakest_season_minutes_share_horizon` | 0.747386 |
| `mv_log_last_horizon` | 17.370859 |
| `prior_paid_transfers_horizon` | 0 |
| `prior_max_paid_transfer_fee_log_horizon` | 0 |
| `inj_days_out_horizon` | 40 |
| `tier1_minutes_share_horizon` | 0 |
| `PAdj Interceptions` | 5.57953071972 |
| `PAdj Sliding tackles` | 0.794042129901 |
| `Defensive duels per 90` | 5.11765476887 |
| `Defensive duels won, %` | 66.2523361367 |
| `Aerial duels per 90` | 5.24441661791 |
| `Aerial duels won, %` | 56.2271663564 |
| `Passes per 90` | 53.6297156232 |
| `Accurate passes, %` | 89.3752430982 |
| `Progressive passes per 90` | 10.7679684026 |
| `Accurate progressive passes, %` | 82.5837187739 |
| `Long passes per 90` | 6.14386073727 |
| `Accurate long passes, %` | 51.2855578066 |
| `Progressive runs per 90` | 1.33903218256 |
| `Goals per 90` | 0.0867489760094 |
| `xG per 90` | 0.076239906378 |
| `xA per 90` | 0.021280280866 |
| `Crosses per 90` | 0.319551784669 |
| `Accurate crosses, %` | 43.3395908547 |
| `Touches in box per 90` | 0.761667641896 |
| `Yellow cards per 90` | 0.213648917496 |
| `trend_padj_interceptions` | -0.485 |
| `trend_progressive_passes` | 1.445 |
| `trend_xa` | 0.03 |
| `trend_defensive_duels_won_pct` | 0.075 |
| `minutes_share_trend_horizon` | 0.178758169935 |
| `mv_vs_prior_peak_horizon` | 0.0896121586897 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

