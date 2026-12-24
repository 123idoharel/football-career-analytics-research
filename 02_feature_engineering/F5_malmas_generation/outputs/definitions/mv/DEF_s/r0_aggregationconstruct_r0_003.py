def _get_numeric(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _get_group_key(df, col):
    if col not in df.columns:
        return None
    return df[col]


def _safe_divide(numerator, denominator):
    denom = denominator.where(denominator.notna() & (denominator != 0))
    return numerator / denom


def _log_positive(values):
    positive = values.where(values.notna() & (values > 0))
    return np.log(positive)


def _group_mean(values, keys):
    return values.groupby(keys, dropna=False).transform("mean")


def _group_std(values, keys):
    return values.groupby(keys, dropna=False).transform("std")


def _derive_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. defensive_output_vs_tier_z
    tier = _get_group_key(df, "tier")
    x = _get_numeric(df, "Successful defensive actions per 90")
    if tier is None:
        out["defensive_output_vs_tier_z"] = np.nan
    else:
        mean_t = _group_mean(x, tier)
        std_t = _group_std(x, tier)
        std_t = std_t.where(std_t.notna() & (std_t != 0))
        out["defensive_output_vs_tier_z"] = (x - mean_t) / std_t

    # 2. in_season_valuation_momentum
    start = _get_numeric(df, "mv_season_start_eur")
    end = _get_numeric(df, "mv_season_end_eur")
    start_pos = start.where(start.notna() & (start > 0))
    end_pos = end.where(end.notna() & (end > 0))
    out["in_season_valuation_momentum"] = np.log(end_pos / start_pos)

    # 3. valuation_vs_tier_peers
    log_end = _log_positive(end)
    if tier is None:
        out["valuation_vs_tier_peers"] = np.nan
    else:
        out["valuation_vs_tier_peers"] = log_end - _group_mean(log_end, tier)

    # 4. interception_share_of_duels
    interceptions = _get_numeric(df, "Interceptions per 90")
    duels = _get_numeric(df, "Duels per 90")
    out["interception_share_of_duels"] = _safe_divide(interceptions, duels)

    # 5. progressive_pass_share
    prog = _get_numeric(df, "Progressive passes per 90")
    passes = _get_numeric(df, "Passes per 90")
    out["progressive_pass_share"] = _safe_divide(prog, passes)

    # 6. pass_accuracy_vs_club_tier_peers
    club_tier = _get_group_key(df, "club_tier")
    acc = _get_numeric(df, "Accurate passes, %")
    if club_tier is None:
        out["pass_accuracy_vs_club_tier_peers"] = np.nan
    else:
        out["pass_accuracy_vs_club_tier_peers"] = acc - _group_mean(acc, club_tier)

    # 7. minutes_per_appearance
    minutes = _get_numeric(df, "minutes")
    matches = _get_numeric(df, "matches")
    out["minutes_per_appearance"] = _safe_divide(minutes, matches)

    # 8. injury_days_per_appearance
    inj = _get_numeric(df, "inj_days_out")
    out["injury_days_per_appearance"] = _safe_divide(inj, matches)

    # 9. aerial_wins_per_90
    aerial_duels = _get_numeric(df, "Aerial duels per 90")
    aerial_pct = _get_numeric(df, "Aerial duels won, %")
    out["aerial_wins_per_90"] = aerial_duels * (aerial_pct / 100.0)

    # 10. foul_rate_per_duel
    fouls = _get_numeric(df, "Fouls per 90")
    out["foul_rate_per_duel"] = _safe_divide(fouls, duels)

    return out


def derive_features(df):
    return _derive_features(df)