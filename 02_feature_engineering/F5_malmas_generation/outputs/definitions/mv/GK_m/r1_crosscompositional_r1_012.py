def _get_numeric_col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _observed_slots_slope(df, prefix, n_slots=5):
    cols = [f"{prefix}_s{k}" for k in range(1, n_slots + 1)]
    Y = np.column_stack([_get_numeric_col(df, c).to_numpy() for c in cols])
    T = np.array([-k for k in range(1, n_slots + 1)], dtype=float)

    mask = ~np.isnan(Y)
    n = mask.sum(axis=1).astype(float)
    n_safe = np.where(n > 0, n, 1.0)

    Y0 = np.where(mask, Y, 0.0)
    T_mat = np.broadcast_to(T, Y.shape)
    tbar = (np.where(mask, T_mat, 0.0)).sum(axis=1) / n_safe
    ybar = Y0.sum(axis=1) / n_safe

    dt = np.where(mask, T_mat - tbar[:, None], 0.0)
    dy = np.where(mask, Y - ybar[:, None], 0.0)

    cov = (dt * dy).sum(axis=1)
    var = (dt * dt).sum(axis=1)

    valid = (n >= 2) & (var > 0)
    var_safe = np.where(valid, var, 1.0)
    slope = np.where(valid, cov / var_safe, np.nan)
    return pd.Series(slope, index=df.index, dtype=float)


def _safe_div(num, den, valid_extra=None):
    valid = num.notna() & den.notna() & (den != 0)
    if valid_extra is not None:
        valid = valid & valid_extra
    den_safe = den.where(valid, 1.0)
    num_safe = num.where(valid, 0.0)
    return (num_safe / den_safe).where(valid)


def derive_goalkeeper_features(df):
    out = pd.DataFrame(index=df.index)

    shots_s1 = _get_numeric_col(df, "Shots against per 90_s1")
    save_s1 = _get_numeric_col(df, "Save rate, %_s1")
    out["saves_per_90_volume_quality_s1"] = shots_s1 * (save_s1 / 100.0)

    out["save_rate_trajectory_slope"] = _observed_slots_slope(df, "Save rate, %")

    out["minutes_trajectory_slope"] = _observed_slots_slope(df, "minutes")

    # The base column for playing-time share is not present in the input schema,
    # so it is not referenced; the derived feature is returned as NaN.
    inj = _get_numeric_col(df, "inj_days_out_s1")
    pft = pd.Series(np.nan, index=df.index, dtype=float)
    inj_capped = inj.clip(upper=365.0)
    out["availability_adjusted_playing_fraction_s1"] = pft * (1.0 - inj_capped / 365.0)

    tier = _get_numeric_col(df, "tier_s1")
    club_tier = _get_numeric_col(df, "club_tier_s1")
    out["club_position_in_pyramid_s1"] = (tier - 1.0) * 4.0 + club_tier

    exits_s1 = _get_numeric_col(df, "Exits per 90_s1")
    out["exit_intensity_per_shot_faced_s1"] = _safe_div(
        exits_s1, shots_s1, valid_extra=(shots_s1 > 0)
    )

    mv = _get_numeric_col(df, "mv_season_end_eur_s1")
    minutes_s1 = _get_numeric_col(df, "minutes_s1")
    mv_valid = mv.notna() & (mv > 0) & minutes_s1.notna() & (minutes_s1 > 0)
    mv_safe = mv.where(mv_valid, 1.0)
    min_safe = minutes_s1.where(mv_valid, 1.0)
    out["log_market_value_per_minute_s1"] = (np.log(mv_safe) - np.log(min_safe)).where(mv_valid)

    cs = _get_numeric_col(df, "clean_sheet_rate_s1")
    out["league_weighted_clean_sheet_s1"] = cs * (9.0 - tier)

    passes = _get_numeric_col(df, "Passes per 90_s1")
    acc = _get_numeric_col(df, "Accurate passes, %_s1")
    out["accurate_passes_per_90_s1"] = passes * (acc / 100.0)

    prev = _get_numeric_col(df, "Prevented goals per 90_s1")
    xga = _get_numeric_col(df, "xG against per 90_s1")
    out["prevented_goals_share_of_xg_faced_s1"] = _safe_div(
        prev, xga, valid_extra=(xga > 0)
    )

    return out