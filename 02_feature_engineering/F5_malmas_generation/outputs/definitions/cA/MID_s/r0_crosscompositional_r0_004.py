def _numeric_column(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype=float)


def _safe_divide(numerator, denominator):
    denom = denominator.where(denominator > 0)
    return numerator / denom


def _feature_goal_overperformance(df):
    goals = _numeric_column(df, "Goals per 90")
    xg = _numeric_column(df, "xG per 90")
    return goals - xg


def _feature_successful_progressive_passes(df):
    prog = _numeric_column(df, "Progressive passes per 90")
    acc = _numeric_column(df, "Accurate progressive passes, %")
    return prog * acc / 100.0


def _feature_xa_per_key_pass(df):
    xa = _numeric_column(df, "xA per 90")
    kp = _numeric_column(df, "Key passes per 90")
    return _safe_divide(xa, kp)


def _feature_xg_per_shot(df):
    xg = _numeric_column(df, "xG per 90")
    shots = _numeric_column(df, "Shots per 90")
    return _safe_divide(xg, shots)


def _feature_forward_pass_share(df):
    fwd = _numeric_column(df, "Forward passes per 90")
    passes = _numeric_column(df, "Passes per 90")
    return _safe_divide(fwd, passes)


def _feature_successful_dribbles(df):
    drib = _numeric_column(df, "Dribbles per 90")
    succ = _numeric_column(df, "Successful dribbles, %")
    return drib * succ / 100.0


def _feature_net_duel_winning_volume(df):
    off_d = _numeric_column(df, "Offensive duels per 90")
    off_w = _numeric_column(df, "Offensive duels won, %")
    def_d = _numeric_column(df, "Defensive duels per 90")
    def_w = _numeric_column(df, "Defensive duels won, %")
    return (off_d * off_w / 100.0) - (def_d * def_w / 100.0)


def _feature_injury_days_per_1000_minutes(df):
    inj = _numeric_column(df, "inj_days_out")
    minutes = _numeric_column(df, "minutes")
    return _safe_divide(inj, minutes) * 1000.0


def _feature_market_value_momentum(df):
    start = _numeric_column(df, "mv_start_eur")
    end = _numeric_column(df, "mv_end_eur")
    start_valid = start.where(start > 0)
    return (end - start) / start_valid


def _feature_xa_scaled_by_club_position(df):
    xa = _numeric_column(df, "xA per 90")
    tier = _numeric_column(df, "club_tier")
    return xa * tier


def create_derived_features(df):
    index = df.index
    specs = [
        (
            "goal_overperformance_per90",
            ["Goals per 90", "xG per 90"],
            _feature_goal_overperformance,
        ),
        (
            "successful_progressive_passes_per90",
            ["Progressive passes per 90", "Accurate progressive passes, %"],
            _feature_successful_progressive_passes,
        ),
        (
            "xA_per_key_pass",
            ["xA per 90", "Key passes per 90"],
            _feature_xa_per_key_pass,
        ),
        (
            "xG_per_shot",
            ["xG per 90", "Shots per 90"],
            _feature_xg_per_shot,
        ),
        (
            "forward_pass_share_directness",
            ["Forward passes per 90", "Passes per 90", "Average pass length, m"],
            _feature_forward_pass_share,
        ),
        (
            "successful_dribbles_per90",
            ["Dribbles per 90", "Successful dribbles, %"],
            _feature_successful_dribbles,
        ),
        (
            "net_duel_winning_volume_per90",
            [
                "Offensive duels per 90",
                "Offensive duels won, %",
                "Defensive duels per 90",
                "Defensive duels won, %",
            ],
            _feature_net_duel_winning_volume,
        ),
        (
            "injury_days_per_1000_minutes",
            ["inj_days_out", "minutes"],
            _feature_injury_days_per_1000_minutes,
        ),
        (
            "market_value_momentum",
            ["mv_start_eur", "mv_end_eur"],
            _feature_market_value_momentum,
        ),
        (
            "xA_scaled_by_club_position",
            ["xA per 90", "club_tier"],
            _feature_xa_scaled_by_club_position,
        ),
    ]

    result = {}
    for name, required, func in specs:
        if all(col in df.columns for col in required):
            values = func(df)
            result[name] = pd.Series(values, index=index, dtype=float)
        else:
            result[name] = _nan_series(index)

    return pd.DataFrame(result, index=index)