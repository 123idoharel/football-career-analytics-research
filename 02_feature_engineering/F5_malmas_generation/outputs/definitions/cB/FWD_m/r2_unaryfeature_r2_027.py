def _numeric_column(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _missing_series(index, name):
    return pd.Series(np.nan, index=index, name=name, dtype=float)


def _binary_flag(series, condition):
    flag = condition.astype(float)
    return flag.where(series.notna())


def _safe_log(series):
    return np.log(series.where(series > 0))


def _safe_log1p(series):
    return np.log1p(series.where(series >= 0))


def _age_band(series):
    years = np.floor(series)
    conditions = [
        years <= 21,
        (years >= 22) & (years <= 24),
        (years >= 25) & (years <= 28),
        (years >= 29) & (years <= 31),
        years >= 32,
    ]
    choices = [1.0, 2.0, 3.0, 4.0, 5.0]
    result = np.select(conditions, choices, default=np.nan)
    return pd.Series(result, index=series.index, dtype=float).where(series.notna())


def derive_features(df):
    index = df.index
    out = {}

    s = _numeric_column(df, "mv_start_eur_s1")
    out["log_mv_start_eur_s1"] = (
        _safe_log(s) if s is not None else _missing_series(index, "log_mv_start_eur_s1")
    )

    s = _numeric_column(df, "tm_prior_max_fee_eur_s1")
    out["log1p_tm_prior_max_fee_eur_s1"] = (
        _safe_log1p(s) if s is not None else _missing_series(index, "log1p_tm_prior_max_fee_eur_s1")
    )

    s = _numeric_column(df, "tier_s1")
    out["top_tier_flag_s1"] = (
        _binary_flag(s, s == 1) if s is not None else _missing_series(index, "top_tier_flag_s1")
    )

    s = _numeric_column(df, "club_tier_s1")
    out["elite_club_quartile_flag_s1"] = (
        _binary_flag(s, s == 1)
        if s is not None
        else _missing_series(index, "elite_club_quartile_flag_s1")
    )

    s = _numeric_column(df, "age_s1")
    out["age_band_s1"] = (
        _age_band(s) if s is not None else _missing_series(index, "age_band_s1")
    )

    s = _numeric_column(df, "inj_count_s1")
    out["recurrent_injury_flag_s1"] = (
        _binary_flag(s, s >= 2)
        if s is not None
        else _missing_series(index, "recurrent_injury_flag_s1")
    )

    s = _numeric_column(df, "inj_max_days_s1")
    out["log1p_inj_max_days_s1"] = (
        _safe_log1p(s) if s is not None else _missing_series(index, "log1p_inj_max_days_s1")
    )

    s = _numeric_column(df, "Shots per 90_s1")
    out["log1p_shots_per90_s1"] = (
        _safe_log1p(s) if s is not None else _missing_series(index, "log1p_shots_per90_s1")
    )

    s = _numeric_column(df, "Aerial duels per 90_s1")
    out["log1p_aerial_duels_per90_s1"] = (
        _safe_log1p(s)
        if s is not None
        else _missing_series(index, "log1p_aerial_duels_per90_s1")
    )

    result = pd.DataFrame(
        {name: pd.Series(values, index=index) for name, values in out.items()},
        index=index,
    )
    return result