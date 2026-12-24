def _numeric_column(df, name):
    if name not in df.columns:
        return None
    return pd.to_numeric(df[name], errors="coerce")


def _safe_ratio(numerator, denominator):
    denom_pos = denominator.where(denominator > 0)
    return numerator / denom_pos


def _missing_required(df, required):
    return [c for c in required if c not in df.columns]


def engineer_features(df):
    out = pd.DataFrame(index=df.index)

    # progressive_passes_pct_within_tier
    req = ["Progressive passes per 90", "tier"]
    if _missing_required(df, req):
        out["progressive_passes_pct_within_tier"] = np.nan
    else:
        prog = _numeric_column(df, "Progressive passes per 90")
        tier = df["tier"]
        valid = prog.notna() & tier.notna()
        ranked = pd.Series(np.nan, index=df.index, dtype="float64")
        if valid.any():
            ranked.loc[valid] = (
                prog[valid].groupby(tier[valid]).rank(pct=True)
            )
        out["progressive_passes_pct_within_tier"] = ranked

    # penalty_area_pass_share
    req = ["Passes to penalty area per 90", "Passes per 90"]
    if _missing_required(df, req):
        out["penalty_area_pass_share"] = np.nan
    else:
        num = _numeric_column(df, "Passes to penalty area per 90")
        den = _numeric_column(df, "Passes per 90")
        out["penalty_area_pass_share"] = _safe_ratio(num, den).astype("float64")

    # long_ball_share
    req = ["Long passes per 90", "Passes per 90"]
    if _missing_required(df, req):
        out["long_ball_share"] = np.nan
    else:
        num = _numeric_column(df, "Long passes per 90")
        den = _numeric_column(df, "Passes per 90")
        out["long_ball_share"] = _safe_ratio(num, den).astype("float64")

    # duels_won_per_90
    req = ["Duels per 90", "Duels won, %"]
    if _missing_required(df, req):
        out["duels_won_per_90"] = np.nan
    else:
        duels = _numeric_column(df, "Duels per 90")
        won_pct = _numeric_column(df, "Duels won, %")
        out["duels_won_per_90"] = (duels * (won_pct / 100.0)).astype("float64")

    # successful_dribbles_per_90
    req = ["Dribbles per 90", "Successful dribbles, %"]
    if _missing_required(df, req):
        out["successful_dribbles_per_90"] = np.nan
    else:
        drib = _numeric_column(df, "Dribbles per 90")
        succ_pct = _numeric_column(df, "Successful dribbles, %")
        out["successful_dribbles_per_90"] = (drib * (succ_pct / 100.0)).astype("float64")

    # xg_per_shot
    req = ["xG per 90", "Shots per 90"]
    if _missing_required(df, req):
        out["xg_per_shot"] = np.nan
    else:
        xg = _numeric_column(df, "xG per 90")
        shots = _numeric_column(df, "Shots per 90")
        out["xg_per_shot"] = _safe_ratio(xg, shots).astype("float64")

    # market_value_momentum
    req = ["mv_season_start_eur", "mv_pre_transfer_eur"]
    if _missing_required(df, req):
        out["market_value_momentum"] = np.nan
    else:
        start = _numeric_column(df, "mv_season_start_eur")
        pre = _numeric_column(df, "mv_pre_transfer_eur")
        start_pos = start.where(start > 0)
        pre_pos = pre.where(pre > 0)
        out["market_value_momentum"] = (pre_pos / start_pos - 1.0).astype("float64")

    # injury_concentration_ratio
    req = ["inj_max_days", "inj_days_out"]
    if _missing_required(df, req):
        out["injury_concentration_ratio"] = np.nan
    else:
        max_days = _numeric_column(df, "inj_max_days")
        days_out = _numeric_column(df, "inj_days_out")
        out["injury_concentration_ratio"] = _safe_ratio(max_days, days_out).astype("float64")

    # key_pass_quality_gap
    req = ["Key passes per 90", "xA per 90"]
    if _missing_required(df, req):
        out["key_pass_quality_gap"] = np.nan
    else:
        kp = _numeric_column(df, "Key passes per 90")
        xa = _numeric_column(df, "xA per 90")
        both = kp.notna() & xa.notna()
        kp_sum = kp[both].sum()
        xa_sum = xa[both].sum()
        if both.any() and kp_sum > 0:
            baseline = xa_sum / kp_sum
            out["key_pass_quality_gap"] = (xa - kp * baseline).astype("float64")
        else:
            out["key_pass_quality_gap"] = np.nan

    return out