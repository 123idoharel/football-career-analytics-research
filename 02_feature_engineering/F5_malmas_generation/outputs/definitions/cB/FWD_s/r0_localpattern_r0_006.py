_FEATURE_SPECS = {
    "finishing_overperformance_per90": ["Goals per 90", "xG per 90"],
    "offensive_duels_won_per90": ["Offensive duels per 90", "Offensive duels won, %"],
    "xA_per_key_pass": ["xA per 90", "Key passes per 90"],
    "xG_per_shot": ["xG per 90", "Shots per 90"],
    "minutes_per_appearance": ["minutes", "matches"],
    "injury_days_per_1000_minutes": ["inj_days_out", "minutes"],
    "market_value_log_momentum": ["mv_start_eur", "mv_end_eur"],
    "competitive_environment_rank": ["tier", "club_tier"],
    "headed_share_of_goals": ["Head goals per 90", "Goals per 90"],
}


def _get_numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _safe_divide(num, den):
    den_safe = den.where(den > 0)
    return num / den_safe


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _feature_finishing_overperformance(df):
    goals = _get_numeric(df, "Goals per 90")
    xg = _get_numeric(df, "xG per 90")
    return (goals - xg).astype("float64")


def _feature_offensive_duels_won(df):
    duels = _get_numeric(df, "Offensive duels per 90")
    pct = _get_numeric(df, "Offensive duels won, %")
    return (duels * pct / 100.0).astype("float64")


def _feature_xa_per_key_pass(df):
    xa = _get_numeric(df, "xA per 90")
    kp = _get_numeric(df, "Key passes per 90")
    return _safe_divide(xa, kp).astype("float64")


def _feature_xg_per_shot(df):
    xg = _get_numeric(df, "xG per 90")
    shots = _get_numeric(df, "Shots per 90")
    return _safe_divide(xg, shots).astype("float64")


def _feature_minutes_per_appearance(df):
    minutes = _get_numeric(df, "minutes")
    matches = _get_numeric(df, "matches")
    return _safe_divide(minutes, matches).astype("float64")


def _feature_injury_days_per_1000_minutes(df):
    inj = _get_numeric(df, "inj_days_out")
    minutes = _get_numeric(df, "minutes")
    return (_safe_divide(inj, minutes) * 1000.0).astype("float64")


def _feature_market_value_log_momentum(df):
    start = _get_numeric(df, "mv_start_eur").where(lambda s: s > 0)
    end = _get_numeric(df, "mv_end_eur").where(lambda s: s > 0)
    return (np.log(end) - np.log(start)).astype("float64")


def _feature_competitive_environment_rank(df):
    tier = _get_numeric(df, "tier")
    club_tier = _get_numeric(df, "club_tier")
    return ((tier - 1) * 4 + club_tier).astype("float64")


def _feature_headed_share_of_goals(df):
    head = _get_numeric(df, "Head goals per 90")
    goals = _get_numeric(df, "Goals per 90")
    return _safe_divide(head, goals).astype("float64")


_FEATURE_FUNCS = {
    "finishing_overperformance_per90": _feature_finishing_overperformance,
    "offensive_duels_won_per90": _feature_offensive_duels_won,
    "xA_per_key_pass": _feature_xa_per_key_pass,
    "xG_per_shot": _feature_xg_per_shot,
    "minutes_per_appearance": _feature_minutes_per_appearance,
    "injury_days_per_1000_minutes": _feature_injury_days_per_1000_minutes,
    "market_value_log_momentum": _feature_market_value_log_momentum,
    "competitive_environment_rank": _feature_competitive_environment_rank,
    "headed_share_of_goals": _feature_headed_share_of_goals,
}


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    for name, base_cols in _FEATURE_SPECS.items():
        if not _has_columns(df, base_cols):
            out[name] = _nan_series(df)
            continue
        out[name] = _FEATURE_FUNCS[name](df)
    return out