SLOTS = [1, 2, 3, 4, 5]


def _stack(df, template):
    cols = [template.format(k=k) for k in SLOTS]
    if any(c not in df.columns for c in cols):
        return None
    return np.column_stack(
        [pd.to_numeric(df[c], errors="coerce").to_numpy(dtype=float) for c in cols]
    )


def _single(df, name):
    if name not in df.columns:
        return None
    return pd.to_numeric(df[name], errors="coerce").to_numpy(dtype=float)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _masked_mean(arr):
    valid = ~np.isnan(arr)
    cnt = valid.sum(axis=1)
    total = np.where(valid, arr, 0.0).sum(axis=1)
    return np.where(cnt > 0, total / np.where(cnt > 0, cnt, 1), np.nan)


def _log1p_safe(x):
    ok = (~np.isnan(x)) & (x > -1)
    return np.log1p(np.where(ok, x, np.nan))


def _tier_adjusted_key_pass_mean(df):
    kp = _stack(df, "Key passes per 90_s{k}")
    tier = _stack(df, "tier_s{k}")
    if kp is None or tier is None:
        return _nan_series(df)
    obs = (~np.isnan(kp)) & (~np.isnan(tier))
    w = np.where(obs, (9.0 - tier) / 8.0, 0.0)
    val = np.where(obs, kp * w, 0.0)
    sw = w.sum(axis=1)
    sv = val.sum(axis=1)
    res = np.where((obs.sum(axis=1) > 0) & (sw > 0), sv / np.where(sw > 0, sw, 1.0), np.nan)
    return pd.Series(res, index=df.index, dtype=float)


def _valuation_to_peak_fee_ratio(df):
    mv = _single(df, "mv_end_eur_s1")
    tm = _single(df, "tm_prior_max_fee_eur_s1")
    if mv is None or tm is None:
        return _nan_series(df)
    ok = (~np.isnan(tm)) & (tm != 0)
    res = np.where(ok, mv / np.where(ok, tm, 1.0), np.nan)
    return pd.Series(res, index=df.index, dtype=float)


def _minutes_per_appearance_pooled(df):
    mins = _stack(df, "minutes_s{k}")
    mats = _stack(df, "matches_s{k}")
    if mins is None or mats is None:
        return _nan_series(df)
    obs = (~np.isnan(mins)) & (~np.isnan(mats))
    num = np.where(obs, mins, 0.0).sum(axis=1)
    den = 90.0 * np.where(obs, mats, 0.0).sum(axis=1)
    res = np.where(den > 0, num / np.where(den > 0, den, 1.0), np.nan)
    return pd.Series(res, index=df.index, dtype=float)


def _pooled_rate(df, volume_tpl, pct_tpl):
    vol = _stack(df, volume_tpl)
    pct = _stack(df, pct_tpl)
    if vol is None or pct is None:
        return _nan_series(df)
    obs = (~np.isnan(vol)) & (~np.isnan(pct))
    num = np.where(obs, vol * pct / 100.0, 0.0).sum(axis=1)
    den = np.where(obs, vol, 0.0).sum(axis=1)
    res = np.where(den > 0, num / np.where(den > 0, den, 1.0), np.nan)
    return pd.Series(res, index=df.index, dtype=float)


def _vertical_pass_completed_rate(df):
    return _pooled_rate(
        df,
        "Vertical passes per 90_s{k}",
        "Accurate vertical passes, %_s{k}",
    )


def _ball_winning_volume_log_mean(df):
    int = _stack(df, "Interceptions per 90_s{k}")
    sda = _stack(df, "Successful defensive actions per 90_s{k}")
    if int is None or sda is None:
        return _nan_series(df)
    obs = (~np.isnan(int)) & (~np.isnan(sda))
    total = np.where(obs, int + sda, np.nan)
    logged = _log1p_safe(total)
    return pd.Series(_masked_mean(logged), index=df.index, dtype=float)


def _shot_assist_log_mean(df):
    sa = _stack(df, "Shot assists per 90_s{k}")
    if sa is None:
        return _nan_series(df)
    return pd.Series(_masked_mean(_log1p_safe(sa)), index=df.index, dtype=float)


def _aerial_duel_won_volume_pooled(df):
    return _pooled_rate(
        df,
        "Aerial duels per 90_s{k}",
        "Aerial duels won, %_s{k}",
    )


def _long_pass_length_observed_mean(df):
    arr = _stack(df, "Average long pass length, m_s{k}")
    if arr is None:
        return _nan_series(df)
    return pd.Series(_masked_mean(arr), index=df.index, dtype=float)


def _progressive_run_trend_slope(df):
    y = _stack(df, "Progressive runs per 90_s{k}")
    if y is None:
        return _nan_series(df)
    t = np.array([-float(k) for k in SLOTS])
    m = ~np.isnan(y)
    n = m.sum(axis=1)
    n_safe = np.where(n > 0, n, 1)
    T = np.where(m, t[None, :], 0.0)
    Y = np.where(m, y, 0.0)
    tbar = T.sum(axis=1) / n_safe
    ybar = Y.sum(axis=1) / n_safe
    dt = np.where(m, t[None, :] - tbar[:, None], 0.0)
    dy = np.where(m, y - ybar[:, None], 0.0)
    cov = (dt * dy).sum(axis=1)
    var = (dt * dt).sum(axis=1)
    ok = (n >= 2) & (var > 0)
    res = np.where(ok, cov / np.where(var > 0, var, 1.0), np.nan)
    return pd.Series(res, index=df.index, dtype=float)


def _injury_days_log_mean(df):
    inj = _stack(df, "inj_days_out_s{k}")
    if inj is None:
        return _nan_series(df)
    return pd.Series(_masked_mean(_log1p_safe(inj)), index=df.index, dtype=float)


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)
    out["tier_adjusted_key_pass_mean_obs"] = _tier_adjusted_key_pass_mean(df)
    out["valuation_to_peak_fee_ratio_s1"] = _valuation_to_peak_fee_ratio(df)
    out["minutes_per_appearance_pooled_obs"] = _minutes_per_appearance_pooled(df)
    out["vertical_pass_completed_rate_pooled_obs"] = _vertical_pass_completed_rate(df)
    out["ball_winning_volume_log_mean_obs"] = _ball_winning_volume_log_mean(df)
    out["shot_assist_log_mean_obs"] = _shot_assist_log_mean(df)
    out["aerial_duel_won_volume_pooled_obs"] = _aerial_duel_won_volume_pooled(df)
    out["long_pass_length_observed_mean"] = _long_pass_length_observed_mean(df)
    out["progressive_run_trend_slope_obs"] = _progressive_run_trend_slope(df)
    out["injury_days_log_mean_obs"] = _injury_days_log_mean(df)
    return out