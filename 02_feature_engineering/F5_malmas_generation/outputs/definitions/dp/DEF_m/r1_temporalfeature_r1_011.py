def _has_all_columns(df, cols):
    return all(c in df.columns for c in cols)


def _numeric_series(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _numeric_frame(df, cols):
    return df[cols].apply(pd.to_numeric, errors="coerce")


def _safe_divide(numerator, denominator):
    denominator = denominator.where(denominator != 0)
    return numerator / denominator


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _padj_interceptions_step_recent_vs_history(df):
    cols = [f"PAdj Interceptions_s{k}" for k in range(1, 6)]
    if not _has_all_columns(df, cols):
        return _nan_series(df)
    frame = _numeric_frame(df, cols)
    s1 = frame.iloc[:, 0]
    hist_mean = frame.iloc[:, 1:].mean(axis=1)  # NaN when no historical slot observed
    return (s1 - hist_mean).astype(float)


def _aerial_minus_ground_duel_skew_s1(df):
    cols = ["Aerial duels won, %_s1", "Defensive duels won, %_s1"]
    if not _has_all_columns(df, cols):
        return _nan_series(df)
    return (_numeric_series(df, cols[0]) - _numeric_series(df, cols[1])).astype(float)


def _interception_share_of_defensive_actions_s1(df):
    cols = [
        "Interceptions per 90_s1",
        "Sliding tackles per 90_s1",
        "Shots blocked per 90_s1",
    ]
    if not _has_all_columns(df, cols):
        return _nan_series(df)
    inter = _numeric_series(df, cols[0])
    slide = _numeric_series(df, cols[1])
    blocks = _numeric_series(df, cols[2])
    total = inter + slide + blocks
    return _safe_divide(inter, total).astype(float)


def _long_pass_reliance_s1(df):
    cols = ["Long passes per 90_s1", "Passes per 90_s1"]
    if not _has_all_columns(df, cols):
        return _nan_series(df)
    return _safe_divide(
        _numeric_series(df, cols[0]), _numeric_series(df, cols[1])
    ).astype(float)


def _minutes_per_appearance_s1(df):
    cols = ["minutes_s1", "matches_s1"]
    if not _has_all_columns(df, cols):
        return _nan_series(df)
    return _safe_divide(
        _numeric_series(df, cols[0]), _numeric_series(df, cols[1])
    ).astype(float)


def _defensive_duel_volume_slope(df):
    cols = [f"Defensive duels per 90_s{k}" for k in range(1, 6)]
    if not _has_all_columns(df, cols):
        return _nan_series(df)
    # Vectorised least-squares slope of y against x = -k over observed slots,
    # equivalent to np.polyfit(x, y, 1)[0] per row.
    Y = _numeric_frame(df, cols).to_numpy(dtype=float)
    x = -np.arange(1, 6, dtype=float)
    mask = ~np.isnan(Y)
    n = mask.sum(axis=1).astype(float)
    Xm = np.where(mask, x[None, :], 0.0)
    Ym = np.where(mask, Y, 0.0)
    Sx = Xm.sum(axis=1)
    Sy = Ym.sum(axis=1)
    Sxy = (Xm * Ym).sum(axis=1)
    Sxx = (Xm * Xm).sum(axis=1)
    num = n * Sxy - Sx * Sy
    den = n * Sxx - Sx ** 2
    den = np.where(den != 0, den, np.nan)
    slope = num / den
    slope = np.where(n >= 2, slope, np.nan)
    return pd.Series(slope, index=df.index, dtype=float)


def _yellow_card_rate_mean_observed(df):
    cols = [f"Yellow cards per 90_s{k}" for k in range(1, 6)]
    if not _has_all_columns(df, cols):
        return _nan_series(df)
    return _numeric_frame(df, cols).mean(axis=1).astype(float)


def _fouls_suffered_minus_committed_s1(df):
    cols = ["Fouls suffered per 90_s1", "Fouls per 90_s1"]
    if not _has_all_columns(df, cols):
        return _nan_series(df)
    return (_numeric_series(df, cols[0]) - _numeric_series(df, cols[1])).astype(float)


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["padj_interceptions_step_recent_vs_history"] = _padj_interceptions_step_recent_vs_history(df)
    out["aerial_minus_ground_duel_skew_s1"] = _aerial_minus_ground_duel_skew_s1(df)
    out["interception_share_of_defensive_actions_s1"] = _interception_share_of_defensive_actions_s1(df)
    out["long_pass_reliance_s1"] = _long_pass_reliance_s1(df)
    out["minutes_per_appearance_s1"] = _minutes_per_appearance_s1(df)
    out["defensive_duel_volume_slope"] = _defensive_duel_volume_slope(df)
    out["yellow_card_rate_mean_observed"] = _yellow_card_rate_mean_observed(df)
    out["fouls_suffered_minus_committed_s1"] = _fouls_suffered_minus_committed_s1(df)
    return out