def _get_numeric(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _log10_positive(s):
    out = pd.Series(np.nan, index=s.index, dtype=float)
    mask = s.notna() & (s > 0)
    out.loc[mask] = np.log10(s.loc[mask])
    return out


def _log1p_nonnegative(s):
    out = pd.Series(np.nan, index=s.index, dtype=float)
    mask = s.notna() & (s >= 0)
    out.loc[mask] = np.log1p(s.loc[mask])
    return out


def _binary_flag(s, threshold):
    out = pd.Series(np.nan, index=s.index, dtype=float)
    mask = s.notna()
    out.loc[mask] = (s.loc[mask] >= threshold).astype(float)
    return out


def _age_stage(s):
    out = pd.Series(np.nan, index=s.index, dtype=object)
    mask = s.notna()
    out.loc[mask & (s <= 21)] = "youth"
    out.loc[mask & (s >= 22) & (s <= 25)] = "early_prime"
    out.loc[mask & (s >= 26) & (s <= 29)] = "peak"
    out.loc[mask & (s >= 30)] = "late"
    return out


def _duel_tier(s):
    out = pd.Series(np.nan, index=s.index, dtype=object)
    mask = s.notna()
    out.loc[mask & (s < 60.41)] = "low"
    out.loc[mask & (s >= 60.41) & (s <= 69.39)] = "mid"
    out.loc[mask & (s > 69.39)] = "high"
    return out


def derive_features(df):
    mv_start = _get_numeric(df, "mv_start_eur")
    mv_end = _get_numeric(df, "mv_end_eur")
    minutes = _get_numeric(df, "minutes")
    inj_days = _get_numeric(df, "inj_days_out")
    inj_max = _get_numeric(df, "inj_max_days")
    age = _get_numeric(df, "age")
    height = _get_numeric(df, "height")
    duels = _get_numeric(df, "Defensive duels won, %")

    result = pd.DataFrame(index=df.index)
    result["log10_mv_start_eur"] = _log10_positive(mv_start)
    result["log10_mv_end_eur"] = _log10_positive(mv_end)
    result["full_season_starter_flag"] = _binary_flag(minutes, 2700)
    result["log1p_minutes"] = _log1p_nonnegative(minutes)
    result["log1p_inj_days_out"] = _log1p_nonnegative(inj_days)
    result["major_injury_flag"] = _binary_flag(inj_max, 60)
    result["age_development_stage"] = _age_stage(age)
    result["tall_defender_flag"] = _binary_flag(height, 188)
    result["defensive_duel_win_tier"] = _duel_tier(duels)
    return result