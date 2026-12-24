def _numeric_col(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype="float64")


def _safe_ratio(num, den):
    den_ok = den.where(den > 0)
    return num / den_ok


def _tier_percentile(values, tier):
    return values.groupby(tier).rank(pct=True)


def _wilson_lower_bound(win_pct, duels_per_90, minutes, z=1.96):
    p = (win_pct / 100.0).clip(lower=0.0, upper=1.0)
    n = duels_per_90 * minutes / 90.0
    valid = p.notna() & n.notna() & (n > 0)
    pv = p.where(valid)
    nv = n.where(valid)
    lb = (
        pv
        + z ** 2 / (2 * nv)
        - z * np.sqrt(pv * (1 - pv) / nv + z ** 2 / (4 * nv ** 2))
    ) / (1 + z ** 2 / nv)
    return lb


def engineer_features(df):
    idx = df.index
    out = pd.DataFrame(index=idx)

    tier_raw = df["tier"] if "tier" in df.columns else None

    # 1. Wilson lower bound of defensive duel win rate
    req = ["Defensive duels won, %", "Defensive duels per 90", "minutes"]
    if all(c in df.columns for c in req):
        win = _numeric_col(df, "Defensive duels won, %")
        dd90 = _numeric_col(df, "Defensive duels per 90")
        mins = _numeric_col(df, "minutes")
        out["def_duel_win_wilson_lower_bound"] = _wilson_lower_bound(win, dd90, mins)
    else:
        out["def_duel_win_wilson_lower_bound"] = _nan_series(idx)

    # 2. Tier percentile of PAdj Interceptions
    if "PAdj Interceptions" in df.columns and tier_raw is not None:
        vals = _numeric_col(df, "PAdj Interceptions")
        out["padj_interceptions_tier_percentile"] = _tier_percentile(vals, tier_raw)
    else:
        out["padj_interceptions_tier_percentile"] = _nan_series(idx)

    # 3. Fouls per defensive duel
    if "Fouls per 90" in df.columns and "Defensive duels per 90" in df.columns:
        fouls = _numeric_col(df, "Fouls per 90")
        dd90 = _numeric_col(df, "Defensive duels per 90")
        out["fouls_per_defensive_duel"] = _safe_ratio(fouls, dd90)
    else:
        out["fouls_per_defensive_duel"] = _nan_series(idx)

    # 4. Defensive share of duels
    if "Defensive duels per 90" in df.columns and "Duels per 90" in df.columns:
        dd90 = _numeric_col(df, "Defensive duels per 90")
        duels = _numeric_col(df, "Duels per 90")
        out["defensive_share_of_duels"] = _safe_ratio(dd90, duels)
    else:
        out["defensive_share_of_duels"] = _nan_series(idx)

    # 5. Tier percentile of progressive passes
    if "Progressive passes per 90" in df.columns and tier_raw is not None:
        vals = _numeric_col(df, "Progressive passes per 90")
        out["progressive_passes_tier_percentile"] = _tier_percentile(vals, tier_raw)
    else:
        out["progressive_passes_tier_percentile"] = _nan_series(idx)

    # 6. Minutes per appearance
    if "minutes" in df.columns and "matches" in df.columns:
        mins = _numeric_col(df, "minutes")
        matches = _numeric_col(df, "matches")
        out["minutes_per_appearance"] = _safe_ratio(mins, matches)
    else:
        out["minutes_per_appearance"] = _nan_series(idx)

    # 7. Log-compressed injury days
    if "inj_days_out" in df.columns:
        days = _numeric_col(df, "inj_days_out")
        days_ok = days.where(days >= 0)
        out["log_inj_days_out"] = np.log1p(days_ok)
    else:
        out["log_inj_days_out"] = _nan_series(idx)

    # 8. Market value log growth
    if "mv_start_eur" in df.columns and "mv_end_eur" in df.columns:
        start = _numeric_col(df, "mv_start_eur")
        end = _numeric_col(df, "mv_end_eur")
        valid = (start > 0) & (end > 0)
        ratio = (end.where(valid)) / (start.where(valid))
        out["market_value_log_growth"] = np.log(ratio)
    else:
        out["market_value_log_growth"] = _nan_series(idx)

    # 9. Tier percentile of starting market value
    if "mv_start_eur" in df.columns and tier_raw is not None:
        vals = _numeric_col(df, "mv_start_eur")
        out["start_valuation_tier_percentile"] = _tier_percentile(vals, tier_raw)
    else:
        out["start_valuation_tier_percentile"] = _nan_series(idx)

    return out