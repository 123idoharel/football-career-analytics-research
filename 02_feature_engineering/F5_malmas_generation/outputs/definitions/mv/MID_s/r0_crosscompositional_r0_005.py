def _get_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _safe_ratio(num, den):
    den_pos = den.where(den > 0)
    return num / den_pos


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def compute_derived_features(df):
    out = pd.DataFrame(index=df.index)

    goals = _get_numeric(df, "Goals per 90")
    xg = _get_numeric(df, "xG per 90")
    if goals is not None and xg is not None:
        out["finishing_over_expected"] = _safe_ratio(goals, xg.where(xg > 0))
    else:
        out["finishing_over_expected"] = _nan_series(df)

    prog = _get_numeric(df, "Progressive passes per 90")
    passes = _get_numeric(df, "Passes per 90")
    if prog is not None and passes is not None:
        out["progressive_pass_share"] = _safe_ratio(prog, passes)
    else:
        out["progressive_pass_share"] = _nan_series(df)

    if prog is not None and "tier" in df.columns:
        tier_vals = df["tier"]
        ranked = prog.groupby(tier_vals).rank(pct=True)
        out["tier_relative_progression_percentile"] = ranked.where(prog.notna())
    else:
        out["tier_relative_progression_percentile"] = _nan_series(df)

    mv_start = _get_numeric(df, "mv_season_start_eur")
    mv_end = _get_numeric(df, "mv_season_end_eur")
    if mv_start is not None and mv_end is not None:
        valid = (mv_start > 0) & (mv_end > 0)
        start_safe = mv_start.where(valid)
        end_safe = mv_end.where(valid)
        log_start = pd.Series(np.nan, index=df.index, dtype="float64")
        log_end = pd.Series(np.nan, index=df.index, dtype="float64")
        log_start[valid] = np.log(start_safe[valid].astype("float64"))
        log_end[valid] = np.log(end_safe[valid].astype("float64"))
        out["season_valuation_log_momentum"] = log_end - log_start
    else:
        out["season_valuation_log_momentum"] = _nan_series(df)

    off_duels = _get_numeric(df, "Offensive duels per 90")
    duels = _get_numeric(df, "Duels per 90")
    if off_duels is not None and duels is not None:
        out["attacking_duel_involvement_share"] = _safe_ratio(off_duels, duels)
    else:
        out["attacking_duel_involvement_share"] = _nan_series(df)

    xa = _get_numeric(df, "xA per 90")
    key_passes = _get_numeric(df, "Key passes per 90")
    if xa is not None and key_passes is not None:
        out["average_key_pass_quality"] = _safe_ratio(xa, key_passes)
    else:
        out["average_key_pass_quality"] = _nan_series(df)

    shots = _get_numeric(df, "Shots per 90")
    if xg is not None and shots is not None:
        out["average_shot_quality"] = _safe_ratio(xg, shots)
    else:
        out["average_shot_quality"] = _nan_series(df)

    inj_days = _get_numeric(df, "inj_days_out")
    matches = _get_numeric(df, "matches")
    if inj_days is not None and matches is not None:
        out["injury_days_per_appearance"] = _safe_ratio(inj_days, matches)
    else:
        out["injury_days_per_appearance"] = _nan_series(df)

    fouls_suf = _get_numeric(df, "Fouls suffered per 90")
    dribbles = _get_numeric(df, "Dribbles per 90")
    succ_pct = _get_numeric(df, "Successful dribbles, %")
    if fouls_suf is not None and dribbles is not None and succ_pct is not None:
        succ_rate = succ_pct / 100.0
        successful_dribbles = dribbles * succ_rate
        valid_rate = succ_rate > 0
        out["fouls_drawn_per_successful_dribble"] = _safe_ratio(
            fouls_suf.where(valid_rate),
            successful_dribbles.where(valid_rate),
        )
    else:
        out["fouls_drawn_per_successful_dribble"] = _nan_series(df)

    interceptions = _get_numeric(df, "Interceptions per 90")
    if interceptions is not None and prog is not None:
        out["ball_winning_to_progression_ratio"] = _safe_ratio(interceptions, prog)
    else:
        out["ball_winning_to_progression_ratio"] = _nan_series(df)

    return out


def derive_features(df):
    return compute_derived_features(df)