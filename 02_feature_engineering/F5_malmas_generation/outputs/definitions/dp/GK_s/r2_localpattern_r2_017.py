def _numeric_column(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _has_columns(df, cols):
    return all(col in df.columns for col in cols)


def _safe_positive_denominator(series):
    return series.where(series > 0)


def _group_mean_by(df, value_col, group_col):
    values = _numeric_column(df, value_col)
    keys = df[group_col]
    group_means = values.groupby(keys).transform("mean")
    return group_means.where(keys.notna())


def build_derived_features(df):
    result = {}

    # goals_prevented_per_xg_faced
    name = "goals_prevented_per_xg_faced"
    base = ["Prevented goals per 90", "xG against per 90"]
    if _has_columns(df, base):
        prevented = _numeric_column(df, "Prevented goals per 90")
        xg_against = _numeric_column(df, "xG against per 90")
        result[name] = prevented / _safe_positive_denominator(xg_against)
    else:
        result[name] = pd.Series(np.nan, index=df.index, dtype="float64")

    # conceded_goals_per_shot_faced
    name = "conceded_goals_per_shot_faced"
    base = ["Conceded goals per 90", "Shots against per 90"]
    if _has_columns(df, base):
        conceded = _numeric_column(df, "Conceded goals per 90")
        shots = _numeric_column(df, "Shots against per 90")
        result[name] = conceded / _safe_positive_denominator(shots)
    else:
        result[name] = pd.Series(np.nan, index=df.index, dtype="float64")

    # injury_days_concentration
    name = "injury_days_concentration"
    base = ["inj_max_days", "inj_days_out"]
    if _has_columns(df, base):
        max_days = _numeric_column(df, "inj_max_days")
        days_out = _numeric_column(df, "inj_days_out")
        result[name] = max_days / _safe_positive_denominator(days_out)
    else:
        result[name] = pd.Series(np.nan, index=df.index, dtype="float64")

    # long_pass_errors_per_90
    name = "long_pass_errors_per_90"
    base = ["Long passes per 90", "Accurate long passes, %"]
    if _has_columns(df, base):
        volume = _numeric_column(df, "Long passes per 90")
        accuracy = _numeric_column(df, "Accurate long passes, %")
        result[name] = volume * (1 - accuracy / 100)
    else:
        result[name] = pd.Series(np.nan, index=df.index, dtype="float64")

    # long_pass_length_vs_club_tier_peers
    name = "long_pass_length_vs_club_tier_peers"
    base = ["Average long pass length, m", "club_tier"]
    if _has_columns(df, base):
        length = _numeric_column(df, "Average long pass length, m")
        peer_mean = _group_mean_by(df, "Average long pass length, m", "club_tier")
        result[name] = length - peer_mean
    else:
        result[name] = pd.Series(np.nan, index=df.index, dtype="float64")

    # conceded_goals_vs_club_tier_peers
    name = "conceded_goals_vs_club_tier_peers"
    base = ["Conceded goals per 90", "club_tier"]
    if _has_columns(df, base):
        conceded = _numeric_column(df, "Conceded goals per 90")
        peer_mean = _group_mean_by(df, "Conceded goals per 90", "club_tier")
        result[name] = conceded - peer_mean
    else:
        result[name] = pd.Series(np.nan, index=df.index, dtype="float64")

    # forward_pass_share_of_passes
    name = "forward_pass_share_of_passes"
    base = ["Forward passes per 90", "Passes per 90"]
    if _has_columns(df, base):
        forward = _numeric_column(df, "Forward passes per 90")
        total = _numeric_column(df, "Passes per 90")
        result[name] = forward / _safe_positive_denominator(total)
    else:
        result[name] = pd.Series(np.nan, index=df.index, dtype="float64")

    # short_pass_error_volume_per_90
    name = "short_pass_error_volume_per_90"
    base = ["Short / medium passes per 90", "Accurate short / medium passes, %"]
    if _has_columns(df, base):
        volume = _numeric_column(df, "Short / medium passes per 90")
        accuracy = _numeric_column(df, "Accurate short / medium passes, %")
        result[name] = volume * (1 - accuracy / 100)
    else:
        result[name] = pd.Series(np.nan, index=df.index, dtype="float64")

    return pd.DataFrame(result, index=df.index)