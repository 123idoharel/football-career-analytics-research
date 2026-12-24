def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _safe_ratio(num, den, positive_only=False):
    mask = (den > 0) if positive_only else (den != 0)
    return (num / den).where(mask)


def _shot_share_of_box_touches(df):
    shots = _numeric(df, "Shots per 90")
    touches = _numeric(df, "Touches in box per 90")
    return _safe_ratio(shots, touches, positive_only=True)


def _defensive_duels_won_per_90(df):
    duels = _numeric(df, "Defensive duels per 90")
    won_pct = _numeric(df, "Defensive duels won, %")
    return duels * won_pct / 100


def _long_ball_target_share(df):
    long_recv = _numeric(df, "Received long passes per 90")
    recv = _numeric(df, "Received passes per 90")
    return _safe_ratio(long_recv, recv, positive_only=True)


def _aerial_threat_via_box_crosses(df):
    crosses = _numeric(df, "Crosses to goalie box per 90")
    aerial_pct = _numeric(df, "Aerial duels won, %")
    return crosses * aerial_pct / 100


def _avg_injury_spell_days(df):
    days = _numeric(df, "inj_days_out")
    count = _numeric(df, "inj_count")
    return _safe_ratio(days, count, positive_only=True)


def _touches_in_box_z_within_tier(df):
    values = _numeric(df, "Touches in box per 90")
    grp = values.groupby(df["tier"])
    mean = grp.transform("mean")
    std = grp.transform("std")
    z = (values - mean) / std
    return z.where(std > 0)


def _progressive_carry_success(df):
    runs = _numeric(df, "Progressive runs per 90")
    success_pct = _numeric(df, "Successful dribbles, %")
    return runs * success_pct / 100


def _shots_on_target_per_90(df):
    shots = _numeric(df, "Shots per 90")
    on_target_pct = _numeric(df, "Shots on target, %")
    return shots * on_target_pct / 100


def _goal_conversion_pct_rank_within_club_tier(df):
    conversion = _numeric(df, "Goal conversion, %")
    return conversion.groupby(df["club_tier"]).rank(pct=True)


def _feature_specs():
    return [
        ("shot_share_of_box_touches",
         ["Shots per 90", "Touches in box per 90"],
         _shot_share_of_box_touches),
        ("defensive_duels_won_per_90",
         ["Defensive duels per 90", "Defensive duels won, %"],
         _defensive_duels_won_per_90),
        ("long_ball_target_share",
         ["Received long passes per 90", "Received passes per 90"],
         _long_ball_target_share),
        ("aerial_threat_via_box_crosses",
         ["Crosses to goalie box per 90", "Aerial duels won, %"],
         _aerial_threat_via_box_crosses),
        ("avg_injury_spell_days",
         ["inj_days_out", "inj_count"],
         _avg_injury_spell_days),
        ("touches_in_box_z_within_tier",
         ["Touches in box per 90", "tier"],
         _touches_in_box_z_within_tier),
        ("progressive_carry_success",
         ["Progressive runs per 90", "Successful dribbles, %"],
         _progressive_carry_success),
        ("shots_on_target_per_90",
         ["Shots per 90", "Shots on target, %"],
         _shots_on_target_per_90),
        ("goal_conversion_pct_rank_within_club_tier",
         ["Goal conversion, %", "club_tier"],
         _goal_conversion_pct_rank_within_club_tier),
    ]


def derive_features(df):
    out = {}
    for name, required, func in _feature_specs():
        if _has_columns(df, required):
            out[name] = pd.Series(func(df), index=df.index, dtype="float64")
        else:
            out[name] = pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.DataFrame(out, index=df.index)