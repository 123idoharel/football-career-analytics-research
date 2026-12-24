def _col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _tier(df):
    if "tier" in df.columns:
        return df["tier"]
    return pd.Series("all", index=df.index)


def _div(num, den):
    den = den.where(den != 0)
    out = num / den
    return out.replace([np.inf, -np.inf], np.nan)


def _within_tier_z(s, tier):
    grp = s.groupby(tier)
    mean = grp.transform("mean")
    std = grp.transform("std")
    std = std.where(std != 0)
    z = (s - mean) / std
    return z.replace([np.inf, -np.inf], np.nan)


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    tier = _tier(df)

    touches_box = _col(df, "Touches in box per 90")
    shots = _col(df, "Shots per 90")
    goals = _col(df, "Goals per 90")
    xg = _col(df, "xG per 90")
    sot_pct = _col(df, "Shots on target, %")
    prog_runs = _col(df, "Progressive runs per 90")
    prog_passes = _col(df, "Progressive passes per 90")
    off_duels = _col(df, "Offensive duels per 90")
    def_duels = _col(df, "Defensive duels per 90")
    mv_end = _col(df, "mv_season_end_eur")
    mv_start = _col(df, "mv_season_start_eur")
    height = _col(df, "height")

    out["box_arrival_pct_rank_within_tier"] = touches_box.groupby(tier).rank(pct=True)

    out["shot_volume_z_within_tier"] = _within_tier_z(shots, tier)

    touches_pos = touches_box.where(touches_box > 0)
    out["box_touch_to_shot_ratio"] = _div(shots, touches_pos)

    out["finishing_overperformance_vs_xg"] = goals - xg

    out["shots_on_target_per_90"] = shots * sot_pct / 100.0

    runs_total = prog_runs + prog_passes
    out["progressive_carry_share"] = _div(prog_runs, runs_total)

    duel_total = off_duels + def_duels
    out["attacking_duel_share"] = _div(off_duels, duel_total)

    mv_end_pos = mv_end.where(mv_end > 0)
    log_mv = np.log(mv_end_pos)
    z_mv = _within_tier_z(log_mv, tier)
    z_xg = _within_tier_z(xg, tier)
    out["market_premium_vs_output_gap"] = z_mv - z_xg

    mv_start_pos = mv_start.where(mv_start > 0)
    out["log_valuation_change_in_season"] = np.log(_div(mv_end_pos, mv_start_pos))

    out["height_plausible_cm"] = height.where((height >= 150) & (height <= 215))

    return out