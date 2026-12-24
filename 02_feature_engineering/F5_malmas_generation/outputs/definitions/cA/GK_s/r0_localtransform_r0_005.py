def _numeric_column(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _safe_divide(numerator, denominator):
    denominator = denominator.where(denominator != 0)
    return numerator / denominator


def _log_change(start, end):
    start_pos = start.where(start > 0)
    end_pos = end.where(end > 0)
    return np.log(end_pos) - np.log(start_pos)


def _competitive_level_index(tier, club_tier):
    return (tier - 1) * 4 + club_tier


def _percent_product(value, percent):
    return value * percent / 100.0


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # log_market_value_change_season
    mv_start = _numeric_column(df, "mv_start_eur")
    mv_end = _numeric_column(df, "mv_end_eur")
    if mv_start is None or mv_end is None:
        out["log_market_value_change_season"] = np.nan
    else:
        out["log_market_value_change_season"] = _log_change(mv_start, mv_end)

    # competitive_level_index
    tier = _numeric_column(df, "tier")
    club_tier = _numeric_column(df, "club_tier")
    if tier is None or club_tier is None:
        out["competitive_level_index"] = np.nan
    else:
        out["competitive_level_index"] = _competitive_level_index(tier, club_tier)

    # sweeping_intensity_per_shot_faced
    exits = _numeric_column(df, "Exits per 90")
    shots_against = _numeric_column(df, "Shots against per 90")
    if exits is None or shots_against is None:
        out["sweeping_intensity_per_shot_faced"] = np.nan
    else:
        out["sweeping_intensity_per_shot_faced"] = _safe_divide(exits, shots_against)

    # minutes_per_appearance
    minutes = _numeric_column(df, "minutes")
    matches = _numeric_column(df, "matches")
    if minutes is None or matches is None:
        out["minutes_per_appearance"] = np.nan
    else:
        out["minutes_per_appearance"] = _safe_divide(minutes, matches)

    # successful_long_passes_per_90
    acc_long = _numeric_column(df, "Accurate long passes, %")
    long_passes = _numeric_column(df, "Long passes per 90")
    if acc_long is None or long_passes is None:
        out["successful_long_passes_per_90"] = np.nan
    else:
        out["successful_long_passes_per_90"] = _percent_product(long_passes, acc_long)

    # goals_conceded_to_xg_ratio
    conceded = _numeric_column(df, "Conceded goals per 90")
    xg_against = _numeric_column(df, "xG against per 90")
    if conceded is None or xg_against is None:
        out["goals_conceded_to_xg_ratio"] = np.nan
    else:
        out["goals_conceded_to_xg_ratio"] = _safe_divide(conceded, xg_against)

    # saves_per_90
    save_rate = _numeric_column(df, "Save rate, %")
    if save_rate is None or shots_against is None:
        out["saves_per_90"] = np.nan
    else:
        out["saves_per_90"] = _percent_product(shots_against, save_rate)

    # average_injury_spell_days
    inj_days = _numeric_column(df, "inj_days_out")
    inj_count = _numeric_column(df, "inj_count")
    if inj_days is None or inj_count is None:
        out["average_injury_spell_days"] = np.nan
    else:
        out["average_injury_spell_days"] = _safe_divide(inj_days, inj_count)

    # aerial_duels_won_per_90
    aerial_per_90 = _numeric_column(df, "Aerial duels per 90")
    aerial_won_pct = _numeric_column(df, "Aerial duels won, %")
    if aerial_per_90 is None or aerial_won_pct is None:
        out["aerial_duels_won_per_90"] = np.nan
    else:
        out["aerial_duels_won_per_90"] = _percent_product(aerial_per_90, aerial_won_pct)

    # long_pass_directness_share
    passes = _numeric_column(df, "Passes per 90")
    if long_passes is None or passes is None:
        out["long_pass_directness_share"] = np.nan
    else:
        out["long_pass_directness_share"] = _safe_divide(long_passes, passes)

    return out