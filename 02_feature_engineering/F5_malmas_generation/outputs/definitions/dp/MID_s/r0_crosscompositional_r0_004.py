def _safe_divide(numerator, denominator):
    denom = denominator.where(denominator != 0)
    return numerator / denom


def _to_numeric_or_none(df, column):
    if column not in df.columns:
        return None
    return pd.to_numeric(df[column], errors="coerce")


def derive_features(df):
    index = df.index
    out = pd.DataFrame(index=index)

    def nan_series():
        return pd.Series(np.nan, index=index, dtype=float)

    # tier_step_change
    tier = _to_numeric_or_none(df, "tier")
    tier_d = _to_numeric_or_none(df, "tier_d")
    if tier is None or tier_d is None:
        out["tier_step_change"] = nan_series()
    else:
        out["tier_step_change"] = tier_d - tier

    # xG_per90_pct_within_tier
    xg = _to_numeric_or_none(df, "xG per 90")
    if xg is None or tier is None:
        out["xG_per90_pct_within_tier"] = nan_series()
    else:
        result = nan_series()
        valid = xg.notna() & tier.notna()
        if valid.any():
            ranks = xg[valid].groupby(tier[valid]).rank(pct=True)
            result.loc[ranks.index] = ranks.values
        out["xG_per90_pct_within_tier"] = result

    # club_tier_step_change
    club_tier = _to_numeric_or_none(df, "club_tier")
    club_tier_d = _to_numeric_or_none(df, "club_tier_d")
    if club_tier is None or club_tier_d is None:
        out["club_tier_step_change"] = nan_series()
    else:
        out["club_tier_step_change"] = club_tier_d - club_tier

    # expected_output_per_market_million
    mv = _to_numeric_or_none(df, "mv_pre_transfer_eur")
    xa = _to_numeric_or_none(df, "xA per 90")
    if mv is None or xg is None or xa is None:
        out["expected_output_per_market_million"] = nan_series()
    else:
        mv_million = mv.where(mv > 0) / 1e6
        out["expected_output_per_market_million"] = _safe_divide(xg + xa, mv_million)

    # progressive_pass_share
    prog = _to_numeric_or_none(df, "Progressive passes per 90")
    passes = _to_numeric_or_none(df, "Passes per 90")
    if prog is None or passes is None:
        out["progressive_pass_share"] = nan_series()
    else:
        out["progressive_pass_share"] = _safe_divide(prog, passes)

    # box_entry_directness_ratio
    to_box = _to_numeric_or_none(df, "Passes to penalty area per 90")
    to_third = _to_numeric_or_none(df, "Passes to final third per 90")
    if to_box is None or to_third is None:
        out["box_entry_directness_ratio"] = nan_series()
    else:
        out["box_entry_directness_ratio"] = _safe_divide(to_box, to_third)

    # defensive_actions_per_foul
    def_actions = _to_numeric_or_none(df, "Successful defensive actions per 90")
    fouls = _to_numeric_or_none(df, "Fouls per 90")
    if def_actions is None or fouls is None:
        out["defensive_actions_per_foul"] = nan_series()
    else:
        out["defensive_actions_per_foul"] = _safe_divide(def_actions, fouls)

    # xA_per_key_pass
    key_passes = _to_numeric_or_none(df, "Key passes per 90")
    if xa is None or key_passes is None:
        out["xA_per_key_pass"] = nan_series()
    else:
        out["xA_per_key_pass"] = _safe_divide(xa, key_passes)

    # minutes_per_match_with_injury_burden
    minutes = _to_numeric_or_none(df, "minutes")
    matches = _to_numeric_or_none(df, "matches")
    inj_days = _to_numeric_or_none(df, "inj_days_out")
    if minutes is None or matches is None or inj_days is None:
        out["minutes_per_match_with_injury_burden"] = nan_series()
    else:
        minutes_per_match = _safe_divide(minutes, matches)
        injury_share = _safe_divide(inj_days, inj_days + minutes / 90 + 1e-9)
        out["minutes_per_match_with_injury_burden"] = minutes_per_match * (1 - injury_share)

    # left_flank_cross_share
    left_cross = _to_numeric_or_none(df, "Crosses from left flank per 90")
    right_cross = _to_numeric_or_none(df, "Crosses from right flank per 90")
    if left_cross is None or right_cross is None:
        out["left_flank_cross_share"] = nan_series()
    else:
        out["left_flank_cross_share"] = _safe_divide(left_cross, left_cross + right_cross)

    return out