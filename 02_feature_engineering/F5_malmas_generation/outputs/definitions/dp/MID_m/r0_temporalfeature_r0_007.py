def _safe_col(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce")
    return None


def _check_columns(df, required):
    missing = [c for c in required if c not in df.columns]
    return missing


def _xa_recent_vs_prior_gap(df):
    cols = [f"xA per 90_s{k}" for k in range(1, 6)]
    if _check_columns(df, cols):
        return pd.Series(np.nan, index=df.index, name="xa_per90_recent_vs_prior_gap")
    vals = df[cols].apply(pd.to_numeric, errors="coerce")
    s1 = vals[cols[0]]
    older = vals[cols[1:]]
    older_mean = older.mean(axis=1, skipna=True)
    older_count = older.notna().sum(axis=1)
    out = s1 - older_mean
    out = out.where(s1.notna() & (older_count >= 1))
    return out.rename("xa_per90_recent_vs_prior_gap")


def _division_tier_step(df):
    if _check_columns(df, ["tier_d", "tier_s1"]):
        return pd.Series(np.nan, index=df.index, name="division_tier_step")
    tier_d = pd.to_numeric(df["tier_d"], errors="coerce")
    tier_s1 = pd.to_numeric(df["tier_s1"], errors="coerce")
    out = (tier_d - tier_s1).where(tier_s1.notna())
    return out.rename("division_tier_step")


def _club_quality_step(df):
    if _check_columns(df, ["club_tier_d", "club_tier_s1"]):
        return pd.Series(np.nan, index=df.index, name="club_quality_step")
    d = pd.to_numeric(df["club_tier_d"], errors="coerce")
    s1 = pd.to_numeric(df["club_tier_s1"], errors="coerce")
    out = (d - s1).where(d.notna() & s1.notna())
    return out.rename("club_quality_step")


def _finishing_overperformance_mean(df):
    g_cols = [f"Goals per 90_s{k}" for k in range(1, 6)]
    x_cols = [f"xG per 90_s{k}" for k in range(1, 6)]
    if _check_columns(df, g_cols + x_cols):
        return pd.Series(np.nan, index=df.index, name="finishing_overperformance_mean")
    g = df[g_cols].apply(pd.to_numeric, errors="coerce").values
    x = df[x_cols].apply(pd.to_numeric, errors="coerce").values
    d = g - x
    d_df = pd.DataFrame(d, index=df.index)
    out = d_df.mean(axis=1, skipna=True)
    return out.rename("finishing_overperformance_mean")


def _defensive_duel_win_consistency(df):
    cols = [f"Defensive duels won, %_s{k}" for k in range(1, 6)]
    if _check_columns(df, cols):
        return pd.Series(np.nan, index=df.index, name="defensive_duel_win_consistency")
    vals = df[cols].apply(pd.to_numeric, errors="coerce")
    counts = vals.notna().sum(axis=1)
    out = vals.std(axis=1, ddof=1, skipna=True)
    out = out.where(counts >= 2)
    return out.rename("defensive_duel_win_consistency")


def _progressive_pass_trend_slope(df):
    cols = [f"Progressive passes per 90_s{k}" for k in range(1, 6)]
    if _check_columns(df, cols):
        return pd.Series(np.nan, index=df.index, name="progressive_pass_trend_slope")
    vals = df[cols].apply(pd.to_numeric, errors="coerce").values
    n = vals.shape[0]
    slopes = np.full(n, np.nan)
    ks = np.arange(1, 6)
    t_all = -ks.astype(float)
    for i in range(n):
        row = vals[i]
        mask = ~np.isnan(row)
        if mask.sum() >= 2:
            t = t_all[mask]
            y = row[mask]
            slopes[i] = np.polyfit(t, y, 1)[0]
    return pd.Series(slopes, index=df.index, name="progressive_pass_trend_slope")


def _mean_injury_days_out(df):
    cols = [f"inj_days_out_s{k}" for k in range(1, 6)]
    if _check_columns(df, cols):
        return pd.Series(np.nan, index=df.index, name="mean_injury_days_out")
    vals = df[cols].apply(pd.to_numeric, errors="coerce")
    out = vals.mean(axis=1, skipna=True)
    return out.rename("mean_injury_days_out")


def _minutes_per_appearance_s1(df):
    if _check_columns(df, ["minutes_s1", "matches_s1"]):
        return pd.Series(np.nan, index=df.index, name="minutes_per_appearance_s1")
    minutes = pd.to_numeric(df["minutes_s1"], errors="coerce")
    matches = pd.to_numeric(df["matches_s1"], errors="coerce")
    out = (minutes / matches).where(matches > 0)
    return out.rename("minutes_per_appearance_s1")


def _valuation_momentum_log_ratio(df):
    if _check_columns(df, ["mv_pre_transfer_eur", "mv_season_start_eur_s1"]):
        return pd.Series(np.nan, index=df.index, name="valuation_momentum_log_ratio")
    pre = pd.to_numeric(df["mv_pre_transfer_eur"], errors="coerce")
    start = pd.to_numeric(df["mv_season_start_eur_s1"], errors="coerce")
    valid = (pre > 0) & (start > 0)
    ratio = (pre / start).where(valid)
    out = np.log(ratio)
    return out.rename("valuation_momentum_log_ratio")


def _observed_career_depth(df):
    cols = [f"Passes per 90_s{k}" for k in range(1, 6)]
    if _check_columns(df, cols):
        return pd.Series(np.nan, index=df.index, name="observed_career_depth")
    vals = df[cols].apply(pd.to_numeric, errors="coerce")
    out = vals.notna().sum(axis=1).astype(float)
    return out.rename("observed_career_depth")


def derive_features(df):
    parts = [
        _xa_recent_vs_prior_gap(df),
        _division_tier_step(df),
        _club_quality_step(df),
        _finishing_overperformance_mean(df),
        _defensive_duel_win_consistency(df),
        _progressive_pass_trend_slope(df),
        _mean_injury_days_out(df),
        _minutes_per_appearance_s1(df),
        _valuation_momentum_log_ratio(df),
        _observed_career_depth(df),
    ]
    result = pd.concat(parts, axis=1)
    result.index = df.index
    return result