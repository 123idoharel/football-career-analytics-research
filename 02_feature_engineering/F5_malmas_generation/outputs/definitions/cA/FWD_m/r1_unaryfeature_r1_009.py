_SLOTS = [1, 2, 3, 4, 5]


def _slot_frame(df, base):
    """Return a float DataFrame (rows x slots s1..s5) of a base column family.
    Missing slot columns are returned as all-NaN."""
    out = pd.DataFrame(index=df.index, columns=[f"s{k}" for k in _SLOTS], dtype=float)
    for k in _SLOTS:
        col = f"{base}_s{k}"
        if col in df.columns:
            out[f"s{k}"] = pd.to_numeric(df[col], errors="coerce").astype(float)
        else:
            out[f"s{k}"] = np.nan
    return out


def _single_column(df, base):
    if base in df.columns:
        return pd.to_numeric(df[base], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _ls_slope(slot_df):
    """Least-squares slope of values against x = -k over observed slots.
    Null where fewer than 2 slots are observed."""
    xs = np.array([-k for k in _SLOTS], dtype=float)
    mat = slot_df.to_numpy(dtype=float)
    mask = ~np.isnan(mat)
    y = np.where(mask, mat, 0.0)
    n = mask.sum(axis=1).astype(float)
    sx = (mask * xs).sum(axis=1)
    sy = y.sum(axis=1)
    sxx = (mask * xs * xs).sum(axis=1)
    sxy = (mask * xs * y).sum(axis=1)
    num = n * sxy - sx * sy
    den = n * sxx - sx ** 2
    valid = (n >= 2) & (den != 0)
    result = np.full(mat.shape[0], np.nan)
    result[valid] = num[valid] / den[valid]
    return pd.Series(result, index=slot_df.index, dtype=float)


def compute_derived_features(df):
    features = {}

    # 1. log10 of most recent end-of-season market value (s1), positive only
    mv = _single_column(df, "mv_end_eur_s1")
    mv_pos = mv.where(mv > 0)
    features["log10_market_value_end_s1"] = np.log10(mv_pos)

    # 2. Peak non-penalty goals per 90 across observed seasons
    npg = _slot_frame(df, "Non-penalty goals per 90")
    features["non_penalty_goals_per90_observed_peak"] = npg.max(axis=1, skipna=True)

    # 3. Least-squares trend slope of xG per 90 (x = -k, s1 most recent)
    xg = _slot_frame(df, "xG per 90")
    features["xg_per90_trend_slope"] = _ls_slope(xg)

    # 4. Latest shots per 90 relative to own observed peak
    shots = _slot_frame(df, "Shots per 90")
    shots_peak = shots.max(axis=1, skipna=True)
    shots_peak_safe = shots_peak.where(shots_peak != 0)
    features["shots_per90_latest_vs_peak"] = shots["s1"] / shots_peak_safe

    # 5. Least-squares trend slope of touches in box per 90 (x = -k)
    tib = _slot_frame(df, "Touches in box per 90")
    features["touches_in_box_per90_trend_slope"] = _ls_slope(tib)

    # 6. Mean of log1p(injury days out) over observed seasons
    inj = _slot_frame(df, "inj_days_out")
    inj_valid = inj.where(inj > -1)
    features["inj_days_out_log1p_observed_mean"] = np.log1p(inj_valid).mean(axis=1, skipna=True)

    # 7. Mean aerial duels per 90 over observed seasons
    aerial = _slot_frame(df, "Aerial duels per 90")
    features["aerial_duels_per90_observed_mean"] = aerial.mean(axis=1, skipna=True)

    result = pd.DataFrame(
        {name: pd.Series(values, index=df.index, dtype=float) for name, values in features.items()},
        index=df.index,
    )
    return result