def _get_numeric(df, name):
    if name not in df.columns:
        return None
    return pd.to_numeric(df[name], errors="coerce")


def _stack_slots(df, stem, n_slots=5):
    cols = []
    for k in range(1, n_slots + 1):
        s = _get_numeric(df, f"{stem}_s{k}")
        if s is None:
            return None
        cols.append(s.rename(k))
    return pd.concat(cols, axis=1)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _slope_recency(M):
    arr = M.to_numpy(dtype=float)
    x_all = -np.arange(1, arr.shape[1] + 1, dtype=float)
    out = np.full(arr.shape[0], np.nan)
    for i in range(arr.shape[0]):
        row = arr[i]
        m = ~np.isnan(row)
        if m.sum() >= 2:
            out[i] = np.polyfit(x_all[m], row[m], 1)[0]
    return out


def _self_zscore_latest(M):
    s1 = M[1]
    mean = M.mean(axis=1)
    std = M.std(axis=1, ddof=1)
    cnt = M.notna().sum(axis=1)
    valid = s1.notna() & (cnt >= 3) & std.notna() & (std > 0)
    z = (s1 - mean) / std.where(std > 0)
    return z.where(valid)


def _max_abs_step_change(M):
    arr = M.to_numpy(dtype=float)
    out = np.full(arr.shape[0], np.nan)
    for i in range(arr.shape[0]):
        # oldest (s5) to newest (s1)
        vals = [arr[i, k - 1] for k in range(arr.shape[1], 0, -1)]
        vals = [v for v in vals if not np.isnan(v)]
        if len(vals) >= 2:
            out[i] = np.max(np.abs(np.diff(vals)))
    return out


def _safe_ratio(num, den):
    return num / den.where(den != 0)


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. Interception rate trend slope (recency-weighted)
    M = _stack_slots(df, "Interceptions per 90")
    if M is None:
        out["interception_rate_trend_slope_recency"] = _nan_series(df)
    else:
        out["interception_rate_trend_slope_recency"] = pd.Series(
            _slope_recency(M), index=df.index, dtype="float64"
        )

    # 2. Progressive pass self z-score (latest)
    M = _stack_slots(df, "Progressive passes per 90")
    if M is None:
        out["progressive_pass_self_zscore_latest"] = _nan_series(df)
    else:
        out["progressive_pass_self_zscore_latest"] = _self_zscore_latest(M).astype("float64")

    # 3. Defensive actions max absolute step change
    M = _stack_slots(df, "Successful defensive actions per 90")
    if M is None:
        out["def_actions_max_abs_step_change"] = _nan_series(df)
    else:
        out["def_actions_max_abs_step_change"] = pd.Series(
            _max_abs_step_change(M), index=df.index, dtype="float64"
        )

    # 4. Long pass share (latest)
    long_p = _get_numeric(df, "Long passes per 90_s1")
    passes = _get_numeric(df, "Passes per 90_s1")
    if long_p is None or passes is None:
        out["long_pass_share_latest"] = _nan_series(df)
    else:
        out["long_pass_share_latest"] = _safe_ratio(long_p, passes).astype("float64")

    # 5. Long pass accuracy latest vs career mean
    M = _stack_slots(df, "Accurate long passes, %")
    if M is None:
        out["long_pass_accuracy_latest_vs_career"] = _nan_series(df)
    else:
        career_mean = M.mean(axis=1)
        cnt = M.notna().sum(axis=1)
        s1 = M[1]
        valid = s1.notna() & (cnt >= 2)
        out["long_pass_accuracy_latest_vs_career"] = (s1 - career_mean).where(valid).astype("float64")

    # 6. Fouls per interception (latest)
    fouls = _get_numeric(df, "Fouls per 90_s1")
    inter = _get_numeric(df, "Interceptions per 90_s1")
    if fouls is None or inter is None:
        out["fouls_per_interception_latest"] = _nan_series(df)
    else:
        out["fouls_per_interception_latest"] = _safe_ratio(fouls, inter).astype("float64")

    # 7. Aerial involvement self z-score (latest)
    M = _stack_slots(df, "Aerial duels per 90")
    if M is None:
        out["aerial_involvement_self_zscore_latest"] = _nan_series(df)
    else:
        out["aerial_involvement_self_zscore_latest"] = _self_zscore_latest(M).astype("float64")

    # 8. Pass length self z-score (latest)
    M = _stack_slots(df, "Average pass length, m")
    if M is None:
        out["pass_length_self_zscore_latest"] = _nan_series(df)
    else:
        out["pass_length_self_zscore_latest"] = _self_zscore_latest(M).astype("float64")

    return out