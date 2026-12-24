_DERIVED_COLUMNS = [
    "log10_mv_season_start",
    "age_career_stage",
    "log1p_inj_days_out",
    "log1p_minutes_played",
    "low_minutes_flag",
    "logit_defensive_duel_win_rate",
    "logit_aerial_duel_win_rate",
    "card_prone_flag",
]


def _numeric_column(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype=float)


def _log10_market_value(df):
    col = "mv_season_start_eur"
    if col not in df.columns:
        return _nan_series(df.index)
    v = _numeric_column(df, col)
    return np.log10(v.where(v > 0))


def _age_career_stage(df):
    col = "age"
    out = pd.Series(np.nan, index=df.index, dtype=object)
    if col not in df.columns:
        return out
    a = _numeric_column(df, col)
    valid = a.notna()
    out.loc[valid & (a <= 21)] = "developing"
    out.loc[valid & (a > 21) & (a <= 25)] = "emerging"
    out.loc[valid & (a > 25) & (a < 30)] = "prime"
    out.loc[valid & (a >= 30)] = "veteran"
    return out


def _log1p_inj_days_out(df):
    col = "inj_days_out"
    if col not in df.columns:
        return _nan_series(df.index)
    v = _numeric_column(df, col)
    return np.log1p(v.where(v >= 0))


def _log1p_minutes(df):
    col = "minutes"
    if col not in df.columns:
        return _nan_series(df.index)
    v = _numeric_column(df, col)
    return np.log1p(v.where(v >= 0))


def _low_minutes_flag(df):
    col = "minutes"
    if col not in df.columns:
        return _nan_series(df.index)
    v = _numeric_column(df, col)
    return (v < 900).astype(float).where(v.notna())


def _logit_rate(df, col):
    if col not in df.columns:
        return _nan_series(df.index)
    v = _numeric_column(df, col)
    valid = (v > 0) & (v < 100)
    p = (v / 100.0).where(valid)
    return np.log(p / (1.0 - p))


def _card_prone_flag(df):
    col = "Yellow cards per 90"
    if col not in df.columns:
        return _nan_series(df.index)
    v = _numeric_column(df, col)
    return (v >= 0.3).astype(float).where(v.notna())


def derive_defender_features(df):
    out = pd.DataFrame(index=df.index)
    out["log10_mv_season_start"] = _log10_market_value(df)
    out["age_career_stage"] = _age_career_stage(df)
    out["log1p_inj_days_out"] = _log1p_inj_days_out(df)
    out["log1p_minutes_played"] = _log1p_minutes(df)
    out["low_minutes_flag"] = _low_minutes_flag(df)
    out["logit_defensive_duel_win_rate"] = _logit_rate(df, "Defensive duels won, %")
    out["logit_aerial_duel_win_rate"] = _logit_rate(df, "Aerial duels won, %")
    out["card_prone_flag"] = _card_prone_flag(df)
    return out[_DERIVED_COLUMNS]