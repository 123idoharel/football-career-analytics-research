def _get_numeric(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _get_raw(df, col):
    if col in df.columns:
        return df[col]
    return pd.Series(np.nan, index=df.index, dtype="object")


def _safe_ratio(numerator, denominator):
    denominator_clean = denominator.where(denominator > 0)
    return numerator / denominator_clean


def _group_deviation(values, groups):
    group_mean = values.groupby(groups).transform("mean")
    return values - group_mean


def build_derived_features(df):
    out = {}

    # avg_xg_per_shot_faced
    xg_against = _get_numeric(df, "xG against per 90")
    shots_against = _get_numeric(df, "Shots against per 90")
    out["avg_xg_per_shot_faced"] = _safe_ratio(xg_against, shots_against)

    # exits_vs_club_tier_peers
    exits = _get_numeric(df, "Exits per 90")
    club_tier = _get_raw(df, "club_tier")
    out["exits_vs_club_tier_peers"] = _group_deviation(exits, club_tier)

    # log_valuation_vs_club_tier_peers
    valuation = _get_numeric(df, "mv_season_start_eur")
    positive_valuation = valuation.where(valuation > 0)
    log_valuation = np.log(positive_valuation)
    out["log_valuation_vs_club_tier_peers"] = _group_deviation(log_valuation, club_tier)

    # avg_injury_spell_days
    inj_days = _get_numeric(df, "inj_days_out")
    inj_count = _get_numeric(df, "inj_count")
    out["avg_injury_spell_days"] = _safe_ratio(inj_days, inj_count)

    # completed_passes_per_90
    passes = _get_numeric(df, "Passes per 90")
    pass_acc = _get_numeric(df, "Accurate passes, %")
    out["completed_passes_per_90"] = passes * pass_acc / 100

    # aerial_duels_won_per_90
    aerial = _get_numeric(df, "Aerial duels per 90")
    aerial_won = _get_numeric(df, "Aerial duels won, %")
    out["aerial_duels_won_per_90"] = aerial * aerial_won / 100

    # starter_step_up_exposure
    tier_step = _get_numeric(df, "league_tier_step_on_transfer")
    minutes_share = _get_numeric(df, "minutes_share_of_full_matches")
    out["starter_step_up_exposure"] = tier_step * minutes_share

    return pd.DataFrame(out, index=df.index)