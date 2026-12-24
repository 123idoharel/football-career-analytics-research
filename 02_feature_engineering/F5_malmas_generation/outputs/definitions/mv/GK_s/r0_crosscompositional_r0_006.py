def _get_series(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _safe_ratio(num, den):
    return num / den.where(den > 0)


def _tier_relative_log_valuation_z(df):
    mv = _get_series(df, "mv_season_end_eur")
    tier = df["tier"]
    lv = np.log(mv.where(mv > 0))
    grp = lv.groupby(tier)
    mean = grp.transform("mean")
    std = grp.transform("std")
    z = (lv - mean) / std.where(std != 0)
    return z.where(tier.notna())


def _shot_danger_load(df):
    return _get_series(df, "Shots against per 90") * _get_series(df, "xG against per 90")


def _prevented_share_of_expected_conceded(df):
    prevented = _get_series(df, "Prevented goals per 90")
    xg = _get_series(df, "xG against per 90")
    return _safe_ratio(prevented, xg)


def _availability_adjusted_minutes_share(df):
    minutes = _get_series(df, "minutes")
    inj = _get_series(df, "inj_days_out")
    avail = 365 - inj
    return _safe_ratio(minutes, avail)


def _sweeper_exits_per_shot_faced(df):
    exits = _get_series(df, "Exits per 90")
    shots = _get_series(df, "Shots against per 90")
    return _safe_ratio(exits, shots)


def _long_ball_share_of_distribution(df):
    long_p = _get_series(df, "Long passes per 90")
    passes = _get_series(df, "Passes per 90")
    return _safe_ratio(long_p, passes)


def _accurate_long_ball_distance_index(df):
    acc = _get_series(df, "Accurate long passes, %")
    length = _get_series(df, "Average long pass length, m")
    return acc / 100 * length


def _saves_per_90(df):
    shots = _get_series(df, "Shots against per 90")
    save_rate = _get_series(df, "Save rate, %")
    return shots * save_rate / 100


def _in_season_log_valuation_momentum(df):
    start = _get_series(df, "mv_season_start_eur")
    end = _get_series(df, "mv_season_end_eur")
    ratio = end.where(end > 0) / start.where(start > 0)
    return np.log(ratio)


def _successful_vertical_passes_per_90(df):
    vert = _get_series(df, "Vertical passes per 90")
    acc = _get_series(df, "Accurate vertical passes, %")
    return vert * acc / 100


_FEATURE_SPECS = [
    (
        "tier_relative_log_valuation_z",
        ["mv_season_end_eur", "tier"],
        _tier_relative_log_valuation_z,
    ),
    (
        "shot_danger_load",
        ["Shots against per 90", "xG against per 90"],
        _shot_danger_load,
    ),
    (
        "prevented_share_of_expected_conceded",
        ["Prevented goals per 90", "xG against per 90"],
        _prevented_share_of_expected_conceded,
    ),
    (
        "availability_adjusted_minutes_share",
        ["minutes", "matches", "inj_days_out"],
        _availability_adjusted_minutes_share,
    ),
    (
        "sweeper_exits_per_shot_faced",
        ["Exits per 90", "Shots against per 90"],
        _sweeper_exits_per_shot_faced,
    ),
    (
        "long_ball_share_of_distribution",
        ["Long passes per 90", "Passes per 90"],
        _long_ball_share_of_distribution,
    ),
    (
        "accurate_long_ball_distance_index",
        ["Accurate long passes, %", "Average long pass length, m"],
        _accurate_long_ball_distance_index,
    ),
    (
        "saves_per_90",
        ["Save rate, %", "Shots against per 90"],
        _saves_per_90,
    ),
    (
        "in_season_log_valuation_momentum",
        ["mv_season_start_eur", "mv_season_end_eur"],
        _in_season_log_valuation_momentum,
    ),
    (
        "successful_vertical_passes_per_90",
        ["Vertical passes per 90", "Accurate vertical passes, %"],
        _successful_vertical_passes_per_90,
    ),
]


def derive_goalkeeper_features(df):
    out = {}
    for name, base_cols, func in _FEATURE_SPECS:
        missing = [c for c in base_cols if c not in df.columns]
        if missing:
            out[name] = pd.Series(np.nan, index=df.index, dtype="float64")
            continue
        result = func(df)
        out[name] = pd.Series(result, index=df.index, dtype="float64")
    return pd.DataFrame(out, index=df.index)