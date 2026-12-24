def _has(df, cols):
    return all(c in df.columns for c in cols)


def _num(df, name):
    return pd.to_numeric(df[name], errors="coerce").astype("float64")


def _nan_col(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _safe_div(num, den):
    den = den.where(den != 0)
    out = num / den
    return out.replace([np.inf, -np.inf], np.nan)


def _within_group_z(s, grp_key):
    g = s.groupby(grp_key)
    mean = g.transform("mean")
    std = g.transform("std")
    std = std.where(std != 0)
    z = (s - mean) / std
    return z.replace([np.inf, -np.inf], np.nan)


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    has_tier = "tier" in df.columns
    tier = df["tier"] if has_tier else pd.Series("all", index=df.index)

    # box_arrival_pct_rank_within_tier
    if _has(df, ["Touches in box per 90"]) and has_tier:
        touches = _num(df, "Touches in box per 90")
        out["box_arrival_pct_rank_within_tier"] = touches.groupby(tier).rank(pct=True)
    else:
        out["box_arrival_pct_rank_within_tier"] = _nan_col(df)

    # shot_volume_z_within_tier
    if _has(df, ["Shots per 90"]) and has_tier:
        shots = _num(df, "Shots per 90")
        out["shot_volume_z_within_tier"] = _within_group_z(shots, tier)
    else:
        out["shot_volume_z_within_tier"] = _nan_col(df)

    # box_touch_to_shot_ratio
    if _has(df, ["Touches in box per 90", "Shots per 90"]):
        touches = _num(df, "Touches in box per 90")
        shots = _num(df, "Shots per 90")
        out["box_touch_to_shot_ratio"] = _safe_div(shots, touches.where(touches > 0))
    else:
        out["box_touch_to_shot_ratio"] = _nan_col(df)

    # finishing_overperformance_vs_xg
    if _has(df, ["Goals per 90", "xG per 90"]):
        out["finishing_overperformance_vs_xg"] = _num(df, "Goals per 90") - _num(df, "xG per 90")
    else:
        out["finishing_overperformance_vs_xg"] = _nan_col(df)

    # shots_on_target_per_90
    if _has(df, ["Shots per 90", "Shots on target, %"]):
        out["shots_on_target_per_90"] = (
            _num(df, "Shots per 90") * _num(df, "Shots on target, %") / 100.0
        )
    else:
        out["shots_on_target_per_90"] = _nan_col(df)

    # progressive_carry_share
    if _has(df, ["Progressive runs per 90", "Progressive passes per 90"]):
        runs = _num(df, "Progressive runs per 90")
        passes = _num(df, "Progressive passes per 90")
        out["progressive_carry_share"] = _safe_div(runs, runs + passes)
    else:
        out["progressive_carry_share"] = _nan_col(df)

    # attacking_duel_share
    if _has(df, ["Offensive duels per 90", "Defensive duels per 90"]):
        off = _num(df, "Offensive duels per 90")
        dfn = _num(df, "Defensive duels per 90")
        out["attacking_duel_share"] = _safe_div(off, off + dfn)
    else:
        out["attacking_duel_share"] = _nan_col(df)

    # market_premium_vs_output_gap
    if _has(df, ["mv_season_end_eur", "xG per 90"]) and has_tier:
        mv = _num(df, "mv_season_end_eur")
        xg = _num(df, "xG per 90")
        log_mv = np.log(mv.where(mv > 0))
        out["market_premium_vs_output_gap"] = (
            _within_group_z(log_mv, tier) - _within_group_z(xg, tier)
        )
    else:
        out["market_premium_vs_output_gap"] = _nan_col(df)

    # log_valuation_change_in_season
    if _has(df, ["mv_season_start_eur", "mv_season_end_eur"]):
        start = _num(df, "mv_season_start_eur")
        end = _num(df, "mv_season_end_eur")
        ratio = _safe_div(end.where(end > 0), start.where(start > 0))
        out["log_valuation_change_in_season"] = np.log(ratio)
    else:
        out["log_valuation_change_in_season"] = _nan_col(df)

    # height_plausible_cm
    if _has(df, ["height"]):
        h = _num(df, "height")
        out["height_plausible_cm"] = h.where((h >= 150) & (h <= 215))
    else:
        out["height_plausible_cm"] = _nan_col(df)

    return out