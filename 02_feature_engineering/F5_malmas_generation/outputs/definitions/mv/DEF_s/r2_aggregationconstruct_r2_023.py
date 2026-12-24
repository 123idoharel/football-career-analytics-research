def _norm(name):
    return "".join(ch for ch in str(name).lower() if ch.isalnum())


def _resolve(df, keywords, exact=None):
    cols = list(df.columns)
    if exact is not None:
        target = _norm(exact)
        for c in cols:
            if _norm(c) == target:
                return c
    kws = [_norm(k) for k in keywords]
    matches = [c for c in cols if all(k in _norm(c) for k in kws)]
    if len(matches) == 1:
        return matches[0]
    return None


def _to_numeric(series):
    return pd.to_numeric(series, errors="coerce")


def _group_z(df, col, group_col):
    x = _to_numeric(df[col])
    grouped = x.groupby(df[group_col])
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

    tier = _resolve(df, ["tier"], exact="tier")
    age = _resolve(df, ["age"], exact="age")
    pass_len = _resolve(df, ["average", "pass", "length"], exact="Average pass length, m")
    def_win = _resolve(df, ["defensive", "duels", "won"], exact="Defensive duels won, %")
    minutes = _resolve(df, ["minutes"], exact="minutes")
    inj = _resolve(df, ["inj", "days", "out"], exact="inj_days_out")
    prog_p90 = _resolve(df, ["progressive", "passes", "per", "90"], exact="Progressive passes per 90")
    prog_acc = _resolve(df, ["accurate", "progressive", "passes"], exact="Accurate progressive passes, %")
    def_p90 = _resolve(df, ["defensive", "duels", "per", "90"], exact="Defensive duels per 90")
    deep_cross = _resolve(df, ["deep", "completed", "crosses", "per", "90"], exact="Deep completed crosses per 90")
    mv = _resolve(df, ["mv", "season", "end"], exact="mv_season_end_eur")
    long_p90 = _resolve(df, ["long", "passes", "per", "90"], exact="Long passes per 90")
    long_acc = _resolve(df, ["accurate", "long", "passes"], exact="Accurate long passes, %")
    drib_p90 = _resolve(df, ["dribbles", "per", "90"], exact="Dribbles per 90")
    drib_acc = _resolve(df, ["successful", "dribbles"], exact="Successful dribbles, %")

    if tier is not None and age is not None:
        out["age_z_within_tier"] = _group_z(df, age, tier)
    else:
        out["age_z_within_tier"] = pd.Series(np.nan, index=df.index, dtype=float)

    if tier is not None and pass_len is not None:
        out["pass_length_z_within_tier"] = _group_z(df, pass_len, tier)
    else:
        out["pass_length_z_within_tier"] = pd.Series(np.nan, index=df.index, dtype=float)

    if tier is not None and def_win is not None:
        out["def_duel_win_z_within_tier"] = _group_z(df, def_win, tier)
    else:
        out["def_duel_win_z_within_tier"] = pd.Series(np.nan, index=df.index, dtype=float)

    if minutes is not None and inj is not None:
        out["minutes_per_available_day"] = _minutes_per_available_day(df, minutes, inj)
    else:
        out["minutes_per_available_day"] = pd.Series(np.nan, index=df.index, dtype=float)

    if prog_p90 is not None and prog_acc is not None:
        out["progressive_passes_completed_per_90"] = _product_over_100(df, prog_p90, prog_acc)
    else:
        out["progressive_passes_completed_per_90"] = pd.Series(np.nan, index=df.index, dtype=float)

    if def_p90 is not None and def_win is not None:
        out["defensive_duels_won_per_90"] = _product_over_100(df, def_p90, def_win)
    else:
        out["defensive_duels_won_per_90"] = pd.Series(np.nan, index=df.index, dtype=float)

    if tier is not None and deep_cross is not None:
        out["deep_cross_volume_vs_tier_z"] = _group_z(df, deep_cross, tier)
    else:
        out["deep_cross_volume_vs_tier_z"] = pd.Series(np.nan, index=df.index, dtype=float)

    if mv is not None and minutes is not None:
        out["log_value_per_minute_played"] = _log_value_per_minute(df, mv, minutes)
    else:
        out["log_value_per_minute_played"] = pd.Series(np.nan, index=df.index, dtype=float)

    if long_p90 is not None and long_acc is not None:
        out["completed_long_passes_per_90"] = _product_over_100(df, long_p90, long_acc)
    else:
        out["completed_long_passes_per_90"] = pd.Series(np.nan, index=df.index, dtype=float)

    if drib_p90 is not None and drib_acc is not None:
        out["successful_dribbles_per_90"] = _product_over_100(df, drib_p90, drib_acc)
    else:
        out["successful_dribbles_per_90"] = pd.Series(np.nan, index=df.index, dtype=float)

    return out