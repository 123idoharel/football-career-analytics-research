def _numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _has_cols(df, cols):
    return all(c in df.columns for c in cols)


def _within_tier_z(s, tier):
    grouped = s.groupby(tier)
    mean = grouped.transform("mean")
    std = grouped.transform("std")
    z = (s - mean) / std
    z = z.where(std != 0)
    return z.replace([np.inf, -np.inf], np.nan)


def _safe_divide(num, den):
    out = num / den
    return out.replace([np.inf, -np.inf], np.nan)


def _feature_box_arrival_pct_rank_within_tier(df):
    if not _has_cols(df, ["Touches in box per 90", "tier"]):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    s = _numeric(df, "Touches in box per 90")
    tier = df["tier"]
    return s.groupby(tier).rank(pct=True)


def _feature_shot_volume_z_within_tier(df):
    if not _has_cols(df, ["Shots per 90", "tier"]):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    s = _numeric(df, "Shots per 90")
    return _within_tier_z(s, df["tier"])


def _feature_box_touch_to_shot_ratio(df):
    if not _has_cols(df, ["Touches in box per 90", "Shots per 90"]):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    touches = _numeric(df, "Touches in box per 90")
    shots = _numeric(df, "Shots per 90")
    touches = touches.where(touches > 0)
    return _safe_divide(shots, touches)


def _feature_finishing_overperformance_vs_xg(df):
    if not _has_cols(df, ["Goals per 90", "xG per 90"]):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    goals = _numeric(df, "Goals per 90")
    xg = _numeric(df, "xG per 90")
    return goals - xg


def _feature_shots_on_target_per_90(df):
    if not _has_cols(df, ["Shots per 90", "Shots on target, %"]):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    shots = _numeric(df, "Shots per 90")
    sot_pct = _numeric(df, "Shots on target, %")
    return shots * sot_pct / 100.0


def _feature_progressive_carry_share(df):
    if not _has_cols(df, ["Progressive runs per 90", "Progressive passes per 90"]):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    runs = _numeric(df, "Progressive runs per 90")
    passes = _numeric(df, "Progressive passes per 90")
    total = runs + passes
    total = total.where(total != 0)
    return _safe_divide(runs, total)


def _feature_attacking_duel_share(df):
    if not _has_cols(df, ["Offensive duels per 90", "Defensive duels per 90"]):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    off = _numeric(df, "Offensive duels per 90")
    deff = _numeric(df, "Defensive duels per 90")
    total = off + deff
    total = total.where(total != 0)
    return _safe_divide(off, total)


def _feature_market_premium_vs_output_gap(df):
    if not _has_cols(df, ["mv_season_end_eur", "xG per 90", "tier"]):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    mv = _numeric(df, "mv_season_end_eur")
    mv = mv.where(mv > 0)
    log_mv = np.log(mv)
    xg = _numeric(df, "xG per 90")
    tier = df["tier"]
    z_mv = _within_tier_z(log_mv, tier)
    z_xg = _within_tier_z(xg, tier)
    return z_mv - z_xg


def _feature_log_valuation_change_in_season(df):
    if not _has_cols(df, ["mv_season_start_eur", "mv_season_end_eur"]):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    start = _numeric(df, "mv_season_start_eur")
    end = _numeric(df, "mv_season_end_eur")
    start = start.where(start > 0)
    end = end.where(end > 0)
    return np.log(_safe_divide(end, start))


def _feature_height_plausible_cm(df):
    # The spec lists base column "inj_days_out", but the logic describes height.
    # The height field is used here.
    if not _has_cols(df, ["height"]):
        return pd.Series(np.nan, index=df.index, dtype="float64")
    h = _numeric(df, "height")
    return h.where((h >= 150) & (h <= 215))


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["box_arrival_pct_rank_within_tier"] = _feature_box_arrival_pct_rank_within_tier(df)
    out["shot_volume_z_within_tier"] = _feature_shot_volume_z_within_tier(df)
    out["box_touch_to_shot_ratio"] = _feature_box_touch_to_shot_ratio(df)
    out["finishing_overperformance_vs_xg"] = _feature_finishing_overperformance_vs_xg(df)
    out["shots_on_target_per_90"] = _feature_shots_on_target_per_90(df)
    out["progressive_carry_share"] = _feature_progressive_carry_share(df)
    out["attacking_duel_share"] = _feature_attacking_duel_share(df)
    out["market_premium_vs_output_gap"] = _feature_market_premium_vs_output_gap(df)
    out["log_valuation_change_in_season"] = _feature_log_valuation_change_in_season(df)
    out["height_plausible_cm"] = _feature_height_plausible_cm(df)
    return out