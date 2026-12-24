def _get_col(df, name):
    if name not in df.columns:
        return None
    return pd.to_numeric(df[name], errors="coerce")


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _positive_only(den):
    # Values <= 0 and missing values become NaN, so the division returns NaN.
    return den.where(den > 0)


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # mv_season_value_change
    mv_end = _get_col(df, "mv_end_eur")
    mv_start = _get_col(df, "mv_start_eur")
    if mv_end is not None and mv_start is not None:
        out["mv_season_value_change"] = mv_end / _positive_only(mv_start) - 1
    else:
        out["mv_season_value_change"] = _nan_series(df)

    # interception_share_of_defensive_actions
    interceptions = _get_col(df, "Interceptions per 90")
    def_duels = _get_col(df, "Defensive duels per 90")
    if interceptions is not None and def_duels is not None:
        total = interceptions + def_duels
        out["interception_share_of_defensive_actions"] = interceptions / _positive_only(total)
    else:
        out["interception_share_of_defensive_actions"] = _nan_series(df)

    # completed_long_passes_per_90
    long_passes = _get_col(df, "Long passes per 90")
    long_acc = _get_col(df, "Accurate long passes, %")
    if long_passes is not None and long_acc is not None:
        out["completed_long_passes_per_90"] = long_passes * long_acc / 100
    else:
        out["completed_long_passes_per_90"] = _nan_series(df)

    # long_pass_directness
    passes = _get_col(df, "Passes per 90")
    if long_passes is not None and passes is not None:
        out["long_pass_directness"] = long_passes / _positive_only(passes)
    else:
        out["long_pass_directness"] = _nan_series(df)

    # aerial_duels_won_per_90
    aerial = _get_col(df, "Aerial duels per 90")
    aerial_won = _get_col(df, "Aerial duels won, %")
    if aerial is not None and aerial_won is not None:
        out["aerial_duels_won_per_90"] = aerial * aerial_won / 100
    else:
        out["aerial_duels_won_per_90"] = _nan_series(df)

    # aerial_involvement_share
    duels = _get_col(df, "Duels per 90")
    if aerial is not None and duels is not None:
        out["aerial_involvement_share"] = aerial / _positive_only(duels)
    else:
        out["aerial_involvement_share"] = _nan_series(df)

    # offensive_duels_won_per_90
    off_duels = _get_col(df, "Offensive duels per 90")
    off_won = _get_col(df, "Offensive duels won, %")
    if off_duels is not None and off_won is not None:
        out["offensive_duels_won_per_90"] = off_duels * off_won / 100
    else:
        out["offensive_duels_won_per_90"] = _nan_series(df)

    # sliding_tackle_share_of_defensive_actions
    sliding = _get_col(df, "Sliding tackles per 90")
    succ_def = _get_col(df, "Successful defensive actions per 90")
    if sliding is not None and succ_def is not None:
        out["sliding_tackle_share_of_defensive_actions"] = sliding / _positive_only(succ_def)
    else:
        out["sliding_tackle_share_of_defensive_actions"] = _nan_series(df)

    # yellow_cards_per_foul
    yellows = _get_col(df, "Yellow cards per 90")
    fouls = _get_col(df, "Fouls per 90")
    if yellows is not None and fouls is not None:
        out["yellow_cards_per_foul"] = yellows / _positive_only(fouls)
    else:
        out["yellow_cards_per_foul"] = _nan_series(df)

    # injury_spell_concentration
    inj_max = _get_col(df, "inj_max_days")
    inj_out = _get_col(df, "inj_days_out")
    if inj_max is not None and inj_out is not None:
        out["injury_spell_concentration"] = inj_max / _positive_only(inj_out)
    else:
        out["injury_spell_concentration"] = _nan_series(df)

    return out