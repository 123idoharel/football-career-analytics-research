def _get_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype=float)


def _safe_ratio(num, den):
    den = den.where(den != 0)
    out = num / den
    return out.where(np.isfinite(out))


def _tier_pct_rank(values, tier):
    valid = values.notna()
    counts = values.groupby(tier).transform("count")
    ranks = values.groupby(tier).rank(pct=True)
    return ranks.where(valid & (counts >= 2)).astype(float)


def build_defender_features(df):
    idx = df.index
    out = {}

    # 1. Interception anticipation share
    ints = _get_numeric(df, "Interceptions per 90")
    duels = _get_numeric(df, "Defensive duels per 90")
    if ints is not None and duels is not None:
        out["def_interception_anticipation_share"] = _safe_ratio(ints, ints + duels)
    else:
        out["def_interception_anticipation_share"] = _nan_series(idx)

    # 2. PAdj interception percentile within tier
    padj = _get_numeric(df, "PAdj Interceptions")
    if padj is not None and "tier" in df.columns:
        out["def_padj_interception_pct_within_tier"] = _tier_pct_rank(padj, df["tier"])
    else:
        out["def_padj_interception_pct_within_tier"] = _nan_series(idx)

    # 3. Discipline risk z-score within club tier
    fouls = _get_numeric(df, "Fouls per 90")
    yellows = _get_numeric(df, "Yellow cards per 90")
    if fouls is not None and yellows is not None and "club_tier" in df.columns:
        r = fouls + yellows
        grp = r.groupby(df["club_tier"])
        grp_mean = grp.transform("mean")
        grp_std = grp.transform("std")
        grp_std = grp_std.where((grp_std != 0) & grp_std.notna())
        z = (r - grp_mean) / grp_std
        out["def_discipline_risk_z_within_club_tier"] = z.where(np.isfinite(z)).astype(float)
    else:
        out["def_discipline_risk_z_within_club_tier"] = _nan_series(idx)

    # 4. Long pass share
    long_p = _get_numeric(df, "Long passes per 90")
    passes = _get_numeric(df, "Passes per 90")
    if long_p is not None and passes is not None:
        out["def_long_pass_share"] = _safe_ratio(long_p, passes)
    else:
        out["def_long_pass_share"] = _nan_series(idx)

    # 5. Market value momentum (log change)
    mv_start = _get_numeric(df, "mv_start_eur")
    mv_end = _get_numeric(df, "mv_end_eur")
    if mv_start is not None and mv_end is not None:
        valid = (mv_start > 0) & (mv_end > 0)
        ratio = mv_end.where(valid) / mv_start.where(valid)
        log_ratio = np.log(ratio)
        out["def_market_value_momentum"] = pd.Series(
            log_ratio, index=idx, dtype=float
        ).where(lambda s: np.isfinite(s))
    else:
        out["def_market_value_momentum"] = _nan_series(idx)

    # 6. Average injury spell days
    inj_days = _get_numeric(df, "inj_days_out")
    inj_count = _get_numeric(df, "inj_count")
    if inj_days is not None and inj_count is not None:
        out["def_avg_injury_spell_days"] = _safe_ratio(inj_days, inj_count)
    else:
        out["def_avg_injury_spell_days"] = _nan_series(idx)

    # 7. Minutes per appearance
    minutes = _get_numeric(df, "minutes")
    matches = _get_numeric(df, "matches")
    if minutes is not None and matches is not None:
        out["def_minutes_per_appearance"] = _safe_ratio(minutes, matches)
    else:
        out["def_minutes_per_appearance"] = _nan_series(idx)

    # 8. Expected attacking contribution percentile within tier
    xa = _get_numeric(df, "xA per 90")
    xg = _get_numeric(df, "xG per 90")
    if xa is not None and xg is not None and "tier" in df.columns:
        combined = xa + xg
        out["def_expected_attacking_contribution_pct_within_tier"] = _tier_pct_rank(
            combined, df["tier"]
        )
    else:
        out["def_expected_attacking_contribution_pct_within_tier"] = _nan_series(idx)

    return pd.DataFrame(out, index=idx)