def _has_cols(df, cols):
    return all(c in df.columns for c in cols)


def _num(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _slot_frame(df, template, slots=range(1, 6)):
    return pd.DataFrame(
        {k: _num(df, template.format(k)) for k in slots},
        index=df.index,
    )


def _slope_series(frame):
    xs = np.array([-float(k) for k in frame.columns], dtype=float)
    Y = frame.to_numpy(dtype=float)
    M = (~np.isnan(Y)).astype(float)
    Y0 = np.where(M > 0, Y, 0.0)
    n = M.sum(axis=1)
    sx = M @ xs
    sxx = M @ (xs ** 2)
    sy = Y0.sum(axis=1)
    sxy = Y0 @ xs
    denom = n * sxx - sx ** 2
    numer = n * sxy - sx * sy
    valid = (n >= 2) & (denom != 0)
    safe = np.where(valid, denom, 1.0)
    slope = np.where(valid, numer / safe, np.nan)
    return pd.Series(slope, index=frame.index)


def _f_valuation_headroom(df):
    mv = _num(df, "mv_end_eur_s1")
    fee = _num(df, "tm_prior_max_fee_eur_s1")
    valid = mv.notna() & fee.notna() & (fee != 0)
    return (mv / (fee + 1e-6)).where(valid)


def _f_box_touch_slope(df):
    frame = _slot_frame(df, "Touches in box per 90_s{}")
    return _slope_series(frame)


def _f_injury_spell_mean(df):
    spells = []
    for k in range(1, 6):
        days = _num(df, f"inj_days_out_s{k}")
        cnt = _num(df, f"inj_count_s{k}")
        valid = days.notna() & cnt.notna() & (cnt != 0)
        spells.append((days / (cnt + 1e-6)).where(valid))
    return pd.concat(spells, axis=1).mean(axis=1, skipna=True)


def _f_minutes_s1_share_peak(df):
    frame = _slot_frame(df, "minutes_s{}")
    m1 = frame[1]
    peak = frame.max(axis=1, skipna=True)
    peak_safe = peak.where(peak != 0)
    return (m1 / peak_safe).where(m1.notna())


def _f_dribble_cv(df):
    frame = _slot_frame(df, "Successful dribbles, %_s{}")
    cnt = frame.notna().sum(axis=1)
    mean = frame.mean(axis=1, skipna=True)
    std = frame.std(axis=1, ddof=1, skipna=True)
    mean_safe = mean.where(mean != 0)
    cv = std / mean_safe
    return cv.where(cnt >= 2)


def _f_goal_conversion_slope(df):
    frame = _slot_frame(df, "Goal conversion, %_s{}")
    return _slope_series(frame)


def _f_won_offensive_duels_per90_s1(df):
    per90 = _num(df, "Offensive duels per 90_s1")
    pct = _num(df, "Offensive duels won, %_s1")
    return per90 * pct / 100.0


def _f_touch_to_shot_mean(df):
    ratios = []
    for k in range(1, 6):
        shots = _num(df, f"Shots per 90_s{k}")
        touches = _num(df, f"Touches in box per 90_s{k}")
        t = touches.where(touches > 0)
        ratios.append((shots / t).where(shots.notna() & t.notna()))
    return pd.concat(ratios, axis=1).mean(axis=1, skipna=True)


def _f_xg_per90_slope(df):
    frame = _slot_frame(df, "xG per 90_s{}")
    return _slope_series(frame)


def build_derived_features(df):
    specs = [
        (
            "valuation_headroom_s1",
            ["mv_end_eur_s1", "tm_prior_max_fee_eur_s1"],
            _f_valuation_headroom,
        ),
        (
            "box_touch_slope_observed",
            [f"Touches in box per 90_s{k}" for k in range(1, 6)],
            _f_box_touch_slope,
        ),
        (
            "mean_injury_spell_length_observed",
            [c for k in range(1, 6) for c in (f"inj_days_out_s{k}", f"inj_count_s{k}")],
            _f_injury_spell_mean,
        ),
        (
            "minutes_s1_share_of_observed_peak",
            [f"minutes_s{k}" for k in range(1, 6)],
            _f_minutes_s1_share_peak,
        ),
        (
            "successful_dribbles_pct_cv_observed",
            [f"Successful dribbles, %_s{k}" for k in range(1, 6)],
            _f_dribble_cv,
        ),
        (
            "goal_conversion_trend_slope",
            [f"Goal conversion, %_s{k}" for k in range(1, 6)],
            _f_goal_conversion_slope,
        ),
        (
            "won_offensive_duels_per90_s1",
            ["Offensive duels per 90_s1", "Offensive duels won, %_s1"],
            _f_won_offensive_duels_per90_s1,
        ),
        (
            "touch_to_shot_conversion_mean",
            [c for k in range(1, 6)
             for c in (f"Shots per 90_s{k}", f"Touches in box per 90_s{k}")],
            _f_touch_to_shot_mean,
        ),
        (
            "xg_per90_trend_slope",
            [f"xG per 90_s{k}" for k in range(1, 6)],
            _f_xg_per90_slope,
        ),
    ]

    out = {}
    for name, required, func in specs:
        if _has_cols(df, required):
            out[name] = pd.Series(
                np.asarray(func(df), dtype=float), index=df.index
            )
        else:
            out[name] = pd.Series(np.nan, index=df.index, dtype=float)

    return pd.DataFrame(out, index=df.index)