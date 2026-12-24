def _numeric_col(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _safe_divide(numerator, denominator):
    denom = denominator.where(denominator > 0)
    result = numerator / denom
    return result.where(denom.notna())


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    passes_per_90 = _numeric_col(df, "Passes per 90")
    accurate_passes_pct = _numeric_col(df, "Accurate passes, %")
    accurate_prog_passes_pct = _numeric_col(df, "Accurate progressive passes, %")
    prog_runs_per_90 = _numeric_col(df, "Progressive runs per 90")
    prog_passes_per_90 = _numeric_col(df, "Progressive passes per 90")
    aerial_duels_per_90 = _numeric_col(df, "Aerial duels per 90")
    aerial_won_pct = _numeric_col(df, "Aerial duels won, %")
    succ_att_per_90 = _numeric_col(df, "Successful attacking actions per 90")
    succ_def_per_90 = _numeric_col(df, "Successful defensive actions per 90")
    fouls_suffered_per_90 = _numeric_col(df, "Fouls suffered per 90")
    fouls_per_90 = _numeric_col(df, "Fouls per 90")

    # 1. inaccurate_passes_per_90
    out["inaccurate_passes_per_90"] = passes_per_90 * (100 - accurate_passes_pct) / 100

    # 2. progressive_risk_appetite_gap
    out["progressive_risk_appetite_gap"] = accurate_prog_passes_pct - accurate_passes_pct

    # 3. carry_to_pass_progression_ratio
    out["carry_to_pass_progression_ratio"] = _safe_divide(prog_runs_per_90, prog_passes_per_90)

    # 4. passes_per_90_pct_rank_within_tier
    if "tier" in df.columns and "Passes per 90" in df.columns:
        dev = pd.DataFrame(
            {"tier": df["tier"], "passes": passes_per_90},
            index=df.index,
        )
        ranks = dev.groupby("tier")["passes"].rank(pct=True)
        out["passes_per_90_pct_rank_within_tier"] = ranks.astype("float64")
    else:
        out["passes_per_90_pct_rank_within_tier"] = pd.Series(
            np.nan, index=df.index, dtype="float64"
        )

    # 5. aerial_duels_won_per_90
    out["aerial_duels_won_per_90"] = aerial_duels_per_90 * aerial_won_pct / 100

    # 6. attacking_action_share_of_successful_actions
    total_actions = succ_att_per_90 + succ_def_per_90
    out["attacking_action_share_of_successful_actions"] = _safe_divide(
        succ_att_per_90, total_actions
    )

    # 7. net_fouls_drawn_per_90
    out["net_fouls_drawn_per_90"] = fouls_suffered_per_90 - fouls_per_90

    return out