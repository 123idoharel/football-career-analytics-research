def _slot_cols(df, prefix, slots=(1, 2, 3, 4, 5), suffix=""):
    present = set(df.columns)
    found = []
    for k in slots:
        name = f"{prefix}_s{k}{suffix}"
        if name in present:
            found.append((k, name))
    return found


def _to_num(series):
    return pd.to_numeric(series, errors="coerce").astype(float)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _ls_slope_by_prefix(df, prefix, slots=(1, 2, 3, 4, 5), suffix=""):
    found = _slot_cols(df, prefix, slots, suffix)
    if len(found) < 2:
        return _nan_series(df)
    xs = np.array([-k for k, _ in found], dtype=float)
    Y = np.column_stack([_to_num(df[name]).to_numpy(dtype=float) for _, name in found])
    M = ~np.isnan(Y)
    Mf = M.astype(float)
    Y0 = np.where(M, Y, 0.0)
    n = Mf.sum(axis=1)
    sx = (Mf * xs).sum(axis=1)
    sxx = (Mf * xs * xs).sum(axis=1)
    sy = Y0.sum(axis=1)
    sxy = (Y0 * xs).sum(axis=1)
    denom = n * sxx - sx ** 2
    numer = n * sxy - sx * sy
    valid = (n >= 2) & (denom != 0)
    slope = np.where(valid, numer / np.where(valid, denom, 1.0), np.nan)
    return pd.Series(slope, index=df.index, dtype=float)


def build_derived_features(df):
    out = {}

    # valuation_headroom_s1
    if "mv_end_eur_s1" in df.columns and "tm_prior_max_fee_eur_s1" in df.columns:
        mv = _to_num(df["mv_end_eur_s1"])
        fee = _to_num(df["tm_prior_max_fee_eur_s1"])
        valid = mv.notna() & fee.notna() & (fee != 0)
        out["valuation_headroom_s1"] = (mv / (fee + 1e-6)).where(valid)
    else:
        out["valuation_headroom_s1"] = _nan_series(df)

    # box_touch_slope_observed
    out["box_touch_slope_observed"] = _ls_slope_by_prefix(
        df, "Touches in box per 90"
    )

    # mean_injury_spell_length_observed
    spells = []
    for k in range(1, 6):
        days_c = f"inj_days_out_s{k}"
        cnt_c = f"inj_count_s{k}"
        if days_c in df.columns and cnt_c in df.columns:
            days = _to_num(df[days_c])
            cnt = _to_num(df[cnt_c])
            v = days.notna() & cnt.notna() & (cnt != 0)
            spells.append((days / (cnt + 1e-6)).where(v))
    if spells:
        out["mean_injury_spell_length_observed"] = (
            pd.concat(spells, axis=1).mean(axis=1, skipna=True)
        )
    else:
        out["mean_injury_spell_length_observed"] = _nan_series(df)

    # minutes_s1_share_of_observed_peak
    mins = _slot_cols(df, "minutes")
    if mins:
        mframe = pd.concat([_to_num(df[c]) for _, c in mins], axis=1)
        peak = mframe.max(axis=1, skipna=True)
        peak_safe = peak.where(peak != 0)
        if "minutes_s1" in df.columns:
            m1 = _to_num(df["minutes_s1"])
            out["minutes_s1_share_of_observed_peak"] = (
                np.where(m1.notna(), m1 / peak_safe, np.nan)
            )
            out["minutes_s1_share_of_observed_peak"] = pd.Series(
                out["minutes_s1_share_of_observed_peak"], index=df.index, dtype=float
            )
        else:
            out["minutes_s1_share_of_observed_peak"] = _nan_series(df)
    else:
        out["minutes_s1_share_of_observed_peak"] = _nan_series(df)

    # successful_dribbles_pct_cv_observed
    dr = _slot_cols(df, "Successful dribbles, %")
    if len(dr) >= 2:
        dframe = pd.concat([_to_num(df[c]) for _, c in dr], axis=1)
        dcnt = dframe.notna().sum(axis=1)
        dmean = dframe.mean(axis=1, skipna=True)
        dstd = dframe.std(axis=1, ddof=1, skipna=True)
        dmean_safe = dmean.where(dmean != 0)
        out["successful_dribbles_pct_cv_observed"] = (dstd / dmean_safe).where(dcnt >= 2)
    else:
        out["successful_dribbles_pct_cv_observed"] = _nan_series(df)

    # goal_conversion_trend_slope
    out["goal_conversion_trend_slope"] = _ls_slope_by_prefix(
        df, "Goal conversion, %"
    )

    # won_offensive_duels_per90_s1
    if "Offensive duels per 90_s1" in df.columns and "Offensive duels won, %_s1" in df.columns:
        per90 = _to_num(df["Offensive duels per 90_s1"])
        pct = _to_num(df["Offensive duels won, %_s1"])
        out["won_offensive_duels_per90_s1"] = per90 * pct / 100.0
    else:
        out["won_offensive_duels_per90_s1"] = _nan_series(df)

    # touch_to_shot_conversion_mean
    ratios = []
    for k in range(1, 6):
        shots_c = f"Shots per 90_s{k}"
        touch_c = f"Touches in box per 90_s{k}"
        if shots_c in df.columns and touch_c in df.columns:
            shots = _to_num(df[shots_c])
            touches = _to_num(df[touch_c])
            touches_pos = touches.where(touches > 0)
            ratios.append((shots / touches_pos).where(shots.notna() & touches_pos.notna()))
    if ratios:
        out["touch_to_shot_conversion_mean"] = pd.concat(ratios, axis=1).mean(axis=1, skipna=True)
    else:
        out["touch_to_shot_conversion_mean"] = _nan_series(df)

    # xg_per90_trend_slope
    out["xg_per90_trend_slope"] = _ls_slope_by_prefix(df, "xG per 90")

    return pd.DataFrame(out, index=df.index)