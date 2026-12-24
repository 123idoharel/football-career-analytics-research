# Case 276371 - Bruno Fernandes - MID_RS1_3 - LOGREG

*descriptive only: a post-hoc case record, not a causal or inferential statement.*

- shapes: C  (y_true == Superstar AND y_pred != Superstar)
- true class: Superstar · predicted: Elite
- probabilities: Regular 0.1502 · Elite 0.8192 · Superstar 0.0306
- top SHAP drivers for the true class: SHAP = N/A

| feature (final set) | value |
|---|---|
| age_at_first_observed_rs | 20.810404 |
| height_cm | 179.0 |
| minutes_share_horizon | 0.70899 |
| minutes_per_appearance_horizon | 72.3608 |
| weakest_season_minutes_share_horizon | 0.532749 |
| mv_log_last_horizon | 17.216708 |
| prior_max_paid_transfer_fee_log_horizon | 16.087637 |
| tier1_minutes_share_horizon | 0.573871 |
| Passes per 90 | 44.0564268414304 |
| Accurate passes, % | -1.0822510579466331 |
| Progressive passes per 90 | 0.6685712307571923 |
| Long passes per 90 | 5.2447000997293065 |
| Accurate long passes, % | -0.3185977507549996 |
| Passes to penalty area per 90 | 1.8725999980537171 |
| Crosses per 90 | 2.2425476896142293 |
| xA per 90 | 1.2307244677416582 |
| Assists per 90 | 1.0980236147904563 |
| Smart passes per 90 | 1.6972480988165934 |
| Dribbles per 90 | 4.228206297193332 |
| Successful dribbles, % | -0.3839249541290331 |
| Progressive runs per 90 | 0.8703913396816619 |
| xG per 90 | 1.24986708227287 |
| Non-penalty goals per 90 | 1.0716489190666187 |
| Shots per 90 | 1.9018118558361088 |
| Defensive duels per 90 | 6.117800256446786 |
| Defensive duels won, % | -0.0392178125354329 |
| PAdj Interceptions | -0.3458716915359668 |
| PAdj Sliding tackles | -0.2670143909312524 |
| Aerial duels per 90 | 1.9753013249750675 |
| Aerial duels won, % | -0.1324973248592569 |
| Yellow cards per 90 | 0.081122223185365 |
| trend_progressive_passes | 0.396108508692876 |
| trend_xa | 0.2539429478902981 |
| trend_xg | 0.3832961159747488 |
| trend_padj_interceptions | 0.1607385909048179 |
| minutes_share_trend_horizon | 0.388562091503268 |
| mv_vs_prior_peak_horizon | 1.386294361119889 |
| tier_direction_horizon | -1 |
