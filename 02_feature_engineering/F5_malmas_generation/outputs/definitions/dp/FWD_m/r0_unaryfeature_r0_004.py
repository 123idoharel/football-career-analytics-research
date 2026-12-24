_SLOT_COUNT = 5
_SLOT_TIME = -np.arange(1, _SLOT_COUNT + 1, dtype=float)  # slot k -> t = -k


def _slot_matrix(df, prefix):
    """Return an (n_rows, 5) DataFrame of slot values for a base column prefix.
    Missing slot columns are filled with NaN so downstream logic stays robust."""
    data = {}
    for k in range(1, _SLOT_COUNT + 1):
        col = f"{prefix}_s{k}"
        if col in df.columns:
            data[k] = pd.to_numeric(df[col], errors="coerce")
        else:
            data[k] = pd.Series(np.nan, index=df.index, dtype=float)
    mat = pd.DataFrame(data, index=df.index)
    mat.columns = list(range(1, _SLOT_COUNT + 1))
    return mat.astype(float)


def _trend_slope(mat):
    """OLS slope of values against t = -k over non-null slots.
    Returns NaN when fewer than two observed slots exist."""
    Y = mat.to_numpy(dtype=float)
    mask = ~np.isnan(Y)
    cnt = mask.sum(axis=1)
    safe_cnt = np.where(cnt > 0, cnt, 1)

    Tm = np.where(mask, _SLOT_TIME[None, :], 0.0)
    Yz = np.where(mask, Y, 0.0)
    t_bar = Tm.sum(axis=1) / safe_cnt
    y_bar = Yz.sum(axis=1) / safe_cnt

    dt = np.where(mask, _SLOT_TIME[None, :] - t_bar[:, None], 0.0)
    dy = np.where(mask, Y - y_bar[:, None], 0.0)

    num = (dt * dy).sum(axis=1)
    den = (dt ** 2).sum(axis=1)

    valid = (cnt >= 2) & (den > 0)
    slope = np.full(Y.shape[0], np.nan)
    np.divide(num, den, out=slope, where=valid)
    return pd.Series(slope, index=mat.index, dtype=float)


def _derive_numeric_features(df):
    out = {}
    n = len(df)
    nan_series = pd.Series(np.nan, index=df.index, dtype=float)

    # xG per 90
    xg = _slot_matrix(df, "xG per 90")
    out["xg90_trend_slope_obs"] = _trend_slope(xg)
    out["xg90_mean_obs"] = xg.mean(axis=1, skipna=True)

    # Goal conversion, %
    gc = _slot_matrix(df, "Goal conversion, %")
    out["goal_conversion_consistency_obs"] = gc.std(axis=1, skipna=True, ddof=1)
    out["goal_conversion_mean_obs"] = gc.mean(axis=1, skipna=True)

    # Shots on target, %
    sot = _slot_matrix(df, "Shots on target, %")
    out["shots_on_target_pct_mean_obs"] = sot.mean(axis=1, skipna=True)

    # minutes
    mins = _slot_matrix(df, "minutes")
    out["minutes_mean_obs"] = mins.mean(axis=1, skipna=True)
    out["minutes_trend_slope_obs"] = _trend_slope(mins)

    # inj_days_out
    inj = _slot_matrix(df, "inj_days_out")
    out["inj_days_out_mean_obs"] = inj.mean(axis=1, skipna=True)

    # age_s1 distance from forward peak (27)
    if "age_s1" in df.columns:
        age = pd.to_numeric(df["age_s1"], errors="coerce").astype(float)
        out["age_distance_from_peak_fwd"] = (age - 27.0).abs()
    else:
        out["age_distance_from_peak_fwd"] = nan_series.copy()

    # Division move: tier_s1 - tier_d (positive = higher tier number, i.e. moved down)
    if "tier_d" in df.columns and "tier_s1" in df.columns:
        tier_d = pd.to_numeric(df["tier_d"], errors="coerce").astype(float)
        tier_s1 = pd.to_numeric(df["tier_s1"], errors="coerce").astype(float)
        out["division_move_direction"] = tier_s1 - tier_d
    else:
        out["division_move_direction"] = nan_series.copy()

    # Successful dribbles, %
    drb = _slot_matrix(df, "Successful dribbles, %")
    out["successful_dribbles_pct_mean_obs"] = drb.mean(axis=1, skipna=True)

    result = pd.DataFrame(out, index=df.index)
    return result.astype(float)


def derive_features(df):
    return _derive_numeric_features(df)