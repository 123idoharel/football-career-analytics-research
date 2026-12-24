def _get_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _safe_ratio(numerator, denominator):
    denom = denominator.where(denominator > 0)
    return numerator / denom


def _product(a, b):
    return a * b


def _club_tier_step_on_move(df):
    required = ["club_tier_d", "club_tier"]
    if not all(c in df.columns for c in required):
        return _nan_series(df)
    tier_d = _get_numeric(df, "club_tier_d")
    tier = _get_numeric(df, "club_tier")
    return tier_d - tier


def _progressive_pass_share(df):
    required = ["Progressive passes per 90", "Passes per 90"]
    if not all(c in df.columns for c in required):
        return _nan_series(df)
    prog = _get_numeric(df, "Progressive passes per 90")
    passes = _get_numeric(df, "Passes per 90")
    return _safe_ratio(prog, passes)


def _defensive_duels_won_per_90(df):
    required = ["Defensive duels per 90", "Defensive duels won, %"]
    if not all(c in df.columns for c in required):
        return _nan_series(df)
    duels = _get_numeric(df, "Defensive duels per 90")
    won_pct = _get_numeric(df, "Defensive duels won, %")
    return _product(duels, won_pct / 100.0)


def _aerial_duels_won_per_90(df):
    required = ["Aerial duels per 90", "Aerial duels won, %"]
    if not all(c in df.columns for c in required):
        return _nan_series(df)
    duels = _get_numeric(df, "Aerial duels per 90")
    won_pct = _get_numeric(df, "Aerial duels won, %")
    return _product(duels, won_pct / 100.0)


def _fouls_per_defensive_duel(df):
    required = ["Fouls per 90", "Defensive duels per 90"]
    if not all(c in df.columns for c in required):
        return _nan_series(df)
    fouls = _get_numeric(df, "Fouls per 90")
    duels = _get_numeric(df, "Defensive duels per 90")
    return _safe_ratio(fouls, duels)


def _long_pass_share(df):
    required = ["Long passes per 90", "Passes per 90"]
    if not all(c in df.columns for c in required):
        return _nan_series(df)
    long_p = _get_numeric(df, "Long passes per 90")
    passes = _get_numeric(df, "Passes per 90")
    return _safe_ratio(long_p, passes)


def _crossing_share_of_passing(df):
    required = ["Crosses per 90", "Passes per 90"]
    if not all(c in df.columns for c in required):
        return _nan_series(df)
    crosses = _get_numeric(df, "Crosses per 90")
    passes = _get_numeric(df, "Passes per 90")
    return _safe_ratio(crosses, passes)


def derive_features(df):
    features = {
        "club_tier_step_on_move": _club_tier_step_on_move(df),
        "progressive_pass_share": _progressive_pass_share(df),
        "defensive_duels_won_per_90": _defensive_duels_won_per_90(df),
        "aerial_duels_won_per_90": _aerial_duels_won_per_90(df),
        "fouls_per_defensive_duel": _fouls_per_defensive_duel(df),
        "long_pass_share": _long_pass_share(df),
        "crossing_share_of_passing": _crossing_share_of_passing(df),
    }
    return pd.DataFrame(features, index=df.index)