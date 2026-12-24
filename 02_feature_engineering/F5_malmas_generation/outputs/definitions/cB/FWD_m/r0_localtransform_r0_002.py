def _slot_frame(df, prefix):
    cols = [f"{prefix}_s{k}" for k in range(1, 6)]
    frame = pd.DataFrame(index=df.index)
    for c in cols:
        if c in df.columns:
            frame[c] = pd.to_numeric(df[c], errors="coerce").astype(float)
        else:
            frame[c] = np.nan
    return frame


def _slot_series(df, prefix, k=1):
    name = f"{prefix}_s{k}"
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. successful_dribbles_per90_career_mean
    dribbles = _slot_frame(df, "Dribbles per 90")
    succ_pct = _slot_frame(df, "Successful dribbles, %")
    succ_vals = dribbles * succ_pct / 100.0
    succ_vals = succ_vals.where(succ_pct.notna())
    out["successful_dribbles_per90_career_mean"] = succ_vals.mean(axis=1, skipna=True)

    # 2. xa_per90_trend_slope
    Y_df = _slot_frame(df, "xA per 90")
    Y = Y_df.values
    M = ~np.isnan(Y)
    Y0 = np.where(M, Y, 0.0)
    T = np.broadcast_to(np.array([-1.0, -2.0, -3.0, -4.0, -5.0]), Y.shape)
    cnt = M.sum(axis=1)
    safe_cnt = np.where(cnt > 0, cnt, 1)
    Tm = (M * T).sum(axis=1) / safe_cnt
    Ym = (M * Y0).sum(axis=1) / safe_cnt
    dT = np.where(M, T - Tm[:, None], 0.0)
    dY = np.where(M, Y0 - Ym[:, None], 0.0)
    Sxy = (dT * dY).sum(axis=1)
    Sxx = (dT * dT).sum(axis=1)
    valid = (cnt >= 2) & (Sxx > 0)
    slope = np.where(valid, Sxy / np.where(Sxx > 0, Sxx, 1.0), np.nan)
    out["xa_per90_trend_slope"] = pd.Series(slope, index=df.index, dtype=float)

    # 3. finishing_overperformance_career_mean
    goals = _slot_frame(df, "Goals per 90")
    xg = _slot_frame(df, "xG per 90")
    diff = (goals - xg).where(xg.notna())
    out["finishing_overperformance_career_mean"] = diff.mean(axis=1, skipna=True)

    # 4. xg_per_shot_s1
    xg1 = _slot_series(df, "xG per 90", 1)
    shots1 = _slot_series(df, "Shots per 90", 1)
    out["xg_per_shot_s1"] = (xg1 / shots1.where(shots1 > 0)).astype(float)

    # 5. aerial_wins_per90_career_mean
    aerial_vol = _slot_frame(df, "Aerial duels per 90")
    aerial_pct = _slot_frame(df, "Aerial duels won, %")
    aerial_wins = (aerial_vol * aerial_pct / 100.0).where(aerial_pct.notna())
    out["aerial_wins_per90_career_mean"] = aerial_wins.mean(axis=1, skipna=True)

    # 6. offensive_duel_form_vs_career
    off_df = _slot_frame(df, "Offensive duels won, %")
    off_s1 = off_df["Offensive duels won, %_s1"]
    off_mean = off_df.mean(axis=1, skipna=True)
    out["offensive_duel_form_vs_career"] = (off_s1 - off_mean).where(off_s1.notna())

    # 7. goal_conversion_volatility
    conv = _slot_frame(df, "Goal conversion, %")
    out["goal_conversion_volatility"] = conv.std(axis=1, ddof=1, skipna=True)

    # 8. market_value_momentum_s1_vs_s2
    mv1 = _slot_series(df, "mv_start_eur", 1)
    mv2 = _slot_series(df, "mv_start_eur", 2)
    mask = (mv1 > 0) & (mv2 > 0)
    ratio = mv1.where(mask) / mv2.where(mask)
    out["market_value_momentum_s1_vs_s2"] = np.log(ratio).astype(float)

    # 9. league_tier_change_s2_to_s1
    tier1 = _slot_series(df, "tier", 1)
    tier2 = _slot_series(df, "tier", 2)
    out["league_tier_change_s2_to_s1"] = (tier2 - tier1).astype(float)

    # 10. injury_days_mean_observed
    inj = _slot_frame(df, "inj_days_out")
    out["injury_days_mean_observed"] = inj.mean(axis=1, skipna=True)

    return out