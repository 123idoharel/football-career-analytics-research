def _get_numeric(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _safe_ratio(numerator, denominator):
    # Non-positive or missing denominators become NaN, so no division warnings are raised.
    denom = denominator.where(denominator > 0)
    return numerator / denom


def _grouped_zscore(df, group_col, value_col):
    out = pd.Series(np.nan, index=df.index, dtype=float)
    if group_col not in df.columns or value_col not in df.columns:
        return out

    values = pd.to_numeric(df[value_col], errors="coerce").astype(float)
    valid = values.notna() & df[group_col].notna()
    if not valid.any():
        return out

    sub = pd.DataFrame({group_col: df.loc[valid, group_col], value_col: values[valid]})

    def _z(x):
        sd = x.std()
        if pd.isna(sd) or sd <= 0:
            return pd.Series(np.nan, index=x.index, dtype=float)
        return (x - x.mean()) / sd

    z = sub.groupby(group_col)[value_col].transform(_z)
    out.loc[valid] = z.astype(float)
    return out


def derive_features(df):
    result = pd.DataFrame(index=df.index)

    # pass_security_z_within_tier
    result["pass_security_z_within_tier"] = _grouped_zscore(
        df, "tier", "Accurate passes, %"
    )

    # injury_days_per_appearance
    result["injury_days_per_appearance"] = _safe_ratio(
        _get_numeric(df, "inj_days_out"),
        _get_numeric(df, "matches"),
    )

    # interceptions_z_within_club_tier
    result["interceptions_z_within_club_tier"] = _grouped_zscore(
        df, "club_tier", "Interceptions per 90"
    )

    # successful_progressive_carries_per_90
    result["successful_progressive_carries_per_90"] = (
        _get_numeric(df, "Progressive runs per 90")
        * _get_numeric(df, "Successful dribbles, %")
        / 100.0
    )

    # progressive_build_to_defensive_ratio
    result["progressive_build_to_defensive_ratio"] = _safe_ratio(
        _get_numeric(df, "Progressive passes per 90"),
        _get_numeric(df, "Successful defensive actions per 90"),
    )

    # foul_rate_per_defensive_duel
    result["foul_rate_per_defensive_duel"] = _safe_ratio(
        _get_numeric(df, "Fouls per 90"),
        _get_numeric(df, "Defensive duels per 90"),
    )

    # aerial_win_z_within_tier
    result["aerial_win_z_within_tier"] = _grouped_zscore(
        df, "tier", "Aerial duels won, %"
    )

    # deep_completed_cross_share
    result["deep_completed_cross_share"] = _safe_ratio(
        _get_numeric(df, "Deep completed crosses per 90"),
        _get_numeric(df, "Crosses per 90"),
    )

    # injury_concentration_share
    result["injury_concentration_share"] = _safe_ratio(
        _get_numeric(df, "inj_max_days"),
        _get_numeric(df, "inj_days_out"),
    )

    return result