def _get_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _product_pct(a, b):
    return a * b / 100.0


def _group_mean_min_count(values, keys, min_count=1):
    grouped = values.groupby(keys)
    group_mean = grouped.transform("mean")
    group_count = grouped.transform("count")
    return group_mean.where(group_count >= min_count)


def _valuation_vs_tier_clubtier_peers(df):
    required = ["mv_season_end_eur", "tier", "club_tier"]
    if any(c not in df.columns for c in required):
        return _nan_series(df)

    mv = _get_numeric(df, "mv_season_end_eur")
    tier = df["tier"]
    club_tier = df["club_tier"]

    valid = mv.where(mv > 0)
    log_mv = np.log(valid)
    log_mv = log_mv.where(tier.notna() & club_tier.notna())

    peer_mean = _group_mean_min_count(
        log_mv, [tier, club_tier], min_count=2
    )
    result = log_mv - peer_mean
    return result.astype("float64")


def _ball_winning_success_index(df):
    required = ["Interceptions per 90", "Defensive duels won, %"]
    if any(c not in df.columns for c in required):
        return _nan_series(df)
    a = _get_numeric(df, "Interceptions per 90")
    b = _get_numeric(df, "Defensive duels won, %")
    return _product_pct(a, b).astype("float64")


def _successful_progressive_passes_per_90(df):
    required = ["Progressive passes per 90", "Accurate progressive passes, %"]
    if any(c not in df.columns for c in required):
        return _nan_series(df)
    a = _get_numeric(df, "Progressive passes per 90")
    b = _get_numeric(df, "Accurate progressive passes, %")
    return _product_pct(a, b).astype("float64")


def _injury_days_per_match(df):
    required = ["inj_days_out", "matches"]
    if any(c not in df.columns for c in required):
        return _nan_series(df)
    inj = _get_numeric(df, "inj_days_out")
    matches = _get_numeric(df, "matches")
    valid_matches = matches.where(matches > 0)
    return (inj / valid_matches).astype("float64")


def _progressive_carry_success_per_90(df):
    required = ["Progressive runs per 90", "Successful dribbles, %"]
    if any(c not in df.columns for c in required):
        return _nan_series(df)
    a = _get_numeric(df, "Progressive runs per 90")
    b = _get_numeric(df, "Successful dribbles, %")
    return _product_pct(a, b).astype("float64")


def _box_threat_with_attacking_duel_success(df):
    required = ["Touches in box per 90", "Offensive duels won, %"]
    if any(c not in df.columns for c in required):
        return _nan_series(df)
    a = _get_numeric(df, "Touches in box per 90")
    b = _get_numeric(df, "Offensive duels won, %")
    return _product_pct(a, b).astype("float64")


def _aerial_wins_per_90_tier_relative(df):
    required = ["Aerial duels per 90", "Aerial duels won, %", "tier"]
    if any(c not in df.columns for c in required):
        return _nan_series(df)

    a = _get_numeric(df, "Aerial duels per 90")
    b = _get_numeric(df, "Aerial duels won, %")
    tier = df["tier"]

    aerial_wins = _product_pct(a, b)
    aerial_wins = aerial_wins.where(tier.notna())

    tier_mean = _group_mean_min_count(aerial_wins, [tier], min_count=1)
    result = aerial_wins - tier_mean
    return result.astype("float64")


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["valuation_vs_tier_clubtier_peers"] = _valuation_vs_tier_clubtier_peers(df)
    out["ball_winning_success_index"] = _ball_winning_success_index(df)
    out["successful_progressive_passes_per_90"] = _successful_progressive_passes_per_90(df)
    out["injury_days_per_match"] = _injury_days_per_match(df)
    out["progressive_carry_success_per_90"] = _progressive_carry_success_per_90(df)
    out["box_threat_with_attacking_duel_success"] = _box_threat_with_attacking_duel_success(df)
    out["aerial_wins_per_90_tier_relative"] = _aerial_wins_per_90_tier_relative(df)
    return out