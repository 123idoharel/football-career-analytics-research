def _numeric_series(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _prior_frame(df, base, ks=(2, 3, 4, 5)):
    cols = {k: _numeric_series(df, f"{base}_s{k}") for k in ks}
    return pd.DataFrame(cols, index=df.index)


def _safe_ratio(num, den):
    den_ok = den.where(den > 0)
    return num / den_ok


def _zscore_vs_prior(current, prior):
    n_prior = prior.count(axis=1)
    mean_prior = prior.mean(axis=1)
    std_prior = prior.std(axis=1, ddof=1)
    valid = (n_prior >= 2) & (std_prior > 0) & current.notna()
    z = (current - mean_prior) / std_prior.where(std_prior > 0)
    return z.where(valid)


def engineer_features(df):
    result = pd.DataFrame(index=df.index)

    # 1. Log deviation of market value from own prior level
    mv_s1 = _numeric_series(df, "mv_start_eur_s1")
    mv_prior = _prior_frame(df, "mv_start_eur")
    mv_prior_log = np.log(mv_prior.where(mv_prior > 0))
    mv_s1_log = np.log(mv_s1.where(mv_s1 > 0))
    mv_prior_mean = mv_prior_log.mean(axis=1)
    mv_has_prior = mv_prior_log.count(axis=1) >= 1
    result["mv_start_log_deviation_from_own_mean"] = (
        (mv_s1_log - mv_prior_mean).where(mv_has_prior & mv_s1_log.notna())
    )

    # 2. Injury spike vs prior history (log1p scale)
    inj_s1 = _numeric_series(df, "inj_days_out_s1")
    inj_prior = _prior_frame(df, "inj_days_out")
    inj_prior_log = np.log1p(inj_prior.where(inj_prior >= 0))
    inj_s1_log = np.log1p(inj_s1.where(inj_s1 >= 0))
    inj_has_prior = inj_prior_log.count(axis=1) >= 1
    result["injury_days_spike_vs_prior_history"] = (
        (inj_s1_log - inj_prior_log.mean(axis=1)).where(inj_has_prior & inj_s1_log.notna())
    )

    # 3. Dribble success spike vs history
    drb_s1 = _numeric_series(df, "Successful dribbles, %_s1")
    drb_prior = _prior_frame(df, "Successful dribbles, %")
    drb_has_prior = drb_prior.count(axis=1) >= 1
    result["dribble_success_spike_vs_history"] = (
        (drb_s1 - drb_prior.mean(axis=1)).where(drb_has_prior & drb_s1.notna())
    )

    # 4. xG per 90 recent z-score vs history
    xg_s1 = _numeric_series(df, "xG per 90_s1")
    xg_prior = _prior_frame(df, "xG per 90")
    result["xg90_recent_zscore_vs_history"] = _zscore_vs_prior(xg_s1, xg_prior)

    # 5. Minutes share of career peak
    min_frame = pd.DataFrame(
        {k: _numeric_series(df, f"minutes_s{k}") for k in (1, 2, 3, 4, 5)},
        index=df.index,
    )
    min_max = min_frame.max(axis=1)
    min_s1 = _numeric_series(df, "minutes_s1")
    result["minutes_s1_share_of_career_peak"] = _safe_ratio(min_s1, min_max.where(min_max > 0))

    # 6. Non-penalty goal share
    npg_s1 = _numeric_series(df, "Non-penalty goals per 90_s1")
    g_s1 = _numeric_series(df, "Goals per 90_s1")
    result["non_penalty_goal_share_s1"] = _safe_ratio(npg_s1, g_s1)

    # 7. Aerial duel share of all duels
    aer_s1 = _numeric_series(df, "Aerial duels per 90_s1")
    duel_s1 = _numeric_series(df, "Duels per 90_s1")
    result["aerial_duel_share_of_all_duels_s1"] = _safe_ratio(aer_s1, duel_s1)

    # 8. Box touches per successful attacking action
    box_s1 = _numeric_series(df, "Touches in box per 90_s1")
    att_s1 = _numeric_series(df, "Successful attacking actions per 90_s1")
    result["box_touches_per_attacking_action_s1"] = _safe_ratio(box_s1, att_s1)

    # 9. Shot volume recent z-score vs history
    shots_s1 = _numeric_series(df, "Shots per 90_s1")
    shots_prior = _prior_frame(df, "Shots per 90")
    result["shot_volume_recent_zscore_vs_history"] = _zscore_vs_prior(shots_s1, shots_prior)

    # 10. Progressive pass share of passes
    prog_s1 = _numeric_series(df, "Progressive passes per 90_s1")
    pass_s1 = _numeric_series(df, "Passes per 90_s1")
    result["progressive_pass_share_of_passes_s1"] = _safe_ratio(prog_s1, pass_s1)

    return result