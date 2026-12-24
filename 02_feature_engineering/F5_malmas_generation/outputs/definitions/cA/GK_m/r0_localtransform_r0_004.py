def _slot_frame(df, cols):
    out = pd.DataFrame(index=df.index)
    for c in cols:
        if c in df.columns:
            out[c] = pd.to_numeric(df[c], errors="coerce")
        else:
            out[c] = np.nan
    return out


def _ls_slope(mat, x):
    mat = np.asarray(mat, dtype=float)
    mask = ~np.isnan(mat)
    xs = np.broadcast_to(np.asarray(x, dtype=float), mat.shape)
    n = mask.sum(axis=1).astype(float)
    xz = np.where(mask, xs, 0.0)
    yz = np.where(mask, mat, 0.0)
    sx = xz.sum(axis=1)
    sy = yz.sum(axis=1)
    sxy = (xz * yz).sum(axis=1)
    sxx = (xz * xz).sum(axis=1)
    num = n * sxy - sx * sy
    den = n * sxx - sx * sx
    den_safe = np.where(den == 0, np.nan, den)
    slope = num / den_safe
    slope = np.where(n >= 2, slope, np.nan)
    return slope


def derive_features(df):
    idx = df.index
    result = pd.DataFrame(index=idx)
    slots5 = np.arange(1, 6, dtype=float)

    # 1 & 4: Prevented goals per 90
    pg_cols = [f"Prevented goals per 90_s{k}" for k in range(1, 6)]
    P = _slot_frame(df, pg_cols)
    result["prevented_goals_per90_mean_observed"] = P.mean(axis=1, skipna=True)
    result["prevented_goals_per90_trend_slope"] = _ls_slope(P.to_numpy(dtype=float), slots5)

    # 2 & 3: Save rate
    sr_cols = [f"Save rate, %_s{k}" for k in range(1, 6)]
    S = _slot_frame(df, sr_cols)
    result["save_rate_trend_slope"] = _ls_slope(S.to_numpy(dtype=float), slots5)
    result["save_rate_instability"] = S.std(axis=1, ddof=1)

    # 5: Minutes per appearance
    ratio_frames = []
    for k in range(1, 4):
        mcol = f"minutes_s{k}"
        acol = f"matches_s{k}"
        M = _slot_frame(df, [mcol, acol])
        matches = M[acol].where(M[acol] != 0)
        ratio_frames.append(M[mcol] / matches)
    R = pd.concat(ratio_frames, axis=1)
    result["minutes_per_appearance_mean_observed"] = R.mean(axis=1, skipna=True)

    # 6: Injury days out
    inj_cols = [f"inj_days_out_s{k}" for k in range(1, 6)]
    I = _slot_frame(df, inj_cols)
    inj_mean = I.mean(axis=1, skipna=True)
    inj_mean = inj_mean.where(inj_mean > -1)
    result["injury_days_out_mean_observed"] = np.log1p(inj_mean)

    # 7: Competition tier step (categorical)
    t1 = _slot_frame(df, ["tier_s1"])["tier_s1"]
    t2 = _slot_frame(df, ["tier_s2"])["tier_s2"]
    both = t1.notna() & t2.notna()
    step = pd.Series(np.nan, index=idx, dtype=object)
    step[both & (t1 < t2)] = "up"
    step[both & (t1 == t2)] = "same"
    step[both & (t1 > t2)] = "down"
    result["competition_tier_step_s1_vs_s2"] = step

    # 8: Club tier change
    c1 = _slot_frame(df, ["club_tier_s1"])["club_tier_s1"]
    c2 = _slot_frame(df, ["club_tier_s2"])["club_tier_s2"]
    result["club_tier_change_s1_vs_s2"] = c2 - c1

    # 9: Log valuation to career peak fee ratio
    mv = _slot_frame(df, ["mv_start_eur_s1"])["mv_start_eur_s1"]
    tm = _slot_frame(df, ["tm_prior_max_fee_eur_s1"])["tm_prior_max_fee_eur_s1"]
    mv_ok = mv.where(mv > -1)
    tm_ok = tm.where(tm > -1)
    result["log_valuation_to_career_peak_fee_ratio"] = np.log1p(mv_ok) - np.log1p(tm_ok)

    # 10: Shots against per 90 (log)
    sa_cols = [f"Shots against per 90_s{k}" for k in range(1, 6)]
    SA = _slot_frame(df, sa_cols)
    SA_log = np.log1p(SA.where(SA > -1))
    sa_mean = SA_log.mean(axis=1, skipna=True)
    sa_mean = sa_mean.where(sa_mean > -1)
    result["shots_against_per90_log_mean_observed"] = np.log1p(sa_mean)

    return result