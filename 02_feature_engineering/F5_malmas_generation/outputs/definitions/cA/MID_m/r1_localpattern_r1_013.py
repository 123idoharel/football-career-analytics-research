SLOTS = [1, 2, 3, 4, 5]


def _num(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_frame(df, base):
    return pd.DataFrame(
        {k: _num(df, f"{base}_s{k}") for k in SLOTS},
        index=df.index,
        dtype=float,
    )


def _safe_div(num, den):
    out = num / den
    return out.where(np.isfinite(out))


def derive_features(df):
    out = {}

    # 1. Injury days per 1000 minutes over observed slots
    inj = _slot_frame(df, "inj_days_out")
    mins = _slot_frame(df, "minutes")
    mask = inj.notna() & mins.notna()
    any_obs = mask.any(axis=1)
    inj_tot = inj.where(mask).sum(axis=1)
    min_tot = mins.where(mask).sum(axis=1)
    ratio = _safe_div(inj_tot, min_tot) * 1000
    out["injury_days_per_1000_minutes_obs"] = ratio.where(
        any_obs & (min_tot > 0)
    )

    # 2. Shots to box touches ratio (s1)
    shots = _num(df, "Shots per 90_s1")
    touches = _num(df, "Touches in box per 90_s1")
    ratio2 = _safe_div(shots, touches).where(touches > 0)
    out["shot_to_box_touch_ratio_s1"] = ratio2.where(shots.notna())

    # 3. Recent z-score of defensive actions
    M = _slot_frame(df, "Successful defensive actions per 90")
    s1 = M[1]
    cnt = M.notna().sum(axis=1)
    mu = M.mean(axis=1)
    sd = M.std(axis=1, ddof=1)
    z = _safe_div(s1 - mu, sd).where(s1.notna() & (cnt >= 2))
    out["defensive_action_recent_z_obs"] = z

    # 4. Percentile rank of latest interception reading
    M = _slot_frame(df, "Interceptions per 90")
    s1 = M[1]
    n = M.notna().sum(axis=1)
    less = M.lt(s1, axis=0).sum(axis=1)
    ties_other = M[[2, 3, 4, 5]].eq(s1, axis=0).sum(axis=1)
    pct = _safe_div(less + 0.5 * ties_other, n - 1).where(
        s1.notna() & (n >= 2)
    )
    out["interception_history_percentile_s1"] = pct

    # 5. Coefficient of variation of progressive runs
    M = _slot_frame(df, "Progressive runs per 90")
    cnt = M.notna().sum(axis=1)
    mu = M.mean(axis=1)
    sd = M.std(axis=1, ddof=1)
    cv = _safe_div(sd, mu).where((cnt >= 2) & (mu > 0))
    out["progressive_run_volume_cv_obs"] = cv

    # 6. Slope of shot volume over time (x = -k, so recent slots have larger x)
    M = _slot_frame(df, "Shots per 90")
    mask = M.notna().values
    xs = np.array([-k for k in SLOTS], dtype=float)
    Xmat = np.where(mask, xs[None, :], np.nan)
    Y = M.values
    n_obs = mask.sum(axis=1).astype(float)
    Sx = np.nansum(Xmat, axis=1)
    Sy = np.nansum(Y, axis=1)
    Sxy = np.nansum(Xmat * Y, axis=1)
    Sxx = np.nansum(Xmat ** 2, axis=1)
    denom = n_obs * Sxx - Sx ** 2
    numer = n_obs * Sxy - Sx * Sy
    valid = (n_obs >= 2) & (denom > 0)
    slope = np.where(valid, numer / np.where(valid, denom, 1.0), np.nan)
    out["shot_volume_slope_obs"] = pd.Series(slope, index=df.index)

    # 7. Recent change in dribble success vs earlier seasons
    S = _slot_frame(df, "Successful dribbles, %")
    D = _slot_frame(df, "Dribbles per 90")
    s1 = S[1]
    others = [2, 3, 4, 5]
    comp_mask = S[others].notna() & D[others].notna()
    vals = S[others].where(comp_mask)
    mean_other = vals.mean(axis=1)
    has_comp = comp_mask.any(axis=1)
    delta = (s1 - mean_other).where(s1.notna() & has_comp)
    out["dribble_success_recent_delta_obs"] = delta

    # 8. Relative range of passes per 90
    M = _slot_frame(df, "Passes per 90")
    cnt = M.notna().sum(axis=1)
    rng = M.max(axis=1) - M.min(axis=1)
    mu = M.mean(axis=1)
    rel = _safe_div(rng, mu).where((cnt >= 2) & (mu > 0))
    out["pass_volume_relative_range_obs"] = rel

    result = pd.DataFrame(out, index=df.index)
    return result[
        [
            "injury_days_per_1000_minutes_obs",
            "shot_to_box_touch_ratio_s1",
            "defensive_action_recent_z_obs",
            "interception_history_percentile_s1",
            "progressive_run_volume_cv_obs",
            "shot_volume_slope_obs",
            "dribble_success_recent_delta_obs",
            "pass_volume_relative_range_obs",
        ]
    ]