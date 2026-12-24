def _get_numeric_column(df, column):
    if column not in df.columns:
        return None
    return pd.to_numeric(df[column], errors="coerce")


def _missing_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _winsorize_1_99(series):
    non_null = series.dropna()
    if non_null.empty:
        return series.astype("float64")
    q01 = non_null.quantile(0.01)
    q99 = non_null.quantile(0.99)
    return series.clip(lower=q01, upper=q99).astype("float64")


def _percentile_rank(series):
    non_null = series.dropna()
    if non_null.empty:
        return series.astype("float64")
    ranks = series.rank(method="average", pct=True)
    return ranks.astype("float64")


def _high_tail_flag(series):
    non_null = series.dropna()
    result = _missing_series(series.to_frame(name="x").set_index(series.index).iloc[:, 0].to_frame().iloc[:, 0]) if False else pd.Series(np.nan, index=series.index, dtype="float64")
    if non_null.empty:
        return result
    p95 = non_null.quantile(0.95)
    mask = series.notna()
    result.loc[mask] = (series.loc[mask] > p95).astype("float64")
    return result


def _log1p_safe(series):
    valid = series.where(series > -1)
    return pd.Series(np.log1p(valid.astype("float64")), index=series.index, dtype="float64")


def _binary_positive_flag(series):
    result = pd.Series(np.nan, index=series.index, dtype="float64")
    mask = series.notna()
    result.loc[mask] = (series.loc[mask] > 0).astype("float64")
    return result


def _ratio_guarded(numerator, denominator):
    result = pd.Series(np.nan, index=numerator.index, dtype="float64")
    mask = numerator.notna() & denominator.notna() & (denominator > 0)
    result.loc[mask] = numerator.loc[mask] / denominator.loc[mask]
    return result


def derive_features(df):
    out = {}

    s = _get_numeric_column(df, "PAdj Interceptions")
    out["PAdj_Interceptions_winsorized"] = (
        _winsorize_1_99(s) if s is not None else _missing_series(df)
    )

    s = _get_numeric_column(df, "Defensive duels won, %")
    out["Defensive_duels_won_pct_rank"] = (
        _percentile_rank(s) if s is not None else _missing_series(df)
    )

    s = _get_numeric_column(df, "Yellow cards per 90")
    out["Yellow_cards_high_discipline_risk_flag"] = (
        _high_tail_flag(s) if s is not None else _missing_series(df)
    )

    s = _get_numeric_column(df, "mv_season_start_eur")
    out["log_mv_season_start"] = (
        _log1p_safe(s) if s is not None else _missing_series(df)
    )

    s = _get_numeric_column(df, "inj_days_out")
    out["log_inj_days_out"] = (
        _log1p_safe(s) if s is not None else _missing_series(df)
    )

    s = _get_numeric_column(df, "Sliding tackles per 90")
    out["log_Sliding_tackles_per_90"] = (
        _log1p_safe(s) if s is not None else _missing_series(df)
    )

    minutes = _get_numeric_column(df, "minutes")
    matches = _get_numeric_column(df, "matches")
    out["minutes_per_appearance"] = (
        _ratio_guarded(minutes, matches)
        if minutes is not None and matches is not None
        else _missing_series(df)
    )

    s = _get_numeric_column(df, "Head goals per 90")
    out["header_goal_threat_flag"] = (
        _binary_positive_flag(s) if s is not None else _missing_series(df)
    )

    return pd.DataFrame(out, index=df.index)