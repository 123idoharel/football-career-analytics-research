def _get_numeric(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _get_tier(df):
    if "tier" in df.columns:
        return df["tier"]
    return pd.Series(np.nan, index=df.index, dtype=object)


def _safe_divide(num, den):
    out = pd.Series(np.nan, index=num.index, dtype=float)
    mask = num.notna() & den.notna() & (den != 0)
    out[mask] = num[mask] / den[mask]
    return out


def _safe_log(s):
    out = pd.Series(np.nan, index=s.index, dtype=float)
    mask = s.notna() & (s > 0)
    out[mask] = np.log(s[mask])
    return out


def _within_tier_zscore(values, tier):
    grouped = values.groupby(tier)
    mean = grouped.transform("mean")
    std = grouped.transform("std")
    out = pd.Series(np.nan, index=values.index, dtype=float)
    mask = values.notna() & mean.notna() & std.notna() & (std != 0)
    out[mask] = (values[mask] - mean[mask]) / std[mask]
    return out


def derive_features(df):
    result = pd.DataFrame(index=df.index)

    end_eur = _get_numeric(df, "mv_season_end_eur")
    start_eur = _get_numeric(df, "mv_season_start_eur")
    tier = _get_tier(df)

    # mv_season_log_momentum
    end_pos = end_eur.where(end_eur > 0)
    start_pos = start_eur.where(start_eur > 0)
    ratio = _safe_divide(end_pos, start_pos)
    result["mv_season_log_momentum"] = _safe_log(ratio)

    # mv_end_log_tier_zscore
    log_end = _safe_log(end_eur)
    result["mv_end_log_tier_zscore"] = _within_tier_zscore(log_end, tier)

    # xG_per_shot
    xg = _get_numeric(df, "xG per 90")
    shots = _get_numeric(df, "Shots per 90")
    result["xG_per_shot"] = _safe_divide(xg, shots)

    # goals_minus_xg_per_90
    goals = _get_numeric(df, "Goals per 90")
    result["goals_minus_xg_per_90"] = goals - xg

    # successful_dribbles_per_90
    dribbles = _get_numeric(df, "Dribbles per 90")
    dribble_pct = _get_numeric(df, "Successful dribbles, %")
    result["successful_dribbles_per_90"] = dribbles * dribble_pct / 100.0

    # aerial_wins_per_90
    aerial = _get_numeric(df, "Aerial duels per 90")
    aerial_pct = _get_numeric(df, "Aerial duels won, %")
    result["aerial_wins_per_90"] = aerial * aerial_pct / 100.0

    # xA_per_90_tier_zscore
    xa = _get_numeric(df, "xA per 90")
    result["xA_per_90_tier_zscore"] = _within_tier_zscore(xa, tier)

    # minutes_per_match
    minutes = _get_numeric(df, "minutes")
    matches = _get_numeric(df, "matches")
    result["minutes_per_match"] = _safe_divide(minutes, matches)

    # injury_concentration
    inj_max = _get_numeric(df, "inj_max_days")
    inj_total = _get_numeric(df, "inj_days_out")
    result["injury_concentration"] = _safe_divide(inj_max, inj_total)

    # accurate_penalty_area_passes_per_90
    pen_passes = _get_numeric(df, "Passes to penalty area per 90")
    pen_acc_pct = _get_numeric(df, "Accurate passes to penalty area, %")
    result["accurate_penalty_area_passes_per_90"] = pen_passes * pen_acc_pct / 100.0

    return result