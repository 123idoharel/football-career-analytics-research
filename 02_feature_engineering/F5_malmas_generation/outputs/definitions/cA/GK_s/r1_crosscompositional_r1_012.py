def _get_col(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _nan_like(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _directness_weighted_build_up_accuracy_gap(df):
    passes = _get_col(df, "Passes per 90")
    long_passes = _get_col(df, "Long passes per 90")
    short_acc = _get_col(df, "Accurate short / medium passes, %")
    long_acc = _get_col(df, "Accurate long passes, %")
    if passes is None or long_passes is None or short_acc is None or long_acc is None:
        return _nan_like(df)
    directness = long_passes / passes.where(passes > 0)
    return directness * (short_acc - long_acc)


def _completed_aerial_duels_per_90(df):
    duels = _get_col(df, "Aerial duels per 90")
    won_pct = _get_col(df, "Aerial duels won, %")
    if duels is None or won_pct is None:
        return _nan_like(df)
    return duels * won_pct / 100


def _long_ball_distance_per_90(df):
    length = _get_col(df, "Average long pass length, m")
    long_passes = _get_col(df, "Long passes per 90")
    if length is None or long_passes is None:
        return _nan_like(df)
    return length * long_passes


def _vertical_share_of_forward_passes(df):
    vertical = _get_col(df, "Vertical passes per 90")
    forward = _get_col(df, "Forward passes per 90")
    if vertical is None or forward is None:
        return _nan_like(df)
    return vertical / forward.where(forward > 0)


def _saves_per_90(df):
    save_rate = _get_col(df, "Save rate, %")
    shots = _get_col(df, "Shots against per 90")
    if save_rate is None or shots is None:
        return _nan_like(df)
    return save_rate * shots / 100


def _level_weighted_minutes(df):
    tier = _get_col(df, "tier")
    club_tier = _get_col(df, "club_tier")
    minutes = _get_col(df, "minutes")
    if tier is None or club_tier is None or minutes is None:
        return _nan_like(df)
    return minutes * (32 - ((tier - 1) * 4 + club_tier)) / 31


def _clean_sheet_conversion_per_save_rate(df):
    clean_sheet = _get_col(df, "clean_sheet_rate")
    save_rate = _get_col(df, "Save rate, %")
    if clean_sheet is None or save_rate is None:
        return _nan_like(df)
    return clean_sheet / (save_rate / 100).where(save_rate > 0)


def build_derived_features(df):
    result = pd.DataFrame(index=df.index)
    result["directness_weighted_build_up_accuracy_gap"] = _directness_weighted_build_up_accuracy_gap(df)
    result["completed_aerial_duels_per_90"] = _completed_aerial_duels_per_90(df)
    result["long_ball_distance_per_90"] = _long_ball_distance_per_90(df)
    result["vertical_share_of_forward_passes"] = _vertical_share_of_forward_passes(df)
    result["saves_per_90"] = _saves_per_90(df)
    result["level_weighted_minutes"] = _level_weighted_minutes(df)
    result["clean_sheet_conversion_per_save_rate"] = _clean_sheet_conversion_per_save_rate(df)
    return result