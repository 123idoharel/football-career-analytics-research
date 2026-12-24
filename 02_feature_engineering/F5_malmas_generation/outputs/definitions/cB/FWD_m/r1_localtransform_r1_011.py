def _numeric_col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _smart_passes_within_player_z_s1(df):
    cols = [f"Smart passes per 90_s{k}" for k in range(1, 6)]
    smart = pd.DataFrame({c: _numeric_col(df, c) for c in cols}, index=df.index)
    s1 = smart[cols[0]]
    mu = smart.mean(axis=1, skipna=True)
    sd = smart.std(axis=1, ddof=1, skipna=True)
    count = smart.notna().sum(axis=1)
    sd_nonzero = sd.where(sd > 0)
    valid = s1.notna() & (count >= 2) & sd_nonzero.notna()
    z = (s1 - mu) / sd_nonzero
    return z.where(valid)


def _goals_per90_s1_to_career_peak_ratio(df):
    cols = [f"Goals per 90_s{k}" for k in range(1, 6)]
    goals = pd.DataFrame({c: _numeric_col(df, c) for c in cols}, index=df.index)
    g1 = goals[cols[0]]
    m = goals.max(axis=1, skipna=True)
    m_pos = m.where(m > 0)
    ratio = g1 / m_pos
    return ratio.where(g1.notna() & m_pos.notna())


def _log_market_value_start_s1(df):
    mv = _numeric_col(df, "mv_start_eur_s1")
    pos = mv.where(mv > 0)
    return np.log(pos)


def _penalty_taker_flag_s1(df):
    p = _numeric_col(df, "Penalties taken_s1")
    flag = pd.Series(np.nan, index=df.index, dtype="float64")
    flag = flag.mask(p > 0, 1.0)
    flag = flag.mask(p == 0, 0.0)
    return flag


def _elite_conversion_outlier_tag_s1(df):
    conv = _numeric_col(df, "Goal conversion, %_s1")
    tag = pd.Series(np.nan, index=df.index, dtype="float64")
    tag = tag.mask(conv.notna() & (conv > 27.01), 1.0)
    tag = tag.mask(conv.notna() & (conv <= 27.01), 0.0)
    return tag


def _log1p_longest_injury_spell_s1(df):
    inj = _numeric_col(df, "inj_max_days_s1")
    nonneg = inj.where(inj >= 0)
    return np.log1p(nonneg)


def _wing_crossing_imbalance_s1(df):
    left = _numeric_col(df, "Crosses from left flank per 90_s1")
    right = _numeric_col(df, "Crosses from right flank per 90_s1")
    total = left + right
    total_pos = total.where(total > 0)
    both = left.notna() & right.notna()
    return (left - right).abs() / total_pos.where(both)


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)
    out["smart_passes_within_player_z_s1"] = _smart_passes_within_player_z_s1(df)
    out["goals_per90_s1_to_career_peak_ratio"] = _goals_per90_s1_to_career_peak_ratio(df)
    out["log_market_value_start_s1"] = _log_market_value_start_s1(df)
    out["penalty_taker_flag_s1"] = _penalty_taker_flag_s1(df)
    out["elite_conversion_outlier_tag_s1"] = _elite_conversion_outlier_tag_s1(df)
    out["log1p_longest_injury_spell_s1"] = _log1p_longest_injury_spell_s1(df)
    out["wing_crossing_imbalance_s1"] = _wing_crossing_imbalance_s1(df)
    return out