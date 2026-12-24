def _get_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _missing_feature(index):
    return pd.Series(np.nan, index=index, dtype="float64")


def _product(df, a, b, scale_b=1.0):
    sa = _get_numeric(df, a)
    sb = _get_numeric(df, b)
    if sa is None or sb is None:
        return _missing_feature(df.index)
    return sa * (sb * scale_b)


def _ratio(df, num_col, den_col, require_positive_den=True):
    num = _get_numeric(df, num_col)
    den = _get_numeric(df, den_col)
    if num is None or den is None:
        return _missing_feature(df.index)
    if require_positive_den:
        den = den.where(den > 0)
    return num / den


def compute_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # Interaction: successful dribbles per 90 x signed tier step change
    dribbles = _get_numeric(df, "successful_dribbles_per_90")
    tier_step = _get_numeric(df, "tier_step_change")
    if dribbles is None or tier_step is None:
        out["successful_dribbles_per_90_x_tier_step"] = _missing_feature(df.index)
    else:
        out["successful_dribbles_per_90_x_tier_step"] = dribbles * tier_step

    # Expected aerial duels won per 90
    out["aerial_duels_won_per_90"] = _product(
        df, "Aerial duels per 90", "Aerial duels won, %", scale_b=1 / 100
    )

    # Share of received passes that are long
    out["long_ball_target_share"] = _ratio(
        df, "Received long passes per 90", "Received passes per 90"
    )

    # Expected progressive carries completed through successful dribbles
    out["successful_progressive_carries_per_90"] = _product(
        df, "Progressive runs per 90", "Successful dribbles, %", scale_b=1 / 100
    )

    # Expected shots on target per 90
    out["shots_on_target_per_90"] = _product(
        df, "Shots per 90", "Shots on target, %", scale_b=1 / 100
    )

    # Shots per box touch
    out["box_touch_to_shot_ratio"] = _ratio(
        df, "Shots per 90", "Touches in box per 90"
    )

    # Share of goals scored with the head
    out["head_goal_share"] = _ratio(
        df, "Head goals per 90", "Goals per 90"
    )

    # Expected defensive duels won per 90
    out["defensive_duels_won_per_90"] = _product(
        df, "Defensive duels per 90", "Defensive duels won, %", scale_b=1 / 100
    )

    # Fouls drawn to fouls committed
    out["foul_drawn_to_committed_ratio"] = _ratio(
        df, "Fouls suffered per 90", "Fouls per 90"
    )

    return out