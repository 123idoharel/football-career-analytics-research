def _get_numeric_series(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_frame(df, template, k_values=(1, 2, 3, 4, 5)):
    data = {}
    for k in k_values:
        data[f"s{k}"] = _get_numeric_series(df, template.format(k=k))
    return pd.DataFrame(data, index=df.index)


def _safe_divide(numerator, denominator):
    denominator = pd.to_numeric(denominator, errors="coerce").astype(float)
    denominator = denominator.where(denominator != 0)
    return numerator / denominator


def _row_slope(values_frame):
    m = values_frame.to_numpy(dtype=float)
    k = np.arange(1, m.shape[1] + 1, dtype=float)
    x = -k
    mask = ~np.isnan(m)
    w = mask.astype(float)
    y0 = np.where(mask, m, 0.0)
    xb = np.broadcast_to(x, m.shape)

    sw = w.sum(axis=1)
    sx = (w * xb).sum(axis=1)
    sy = (w * y0).sum(axis=1)
    sxx = (w * xb * xb).sum(axis=1)
    sxy = (w * xb * y0).sum(axis=1)

    num = sw * sxy - sx * sy
    den = sw * sxx - sx * sx
    valid = (sw >= 2) & (den != 0)
    safe_den = np.where(valid, den, 1.0)
    slope = np.where(valid, num / safe_den, np.nan)
    return pd.Series(slope, index=values_frame.index, dtype=float)


def _minutes_per_appearance(df):
    frames = []
    for k in range(1, 6):
        minutes = _get_numeric_series(df, f"minutes_s{k}")
        matches = _get_numeric_series(df, f"matches_s{k}")
        frames.append(_safe_divide(minutes, matches).rename(f"s{k}"))
    return pd.concat(frames, axis=1)


def _derive_features(df):
    out = {}

    prevented = _slot_frame(df, "Prevented goals per 90_s{k}")
    out["prevented_goals_per90_hist_mean"] = prevented.mean(axis=1, skipna=True)

    prevented_s1 = _get_numeric_series(df, "Prevented goals per 90_s1")
    xg_s1 = _get_numeric_series(df, "xG against per 90_s1")
    out["prevented_share_of_xg_faced_s1"] = _safe_divide(prevented_s1, xg_s1)

    save = _slot_frame(df, "Save rate, %_s{k}")
    out["save_rate_trend_slope"] = _row_slope(save)
    out["save_rate_consistency_std"] = save.std(axis=1, skipna=True, ddof=1)

    tier_d = _get_numeric_series(df, "tier_d")
    tier_s1 = _get_numeric_series(df, "tier_s1")
    out["league_tier_step_at_transfer"] = tier_d - tier_s1

    long_passes_s1 = _get_numeric_series(df, "Long passes per 90_s1")
    acc_long_s1 = _get_numeric_series(df, "Accurate long passes, %_s1")
    passes_s1 = _get_numeric_series(df, "Passes per 90_s1")
    out["successful_long_passes_per90_s1"] = long_passes_s1 * (acc_long_s1 / 100.0)
    out["long_pass_share_s1"] = _safe_divide(long_passes_s1, passes_s1)

    injury = _slot_frame(df, "inj_days_out_s{k}")
    out["injury_days_out_hist_mean"] = injury.mean(axis=1, skipna=True)

    mpa = _minutes_per_appearance(df)
    out["minutes_per_appearance_hist_mean"] = mpa.mean(axis=1, skipna=True)

    exits_s1 = _get_numeric_series(df, "Exits per 90_s1")
    shots_s1 = _get_numeric_series(df, "Shots against per 90_s1")
    out["exits_per_shot_faced_s1"] = _safe_divide(exits_s1, shots_s1)

    return pd.DataFrame(out, index=df.index)


def derive_goalkeeper_features(df):
    return _derive_features(df)