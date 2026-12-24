def _numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _product_over_100(df, count_col, pct_col):
    return _numeric(df, count_col) * _numeric(df, pct_col) / 100.0


def _safe_ratio(numerator, denominator):
    denominator = denominator.astype(float).replace(0, np.nan)
    return numerator / denominator


def _share(part, other):
    total = part + other
    return _safe_ratio(part, total)


def _feature_successful_through_passes_per90(df):
    return _product_over_100(df, "Through passes per 90", "Accurate through passes, %")


def _feature_won_defensive_duels_per90(df):
    return _product_over_100(df, "Defensive duels per 90", "Defensive duels won, %")


def _feature_interception_share(df):
    return _share(_numeric(df, "Interceptions per 90"), _numeric(df, "Sliding tackles per 90"))


def _feature_long_pass_share(df):
    return _safe_ratio(_numeric(df, "Long passes per 90"), _numeric(df, "Passes per 90"))


def _feature_successful_dribbles_per90(df):
    return _product_over_100(df, "Dribbles per 90", "Successful dribbles, %")


def _feature_shots_per_box_touch(df):
    return _safe_ratio(_numeric(df, "Shots per 90"), _numeric(df, "Touches in box per 90"))


def _feature_fouls_drawn_share(df):
    return _share(_numeric(df, "Fouls suffered per 90"), _numeric(df, "Fouls per 90"))


def _feature_won_aerial_duels_per90(df):
    return _product_over_100(df, "Aerial duels per 90", "Aerial duels won, %")


def _feature_deep_cross_completion_share(df):
    return _safe_ratio(
        _numeric(df, "Deep completed crosses per 90"),
        _numeric(df, "Crosses per 90"),
    )


def derive_features(df):
    specs = [
        (
            "successful_through_passes_per90",
            ["Through passes per 90", "Accurate through passes, %"],
            _feature_successful_through_passes_per90,
        ),
        (
            "won_defensive_duels_per90",
            ["Defensive duels per 90", "Defensive duels won, %"],
            _feature_won_defensive_duels_per90,
        ),
        (
            "interception_share_of_defensive_actions",
            ["Interceptions per 90", "Sliding tackles per 90"],
            _feature_interception_share,
        ),
        (
            "long_pass_share_of_passing",
            ["Long passes per 90", "Passes per 90"],
            _feature_long_pass_share,
        ),
        (
            "successful_dribbles_per90",
            ["Dribbles per 90", "Successful dribbles, %"],
            _feature_successful_dribbles_per90,
        ),
        (
            "shots_per_box_touch",
            ["Shots per 90", "Touches in box per 90"],
            _feature_shots_per_box_touch,
        ),
        (
            "fouls_drawn_share",
            ["Fouls suffered per 90", "Fouls per 90"],
            _feature_fouls_drawn_share,
        ),
        (
            "won_aerial_duels_per90",
            ["Aerial duels per 90", "Aerial duels won, %"],
            _feature_won_aerial_duels_per90,
        ),
        (
            "deep_cross_completion_share",
            ["Deep completed crosses per 90", "Crosses per 90"],
            _feature_deep_cross_completion_share,
        ),
    ]

    out = pd.DataFrame(index=df.index)
    for name, required_cols, func in specs:
        if all(col in df.columns for col in required_cols):
            out[name] = pd.Series(func(df), index=df.index, dtype=float)
        else:
            out[name] = np.nan
    return out