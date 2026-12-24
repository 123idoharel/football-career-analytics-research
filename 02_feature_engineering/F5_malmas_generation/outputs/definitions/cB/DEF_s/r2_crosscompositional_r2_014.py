def _numeric_column(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _columns_present(df, cols):
    return all(c in df.columns for c in cols)


def _safe_ratio(numerator, denominator):
    denominator_positive = denominator.where(denominator > 0)
    return numerator / denominator_positive


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. vertical_pass_accuracy_gap
    cols = ["Accurate vertical passes, %", "Accurate passes, %"]
    if _columns_present(df, cols):
        out["vertical_pass_accuracy_gap"] = (
            _numeric_column(df, cols[0]) - _numeric_column(df, cols[1])
        )
    else:
        out["vertical_pass_accuracy_gap"] = _nan_series(df)

    # 2. two_way_contribution_ratio
    cols = ["Successful attacking actions per 90", "Successful defensive actions per 90"]
    if _columns_present(df, cols):
        out["two_way_contribution_ratio"] = _safe_ratio(
            _numeric_column(df, cols[0]), _numeric_column(df, cols[1])
        )
    else:
        out["two_way_contribution_ratio"] = _nan_series(df)

    # 3. forward_vs_short_accuracy_gap
    cols = ["Accurate forward passes, %", "Accurate short / medium passes, %"]
    if _columns_present(df, cols):
        out["forward_vs_short_accuracy_gap"] = (
            _numeric_column(df, cols[0]) - _numeric_column(df, cols[1])
        )
    else:
        out["forward_vs_short_accuracy_gap"] = _nan_series(df)

    # 4. fouls_suffered_to_committed_ratio
    cols = ["Fouls suffered per 90", "Fouls per 90"]
    if _columns_present(df, cols):
        out["fouls_suffered_to_committed_ratio"] = _safe_ratio(
            _numeric_column(df, cols[0]), _numeric_column(df, cols[1])
        )
    else:
        out["fouls_suffered_to_committed_ratio"] = _nan_series(df)

    # 5. long_pass_range_ratio
    cols = ["Average long pass length, m", "Average pass length, m"]
    if _columns_present(df, cols):
        out["long_pass_range_ratio"] = _safe_ratio(
            _numeric_column(df, cols[0]), _numeric_column(df, cols[1])
        )
    else:
        out["long_pass_range_ratio"] = _nan_series(df)

    # 6. completed_through_passes_per_90
    cols = ["Through passes per 90", "Accurate through passes, %"]
    if _columns_present(df, cols):
        out["completed_through_passes_per_90"] = (
            _numeric_column(df, cols[0]) * _numeric_column(df, cols[1]) / 100
        )
    else:
        out["completed_through_passes_per_90"] = _nan_series(df)

    # 7. interception_share_of_successful_defending
    cols = ["Interceptions per 90", "Successful defensive actions per 90"]
    if _columns_present(df, cols):
        out["interception_share_of_successful_defending"] = _safe_ratio(
            _numeric_column(df, cols[0]), _numeric_column(df, cols[1])
        )
    else:
        out["interception_share_of_successful_defending"] = _nan_series(df)

    # 8. sliding_tackle_share_of_defensive_duels
    cols = ["Sliding tackles per 90", "Defensive duels per 90"]
    if _columns_present(df, cols):
        out["sliding_tackle_share_of_defensive_duels"] = _safe_ratio(
            _numeric_column(df, cols[0]), _numeric_column(df, cols[1])
        )
    else:
        out["sliding_tackle_share_of_defensive_duels"] = _nan_series(df)

    return out