_FEATURE_SPECS = {
    "mv_log_growth_ratio": ["mv_end_eur", "mv_start_eur"],
    "prevented_goals_per_shot_faced": ["Prevented goals per 90", "Shots against per 90"],
    "minutes_per_appearance": ["minutes", "matches"],
    "long_pass_distance_per_90": ["Average long pass length, m", "Long passes per 90"],
    "exits_per_shot_faced": ["Exits per 90", "Shots against per 90"],
    "defensive_actions_per_shot_faced": ["Successful defensive actions per 90", "Shots against per 90"],
    "aerial_duels_won_per_90": ["Aerial duels per 90", "Aerial duels won, %"],
    "forward_pass_share": ["Forward passes per 90", "Passes per 90"],
    "mean_injury_spell_days": ["inj_days_out", "inj_count"],
    "log1p_conceded_goals_per_90": ["Conceded goals per 90"],
}


def _get_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype=float)


def _safe_divide(numerator, denominator):
    denom = denominator.where(denominator != 0)
    return numerator / denom


def _log_ratio(df, end_col, start_col):
    end = _get_numeric(df, end_col)
    start = _get_numeric(df, start_col)
    out = _nan_series(df.index)
    if end is None or start is None:
        return out
    valid = end.gt(0) & start.gt(0)
    out.loc[valid] = np.log(end[valid] / start[valid])
    return out


def _log1p_safe(df, col):
    x = _get_numeric(df, col)
    out = _nan_series(df.index)
    if x is None:
        return out
    valid = x.gt(-1)
    out.loc[valid] = np.log1p(x[valid])
    return out


def _product(df, col_a, col_b):
    a = _get_numeric(df, col_a)
    b = _get_numeric(df, col_b)
    if a is None or b is None:
        return _nan_series(df.index)
    return a * b


def _ratio(df, num_col, den_col):
    num = _get_numeric(df, num_col)
    den = _get_numeric(df, den_col)
    if num is None or den is None:
        return _nan_series(df.index)
    return _safe_divide(num, den)


def _aerial_won_volume(df):
    rate = _get_numeric(df, "Aerial duels per 90")
    pct = _get_numeric(df, "Aerial duels won, %")
    if rate is None or pct is None:
        return _nan_series(df.index)
    return rate * pct / 100.0


def _mean_injury_spell(df):
    days = _get_numeric(df, "inj_days_out")
    count = _get_numeric(df, "inj_count")
    if days is None or count is None:
        return _nan_series(df.index)
    return _safe_divide(days, count)


def _minutes_per_app(df):
    return _ratio(df, "minutes", "matches")


def derive_goalkeeper_features(df):
    result = {}

    result["mv_log_growth_ratio"] = _log_ratio(df, "mv_end_eur", "mv_start_eur")
    result["prevented_goals_per_shot_faced"] = _ratio(
        df, "Prevented goals per 90", "Shots against per 90"
    )
    result["minutes_per_appearance"] = _minutes_per_app(df)
    result["long_pass_distance_per_90"] = _product(
        df, "Average long pass length, m", "Long passes per 90"
    )
    result["exits_per_shot_faced"] = _ratio(df, "Exits per 90", "Shots against per 90")
    result["defensive_actions_per_shot_faced"] = _ratio(
        df, "Successful defensive actions per 90", "Shots against per 90"
    )
    result["aerial_duels_won_per_90"] = _aerial_won_volume(df)
    result["forward_pass_share"] = _ratio(df, "Forward passes per 90", "Passes per 90")
    result["mean_injury_spell_days"] = _mean_injury_spell(df)
    result["log1p_conceded_goals_per_90"] = _log1p_safe(df, "Conceded goals per 90")

    out = pd.DataFrame(result, index=df.index)
    return out[list(_FEATURE_SPECS.keys())]