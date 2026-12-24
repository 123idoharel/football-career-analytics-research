def _numeric_series(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _safe_divide(numerator, denominator):
    denom = denominator.where(denominator > 0)
    return numerator / denom


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # tier_step_change
    req = ["tier", "tier_d"]
    if _has_columns(df, req):
        out["tier_step_change"] = (
            _numeric_series(df, "tier_d") - _numeric_series(df, "tier")
        )
    else:
        out["tier_step_change"] = _nan_series(df)

    # club_tier_step_change
    req = ["club_tier", "club_tier_d"]
    if _has_columns(df, req):
        out["club_tier_step_change"] = (
            _numeric_series(df, "club_tier_d") - _numeric_series(df, "club_tier")
        )
    else:
        out["club_tier_step_change"] = _nan_series(df)

    # finishing_over_expected
    req = ["Goals per 90", "xG per 90"]
    if _has_columns(df, req):
        out["finishing_over_expected"] = (
            _numeric_series(df, "Goals per 90") - _numeric_series(df, "xG per 90")
        )
    else:
        out["finishing_over_expected"] = _nan_series(df)

    # penalty_goal_dependence_per90
    req = ["Goals per 90", "Non-penalty goals per 90"]
    if _has_columns(df, req):
        out["penalty_goal_dependence_per90"] = (
            _numeric_series(df, "Goals per 90")
            - _numeric_series(df, "Non-penalty goals per 90")
        )
    else:
        out["penalty_goal_dependence_per90"] = _nan_series(df)

    # average_shot_quality
    req = ["xG per 90", "Shots per 90"]
    if _has_columns(df, req):
        out["average_shot_quality"] = _safe_divide(
            _numeric_series(df, "xG per 90"),
            _numeric_series(df, "Shots per 90"),
        )
    else:
        out["average_shot_quality"] = _nan_series(df)

    # xA_per_key_pass
    req = ["xA per 90", "Key passes per 90"]
    if _has_columns(df, req):
        out["xA_per_key_pass"] = _safe_divide(
            _numeric_series(df, "xA per 90"),
            _numeric_series(df, "Key passes per 90"),
        )
    else:
        out["xA_per_key_pass"] = _nan_series(df)

    # successful_dribbles_per_90
    req = ["Dribbles per 90", "Successful dribbles, %"]
    if _has_columns(df, req):
        out["successful_dribbles_per_90"] = (
            _numeric_series(df, "Dribbles per 90")
            * (_numeric_series(df, "Successful dribbles, %") / 100)
        )
    else:
        out["successful_dribbles_per_90"] = _nan_series(df)

    # offensive_duels_won_per_90
    req = ["Offensive duels per 90", "Offensive duels won, %"]
    if _has_columns(df, req):
        out["offensive_duels_won_per_90"] = (
            _numeric_series(df, "Offensive duels per 90")
            * (_numeric_series(df, "Offensive duels won, %") / 100)
        )
    else:
        out["offensive_duels_won_per_90"] = _nan_series(df)

    # minutes_per_appearance
    req = ["minutes", "matches"]
    if _has_columns(df, req):
        out["minutes_per_appearance"] = _safe_divide(
            _numeric_series(df, "minutes"),
            _numeric_series(df, "matches"),
        )
    else:
        out["minutes_per_appearance"] = _nan_series(df)

    # injury_days_per_1000_minutes
    req = ["inj_days_out", "minutes"]
    if _has_columns(df, req):
        out["injury_days_per_1000_minutes"] = (
            _safe_divide(
                _numeric_series(df, "inj_days_out"),
                _numeric_series(df, "minutes"),
            )
            * 1000
        )
    else:
        out["injury_days_per_1000_minutes"] = _nan_series(df)

    return out