def _safe_numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _tier_group_key(df):
    if "tier" in df.columns:
        return pd.to_numeric(df["tier"], errors="coerce")
    return pd.Series(np.nan, index=df.index)


def compute_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. def_duel_win_z_within_tier
    req = ["Defensive duels won, %", "tier"]
    if all(c in df.columns for c in req):
        x = _safe_numeric(df, "Defensive duels won, %")
        tier = _tier_group_key(df)
        grp = x.groupby(tier)
        mean = grp.transform("mean")
        std = grp.transform("std")
        z = (x - mean) / std.where(std > 0)
        out["def_duel_win_z_within_tier"] = z.where(x.notna())
    else:
        out["def_duel_win_z_within_tier"] = np.nan

    # 2. log_valuation_momentum_in_season
    req = ["mv_season_end_eur", "mv_season_start_eur"]
    if all(c in df.columns for c in req):
        end = _safe_numeric(df, "mv_season_end_eur")
        start = _safe_numeric(df, "mv_season_start_eur")
        valid = (end > 0) & (start > 0)
        ratio = (end / start).where(valid)
        out["log_valuation_momentum_in_season"] = np.log(ratio)
    else:
        out["log_valuation_momentum_in_season"] = np.nan

    # 3. progressive_pass_pct_rank_within_tier
    req = ["Progressive passes per 90", "tier"]
    if all(c in df.columns for c in req):
        x = _safe_numeric(df, "Progressive passes per 90")
        tier = _tier_group_key(df)
        rank = x.groupby(tier).rank(pct=True, method="average")
        out["progressive_pass_pct_rank_within_tier"] = rank.where(x.notna())
    else:
        out["progressive_pass_pct_rank_within_tier"] = np.nan

    # 4. severe_injury_flag and log_injury_days_out
    if "inj_max_days" in df.columns:
        mx = _safe_numeric(df, "inj_max_days")
        flag = (mx >= 60).astype(float)
        out["severe_injury_flag"] = flag.where(mx.notna())
    else:
        out["severe_injury_flag"] = np.nan

    if "inj_days_out" in df.columns:
        d = _safe_numeric(df, "inj_days_out")
        out["log_injury_days_out"] = np.log1p(d.where(d >= 0))
    else:
        out["log_injury_days_out"] = np.nan

    # 5. minutes_per_appearance
    req = ["minutes", "matches"]
    if all(c in df.columns for c in req):
        m = _safe_numeric(df, "minutes")
        n = _safe_numeric(df, "matches")
        valid = m.notna() & n.notna() & (n > 0)
        out["minutes_per_appearance"] = (m / n).where(valid)
    else:
        out["minutes_per_appearance"] = np.nan

    # 6. long_pass_share_of_passing
    req = ["Long passes per 90", "Passes per 90"]
    if all(c in df.columns for c in req):
        lp = _safe_numeric(df, "Long passes per 90")
        p = _safe_numeric(df, "Passes per 90")
        valid = lp.notna() & p.notna() & (p > 0)
        out["long_pass_share_of_passing"] = (lp / p).where(valid)
    else:
        out["long_pass_share_of_passing"] = np.nan

    # 7. high_defensive_duel_load_tag
    req = ["Defensive duels per 90", "tier"]
    if all(c in df.columns for c in req):
        x = _safe_numeric(df, "Defensive duels per 90")
        tier = _tier_group_key(df)
        p95 = x.groupby(tier).transform(lambda s: s.quantile(0.95))
        flag = (x > p95).astype(float)
        out["high_defensive_duel_load_tag"] = flag.where(x.notna())
    else:
        out["high_defensive_duel_load_tag"] = np.nan

    # 8. aerial_duels_won_per90_rank_within_tier
    req = ["Aerial duels per 90", "Aerial duels won, %", "tier"]
    if all(c in df.columns for c in req):
        vol = _safe_numeric(df, "Aerial duels per 90")
        pct = _safe_numeric(df, "Aerial duels won, %")
        won = (vol * pct / 100).where(vol.notna() & pct.notna())
        tier = _tier_group_key(df)
        rank = won.groupby(tier).rank(pct=True, method="average")
        out["aerial_duels_won_per90_rank_within_tier"] = rank.where(won.notna())
    else:
        out["aerial_duels_won_per90_rank_within_tier"] = np.nan

    # 9. log_shots_blocked_per90
    if "Shots blocked per 90" in df.columns:
        sb = _safe_numeric(df, "Shots blocked per 90")
        out["log_shots_blocked_per90"] = np.log1p(sb.where(sb >= 0))
    else:
        out["log_shots_blocked_per90"] = np.nan

    return out