def _numeric_series(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _missing_check(df, required_cols):
    return all(col in df.columns for col in required_cols)


def _tier_step_up_s1_vs_s2(df):
    required = ["tier_s1", "tier_s2"]
    if not _missing_check(df, required):
        return pd.Series(np.nan, index=df.index, name="tier_step_up_s1_vs_s2")
    t1 = _numeric_series(df, "tier_s1")
    t2 = _numeric_series(df, "tier_s2")
    delta = t2 - t1
    out = pd.Series(np.sign(delta.astype(float)), index=df.index)
    out = out.where(t1.notna() & t2.notna())
    return out.rename("tier_step_up_s1_vs_s2")


def _offensive_duel_win_shrunk_s1(df):
    required = ["Offensive duels won, %_s1", "Offensive duels per 90_s1"]
    if not _missing_check(df, required):
        return pd.Series(np.nan, index=df.index, name="offensive_duel_win_shrunk_s1")
    won = _numeric_series(df, "Offensive duels won, %_s1")
    vol = _numeric_series(df, "Offensive duels per 90_s1")
    m = 43.08
    k = 10.0
    denom = vol + k
    valid = won.notna() & vol.notna() & (denom != 0)
    num = won * vol + m * k
    out = pd.Series(np.nan, index=df.index, dtype=float)
    out.loc[valid] = (num[valid] / denom[valid]).astype(float)
    return out.rename("offensive_duel_win_shrunk_s1")


def _market_value_log_growth_s1(df):
    required = ["mv_start_eur_s1", "mv_end_eur_s1"]
    if not _missing_check(df, required):
        return pd.Series(np.nan, index=df.index, name="market_value_log_growth_s1")
    start = _numeric_series(df, "mv_start_eur_s1")
    end = _numeric_series(df, "mv_end_eur_s1")
    valid = start.notna() & end.notna() & (start > 0) & (end > 0)
    out = pd.Series(np.nan, index=df.index, dtype=float)
    ratio = end[valid] / start[valid]
    out.loc[valid] = np.log10(ratio.astype(float))
    return out.rename("market_value_log_growth_s1")


def _progressive_pass_accuracy_mean_obs(df):
    cols = [f"Accurate progressive passes, %_s{i}" for i in range(1, 6)]
    if not _missing_check(df, cols):
        return pd.Series(np.nan, index=df.index, name="progressive_pass_accuracy_mean_obs")
    vals = pd.concat([_numeric_series(df, c) for c in cols], axis=1)
    out = vals.mean(axis=1, skipna=True)
    return out.rename("progressive_pass_accuracy_mean_obs")


def _final_third_accuracy_std_obs(df):
    cols = [f"Accurate passes to final third, %_s{i}" for i in range(1, 6)]
    if not _missing_check(df, cols):
        return pd.Series(np.nan, index=df.index, name="final_third_accuracy_std_obs")
    vals = pd.concat([_numeric_series(df, c) for c in cols], axis=1)
    count = vals.notna().sum(axis=1)
    std = vals.std(axis=1, ddof=0, skipna=True)
    out = std.where(count >= 2)
    return out.rename("final_third_accuracy_std_obs")


def _xa_per90_winsorised_log_s1(df):
    col = "xA per 90_s1"
    if not _missing_check(df, [col]):
        return pd.Series(np.nan, index=df.index, name="xa_per90_winsorised_log_s1")
    x = _numeric_series(df, col).astype(float)
    capped = x.clip(upper=0.25)
    out = np.log1p(capped)
    return pd.Series(out, index=df.index).rename("xa_per90_winsorised_log_s1")


def _injury_days_outlier_flag_s1(df):
    col = "inj_days_out_s1"
    if not _missing_check(df, [col]):
        return pd.Series(np.nan, index=df.index, name="injury_days_outlier_flag_s1")
    x = _numeric_series(df, col)
    out = pd.Series(np.nan, index=df.index, dtype=float)
    valid = x.notna()
    out.loc[valid] = (x[valid] > 133.1).astype(float)
    return out.rename("injury_days_outlier_flag_s1")


def _shot_volume_quartile_s1(df):
    col = "Shots per 90_s1"
    if not _missing_check(df, [col]):
        return pd.Series(np.nan, index=df.index, name="shot_volume_quartile_s1")
    x = _numeric_series(df, col).astype(float)
    conditions = [x <= 0.75, x <= 1.19, x <= 1.79, x > 1.79]
    choices = [0.0, 1.0, 2.0, 3.0]
    out = np.select(conditions, choices, default=np.nan)
    out = pd.Series(out, index=df.index, dtype=float)
    out = out.where(x.notna())
    return out.rename("shot_volume_quartile_s1")


def derive_features(df):
    feature_builders = [
        _tier_step_up_s1_vs_s2,
        _offensive_duel_win_shrunk_s1,
        _market_value_log_growth_s1,
        _progressive_pass_accuracy_mean_obs,
        _final_third_accuracy_std_obs,
        _xa_per90_winsorised_log_s1,
        _injury_days_outlier_flag_s1,
        _shot_volume_quartile_s1,
    ]
    result = pd.DataFrame(index=df.index)
    for builder in feature_builders:
        series = builder(df)
        result[series.name] = series.values
    return result