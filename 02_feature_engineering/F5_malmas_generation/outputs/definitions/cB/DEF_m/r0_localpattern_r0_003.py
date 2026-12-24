SLOTS = [1, 2, 3, 4, 5]


def _slot_cols(base):
    return [f"{base}_s{k}" for k in SLOTS]


def _all_present(df, cols):
    return all(c in df.columns for c in cols)


def _numeric_matrix(df, cols):
    return df[cols].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)


def _trend_slope(M):
    n = M.shape[0]
    out = np.full(n, np.nan)
    x_all = -np.array(SLOTS, dtype=float)
    for i in range(n):
        row = M[i]
        m = ~np.isnan(row)
        if m.sum() < 2:
            continue
        out[i] = np.polyfit(x_all[m], row[m], 1)[0]
    return out


def _spike_ratio(M):
    v1 = M[:, 0]
    older = M[:, 1:]
    cnt = (~np.isnan(older)).sum(axis=1)
    total = np.nansum(older, axis=1)
    valid_mean = cnt > 0
    mean = np.where(valid_mean, total / np.where(valid_mean, cnt, 1), np.nan)
    valid = valid_mean & (np.where(valid_mean, mean, 0.0) > 0) & ~np.isnan(v1)
    safe_mean = np.where(valid, mean, 1.0)
    return np.where(valid, v1 / safe_mean, np.nan)


def _self_zscore_latest(M):
    v1 = M[:, 0]
    cnt = (~np.isnan(M)).sum(axis=1)
    total = np.nansum(M, axis=1)
    mean = np.where(cnt > 0, total / np.where(cnt > 0, cnt, 1), np.nan)
    dev_sq = np.where(np.isnan(M), 0.0, (M - mean[:, None]) ** 2)
    ss = dev_sq.sum(axis=1)
    var = np.where(cnt > 1, ss / np.where(cnt > 1, cnt - 1, 1), np.nan)
    std = np.sqrt(var)
    valid = (cnt >= 3) & (np.where(cnt >= 3, std, 0.0) > 0) & ~np.isnan(v1)
    safe_std = np.where(valid, std, 1.0)
    safe_mean = np.where(valid, mean, 0.0)
    return np.where(valid, (v1 - safe_mean) / safe_std, np.nan)


def _aerial_weighted(won, per):
    mask = ~np.isnan(won) & ~np.isnan(per)
    num = np.nansum(np.where(mask, won * per, np.nan), axis=1)
    den = np.nansum(np.where(mask, per, np.nan), axis=1)
    valid = mask.any(axis=1) & (np.where(mask.any(axis=1), den, 0.0) > 0)
    safe_den = np.where(valid, den, 1.0)
    return np.where(valid, num / safe_den, np.nan)


def _low_minutes_count(M, threshold=900):
    obs = ~np.isnan(M)
    below = obs & (np.where(obs, M, np.inf) < threshold)
    cnt = below.sum(axis=1).astype(float)
    nobs = obs.sum(axis=1)
    return np.where(nobs > 0, cnt, np.nan)


def _tier_step(t1, t2):
    valid = ~np.isnan(t1) & ~np.isnan(t2)
    return np.where(valid, t1 - t2, np.nan)


def _max_step_change(M):
    n = M.shape[0]
    out = np.full(n, np.nan)
    for i in range(n):
        # Slots are ordered s1..s5 (newest to oldest); reverse to oldest->newest.
        vals = M[i][::-1]
        vals = vals[~np.isnan(vals)]
        if vals.size < 2:
            continue
        out[i] = np.max(np.abs(np.diff(vals)))
    return out


def _cv(M):
    cnt = (~np.isnan(M)).sum(axis=1)
    total = np.nansum(M, axis=1)
    mean = np.where(cnt > 0, total / np.where(cnt > 0, cnt, 1), np.nan)
    dev_sq = np.where(np.isnan(M), 0.0, (M - mean[:, None]) ** 2)
    ss = dev_sq.sum(axis=1)
    var = np.where(cnt > 1, ss / np.where(cnt > 1, cnt - 1, 1), np.nan)
    std = np.sqrt(var)
    valid = (cnt >= 2) & (np.where(cnt >= 2, mean, 0.0) > 0)
    safe_mean = np.where(valid, mean, 1.0)
    return np.where(valid, std / safe_mean, np.nan)


def build_derived_features(df):
    n = len(df)
    out = pd.DataFrame(index=df.index)

    # 1. def_duel_win_trend_slope
    base = "Defensive duels won, %"
    cols = _slot_cols(base)
    if _all_present(df, cols):
        out["def_duel_win_trend_slope"] = _trend_slope(_numeric_matrix(df, cols))
    else:
        out["def_duel_win_trend_slope"] = np.nan

    # 2. def_activity_spike_ratio
    base = "Successful defensive actions per 90"
    cols = _slot_cols(base)
    if _all_present(df, cols):
        out["def_activity_spike_ratio"] = _spike_ratio(_numeric_matrix(df, cols))
    else:
        out["def_activity_spike_ratio"] = np.nan

    # 3. interceptions_self_zscore_latest
    base = "Interceptions per 90"
    cols = _slot_cols(base)
    if _all_present(df, cols):
        out["interceptions_self_zscore_latest"] = _self_zscore_latest(
            _numeric_matrix(df, cols)
        )
    else:
        out["interceptions_self_zscore_latest"] = np.nan

    # 4. aerial_win_rate_volume_weighted
    won_base = "Aerial duels won, %"
    per_base = "Aerial duels per 90"
    won_cols = _slot_cols(won_base)
    per_cols = _slot_cols(per_base)
    if _all_present(df, won_cols + per_cols):
        out["aerial_win_rate_volume_weighted"] = _aerial_weighted(
            _numeric_matrix(df, won_cols), _numeric_matrix(df, per_cols)
        )
    else:
        out["aerial_win_rate_volume_weighted"] = np.nan

    # 5. low_minutes_season_count
    cols = [f"minutes_s{k}" for k in SLOTS]
    if _all_present(df, cols):
        out["low_minutes_season_count"] = _low_minutes_count(_numeric_matrix(df, cols))
    else:
        out["low_minutes_season_count"] = np.nan

    # 6. tier_step_latest_vs_prior
    if _all_present(df, ["tier_s1", "tier_s2"]):
        t = _numeric_matrix(df, ["tier_s1", "tier_s2"])
        out["tier_step_latest_vs_prior"] = _tier_step(t[:, 0], t[:, 1])
    else:
        out["tier_step_latest_vs_prior"] = np.nan

    # 7. progressive_pass_max_step_change
    base = "Progressive passes per 90"
    cols = _slot_cols(base)
    if _all_present(df, cols):
        out["progressive_pass_max_step_change"] = _max_step_change(
            _numeric_matrix(df, cols)
        )
    else:
        out["progressive_pass_max_step_change"] = np.nan

    # 8. duel_win_consistency_cv
    base = "Duels won, %"
    cols = _slot_cols(base)
    if _all_present(df, cols):
        out["duel_win_consistency_cv"] = _cv(_numeric_matrix(df, cols))
    else:
        out["duel_win_consistency_cv"] = np.nan

    return out.astype(float)