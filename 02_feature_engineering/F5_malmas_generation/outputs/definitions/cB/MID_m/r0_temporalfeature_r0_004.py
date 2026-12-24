def _num_col(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
    return np.full(len(df), np.nan)


def _slot_matrix(df, prefix, n_slots=5):
    cols = [_num_col(df, f"{prefix}_s{k}") for k in range(1, n_slots + 1)]
    if len(df) == 0:
        return np.empty((0, n_slots), dtype=float)
    return np.column_stack(cols)


def _any_present(df, cols):
    return any(c in df.columns for c in cols)


def _all_present(df, cols):
    return all(c in df.columns for c in cols)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _progressive_trend(df):
    prefix = "Progressive passes per 90"
    cols = [f"{prefix}_s{k}" for k in range(1, 6)]
    if not _any_present(df, cols):
        return _nan_series(df)
    S = _slot_matrix(df, prefix)
    x_all = -np.arange(1, 6, dtype=float)
    out = np.full(len(df), np.nan)
    for i in range(len(df)):
        mask = ~np.isnan(S[i])
        if mask.sum() < 2:
            continue
        out[i] = np.polyfit(x_all[mask], S[i][mask], 1)[0]
    return pd.Series(out, index=df.index, dtype=float)


def _market_value_momentum(df):
    cols = ["mv_end_eur_s1", "mv_start_eur_s1"]
    if not _all_present(df, cols):
        return _nan_series(df)
    end = _num_col(df, "mv_end_eur_s1")
    start = _num_col(df, "mv_start_eur_s1")
    # log requires a strictly positive ratio, so end must also be > 0
    valid = ~np.isnan(end) & ~np.isnan(start) & (start > 0) & (end > 0)
    out = np.full(len(df), np.nan)
    out[valid] = np.log(end[valid] / start[valid])
    return pd.Series(out, index=df.index, dtype=float)


def _minutes_per_appearance(df):
    mins = _slot_matrix(df, "minutes")
    apps = _slot_matrix(df, "matches")
    if not (_any_present(df, [f"minutes_s{k}" for k in range(1, 6)])
            and _any_present(df, [f"matches_s{k}" for k in range(1, 6)])):
        return _nan_series(df)
    qual = ~np.isnan(mins) & ~np.isnan(apps) & (apps > 0)
    sum_m = np.where(qual, mins, 0.0).sum(axis=1)
    sum_a = np.where(qual, apps, 0.0).sum(axis=1)
    cnt = qual.sum(axis=1)
    safe_a = np.where(sum_a > 0, sum_a, 1.0)
    out = np.where(cnt > 0, sum_m / safe_a, np.nan)
    return pd.Series(out, index=df.index, dtype=float)


def _league_tier_move(df):
    cols = ["tier_s1", "tier_s2"]
    if not _all_present(df, cols):
        return _nan_series(df)
    t1 = _num_col(df, "tier_s1")
    t2 = _num_col(df, "tier_s2")
    out = np.where(~np.isnan(t1) & ~np.isnan(t2), t1 - t2, np.nan)
    return pd.Series(out, index=df.index, dtype=float)


def _attacking_output_per_tier(df):
    cols = ["Successful attacking actions per 90_s1", "tier_s1"]
    if not _all_present(df, cols):
        return _nan_series(df)
    a = _num_col(df, "Successful attacking actions per 90_s1")
    t = _num_col(df, "tier_s1")
    valid = ~np.isnan(a) & ~np.isnan(t) & (t > 0)
    out = np.full(len(df), np.nan)
    out[valid] = a[valid] / t[valid]
    return pd.Series(out, index=df.index, dtype=float)


def _progressive_share_mean(df):
    p_prefix = "Progressive passes per 90"
    f_prefix = "Passes to final third per 90"
    if not (_any_present(df, [f"{p_prefix}_s{k}" for k in range(1, 6)])
            and _any_present(df, [f"{f_prefix}_s{k}" for k in range(1, 6)])):
        return _nan_series(df)
    P = _slot_matrix(df, p_prefix)
    F = _slot_matrix(df, f_prefix)
    qual = ~np.isnan(P) & ~np.isnan(F) & (F > 0)
    safe_F = np.where(qual, F, 1.0)
    ratio = np.where(qual, P / safe_F, 0.0)
    cnt = qual.sum(axis=1)
    total = ratio.sum(axis=1)
    out = np.where(cnt > 0, total / np.maximum(cnt, 1), np.nan)
    return pd.Series(out, index=df.index, dtype=float)


def _xa_peak_drop(df):
    prefix = "xA per 90"
    if not _any_present(df, [f"{prefix}_s{k}" for k in range(1, 6)]):
        return _nan_series(df)
    X = _slot_matrix(df, prefix)
    obs = ~np.isnan(X)
    peak = np.where(obs, X, -np.inf).max(axis=1)
    s1 = X[:, 0]
    valid = obs.any(axis=1) & ~np.isnan(s1)
    out = np.full(len(df), np.nan)
    out[valid] = peak[valid] - s1[valid]
    return pd.Series(out, index=df.index, dtype=float)


def _pass_accuracy_cv(df):
    prefix = "Accurate passes, %"
    if not _any_present(df, [f"{prefix}_s{k}" for k in range(1, 6)]):
        return _nan_series(df)
    P = _slot_matrix(df, prefix)
    obs = ~np.isnan(P)
    cnt = obs.sum(axis=1)
    cnt_safe = np.maximum(cnt, 1)
    mean = np.where(obs, P, 0.0).sum(axis=1) / cnt_safe
    dev = np.where(obs, P - mean[:, None], 0.0)
    std = np.sqrt((dev ** 2).sum(axis=1) / cnt_safe)
    valid = (cnt >= 2) & (mean > 0)
    safe_mean = np.where(valid, mean, 1.0)
    out = np.where(valid, std / safe_mean, np.nan)
    return pd.Series(out, index=df.index, dtype=float)


def _injury_days_mean(df):
    prefix = "inj_days_out"
    if not _any_present(df, [f"{prefix}_s{k}" for k in range(1, 6)]):
        return _nan_series(df)
    I = _slot_matrix(df, prefix)
    obs = ~np.isnan(I)
    cnt = obs.sum(axis=1)
    total = np.where(obs, I, 0.0).sum(axis=1)
    out = np.where(cnt > 0, total / np.maximum(cnt, 1), np.nan)
    return pd.Series(out, index=df.index, dtype=float)


def derive_career_features(df):
    result = {
        "progressive_passes_per90_trend": _progressive_trend(df),
        "market_value_momentum_s1": _market_value_momentum(df),
        "minutes_per_appearance_career": _minutes_per_appearance(df),
        "league_tier_move_s1_vs_s2": _league_tier_move(df),
        "attacking_output_per_tier_s1": _attacking_output_per_tier(df),
        "progressive_share_of_final_third_mean": _progressive_share_mean(df),
        "xA_peak_drop_to_latest": _xa_peak_drop(df),
        "pass_accuracy_cv_career": _pass_accuracy_cv(df),
        "injury_days_mean_career": _injury_days_mean(df),
    }
    return pd.DataFrame(result, index=df.index)