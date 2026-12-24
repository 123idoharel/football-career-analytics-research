def _numcol(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _ls_slope(df, xs, cols):
    series = [_numcol(df, c) for c in cols]
    Y = np.column_stack([s.to_numpy(dtype=float) for s in series])
    X = np.asarray(xs, dtype=float)
    M = ~np.isnan(Y)
    Mf = M.astype(float)
    Y0 = np.where(M, Y, 0.0)
    n = Mf.sum(axis=1)
    sx = (Mf * X).sum(axis=1)
    sxx = (Mf * X * X).sum(axis=1)
    sy = Y0.sum(axis=1)
    sxy = (Y0 * X).sum(axis=1)
    denom = n * sxx - sx ** 2
    numer = n * sxy - sx * sy
    valid = (n >= 2) & (denom != 0)
    slope = np.where(valid, numer / np.where(valid, denom, 1.0), np.nan)
    return pd.Series(slope, index=df.index, dtype=float)


def _mean_of_ratios(pairs, index):
    parts = []
    for num, den in pairs:
        parts.append((num / den).where(num.notna() & den.notna()))
    if not parts:
        return pd.Series(np.nan, index=index, dtype=float)
    return pd.concat(parts, axis=1).mean(axis=1, skipna=True)


def build_derived_features(df):
    out = {}

    # valuation_headroom_s1
    mv = _numcol(df, "mv_end_eur_s1")
    fee = _numcol(df, "tm_prior_max_fee_eur_s1")
    valid = mv.notna() & fee.notna() & (fee != 0)
    out["valuation_headroom_s1"] = (mv / (fee + 1e-6)).where(valid)

    # box_touch_slope_observed
    out["box_touch_slope_observed"] = _ls_slope(
        df,
        [-1, -2, -3, -4, -5],
        [
            "Touches in box per 90_s1",
            "Touches in box per 90_s2",
            "Touches in box per 90_s3",
            "Touches in box per 90_s4",
            "Touches in box per 90_s5",
        ],
    )

    # mean_injury_spell_length_observed
    spells = []
    for days_c, cnt_c in [
        ("inj_days_out_s1", "inj_count_s1"),
        ("inj_days_out_s2", "inj_count_s2"),
        ("inj_days_out_s3", "inj_count_s3"),
        ("inj_days_out_s4", "inj_count_s4"),
        ("inj_days_out_s5", "inj_count_s5"),
    ]:
        days = _numcol(df, days_c)
        cnt = _numcol(df, cnt_c)
        v = days.notna() & cnt.notna() & (cnt != 0)
        spells.append((days / (cnt + 1e-6)).where(v))
    out["mean_injury_spell_length_observed"] = (
        pd.concat(spells, axis=1).mean(axis=1, skipna=True)
    )

    # minutes_s1_share_of_observed_peak
    m1 = _numcol(df, "minutes_s1")
    m2 = _numcol(df, "minutes_s2")
    m3 = _numcol(df, "minutes_s3")
    m4 = _numcol(df, "minutes_s4")
    m5 = _numcol(df, "minutes_s5")
    peak = pd.concat([m1, m2, m3, m4, m5], axis=1).max(axis=1, skipna=True)
    peak_safe = peak.where(peak != 0)
    out["minutes_s1_share_of_observed_peak"] = (m1 / peak_safe).where(m1.notna())

    # successful_dribbles_pct_cv_observed
    d1 = _numcol(df, "Successful dribbles, %_s1")
    d2 = _numcol(df, "Successful dribbles, %_s2")
    d3 = _numcol(df, "Successful dribbles, %_s3")
    d4 = _numcol(df, "Successful dribbles, %_s4")
    d5 = _numcol(df, "Successful dribbles, %_s5")
    dframe = pd.concat([d1, d2, d3, d4, d5], axis=1)
    dcnt = dframe.notna().sum(axis=1)
    dmean = dframe.mean(axis=1, skipna=True)
    dstd = dframe.std(axis=1, ddof=1, skipna=True)
    dmean_safe = dmean.where(dmean != 0)
    out["successful_dribbles_pct_cv_observed"] = (dstd / dmean_safe).where(dcnt >= 2)

    # goal_conversion_trend_slope
    out["goal_conversion_trend_slope"] = _ls_slope(
        df,
        [-1, -2, -3, -4, -5],
        [
            "Goal conversion, %_s1",
            "Goal conversion, %_s2",
            "Goal conversion, %_s3",
            "Goal conversion, %_s4",
            "Goal conversion, %_s5",
        ],
    )

    # won_offensive_duels_per90_s1
    per90 = _numcol(df, "Offensive duels per 90_s1")
    pct = _numcol(df, "Offensive duels won, %_s1")
    out["won_offensive_duels_per90_s1"] = per90 * pct / 100.0

    # touch_to_shot_conversion_mean
    pairs = []
    for shots_c, touch_c in [
        ("Shots per 90_s1", "Touches in box per 90_s1"),
        ("Shots per 90_s2", "Touches in box per 90_s2"),
        ("Shots per 90_s3", "Touches in box per 90_s3"),
        ("Shots per 90_s4", "Touches in box per 90_s4"),
        ("Shots per 90_s5", "Touches in box per 90_s5"),
    ]:
        shots = _numcol(df, shots_c)
        touches = _numcol(df, touch_c)
        touches_pos = touches.where(touches > 0)
        pairs.append((shots, touches_pos))
    out["touch_to_shot_conversion_mean"] = _mean_of_ratios(pairs, df.index)

    # xg_per90_trend_slope
    out["xg_per90_trend_slope"] = _ls_slope(
        df,
        [-1, -2, -3, -4, -5],
        [
            "xG per 90_s1",
            "xG per 90_s2",
            "xG per 90_s3",
            "xG per 90_s4",
            "xG per 90_s5",
        ],
    )

    return pd.DataFrame(out, index=df.index)