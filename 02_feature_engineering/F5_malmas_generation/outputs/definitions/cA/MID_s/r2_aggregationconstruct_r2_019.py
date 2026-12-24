def _numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _nan_feature(df, name):
    return pd.Series(np.nan, index=df.index, name=name, dtype=float)


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _finishing_overperformance_vs_xg(df):
    name = "finishing_overperformance_vs_xg"
    if not _has_columns(df, ["Goals per 90", "xG per 90"]):
        return _nan_feature(df, name)
    goals = _numeric(df, "Goals per 90")
    xg = _numeric(df, "xG per 90")
    return (goals - xg).rename(name)


def _box_touches_per_shot(df):
    name = "box_touches_per_shot"
    if not _has_columns(df, ["Touches in box per 90", "Shots per 90"]):
        return _nan_feature(df, name)
    touches = _numeric(df, "Touches in box per 90")
    shots = _numeric(df, "Shots per 90")
    return (touches / shots.where(shots > 0)).rename(name)


def _injury_burden_concentration(df):
    name = "injury_burden_concentration"
    if not _has_columns(df, ["inj_max_days", "inj_days_out"]):
        return _nan_feature(df, name)
    max_days = _numeric(df, "inj_max_days")
    days_out = _numeric(df, "inj_days_out")
    return (max_days / days_out.where(days_out > 0)).rename(name)


def _attacking_actions_vs_club_tier(df):
    name = "attacking_actions_vs_club_tier"
    if not _has_columns(df, ["Successful attacking actions per 90", "club_tier"]):
        return _nan_feature(df, name)
    actions = _numeric(df, "Successful attacking actions per 90")
    group_mean = actions.groupby(df["club_tier"]).transform("mean")
    return (actions - group_mean).rename(name)


def _aerial_volume_zscore_within_tier(df):
    name = "aerial_volume_zscore_within_tier"
    if not _has_columns(df, ["tier", "Aerial duels per 90"]):
        return _nan_feature(df, name)
    aerial = _numeric(df, "Aerial duels per 90")
    g = aerial.groupby(df["tier"])
    mean = g.transform("mean")
    std = g.transform("std")
    return ((aerial - mean) / std.where(std > 0)).rename(name)


def _long_pass_share(df):
    name = "long_pass_share"
    if not _has_columns(df, ["Long passes per 90", "Passes per 90"]):
        return _nan_feature(df, name)
    long_passes = _numeric(df, "Long passes per 90")
    passes = _numeric(df, "Passes per 90")
    return (long_passes / passes.where(passes > 0)).rename(name)


def _defensive_duel_share_of_all_duels(df):
    name = "defensive_duel_share_of_all_duels"
    if not _has_columns(df, ["Defensive duels per 90", "Duels per 90"]):
        return _nan_feature(df, name)
    defensive = _numeric(df, "Defensive duels per 90")
    duels = _numeric(df, "Duels per 90")
    return (defensive / duels.where(duels > 0)).rename(name)


def _dribble_share_of_on_ball_actions(df):
    name = "dribble_share_of_on_ball_actions"
    if not _has_columns(df, ["Dribbles per 90", "Passes per 90"]):
        return _nan_feature(df, name)
    dribbles = _numeric(df, "Dribbles per 90")
    passes = _numeric(df, "Passes per 90")
    total = dribbles + passes
    return (dribbles / total.where(total > 0)).rename(name)


def _height_zscore_within_tier(df):
    name = "height_zscore_within_tier"
    if not _has_columns(df, ["height", "tier"]):
        return _nan_feature(df, name)
    height = _numeric(df, "height")
    g = height.groupby(df["tier"])
    mean = g.transform("mean")
    std = g.transform("std")
    return ((height - mean) / std.where(std > 0)).rename(name)


def derive_features(df):
    builders = [
        _finishing_overperformance_vs_xg,
        _box_touches_per_shot,
        _injury_burden_concentration,
        _attacking_actions_vs_club_tier,
        _aerial_volume_zscore_within_tier,
        _long_pass_share,
        _defensive_duel_share_of_all_duels,
        _dribble_share_of_on_ball_actions,
        _height_zscore_within_tier,
    ]
    columns = [builder(df) for builder in builders]
    return pd.DataFrame({s.name: s for s in columns}, index=df.index)