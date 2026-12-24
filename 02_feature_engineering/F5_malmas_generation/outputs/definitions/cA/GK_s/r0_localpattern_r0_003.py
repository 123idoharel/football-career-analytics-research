def _numeric_series(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _safe_divide(numerator, denominator):
    denominator = denominator.replace(0, np.nan)
    return numerator / denominator


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def derive_keeper_features(df):
    out = pd.DataFrame(index=df.index)

    # save_rate_tier_zscore
    name = "save_rate_tier_zscore"
    required = ["Save rate, %", "tier"]
    if _has_columns(df, required):
        save = _numeric_series(df, "Save rate, %")
        tier = df["tier"]
        grp_mean = save.groupby(tier).transform("mean")
        grp_std = save.groupby(tier).transform("std")
        grp_std = grp_std.where(grp_std != 0)
        out[name] = (save - grp_mean) / grp_std
    else:
        out[name] = np.nan

    # high_difficulty_save_flag
    name = "high_difficulty_save_flag"
    required = ["Save rate, %", "xG against per 90"]
    if _has_columns(df, required):
        save = _numeric_series(df, "Save rate, %")
        xga = _numeric_series(df, "xG against per 90")
        save_q75 = save.quantile(0.75)
        xga_q75 = xga.quantile(0.75)
        flag = ((xga >= xga_q75) & (save >= save_q75)).astype(float)
        flag = flag.where(save.notna() & xga.notna())
        out[name] = flag
    else:
        out[name] = np.nan

    # prevented_goals_per_shot_faced
    name = "prevented_goals_per_shot_faced"
    required = ["Prevented goals per 90", "Shots against per 90"]
    if _has_columns(df, required):
        out[name] = _safe_divide(
            _numeric_series(df, "Prevented goals per 90"),
            _numeric_series(df, "Shots against per 90"),
        )
    else:
        out[name] = np.nan

    # completed_long_passes_per_90
    name = "completed_long_passes_per_90"
    required = ["Long passes per 90", "Accurate long passes, %"]
    if _has_columns(df, required):
        out[name] = (
            _numeric_series(df, "Long passes per 90")
            * _numeric_series(df, "Accurate long passes, %")
            / 100
        )
    else:
        out[name] = np.nan

    # long_pass_share_of_distribution
    name = "long_pass_share_of_distribution"
    required = ["Long passes per 90", "Passes per 90"]
    if _has_columns(df, required):
        out[name] = _safe_divide(
            _numeric_series(df, "Long passes per 90"),
            _numeric_series(df, "Passes per 90"),
        )
    else:
        out[name] = np.nan

    # sweeping_actions_per_shot_faced
    name = "sweeping_actions_per_shot_faced"
    required = ["Exits per 90", "Shots against per 90"]
    if _has_columns(df, required):
        out[name] = _safe_divide(
            _numeric_series(df, "Exits per 90"),
            _numeric_series(df, "Shots against per 90"),
        )
    else:
        out[name] = np.nan

    # mean_injury_spell_days
    name = "mean_injury_spell_days"
    required = ["inj_days_out", "inj_count"]
    if _has_columns(df, required):
        days = _numeric_series(df, "inj_days_out")
        count = _numeric_series(df, "inj_count")
        valid = count > 0
        out[name] = (days / count).where(valid)
    else:
        out[name] = np.nan

    # minutes_share_of_available_time
    name = "minutes_share_of_available_time"
    required = ["minutes", "matches"]
    if _has_columns(df, required):
        minutes = _numeric_series(df, "minutes")
        matches = _numeric_series(df, "matches")
        out[name] = _safe_divide(minutes, matches * 90)
    else:
        out[name] = np.nan

    # market_value_season_growth_ratio
    name = "market_value_season_growth_ratio"
    required = ["mv_end_eur", "mv_start_eur"]
    if _has_columns(df, required):
        out[name] = _safe_divide(
            _numeric_series(df, "mv_end_eur"),
            _numeric_series(df, "mv_start_eur"),
        )
    else:
        out[name] = np.nan

    return out