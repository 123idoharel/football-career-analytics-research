def _numeric_col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce")
    return None


def _na_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _slot_frame(df, prefix):
    data = {}
    for k in range(1, 6):
        name = f"{prefix}_s{k}"
        if name in df.columns:
            data[k] = pd.to_numeric(df[name], errors="coerce")
    if not data:
        return pd.DataFrame(index=df.index, dtype="float64")
    return pd.DataFrame(data, index=df.index, dtype="float64")


def _log_market_value_level_s1(df):
    mv = _numeric_col(df, "mv_start_eur_s1")
    if mv is None:
        return _na_series(df)
    mv = mv.where(mv > 0)
    return np.log(mv)


def _dribble_volume_cv(df):
    M = _slot_frame(df, "Dribbles per 90")
    if M.shape[1] == 0:
        return _na_series(df)
    n = M.notna().sum(axis=1)
    mean = M.mean(axis=1)
    std = M.std(axis=1, ddof=1)
    cv = std / mean.where(mean > 0)
    return cv.where(n >= 2)


def _received_long_pass_share_s1(df):
    num = _numeric_col(df, "Received long passes per 90_s1")
    den = _numeric_col(df, "Received passes per 90_s1")
    if num is None or den is None:
        return _na_series(df)
    den = den.where(den > 0)
    return num / den


def _successful_attacking_actions_percentile_s1(df):
    M = _slot_frame(df, "Successful attacking actions per 90")
    if 1 not in M.columns:
        return _na_series(df)
    s1 = M[1]
    others = [c for c in M.columns if c != 1]
    n = M.notna().sum(axis=1)
    below = pd.Series(0.0, index=df.index)
    equal = pd.Series(0.0, index=df.index)
    for c in others:
        below = below + (M[c] < s1).astype("float64").where(M[c].notna() & s1.notna(), 0.0)
        equal = equal + (M[c] == s1).astype("float64").where(M[c].notna() & s1.notna(), 0.0)
    denom = (n - 1).where(n >= 2)
    pct = (below + 0.5 * equal) / denom
    return pct.where(s1.notna())


def _log1p_longest_injury_spell_s1(df):
    x = _numeric_col(df, "inj_max_days_s1")
    if x is None:
        return _na_series(df)
    x = x.where(x >= 0)
    return np.log1p(x)


def _log_market_value_per_90min_s1(df):
    mv = _numeric_col(df, "mv_start_eur_s1")
    minutes = _numeric_col(df, "minutes_s1")
    if mv is None or minutes is None:
        return _na_series(df)
    mv = mv.where(mv > 0)
    minutes = minutes.where(minutes > 0)
    per90 = mv / (minutes / 90.0)
    return np.log(per90.where(per90 > 0))


def _fouls_committed_own_history_zscore_s1(df):
    M = _slot_frame(df, "Fouls per 90")
    if 1 not in M.columns:
        return _na_series(df)
    s1 = M[1]
    n = M.notna().sum(axis=1)
    mean = M.mean(axis=1)
    std = M.std(axis=1, ddof=1)
    z = (s1 - mean) / std.where(std > 0)
    return z.where(s1.notna() & (n >= 2))


def _goal_spike_flag_s1(df):
    M = _slot_frame(df, "Goals per 90")
    if 1 not in M.columns:
        return _na_series(df)
    s1 = M[1]
    n = M.notna().sum(axis=1)
    mean = M.mean(axis=1)
    std = M.std(axis=1, ddof=1)
    valid = s1.notna() & (n >= 2) & (std > 0)
    flag = (s1 > mean + 1.5 * std).astype("float64")
    return flag.where(valid)


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["log_market_value_level_s1"] = _log_market_value_level_s1(df).astype("float64")
    out["dribble_volume_cv"] = _dribble_volume_cv(df).astype("float64")
    out["received_long_pass_share_s1"] = _received_long_pass_share_s1(df).astype("float64")
    out["successful_attacking_actions_percentile_s1"] = (
        _successful_attacking_actions_percentile_s1(df).astype("float64")
    )
    out["log1p_longest_injury_spell_s1"] = _log1p_longest_injury_spell_s1(df).astype("float64")
    out["log_market_value_per_90min_s1"] = _log_market_value_per_90min_s1(df).astype("float64")
    out["fouls_committed_own_history_zscore_s1"] = (
        _fouls_committed_own_history_zscore_s1(df).astype("float64")
    )
    out["goal_spike_flag_s1"] = _goal_spike_flag_s1(df).astype("float64")
    return out