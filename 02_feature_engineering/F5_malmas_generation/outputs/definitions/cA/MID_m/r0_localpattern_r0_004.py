def _safe_series(index, values):
    return pd.Series(values, index=index, dtype="float64")


def _slot_matrix(df, base, max_slots=5):
    n = len(df)
    mat = np.full((n, max_slots), np.nan, dtype=float)
    for i in range(1, max_slots + 1):
        col = f"{base}_s{i}"
        if col in df.columns:
            mat[:, i - 1] = pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
    return mat


def _single_column(df, base):
    col = f"{base}_s1"
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
    return np.full(len(df), np.nan, dtype=float)


def _masked_stats(mat):
    valid = ~np.isnan(mat)
    cnt = valid.sum(axis=1)
    total = np.where(valid, mat, 0.0).sum(axis=1)
    mean = np.where(cnt > 0, total / np.maximum(cnt, 1), np.nan)
    dev = np.where(valid, mat - mean[:, None], 0.0)
    var = (dev ** 2).sum(axis=1) / np.maximum(cnt - 1, 1)
    std = np.where(cnt >= 2, np.sqrt(var), np.nan)
    return cnt, mean, std


def _safe_ratio(num, den, ok):
    den_safe = np.where(ok, den, 1.0)
    return np.where(ok, num / den_safe, np.nan)


def _feature_key_pass_recent_peak_flag(df):
    mat = _slot_matrix(df, "Key passes per 90")
    cnt = (~np.isnan(mat)).sum(axis=1)
    s1 = mat[:, 0]
    maxv = np.where(~np.isnan(mat), mat, -np.inf).max(axis=1)
    ok = (cnt >= 2) & (~np.isnan(s1))
    flag = np.where(ok, (s1 >= maxv).astype(float), np.nan)
    return flag


def _feature_smart_pass_density_s1(df):
    num = _single_column(df, "Smart passes per 90")
    den = _single_column(df, "Passes per 90")
    ok = (~np.isnan(num)) & (~np.isnan(den)) & (den > 0)
    return _safe_ratio(num, den, ok)


def _feature_long_pass_directness_s1(df):
    num = _single_column(df, "Long passes per 90")
    den = _single_column(df, "Passes per 90")
    ok = (~np.isnan(num)) & (~np.isnan(den)) & (den > 0)
    return _safe_ratio(num, den, ok)


def _feature_offensive_duel_share_s1(df):
    o = _single_column(df, "Offensive duels per 90")
    d = _single_column(df, "Defensive duels per 90")
    total = o + d
    ok = (~np.isnan(o)) & (~np.isnan(d)) & (total > 0)
    return _safe_ratio(o, total, ok)


def _feature_pass_accuracy_curvature(df):
    mat = _slot_matrix(df, "Accurate passes, %")
    n = mat.shape[0]
    recent = np.full((n, 3), np.nan, dtype=float)
    for i in range(n):
        row = mat[i]
        vals = row[~np.isnan(row)]
        if len(vals) >= 3:
            recent[i] = vals[:3]
    latest, middle, oldest = recent[:, 0], recent[:, 1], recent[:, 2]
    return (latest - middle) - (middle - oldest)


def _feature_pass_accuracy_volatility(df):
    mat = _slot_matrix(df, "Accurate passes, %")
    _, _, std = _masked_stats(mat)
    return std


def _feature_dribble_volume_cv(df):
    mat = _slot_matrix(df, "Dribbles per 90")
    cnt, mean, std = _masked_stats(mat)
    ok = (cnt >= 2) & (mean > 0) & (~np.isnan(std))
    return _safe_ratio(std, mean, ok)


def _feature_key_pass_spike_z(df):
    mat = _slot_matrix(df, "Key passes per 90")
    latest = mat[:, 0]
    prior = mat[:, 1:5]
    cnt, mean, std = _masked_stats(prior)
    ok = (~np.isnan(latest)) & (cnt >= 2) & (~np.isnan(std)) & (std > 0)
    return _safe_ratio(latest - mean, std, ok)


def _feature_progression_to_final_third_ratio_s1(df):
    num = _single_column(df, "Progressive passes per 90")
    den = _single_column(df, "Passes to final third per 90")
    ok = (~np.isnan(num)) & (~np.isnan(den)) & (den > 0)
    return _safe_ratio(num, den, ok)


def build_derived_features(df):
    idx = df.index
    features = {
        "key_pass_recent_peak_flag": _feature_key_pass_recent_peak_flag,
        "smart_pass_density_s1": _feature_smart_pass_density_s1,
        "long_pass_directness_s1": _feature_long_pass_directness_s1,
        "offensive_duel_share_s1": _feature_offensive_duel_share_s1,
        "pass_accuracy_curvature": _feature_pass_accuracy_curvature,
        "pass_accuracy_volatility": _feature_pass_accuracy_volatility,
        "dribble_volume_cv": _feature_dribble_volume_cv,
        "key_pass_spike_z": _feature_key_pass_spike_z,
        "progression_to_final_third_ratio_s1": _feature_progression_to_final_third_ratio_s1,
    }
    out = {}
    for name, func in features.items():
        out[name] = _safe_series(idx, func(df))
    return pd.DataFrame(out, index=idx)