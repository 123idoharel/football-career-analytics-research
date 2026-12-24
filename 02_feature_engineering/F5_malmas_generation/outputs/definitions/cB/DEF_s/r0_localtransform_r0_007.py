def _cols_present(df, cols):
    return all(c in df.columns for c in cols)


def _numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _safe_ratio(num, den):
    den_valid = den.where(den > 0)
    return num / den_valid


def _log_growth(df):
    start = _numeric(df, "mv_start_eur")
    end = _numeric(df, "mv_end_eur")
    start_valid = start.where(start > 0)
    end_valid = end.where(end > 0)
    return np.log(end_valid / start_valid)


def _pct_rank_within_tier(df, value_col):
    values = _numeric(df, value_col)
    return values.groupby(df["tier"]).rank(pct=True)


def _progressive_share(df):
    return _safe_ratio(
        _numeric(df, "Progressive passes per 90"),
        _numeric(df, "Passes per 90"),
    )


def _long_share(df):
    return _safe_ratio(
        _numeric(df, "Long passes per 90"),
        _numeric(df, "Passes per 90"),
    )


def _aerial_won_per_90(df):
    volume = _numeric(df, "Aerial duels per 90")
    win_rate = _numeric(df, "Aerial duels won, %")
    return volume * (win_rate / 100.0)


def _fouls_per_duel(df):
    return _safe_ratio(
        _numeric(df, "Fouls per 90"),
        _numeric(df, "Defensive duels per 90"),
    )


def _minutes_per_appearance(df):
    return _safe_ratio(
        _numeric(df, "minutes"),
        _numeric(df, "matches"),
    )


def compute_derived_features(df):
    feature_specs = [
        ("mv_season_log_growth",
         ["mv_start_eur", "mv_end_eur"],
         _log_growth),
        ("mv_start_pct_rank_within_tier",
         ["mv_start_eur", "tier"],
         lambda d: _pct_rank_within_tier(d, "mv_start_eur")),
        ("def_actions_pct_rank_within_tier",
         ["Successful defensive actions per 90", "Defensive duels per 90",
          "Interceptions per 90", "Shots blocked per 90", "tier"],
         lambda d: _pct_rank_within_tier(d, "Successful defensive actions per 90")),
        ("progressive_pass_share",
         ["Progressive passes per 90", "Passes per 90"],
         _progressive_share),
        ("long_pass_share",
         ["Long passes per 90", "Passes per 90"],
         _long_share),
        ("aerial_duels_won_per_90",
         ["Aerial duels per 90", "Aerial duels won, %"],
         _aerial_won_per_90),
        ("fouls_per_defensive_duel",
         ["Fouls per 90", "Defensive duels per 90"],
         _fouls_per_duel),
        ("minutes_per_appearance",
         ["minutes", "matches"],
         _minutes_per_appearance),
    ]

    result = {}
    for name, required, func in feature_specs:
        if _cols_present(df, required):
            result[name] = func(df).astype(float)
        else:
            result[name] = _nan_series(df)

    return pd.DataFrame(result, index=df.index)