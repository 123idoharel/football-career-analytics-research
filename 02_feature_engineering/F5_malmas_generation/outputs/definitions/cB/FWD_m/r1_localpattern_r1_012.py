def _numeric_col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _has_columns(df, names):
    return all(n in df.columns for n in names)


def _safe_divide(num, den):
    den = den.where(den != 0)
    return num / den


def _goals_recent_to_peak_ratio(df):
    cols = [f"Goals per 90_s{k}" for k in range(1, 6)]
    if not _has_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype=float)
    G = pd.concat([_numeric_col(df, c) for c in cols], axis=1)
    s1 = G.iloc[:, 0]
    peak = G.max(axis=1, skipna=True)
    valid = s1.notna() & peak.notna() & (peak > 0)
    ratio = _safe_divide(s1, peak)
    return ratio.where(valid)


def _goals_recent_zscore_vs_history(df):
    cols = [f"Goals per 90_s{k}" for k in range(1, 6)]
    if not _has_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype=float)
    G = pd.concat([_numeric_col(df, c) for c in cols], axis=1)
    s1 = G.iloc[:, 0]
    H = G.iloc[:, 1:5]
    n = H.count(axis=1)
    mean = H.mean(axis=1, skipna=True)
    std = H.std(axis=1, ddof=1, skipna=True)
    valid = (n >= 2) & std.notna() & (std > 0) & s1.notna()
    z = _safe_divide(s1 - mean, std)
    return z.where(valid)


def _goals_minus_xg_residual_std(df):
    g_cols = [f"Goals per 90_s{k}" for k in range(1, 6)]
    x_cols = [f"xG per 90_s{k}" for k in range(1, 6)]
    if not _has_columns(df, g_cols + x_cols):
        return pd.Series(np.nan, index=df.index, dtype=float)
    residuals = []
    for g, x in zip(g_cols, x_cols):
        residuals.append(_numeric_col(df, g) - _numeric_col(df, x))
    R = pd.concat(residuals, axis=1)
    cnt = R.count(axis=1)
    std = R.std(axis=1, ddof=0, skipna=True)
    return std.where(cnt >= 2)


def _box_touch_to_goal_efficiency_s1(df):
    cols = ["Goals per 90_s1", "Touches in box per 90_s1"]
    if not _has_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype=float)
    goals = _numeric_col(df, cols[0])
    touches = _numeric_col(df, cols[1])
    return _safe_divide(goals, touches)


def _completed_box_passes_per90_s1(df):
    cols = ["Passes to penalty area per 90_s1", "Accurate passes to penalty area, %_s1"]
    if not _has_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype=float)
    volume = _numeric_col(df, cols[0])
    pct = _numeric_col(df, cols[1])
    return volume * pct / 100.0


def _completed_dribbles_per90_s1(df):
    cols = ["Dribbles per 90_s1", "Successful dribbles, %_s1"]
    if not _has_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype=float)
    attempts = _numeric_col(df, cols[0])
    pct = _numeric_col(df, cols[1])
    return attempts * pct / 100.0


def _aerial_wins_per90_s1(df):
    cols = ["Aerial duels per 90_s1", "Aerial duels won, %_s1"]
    if not _has_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype=float)
    duels = _numeric_col(df, cols[0])
    pct = _numeric_col(df, cols[1])
    return duels * pct / 100.0


def _tier_adjusted_np_goals_per90_s1(df):
    cols = ["Non-penalty goals per 90_s1", "tier_s1"]
    if not _has_columns(df, cols):
        return pd.Series(np.nan, index=df.index, dtype=float)
    np_goals = _numeric_col(df, cols[0])
    tier = _numeric_col(df, cols[1])
    return np_goals * tier


def derive_forward_features(df):
    out = pd.DataFrame(index=df.index)
    out["goals_per90_recent_to_peak_ratio"] = _goals_recent_to_peak_ratio(df)
    out["goals_recent_zscore_vs_history"] = _goals_recent_zscore_vs_history(df)
    out["goals_minus_xg_residual_std"] = _goals_minus_xg_residual_std(df)
    out["box_touch_to_goal_efficiency_s1"] = _box_touch_to_goal_efficiency_s1(df)
    out["completed_box_passes_per90_s1"] = _completed_box_passes_per90_s1(df)
    out["completed_dribbles_per90_s1"] = _completed_dribbles_per90_s1(df)
    out["aerial_wins_per90_s1"] = _aerial_wins_per90_s1(df)
    out["tier_adjusted_np_goals_per90_s1"] = _tier_adjusted_np_goals_per90_s1(df)
    return out.astype(float)