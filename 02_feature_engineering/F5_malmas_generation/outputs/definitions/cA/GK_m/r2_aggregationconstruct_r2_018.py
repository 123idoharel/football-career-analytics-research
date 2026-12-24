def _slot_matrix(df, base, n_slots=5):
    """Return an (n_rows, n_slots) float matrix for base_s1..base_sN.
    Missing slot columns are filled with NaN so downstream logic stays valid."""
    n = len(df)
    cols = []
    for k in range(1, n_slots + 1):
        name = f"{base}_s{k}"
        if name in df.columns:
            cols.append(pd.to_numeric(df[name], errors="coerce").to_numpy(dtype=float))
        else:
            cols.append(np.full(n, np.nan))
    return np.column_stack(cols) if n_slots > 0 else np.empty((n, 0))


def _single_column(df, name):
    """Return a float array for a single column, or NaN array if absent."""
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").to_numpy(dtype=float)
    return np.full(len(df), np.nan)


def _masked_mean(values, valid):
    """Row-wise mean over valid entries; NaN where no valid entry exists."""
    cnt = valid.sum(axis=1)
    total = np.where(valid, values, 0.0).sum(axis=1)
    out = np.full(valid.shape[0], np.nan)
    np.divide(total, cnt, out=out, where=cnt > 0)
    return out


def build_derived_features(df):
    n = len(df)
    result = {}

    # 1. tier_weighted_prevented_goals_observed_mean
    prev = _slot_matrix(df, "Prevented goals per 90")
    tier = _slot_matrix(df, "tier")
    valid = ~np.isnan(prev) & ~np.isnan(tier)
    x = np.where(valid, prev * (9.0 - tier) / 8.0, np.nan)
    result["tier_weighted_prevented_goals_observed_mean"] = _masked_mean(x, valid)

    # 2. club_tier_step_change
    t1 = _single_column(df, "club_tier_s1")
    t2 = _single_column(df, "club_tier_s2")
    result["club_tier_step_change"] = t2 - t1  # NaN propagates when either is missing

    # 3. shots_against_per90_log_workload_mean
    sa = _slot_matrix(df, "Shots against per 90")
    valid = ~np.isnan(sa) & (sa > -1)
    z = np.zeros_like(sa)
    z[valid] = np.log1p(sa[valid])
    result["shots_against_per90_log_workload_mean"] = _masked_mean(z, valid)

    # 4. age_s1_peak_distance_sq
    age1 = _single_column(df, "age_s1")
    result["age_s1_peak_distance_sq"] = (age1 - 28.0) ** 2

    # 5. minutes_growth_log_slope
    mins = _slot_matrix(df, "minutes")
    valid = ~np.isnan(mins) & (mins > -1)
    Y = np.zeros_like(mins)
    Y[valid] = np.log1p(mins[valid])
    ks = np.arange(1, mins.shape[1] + 1, dtype=float)
    X = np.broadcast_to(-ks, mins.shape)  # more recent (lower k) -> larger x
    mf = valid.astype(float)
    cnt = mf.sum(axis=1)
    sx = (mf * X).sum(axis=1)
    sy = (mf * Y).sum(axis=1)
    sxx = (mf * X * X).sum(axis=1)
    sxy = (mf * X * Y).sum(axis=1)
    den = cnt * sxx - sx * sx
    num = cnt * sxy - sx * sy
    slope = np.full(n, np.nan)
    ok = (cnt >= 2) & (den != 0)
    np.divide(num, den, out=slope, where=ok)
    result["minutes_growth_log_slope"] = slope

    # 6. share_seasons_positive_prevented_goals
    prev_valid = ~np.isnan(prev)
    pos = prev_valid & (prev > 0)
    denom = prev_valid.sum(axis=1)
    numer = pos.sum(axis=1)
    share = np.full(n, np.nan)
    np.divide(numer.astype(float), denom.astype(float), out=share, where=denom > 0)
    result["share_seasons_positive_prevented_goals"] = share

    # 7. effective_long_pass_reach_career_mean
    lp = _slot_matrix(df, "Average long pass length, m")
    acc = _slot_matrix(df, "Accurate long passes, %")
    valid = ~np.isnan(lp) & ~np.isnan(acc)
    x = np.where(valid, lp * (acc / 100.0), np.nan)
    result["effective_long_pass_reach_career_mean"] = _masked_mean(x, valid)

    # 8. market_value_log_growth_observed
    mv = _slot_matrix(df, "mv_start_eur")
    valid = ~np.isnan(mv) & (mv > 0)
    logv = np.zeros_like(mv)
    logv[valid] = np.log(mv[valid])
    mv_growth = np.full(n, np.nan)
    for i in range(n):
        idx = np.flatnonzero(valid[i])
        if idx.size >= 2:
            k_new = idx[0]   # smallest slot index = most recent (x = -k convention)
            k_old = idx[-1]  # largest slot index = oldest
            mv_growth[i] = logv[i, k_new] - logv[i, k_old]
    result["market_value_log_growth_observed"] = mv_growth

    # 9. inj_max_spell_log1p_mean_observed
    inj = _slot_matrix(df, "inj_max_days")
    valid = ~np.isnan(inj) & (inj > -1)
    z = np.zeros_like(inj)
    z[valid] = np.log1p(inj[valid])
    result["inj_max_spell_log1p_mean_observed"] = _masked_mean(z, valid)

    # 10. in_season_market_value_log_change_s1
    mv_s1 = _single_column(df, "mv_start_eur_s1")
    mv_e1 = _single_column(df, "mv_end_eur_s1")
    valid = (~np.isnan(mv_s1)) & (~np.isnan(mv_e1)) & (mv_s1 > 0) & (mv_e1 > 0)
    change = np.full(n, np.nan)
    s_safe = np.where(valid, mv_s1, 1.0)
    e_safe = np.where(valid, mv_e1, 1.0)
    change = np.where(valid, np.log(e_safe) - np.log(s_safe), np.nan)
    result["in_season_market_value_log_change_s1"] = change

    return pd.DataFrame(result, index=df.index)