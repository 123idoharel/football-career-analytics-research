def _numeric_column(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _directness_weighted_build_up_accuracy_gap(df):
    passes = _numeric_column(df, "Passes per 90")
    long_passes = _numeric_column(df, "Long passes per 90")
    short_acc = _numeric_column(df, "Accurate short / medium passes, %")
    long_acc = _numeric_column(df, "Accurate long passes, %")
    directness = long_passes / passes.where(passes > 0)
    return directness * (short_acc - long_acc)


def _completed_aerial_duels_per_90(df):
    duels = _numeric_column(df, "Aerial duels per 90")
    won_pct = _numeric_column(df, "Aerial duels won, %")
    return duels * won_pct / 100


def _long_ball_distance_per_90(df):
    length = _numeric_column(df, "Average long pass length, m")
    long_passes = _numeric_column(df, "Long passes per 90")
    return length * long_passes


def _vertical_share_of_forward_passes(df):
    vertical = _numeric_column(df, "Vertical passes per 90")
    forward = _numeric_column(df, "Forward passes per 90")
    return vertical / forward.where(forward > 0)


def _saves_per_90(df):
    save_rate = _numeric_column(df, "Save rate, %")
    shots = _numeric_column(df, "Shots against per 90")
    return save_rate * shots / 100


def _level_weighted_minutes(df):
    tier = _numeric_column(df, "tier")
    club_tier = _numeric_column(df, "club_tier")
    minutes = _numeric_column(df, "minutes")
    return minutes * (32 - ((tier - 1) * 4 + club_tier)) / 31


def _clean_sheet_conversion_per_save_rate(df):
    clean_sheet = _numeric_column(df, "clean_sheet_rate")
    save_rate = _numeric_column(df, "Save rate, %")
    return clean_sheet / (save_rate / 100).where(save_rate > 0)


def build_derived_features(df):
    feature_specs = [
        (
            "directness_weighted_build_up_accuracy_gap",
            ["Passes per 90", "Long passes per 90",
             "Accurate short / medium passes, %", "Accurate long passes, %"],
            _directness_weighted_build_up_accuracy_gap,
        ),
        (
            "completed_aerial_duels_per_90",
            ["Aerial duels per 90", "Aerial duels won, %"],
            _completed_aerial_duels_per_90,
        ),
        (
            "long_ball_distance_per_90",
            ["Average long pass length, m", "Long passes per 90"],
            _long_ball_distance_per_90,
        ),
        (
            "vertical_share_of_forward_passes",
            ["Vertical passes per 90", "Forward passes per 90"],
            _vertical_share_of_forward_passes,
        ),
        (
            "saves_per_90",
            ["Save rate, %", "Shots against per 90"],
            _saves_per_90,
        ),
        (
            "level_weighted_minutes",
            ["tier", "club_tier", "minutes"],
            _level_weighted_minutes,
        ),
        (
            "clean_sheet_conversion_per_save_rate",
            ["clean_sheet_rate", "Save rate, %"],
            _clean_sheet_conversion_per_save_rate,
        ),
    ]

    result = pd.DataFrame(index=df.index)

    for name, required_cols, func in feature_specs:
        missing = [c for c in required_cols if c not in df.columns]
        if missing:
            result[name] = pd.Series(np.nan, index=df.index, dtype="float64")
            continue
        result[name] = pd.to_numeric(func(df), errors="coerce").astype("float64")

    return result