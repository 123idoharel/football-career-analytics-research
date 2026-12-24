def _to_numeric(series):
    return pd.to_numeric(series, errors="coerce")


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype=float)


def _has_cols(df, cols):
    return all(c in df.columns for c in cols)


def _group_z(df, col, group_col):
    x = _to_numeric(df[col])
    keys = df[group_col]
    grouped = x.groupby(keys)
    group_mean = grouped.transform("mean")
    group_std = grouped.transform("std")
    group_std = group_std.where(group_std != 0)
    return (x - group_mean) / group_std


def _product_over_100(df, a_col, b_col):
    a = _to_numeric(df[a_col])
    b = _to_numeric(df[b_col])
    return a * b / 100.0


def _minutes_per_available_day(df, minutes_col, inj_col):
    minutes = _to_numeric(df[minutes_col])
    inj = _to_numeric(df[inj_col])
    available = 365.0 - inj
    available = available.where(available > 0)
    return minutes / available


def _log_value_per_minute(df, value_col, minutes_col):
    value = _to_numeric(df[value_col])
    minutes = _to_numeric(df[minutes_col])
    value = value.where(value > 0)
    minutes = minutes.where(minutes > 0)
    return np.log(value) - np.log(minutes)


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    if _has_cols(df, ["tier", "age"]):
        out["age_z_within_tier"] = _group_z(df, "age", "tier")
    else:
        out["age_z_within_tier"] = _nan_series(df.index)

    if _has_cols(df, ["tier", "Average pass length, m"]):
        out["pass_length_z_within_tier"] = _group_z(df, "Average pass length, m", "tier")
    else:
        out["pass_length_z_within_tier"] = _nan_series(df.index)

    if _has_cols(df, ["tier", "Defensive duels won, %"]):
        out["def_duel_win_z_within_tier"] = _group_z(df, "Defensive duels won, %", "tier")
    else:
        out["def_duel_win_z_within_tier"] = _nan_series(df.index)

    if _has_cols(df, ["minutes", "inj_days_out"]):
        out["minutes_per_available_day"] = _minutes_per_available_day(df, "minutes", "inj_days_out")
    else:
        out["minutes_per_available_day"] = _nan_series(df.index)

    if _has_cols(df, ["Progressive passes per 90", "Accurate progressive passes, %"]):
        out["progressive_passes_completed_per_90"] = _product_over_100(
            df, "Progressive passes per 90", "Accurate progressive passes, %"
        )
    else:
        out["progressive_passes_completed_per_90"] = _nan_series(df.index)

    if _has_cols(df, ["Defensive duels per 90", "Defensive duels won, %"]):
        out["defensive_duels_won_per_90"] = _product_over_100(
            df, "Defensive duels per 90", "Defensive duels won, %"
        )
    else:
        out["defensive_duels_won_per_90"] = _nan_series(df.index)

    if _has_cols(df, ["tier", "Deep completed crosses per 90"]):
        out["deep_cross_volume_vs_tier_z"] = _group_z(df, "Deep completed crosses per 90", "tier")
    else:
        out["deep_cross_volume_vs_tier_z"] = _nan_series(df.index)

    if _has_cols(df, ["mv_season_end_eur", "minutes"]):
        out["log_value_per_minute_played"] = _log_value_per_minute(df, "mv_season_end_eur", "minutes")
    else:
        out["log_value_per_minute_played"] = _nan_series(df.index)

    if _has_cols(df, ["Long passes per 90", "Accurate long passes, %"]):
        out["completed_long_passes_per_90"] = _product_over_100(
            df, "Long passes per 90", "Accurate long passes, %"
        )
    else:
        out["completed_long_passes_per_90"] = _nan_series(df.index)

    if _has_cols(df, ["Dribbles per 90", "Successful dribbles, %"]):
        out["successful_dribbles_per_90"] = _product_over_100(
            df, "Dribbles per 90", "Successful dribbles, %"
        )
    else:
        out["successful_dribbles_per_90"] = _nan_series(df.index)

    return out