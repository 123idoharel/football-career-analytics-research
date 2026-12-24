def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _to_numeric(series):
    return pd.to_numeric(series, errors="coerce")


def _group_z_within_tier(df, value_col, group_col="tier"):
    x = _to_numeric(df[value_col])
    keys = df[group_col]
    grouped = x.groupby(keys)
    group_mean = grouped.transform("mean")
    group_std = grouped.transform("std").replace(0, np.nan)
    return (x - group_mean) / group_std


def _product_over_100(df, a_col, b_col):
    a = _to_numeric(df[a_col])
    b = _to_numeric(df[b_col])
    return a * b / 100.0


def _minutes_per_available_day(df, minutes_col="minutes", inj_col="inj_days_out"):
    minutes = _to_numeric(df[minutes_col])
    inj = _to_numeric(df[inj_col])
    available = 365.0 - inj
    mask = available > 0
    safe_available = available.where(mask)
    return minutes / safe_available


def _log_value_per_minute(df, value_col="mv_season_end_eur", minutes_col="minutes"):
    value = _to_numeric(df[value_col])
    minutes = _to_numeric(df[minutes_col])
    mask = (value > 0) & (minutes > 0)
    log_value = np.log(value.where(mask))
    log_minutes = np.log(minutes.where(mask))
    return log_value - log_minutes


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # age_z_within_tier
    if _has_columns(df, ["tier", "age"]):
        out["age_z_within_tier"] = _group_z_within_tier(df, "age")
    else:
        out["age_z_within_tier"] = np.nan

    # pass_length_z_within_tier
    col = "Average pass length, m"
    if _has_columns(df, ["tier", col]):
        out["pass_length_z_within_tier"] = _group_z_within_tier(df, col)
    else:
        out["pass_length_z_within_tier"] = np.nan

    # def_duel_win_z_within_tier
    col = "Defensive duels won, %"
    if _has_columns(df, ["tier", col]):
        out["def_duel_win_z_within_tier"] = _group_z_within_tier(df, col)
    else:
        out["def_duel_win_z_within_tier"] = np.nan

    # minutes_per_available_day
    if _has_columns(df, ["minutes", "inj_days_out"]):
        out["minutes_per_available_day"] = _minutes_per_available_day(df)
    else:
        out["minutes_per_available_day"] = np.nan

    # progressive_passes_completed_per_90
    if _has_columns(df, ["Progressive passes per 90", "Accurate progressive passes, %"]):
        out["progressive_passes_completed_per_90"] = _product_over_100(
            df, "Progressive passes per 90", "Accurate progressive passes, %"
        )
    else:
        out["progressive_passes_completed_per_90"] = np.nan

    # defensive_duels_won_per_90
    if _has_columns(df, ["Defensive duels per 90", "Defensive duels won, %"]):
        out["defensive_duels_won_per_90"] = _product_over_100(
            df, "Defensive duels per 90", "Defensive duels won, %"
        )
    else:
        out["defensive_duels_won_per_90"] = np.nan

    # deep_cross_volume_vs_tier_z
    col = "Deep completed crosses per 90"
    if _has_columns(df, ["tier", col]):
        out["deep_cross_volume_vs_tier_z"] = _group_z_within_tier(df, col)
    else:
        out["deep_cross_volume_vs_tier_z"] = np.nan

    # log_value_per_minute_played
    if _has_columns(df, ["mv_season_end_eur", "minutes"]):
        out["log_value_per_minute_played"] = _log_value_per_minute(df)
    else:
        out["log_value_per_minute_played"] = np.nan

    # completed_long_passes_per_90
    if _has_columns(df, ["Long passes per 90", "Accurate long passes, %"]):
        out["completed_long_passes_per_90"] = _product_over_100(
            df, "Long passes per 90", "Accurate long passes, %"
        )
    else:
        out["completed_long_passes_per_90"] = np.nan

    # successful_dribbles_per_90
    if _has_columns(df, ["Dribbles per 90", "Successful dribbles, %"]):
        out["successful_dribbles_per_90"] = _product_over_100(
            df, "Dribbles per 90", "Successful dribbles, %"
        )
    else:
        out["successful_dribbles_per_90"] = np.nan

    return out