def _get_numeric(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _safe_ratio(numer, denom):
    valid = denom.notna() & (denom > 0) & numer.notna()
    result = pd.Series(np.nan, index=numer.index, dtype="float64")
    result.loc[valid] = numer.loc[valid] / denom.loc[valid]
    return result


def _interception_share(df):
    interceptions = _get_numeric(df, "Interceptions per 90")
    defensive_actions = _get_numeric(df, "Successful defensive actions per 90")
    return _safe_ratio(interceptions, defensive_actions)


def _competitive_level_index(df):
    tier = _get_numeric(df, "tier")
    club_tier = _get_numeric(df, "club_tier")
    return (tier - 1) * 4 + club_tier


def _defensive_duel_rank_within_tier(df):
    duel_pct = _get_numeric(df, "Defensive duels won, %")
    tier = _get_numeric(df, "tier")
    result = pd.Series(np.nan, index=df.index, dtype="float64")
    valid = tier.notna()
    if valid.any():
        ranked = duel_pct[valid].groupby(tier[valid]).rank(pct=True, na_option="keep")
        result.loc[valid] = ranked
    return result


def _progressive_carry_share(df):
    runs = _get_numeric(df, "Progressive runs per 90")
    passes = _get_numeric(df, "Progressive passes per 90")
    total = runs + passes
    return _safe_ratio(runs, total)


def _offensive_duels_won_volume(df):
    duels = _get_numeric(df, "Offensive duels per 90")
    won_pct = _get_numeric(df, "Offensive duels won, %")
    return duels * won_pct / 100.0


def _shot_block_share(df):
    blocks = _get_numeric(df, "Shots blocked per 90")
    defensive_actions = _get_numeric(df, "Successful defensive actions per 90")
    return _safe_ratio(blocks, defensive_actions)


def _cards_per_foul(df):
    yellows = _get_numeric(df, "Yellow cards per 90")
    fouls = _get_numeric(df, "Fouls per 90")
    return _safe_ratio(yellows, fouls)


def _injury_concentration_share(df):
    max_days = _get_numeric(df, "inj_max_days")
    days_out = _get_numeric(df, "inj_days_out")
    return _safe_ratio(max_days, days_out)


def _sliding_tackle_share(df):
    sliding = _get_numeric(df, "Sliding tackles per 90")
    duels = _get_numeric(df, "Defensive duels per 90")
    return _safe_ratio(sliding, duels)


def derive_features(df):
    features = {
        "interception_share_of_defensive_actions": _interception_share(df),
        "competitive_level_index": _competitive_level_index(df),
        "defensive_duel_success_pct_rank_within_tier": _defensive_duel_rank_within_tier(df),
        "progressive_carry_share": _progressive_carry_share(df),
        "offensive_duels_won_per_90_volume": _offensive_duels_won_volume(df),
        "shot_block_share_of_defensive_actions": _shot_block_share(df),
        "cards_per_foul_discipline_ratio": _cards_per_foul(df),
        "injury_concentration_share": _injury_concentration_share(df),
        "sliding_tackle_share_of_defensive_duels": _sliding_tackle_share(df),
    }
    return pd.DataFrame(features, index=df.index)