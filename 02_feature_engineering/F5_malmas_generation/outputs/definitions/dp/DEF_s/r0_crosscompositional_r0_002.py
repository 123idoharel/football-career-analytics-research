def _get_numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _missing_columns(df, cols):
    return [c for c in cols if c not in df.columns]


def _nan_series(df, name):
    return pd.Series(np.nan, index=df.index, name=name, dtype="float64")


def _safe_divide(num, den):
    den = den.where(den > 0)
    return num / den


def _safe_product_pct(value, pct):
    return value * pct / 100.0


def _safe_log_ratio(numer, denom):
    numer = numer.where(numer > 0)
    denom = denom.where(denom > 0)
    return np.log(numer) - np.log(denom)


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # league_tier_step
    req = ["tier", "tier_d"]
    if _missing_columns(df, req):
        out["league_tier_step"] = _nan_series(df, "league_tier_step")
    else:
        tier = _get_numeric(df, "tier")
        tier_d = _get_numeric(df, "tier_d")
        out["league_tier_step"] = tier_d - tier

    # club_tier_step_within_league
    req = ["tier", "tier_d", "club_tier", "club_tier_d"]
    if _missing_columns(df, req):
        out["club_tier_step_within_league"] = _nan_series(df, "club_tier_step_within_league")
    else:
        tier = _get_numeric(df, "tier")
        tier_d = _get_numeric(df, "tier_d")
        club_tier = _get_numeric(df, "club_tier")
        club_tier_d = _get_numeric(df, "club_tier_d")
        same_tier = tier.notna() & tier_d.notna() & (tier == tier_d)
        step = club_tier_d - club_tier
        out["club_tier_step_within_league"] = step.where(same_tier)

    # defensive_duels_won_per_90
    req = ["Defensive duels per 90", "Defensive duels won, %"]
    if _missing_columns(df, req):
        out["defensive_duels_won_per_90"] = _nan_series(df, "defensive_duels_won_per_90")
    else:
        a = _get_numeric(df, "Defensive duels per 90")
        b = _get_numeric(df, "Defensive duels won, %")
        out["defensive_duels_won_per_90"] = _safe_product_pct(a, b)

    # aerial_duels_won_per_90
    req = ["Aerial duels per 90", "Aerial duels won, %"]
    if _missing_columns(df, req):
        out["aerial_duels_won_per_90"] = _nan_series(df, "aerial_duels_won_per_90")
    else:
        a = _get_numeric(df, "Aerial duels per 90")
        b = _get_numeric(df, "Aerial duels won, %")
        out["aerial_duels_won_per_90"] = _safe_product_pct(a, b)

    # successful_progressive_passes_per_90
    req = ["Progressive passes per 90", "Accurate progressive passes, %"]
    if _missing_columns(df, req):
        out["successful_progressive_passes_per_90"] = _nan_series(df, "successful_progressive_passes_per_90")
    else:
        a = _get_numeric(df, "Progressive passes per 90")
        b = _get_numeric(df, "Accurate progressive passes, %")
        out["successful_progressive_passes_per_90"] = _safe_product_pct(a, b)

    # long_pass_share
    req = ["Long passes per 90", "Passes per 90"]
    if _missing_columns(df, req):
        out["long_pass_share"] = _nan_series(df, "long_pass_share")
    else:
        a = _get_numeric(df, "Long passes per 90")
        b = _get_numeric(df, "Passes per 90")
        out["long_pass_share"] = _safe_divide(a, b)

    # fouls_per_defensive_duel
    req = ["Fouls per 90", "Defensive duels per 90"]
    if _missing_columns(df, req):
        out["fouls_per_defensive_duel"] = _nan_series(df, "fouls_per_defensive_duel")
    else:
        a = _get_numeric(df, "Fouls per 90")
        b = _get_numeric(df, "Defensive duels per 90")
        out["fouls_per_defensive_duel"] = _safe_divide(a, b)

    # minutes_per_appearance_injury_burden
    req = ["inj_days_out", "matches"]
    if _missing_columns(df, req):
        out["minutes_per_appearance_injury_burden"] = _nan_series(df, "minutes_per_appearance_injury_burden")
    else:
        a = _get_numeric(df, "inj_days_out")
        b = _get_numeric(df, "matches")
        out["minutes_per_appearance_injury_burden"] = _safe_divide(a, b)

    # market_value_momentum
    req = ["mv_season_start_eur", "mv_pre_transfer_eur"]
    if _missing_columns(df, req):
        out["market_value_momentum"] = _nan_series(df, "market_value_momentum")
    else:
        start = _get_numeric(df, "mv_season_start_eur")
        pre = _get_numeric(df, "mv_pre_transfer_eur")
        out["market_value_momentum"] = _safe_log_ratio(pre, start)

    # anticipation_share_of_defensive_actions
    req = ["Interceptions per 90", "Shots blocked per 90", "Successful defensive actions per 90"]
    if _missing_columns(df, req):
        out["anticipation_share_of_defensive_actions"] = _nan_series(df, "anticipation_share_of_defensive_actions")
    else:
        inter = _get_numeric(df, "Interceptions per 90")
        blocks = _get_numeric(df, "Shots blocked per 90")
        succ = _get_numeric(df, "Successful defensive actions per 90")
        out["anticipation_share_of_defensive_actions"] = _safe_divide(inter + blocks, succ)

    return out