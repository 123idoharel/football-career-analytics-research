def _get_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _missing_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _defensive_actions_z_within_tier(df):
    x = _get_numeric(df, "Successful defensive actions per 90")
    tier = df["tier"] if "tier" in df.columns else None
    if x is None or tier is None:
        return _missing_series(df)
    grp = x.groupby(tier)
    mean = grp.transform("mean")
    std = grp.transform("std")
    std = std.where(std > 0)
    return (x - mean) / std


def _successful_long_passes_per_90(df):
    a = _get_numeric(df, "Long passes per 90")
    b = _get_numeric(df, "Accurate long passes, %")
    if a is None or b is None:
        return _missing_series(df)
    return a * b / 100


def _progressive_carry_quality(df):
    a = _get_numeric(df, "Progressive runs per 90")
    b = _get_numeric(df, "Successful dribbles, %")
    if a is None or b is None:
        return _missing_series(df)
    return a * b / 100


def _box_entry_passes_weighted_by_club_level(df):
    a = _get_numeric(df, "Passes to penalty area per 90")
    b = _get_numeric(df, "Accurate passes to penalty area, %")
    t = _get_numeric(df, "club_tier")
    if a is None or b is None or t is None:
        return _missing_series(df)
    return a * b / 100 * ((5 - t) / 4)


def _log_value_per_minute_played(df):
    mv = _get_numeric(df, "mv_season_end_eur")
    mins = _get_numeric(df, "minutes")
    if mv is None or mins is None:
        return _missing_series(df)
    mv_pos = mv.where(mv > 0)
    mins_pos = mins.where(mins > 0)
    return np.log(mv_pos) - np.log(mins_pos)


def _successful_progressive_passes_per_90(df):
    a = _get_numeric(df, "Progressive passes per 90")
    b = _get_numeric(df, "Accurate progressive passes, %")
    if a is None or b is None:
        return _missing_series(df)
    return a * b / 100


def _age_relative_to_tier_peers(df):
    age = _get_numeric(df, "age")
    if age is None or "tier" not in df.columns:
        return _missing_series(df)
    tier = df["tier"]
    peer_mean = age.groupby(tier).transform("mean")
    return age - peer_mean


def _minutes_per_available_day(df):
    mins = _get_numeric(df, "minutes")
    inj = _get_numeric(df, "inj_days_out")
    if mins is None or inj is None:
        return _missing_series(df)
    denom = 365 - inj
    denom = denom.where(denom > 0)
    return mins / denom


def _blocks_and_interceptions_share_of_defending(df):
    blocks = _get_numeric(df, "Shots blocked per 90")
    intercept = _get_numeric(df, "Interceptions per 90")
    sda = _get_numeric(df, "Successful defensive actions per 90")
    if blocks is None or intercept is None or sda is None:
        return _missing_series(df)
    denom = sda.where(sda > 0)
    return (blocks + intercept) / denom


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["defensive_actions_z_within_tier"] = _defensive_actions_z_within_tier(df)
    out["successful_long_passes_per_90"] = _successful_long_passes_per_90(df)
    out["progressive_carry_quality"] = _progressive_carry_quality(df)
    out["box_entry_passes_weighted_by_club_level"] = _box_entry_passes_weighted_by_club_level(df)
    out["log_value_per_minute_played"] = _log_value_per_minute_played(df)
    out["successful_progressive_passes_per_90"] = _successful_progressive_passes_per_90(df)
    out["age_relative_to_tier_peers"] = _age_relative_to_tier_peers(df)
    out["minutes_per_available_day"] = _minutes_per_available_day(df)
    out["blocks_and_interceptions_share_of_defending"] = _blocks_and_interceptions_share_of_defending(df)
    return out