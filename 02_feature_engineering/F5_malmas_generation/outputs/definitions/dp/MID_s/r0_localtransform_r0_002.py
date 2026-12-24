def _get_col(df, name):
    if name not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[name], errors="coerce")


def _safe_ratio(numer, denom):
    denom = denom.where(denom > 0)
    return numer / denom


def _check_columns(df, required):
    missing = [c for c in required if c not in df.columns]
    return missing


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # xG_per_shot
    xg90 = _get_col(df, "xG per 90")
    shots90 = _get_col(df, "Shots per 90")
    out["xG_per_shot"] = _safe_ratio(xg90, shots90)

    # goal_overperformance_per_90
    goals90 = _get_col(df, "Goals per 90")
    out["goal_overperformance_per_90"] = goals90 - xg90

    # xA_pct_rank_within_tier
    xa90 = _get_col(df, "xA per 90")
    if "tier" in df.columns:
        tier = df["tier"]
        valid = xa90.notna() & tier.notna()
        ranks = pd.Series(np.nan, index=df.index, dtype="float64")
        if valid.any():
            ranks.loc[valid] = (
                xa90[valid]
                .groupby(tier[valid])
                .rank(pct=True)
            )
        out["xA_pct_rank_within_tier"] = ranks
    else:
        out["xA_pct_rank_within_tier"] = np.nan

    # minutes_per_appearance
    minutes = _get_col(df, "minutes")
    matches = _get_col(df, "matches")
    out["minutes_per_appearance"] = _safe_ratio(minutes, matches)

    # progressive_pass_share
    prog90 = _get_col(df, "Progressive passes per 90")
    passes90 = _get_col(df, "Passes per 90")
    out["progressive_pass_share"] = _safe_ratio(prog90, passes90)

    # completed_box_passes_per_90
    box90 = _get_col(df, "Passes to penalty area per 90")
    box_acc = _get_col(df, "Accurate passes to penalty area, %")
    out["completed_box_passes_per_90"] = box90 * (box_acc / 100.0)

    # season_availability_fraction
    inj = _get_col(df, "inj_days_out")
    out["season_availability_fraction"] = 1.0 - inj.clip(upper=365) / 365.0

    # league_tier_change
    tier_o = _get_col(df, "tier")
    tier_d = _get_col(df, "tier_d")
    out["league_tier_change"] = tier_d - tier_o

    # club_tier_change
    club_o = _get_col(df, "club_tier")
    club_d = _get_col(df, "club_tier_d")
    out["club_tier_change"] = club_d - club_o

    # log_valuation_momentum
    mv_pre = _get_col(df, "mv_pre_transfer_eur")
    mv_start = _get_col(df, "mv_season_start_eur")
    mv_pre = mv_pre.where(mv_pre > 0)
    mv_start = mv_start.where(mv_start > 0)
    out["log_valuation_momentum"] = np.log(mv_pre / mv_start)

    return out