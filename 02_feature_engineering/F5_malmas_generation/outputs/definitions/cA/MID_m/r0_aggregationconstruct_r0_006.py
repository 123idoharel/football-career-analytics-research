_SLOTS = [1, 2, 3, 4, 5]


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_cols(df, base):
    names = [f"{base}_s{k}" for k in _SLOTS]
    if all(n in df.columns for n in names):
        return pd.DataFrame(
            {k: pd.to_numeric(df[n], errors="coerce") for k, n in zip(_SLOTS, names)},
            index=df.index,
        )
    return None


def _single_col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce")
    return None


def _xa_assist_gap_mean_obs(df):
    xa = _slot_cols(df, "xA per 90")
    ast = _slot_cols(df, "Assists per 90")
    if xa is None or ast is None:
        return _nan_series(df)
    gap = (xa - ast).where(xa.notna())
    return gap.mean(axis=1, skipna=True)


def _prog_pass_volume_slope_obs(df):
    pp = _slot_cols(df, "Progressive passes per 90")
    if pp is None:
        return _nan_series(df)
    out = np.full(len(df), np.nan)
    x_all = np.array([-k for k in _SLOTS], dtype=float)
    vals = pp.to_numpy(dtype=float)
    for i in range(len(df)):
        row = vals[i]
        m = ~np.isnan(row)
        if m.sum() >= 2:
            coef = np.polyfit(x_all[m], row[m], 1)
            out[i] = coef[0]
    return pd.Series(out, index=df.index)


def _prog_pass_accuracy_mean_obs(df):
    acc = _slot_cols(df, "Accurate progressive passes, %")
    if acc is None:
        return _nan_series(df)
    return acc.mean(axis=1, skipna=True)


def _dribble_success_mean_obs(df):
    succ = _slot_cols(df, "Successful dribbles, %")
    drib = _slot_cols(df, "Dribbles per 90")
    if succ is None or drib is None:
        return _nan_series(df)
    masked = succ.where(drib.notna() & succ.notna())
    return masked.mean(axis=1, skipna=True)


def _pass_accuracy_volatility_obs(df):
    acc = _slot_cols(df, "Accurate passes, %")
    if acc is None:
        return _nan_series(df)
    return acc.std(axis=1, ddof=1, skipna=True)


def _tier_step_s1_vs_s2(df):
    tier = _slot_cols(df, "tier")
    if tier is None:
        return _nan_series(df)
    return tier[2] - tier[1]


def _club_tier_recent_vs_history(df):
    ct = _slot_cols(df, "club_tier")
    if ct is None:
        return _nan_series(df)
    hist_mean = ct.mean(axis=1, skipna=True)
    return (ct[1] - hist_mean).where(ct[1].notna())


def _minutes_per_appearance_s1(df):
    mins = _single_col(df, "minutes_s1")
    matches = _single_col(df, "matches_s1")
    if mins is None or matches is None:
        return _nan_series(df)
    return mins / matches.where(matches > 0)


def _injury_days_per_1000min_obs(df):
    inj = _slot_cols(df, "inj_days_out")
    mins = _slot_cols(df, "minutes")
    if inj is None or mins is None:
        return _nan_series(df)
    mask = inj.notna() & mins.notna()
    inj_sum = inj.where(mask).sum(axis=1, min_count=1)
    min_sum = mins.where(mask).sum(axis=1, min_count=1)
    denom = (min_sum / 1000.0).where(lambda s: s != 0)
    return inj_sum / denom


def _xg_per_shot_s1(df):
    xg = _single_col(df, "xG per 90_s1")
    sh = _single_col(df, "Shots per 90_s1")
    if xg is None or sh is None:
        return _nan_series(df)
    return xg / sh.where(sh > 0)


def _log_mv_start_s1_vs_obs_mean(df):
    mv = _slot_cols(df, "mv_start_eur")
    if mv is None:
        return _nan_series(df)
    observed = mv.notna()
    bad_rows = (observed & ~(mv > 0)).any(axis=1)
    logs = np.log(mv.where(mv > 0))
    obs_mean = logs.mean(axis=1, skipna=True)
    obs_count = logs.notna().sum(axis=1)
    result = logs[1] - obs_mean
    valid = (~bad_rows) & logs[1].notna() & (obs_count >= 2)
    return result.where(valid)


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["xa_assist_gap_mean_obs"] = _xa_assist_gap_mean_obs(df)
    out["prog_pass_volume_slope_obs"] = _prog_pass_volume_slope_obs(df)
    out["prog_pass_accuracy_mean_obs"] = _prog_pass_accuracy_mean_obs(df)
    out["dribble_success_mean_obs"] = _dribble_success_mean_obs(df)
    out["pass_accuracy_volatility_obs"] = _pass_accuracy_volatility_obs(df)
    out["tier_step_s1_vs_s2"] = _tier_step_s1_vs_s2(df)
    out["club_tier_recent_vs_history"] = _club_tier_recent_vs_history(df)
    out["minutes_per_appearance_s1"] = _minutes_per_appearance_s1(df)
    out["injury_days_per_1000min_obs"] = _injury_days_per_1000min_obs(df)
    out["xg_per_shot_s1"] = _xg_per_shot_s1(df)
    out["log_mv_start_s1_vs_obs_mean"] = _log_mv_start_s1_vs_obs_mean(df)
    return out