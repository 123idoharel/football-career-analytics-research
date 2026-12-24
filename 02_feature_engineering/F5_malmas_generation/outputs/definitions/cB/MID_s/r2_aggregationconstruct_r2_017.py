def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _to_numeric(series):
    return pd.to_numeric(series, errors="coerce")


def _safe_ratio(numerator, denominator):
    positive_denominator = denominator.where(denominator > 0)
    return numerator / positive_denominator


def _group_z_score(values, groups):
    group_mean = values.groupby(groups).transform("mean")
    group_std = values.groupby(groups).transform("std")
    return (values - group_mean) / group_std.where(group_std > 0)


def derive_features(df):
    out = {}

    # market_value_momentum_ratio
    required = ["mv_start_eur", "mv_end_eur"]
    if _has_columns(df, required):
        mv_start = _to_numeric(df["mv_start_eur"])
        mv_end = _to_numeric(df["mv_end_eur"])
        out["market_value_momentum_ratio"] = _safe_ratio(mv_end, mv_start)

    # shot_assists_z_within_tier
    required = ["tier", "Shot assists per 90"]
    if _has_columns(df, required):
        values = _to_numeric(df["Shot assists per 90"])
        out["shot_assists_z_within_tier"] = _group_z_score(values, df["tier"])

    # six_yard_cross_share
    required = ["Crosses to goalie box per 90", "Crosses per 90"]
    if _has_columns(df, required):
        num = _to_numeric(df["Crosses to goalie box per 90"])
        den = _to_numeric(df["Crosses per 90"])
        out["six_yard_cross_share"] = _safe_ratio(num, den)

    # through_pass_accuracy_z_within_club_tier
    required = ["club_tier", "Accurate through passes, %"]
    if _has_columns(df, required):
        values = _to_numeric(df["Accurate through passes, %"])
        out["through_pass_accuracy_z_within_club_tier"] = _group_z_score(
            values, df["club_tier"]
        )

    # dribble_success_z_within_tier
    required = ["tier", "Successful dribbles, %"]
    if _has_columns(df, required):
        values = _to_numeric(df["Successful dribbles, %"])
        out["dribble_success_z_within_tier"] = _group_z_score(values, df["tier"])

    # shot_accuracy_z_within_club_tier
    required = ["club_tier", "Shots on target, %"]
    if _has_columns(df, required):
        values = _to_numeric(df["Shots on target, %"])
        out["shot_accuracy_z_within_club_tier"] = _group_z_score(
            values, df["club_tier"]
        )

    # box_touches_per_shot
    required = ["Touches in box per 90", "Shots per 90"]
    if _has_columns(df, required):
        num = _to_numeric(df["Touches in box per 90"])
        den = _to_numeric(df["Shots per 90"])
        out["box_touches_per_shot"] = _safe_ratio(num, den)

    # long_pass_length_z_within_tier
    required = ["tier", "Average long pass length, m"]
    if _has_columns(df, required):
        values = _to_numeric(df["Average long pass length, m"])
        out["long_pass_length_z_within_tier"] = _group_z_score(values, df["tier"])

    # fouls_drawn_to_committed_ratio
    required = ["Fouls suffered per 90", "Fouls per 90"]
    if _has_columns(df, required):
        num = _to_numeric(df["Fouls suffered per 90"])
        den = _to_numeric(df["Fouls per 90"])
        out["fouls_drawn_to_committed_ratio"] = _safe_ratio(num, den)

    # possession_adjustment_factor_interceptions
    required = ["PAdj Interceptions", "Interceptions per 90"]
    if _has_columns(df, required):
        num = _to_numeric(df["PAdj Interceptions"])
        den = _to_numeric(df["Interceptions per 90"])
        out["possession_adjustment_factor_interceptions"] = _safe_ratio(num, den)

    return pd.DataFrame(out, index=df.index)