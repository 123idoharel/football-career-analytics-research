def _get_numeric(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype=float)


def _get_key(df, col):
    if col in df.columns:
        return df[col]
    return pd.Series(np.nan, index=df.index, dtype=object)


def _safe_ratio(num, den):
    mask = num.notna() & den.notna() & (den > 0)
    out = pd.Series(np.nan, index=num.index, dtype=float)
    out.loc[mask] = num.loc[mask] / den.loc[mask]
    return out


def derive_features(df):
    idx = df.index

    interceptions = _get_numeric(df, "Interceptions per 90")
    successful_def = _get_numeric(df, "Successful defensive actions per 90")
    progressive_per90 = _get_numeric(df, "Progressive passes per 90")
    accurate_prog_pct = _get_numeric(df, "Accurate progressive passes, %")
    mv_start = _get_numeric(df, "mv_start_eur")
    mv_end = _get_numeric(df, "mv_end_eur")
    minutes = _get_numeric(df, "minutes")
    matches = _get_numeric(df, "matches")
    inj_days = _get_numeric(df, "inj_days_out")
    inj_count = _get_numeric(df, "inj_count")
    long_passes = _get_numeric(df, "Long passes per 90")
    passes = _get_numeric(df, "Passes per 90")
    xg = _get_numeric(df, "xG per 90")
    xa = _get_numeric(df, "xA per 90")
    tier = _get_key(df, "tier")
    club_tier = _get_key(df, "club_tier")

    out = pd.DataFrame(index=idx)

    # 1. Interception share of defensive actions
    out["interception_share_of_defensive_actions"] = _safe_ratio(interceptions, successful_def)

    # 2. Defensive action percentile within (tier, club_tier)
    def_vals = successful_def.where(successful_def.notna())
    valid_group = tier.notna() & club_tier.notna()
    grp_tier = tier.astype(object).where(tier.notna(), "__missing__")
    grp_club = club_tier.astype(object).where(club_tier.notna(), "__missing__")
    tmp = pd.DataFrame(
        {"v": def_vals, "t": grp_tier, "c": grp_club}, index=idx
    )
    pct = tmp.groupby(["t", "c"])["v"].rank(pct=True)
    pct = pct.where(valid_group & def_vals.notna())
    out["defensive_action_percentile_within_tier_club_tier"] = pct.astype(float)

    # 3. Season valuation growth ratio
    out["season_valuation_growth_ratio"] = _safe_ratio(mv_end, mv_start)

    # 4. Completed progressive passes per 90
    out["completed_progressive_passes_per_90"] = progressive_per90 * accurate_prog_pct / 100

    # 5. Minutes per appearance
    out["minutes_per_appearance"] = _safe_ratio(minutes, matches)

    # 6. Average injury spell days
    out["average_injury_spell_days"] = _safe_ratio(inj_days, inj_count)

    # 7. Long pass share of passing
    out["long_pass_share_of_passing"] = _safe_ratio(long_passes, passes)

    # 8. Expected goal contributions per 90
    out["expected_goal_contributions_per_90"] = xg + xa

    # 9. Log valuation z-score within tier
    pos_mv = mv_start.where(mv_start > 0)
    log_mv = np.log(pos_mv)
    grp_t = tier.astype(object).where(tier.notna(), "__missing__")
    grouped = log_mv.groupby(grp_t)
    grp_mean = grouped.transform("mean")
    grp_std = grouped.transform("std")
    z = (log_mv - grp_mean) / grp_std
    valid_z = log_mv.notna() & tier.notna() & grp_std.notna() & (grp_std != 0)
    out["log_valuation_z_within_tier"] = z.where(valid_z).astype(float)

    return out