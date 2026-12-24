def _get_series(df, col):
    """Return a numeric Series for col, or None if the column is absent."""
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _nan_series(df, name):
    return pd.Series(np.nan, index=df.index, name=name, dtype="float64")


def _safe_ratio(numerator, denominator, name):
    """Divide where denominator > 0; otherwise NaN. Avoids division warnings."""
    guarded = denominator.where(denominator > 0)
    return (numerator / guarded).rename(name)


def _group_centered(df, value_col, group_col, name):
    """Value minus group mean. Rows with a null group key or null value stay NaN."""
    values = _get_series(df, value_col)
    groups = df[group_col] if group_col in df.columns else None
    if values is None or groups is None:
        return _nan_series(df, name)
    group_mean = values.groupby(groups).transform("mean")
    return (values - group_mean).rename(name)


def create_keeper_features(df):
    out = {}

    # save_rate_vs_tier_peers
    if {"tier", "Save rate, %"}.issubset(df.columns):
        out["save_rate_vs_tier_peers"] = _group_centered(
            df, "Save rate, %", "tier", "save_rate_vs_tier_peers"
        )
    else:
        out["save_rate_vs_tier_peers"] = _nan_series(df, "save_rate_vs_tier_peers")

    # prevented_goals_per_xg_faced
    if {"Prevented goals per 90", "xG against per 90"}.issubset(df.columns):
        out["prevented_goals_per_xg_faced"] = _safe_ratio(
            _get_series(df, "Prevented goals per 90"),
            _get_series(df, "xG against per 90"),
            "prevented_goals_per_xg_faced",
        )
    else:
        out["prevented_goals_per_xg_faced"] = _nan_series(df, "prevented_goals_per_xg_faced")

    # shots_against_workload_vs_club_tier
    if {"club_tier", "Shots against per 90"}.issubset(df.columns):
        out["shots_against_workload_vs_club_tier"] = _group_centered(
            df, "Shots against per 90", "club_tier", "shots_against_workload_vs_club_tier"
        )
    else:
        out["shots_against_workload_vs_club_tier"] = _nan_series(
            df, "shots_against_workload_vs_club_tier"
        )

    # long_ball_share_of_distribution
    if {"Long passes per 90", "Passes per 90"}.issubset(df.columns):
        out["long_ball_share_of_distribution"] = _safe_ratio(
            _get_series(df, "Long passes per 90"),
            _get_series(df, "Passes per 90"),
            "long_ball_share_of_distribution",
        )
    else:
        out["long_ball_share_of_distribution"] = _nan_series(df, "long_ball_share_of_distribution")

    # long_pass_range_vs_tier_peers
    if {"tier", "Average long pass length, m"}.issubset(df.columns):
        out["long_pass_range_vs_tier_peers"] = _group_centered(
            df, "Average long pass length, m", "tier", "long_pass_range_vs_tier_peers"
        )
    else:
        out["long_pass_range_vs_tier_peers"] = _nan_series(df, "long_pass_range_vs_tier_peers")

    # exit_share_of_defensive_actions
    if {"Exits per 90", "Successful defensive actions per 90"}.issubset(df.columns):
        out["exit_share_of_defensive_actions"] = _safe_ratio(
            _get_series(df, "Exits per 90"),
            _get_series(df, "Successful defensive actions per 90"),
            "exit_share_of_defensive_actions",
        )
    else:
        out["exit_share_of_defensive_actions"] = _nan_series(df, "exit_share_of_defensive_actions")

    # clean_sheet_rate_vs_club_tier
    if {"club_tier", "clean_sheet_rate"}.issubset(df.columns):
        out["clean_sheet_rate_vs_club_tier"] = _group_centered(
            df, "clean_sheet_rate", "club_tier", "clean_sheet_rate_vs_club_tier"
        )
    else:
        out["clean_sheet_rate_vs_club_tier"] = _nan_series(df, "clean_sheet_rate_vs_club_tier")

    # minutes_per_appearance_usage
    if {"minutes", "matches"}.issubset(df.columns):
        out["minutes_per_appearance_usage"] = _safe_ratio(
            _get_series(df, "minutes"),
            _get_series(df, "matches"),
            "minutes_per_appearance_usage",
        )
    else:
        out["minutes_per_appearance_usage"] = _nan_series(df, "minutes_per_appearance_usage")

    # league_tier_step_on_transfer
    if {"tier", "tier_d"}.issubset(df.columns):
        tier_d = _get_series(df, "tier_d")
        tier = _get_series(df, "tier")
        out["league_tier_step_on_transfer"] = (tier_d - tier).rename("league_tier_step_on_transfer")
    else:
        out["league_tier_step_on_transfer"] = _nan_series(df, "league_tier_step_on_transfer")

    return pd.DataFrame(out, index=df.index)