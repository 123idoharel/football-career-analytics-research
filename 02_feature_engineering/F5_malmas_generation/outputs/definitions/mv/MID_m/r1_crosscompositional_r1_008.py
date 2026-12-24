def _get_numeric(df, col, index):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce").reindex(index)


def _missing_result(index, name):
    return pd.Series(np.nan, index=index, name=name, dtype="float64")


def derive_features(df):
    index = df.index
    out = pd.DataFrame(index=index)

    xg = _get_numeric(df, "xG per 90_s1", index)
    xa = _get_numeric(df, "xA per 90_s1", index)
    tier = _get_numeric(df, "tier_s1", index)
    mv = _get_numeric(df, "mv_season_end_eur_s1", index)
    acc_pen_pct = _get_numeric(df, "Accurate passes to penalty area, %_s1", index)
    pen_passes = _get_numeric(df, "Passes to penalty area per 90_s1", index)
    interceptions = _get_numeric(df, "Interceptions per 90_s1", index)
    def_duels_pct = _get_numeric(df, "Defensive duels won, %_s1", index)
    def_duels = _get_numeric(df, "Defensive duels per 90_s1", index)
    prog_runs = _get_numeric(df, "Progressive runs per 90_s1", index)
    dribbles = _get_numeric(df, "Dribbles per 90_s1", index)
    prog_passes = _get_numeric(df, "Progressive passes per 90_s1", index)
    age = _get_numeric(df, "age_s1", index)
    minutes = _get_numeric(df, "minutes_s1", index)
    matches = _get_numeric(df, "matches_s1", index)

    # 1. strength_adjusted_expected_goal_contribution_s1
    name = "strength_adjusted_expected_goal_contribution_s1"
    if xg is None or xa is None or tier is None:
        out[name] = _missing_result(index, name)
    else:
        valid_tier = tier.where(tier.between(1, 8))
        out[name] = (xg + xa) * (9 - valid_tier)

    # 2. output_per_million_valuation_s1
    name = "output_per_million_valuation_s1"
    if xg is None or xa is None or mv is None:
        out[name] = _missing_result(index, name)
    else:
        mv_m = (mv / 1_000_000).where(mv > 0)
        out[name] = (xg + xa) / mv_m

    # 3. accurate_penalty_area_passes_per_90_s1
    name = "accurate_penalty_area_passes_per_90_s1"
    if acc_pen_pct is None or pen_passes is None:
        out[name] = _missing_result(index, name)
    else:
        out[name] = (acc_pen_pct / 100) * pen_passes

    # 4. strength_adjusted_interceptions_s1
    name = "strength_adjusted_interceptions_s1"
    if interceptions is None or tier is None:
        out[name] = _missing_result(index, name)
    else:
        out[name] = interceptions * (9 - tier)

    # 5. won_defensive_duels_per_90_s1
    name = "won_defensive_duels_per_90_s1"
    if def_duels_pct is None or def_duels is None:
        out[name] = _missing_result(index, name)
    else:
        out[name] = (def_duels_pct / 100) * def_duels

    # 6. progressive_carries_per_dribble_s1
    name = "progressive_carries_per_dribble_s1"
    if prog_runs is None or dribbles is None:
        out[name] = _missing_result(index, name)
    else:
        safe_dribbles = dribbles.where(dribbles > 0)
        out[name] = prog_runs / safe_dribbles

    # 7. progressive_passing_development_window_s1
    name = "progressive_passing_development_window_s1"
    if prog_passes is None or age is None:
        out[name] = _missing_result(index, name)
    else:
        out[name] = prog_passes * (30 - age).clip(lower=0)

    # 8. minutes_per_match_s1
    name = "minutes_per_match_s1"
    if minutes is None or matches is None:
        out[name] = _missing_result(index, name)
    else:
        safe_matches = matches.where(matches > 0)
        out[name] = minutes / safe_matches

    return out