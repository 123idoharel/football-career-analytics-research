_FEATURE_SPECS = {
    "attack_vs_defence_action_balance": ["Successful attacking actions per 90", "Successful defensive actions per 90"],
    "key_passes_pctrank_within_tier": ["Key passes per 90", "tier"],
    "defensive_duels_won_pctrank_within_tier": ["Defensive duels won, %", "tier"],
    "interceptions_pctrank_within_tier": ["Interceptions per 90", "tier"],
    "shots_on_target_per90": ["Shots per 90", "Shots on target, %"],
    "accurate_crosses_per90": ["Crosses per 90", "Accurate crosses, %"],
    "fouls_suffered_share_of_contact": ["Fouls suffered per 90", "Fouls per 90"],
    "shots_pctrank_within_tier": ["Shots per 90", "tier"],
}


def _to_numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _safe_share(num, other):
    total = num + other
    denom = total.where(total > 0)
    return num / denom


def _pctrank_within_tier(df, col):
    values = _to_numeric(df, col)
    tier = df["tier"]
    out = pd.Series(np.nan, index=df.index, dtype=float)
    valid = tier.notna()
    if valid.any():
        ranked = values[valid].groupby(tier[valid]).rank(pct=True, na_option="keep")
        out.loc[valid] = ranked.astype(float)
    return out


def _missing_result(index):
    return pd.Series(np.nan, index=index, dtype=float)


def derive_features(df):
    result = {}
    cols = set(df.columns)

    def has(required):
        return all(c in cols for c in required)

    name = "attack_vs_defence_action_balance"
    if has(_FEATURE_SPECS[name]):
        a = _to_numeric(df, "Successful attacking actions per 90")
        d = _to_numeric(df, "Successful defensive actions per 90")
        result[name] = _safe_share(a, d)
    else:
        result[name] = _missing_result(df.index)

    name = "key_passes_pctrank_within_tier"
    result[name] = _pctrank_within_tier(df, "Key passes per 90") if has(_FEATURE_SPECS[name]) else _missing_result(df.index)

    name = "defensive_duels_won_pctrank_within_tier"
    result[name] = _pctrank_within_tier(df, "Defensive duels won, %") if has(_FEATURE_SPECS[name]) else _missing_result(df.index)

    name = "interceptions_pctrank_within_tier"
    result[name] = _pctrank_within_tier(df, "Interceptions per 90") if has(_FEATURE_SPECS[name]) else _missing_result(df.index)

    name = "shots_on_target_per90"
    if has(_FEATURE_SPECS[name]):
        result[name] = _to_numeric(df, "Shots per 90") * _to_numeric(df, "Shots on target, %") / 100.0
    else:
        result[name] = _missing_result(df.index)

    name = "accurate_crosses_per90"
    if has(_FEATURE_SPECS[name]):
        result[name] = _to_numeric(df, "Crosses per 90") * _to_numeric(df, "Accurate crosses, %") / 100.0
    else:
        result[name] = _missing_result(df.index)

    name = "fouls_suffered_share_of_contact"
    if has(_FEATURE_SPECS[name]):
        suffered = _to_numeric(df, "Fouls suffered per 90")
        committed = _to_numeric(df, "Fouls per 90")
        result[name] = _safe_share(suffered, committed)
    else:
        result[name] = _missing_result(df.index)

    name = "shots_pctrank_within_tier"
    result[name] = _pctrank_within_tier(df, "Shots per 90") if has(_FEATURE_SPECS[name]) else _missing_result(df.index)

    return pd.DataFrame(result, index=df.index)