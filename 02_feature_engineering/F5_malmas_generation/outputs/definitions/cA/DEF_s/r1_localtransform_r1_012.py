def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _tier_percentile(df, value_col, group_col):
    out = pd.Series(np.nan, index=df.index, dtype=float)
    if not _has_columns(df, [value_col, group_col]):
        return out
    vals = pd.to_numeric(df[value_col], errors="coerce")
    grp = df[group_col]
    valid = vals.notna() & grp.notna()
    if valid.any():
        ranked = vals[valid].groupby(grp[valid]).rank(pct=True)
        out.loc[valid] = ranked
    return out


def _long_pass_accuracy_percentile(df):
    cols = ["Accurate long passes, %", "Long passes per 90", "tier"]
    out = pd.Series(np.nan, index=df.index, dtype=float)
    if not _has_columns(df, cols):
        return out
    acc = pd.to_numeric(df["Accurate long passes, %"], errors="coerce")
    lp = pd.to_numeric(df["Long passes per 90"], errors="coerce")
    tier = df["tier"]
    mask = (lp > 0) & tier.notna() & acc.notna()
    if mask.any():
        ranked = acc[mask].groupby(tier[mask]).rank(pct=True)
        out.loc[mask] = ranked
    return out


def _defensive_workload_tag(df):
    col = "Defensive duels per 90"
    out = pd.Series(np.nan, index=df.index, dtype=object)
    if not _has_columns(df, [col]):
        return out
    s = pd.to_numeric(df[col], errors="coerce")
    if s.notna().sum() == 0:
        return out
    q1 = s.quantile(0.25)
    q3 = s.quantile(0.75)
    iqr = q3 - q1
    low = q1 - 1.5 * iqr
    high = q3 + 1.5 * iqr
    valid = s.notna()
    out.loc[valid] = "typical"
    out.loc[valid & (s < low)] = "low_outlier"
    out.loc[valid & (s > high)] = "high_outlier"
    return out


def _log1p_padj_sliding_tackles(df):
    col = "PAdj Sliding tackles"
    out = pd.Series(np.nan, index=df.index, dtype=float)
    if not _has_columns(df, [col]):
        return out
    s = pd.to_numeric(df[col], errors="coerce").clip(lower=0)
    out = pd.Series(np.log1p(s.to_numpy(dtype=float)), index=df.index)
    out[s.isna()] = np.nan
    return out


def _header_goal_flag(df):
    col = "Head goals per 90"
    out = pd.Series(np.nan, index=df.index, dtype=object)
    if not _has_columns(df, [col]):
        return out
    s = pd.to_numeric(df[col], errors="coerce")
    valid = s.notna()
    out.loc[valid] = np.where(s[valid] > 0, "scores_headers", "no_header_goals")
    return out


def derive_defender_features(df):
    features = {}
    features["aerial_win_percentile_within_tier"] = _tier_percentile(
        df, "Aerial duels won, %", "tier"
    )
    features["pass_accuracy_percentile_within_tier"] = _tier_percentile(
        df, "Accurate passes, %", "tier"
    )
    features["long_pass_accuracy_percentile_within_tier"] = _long_pass_accuracy_percentile(df)
    features["defensive_workload_outlier_tag"] = _defensive_workload_tag(df)
    features["log1p_padj_sliding_tackles"] = _log1p_padj_sliding_tackles(df)
    features["defensive_action_percentile_within_club_tier"] = _tier_percentile(
        df, "Successful defensive actions per 90", "club_tier"
    )
    features["header_goal_threat_flag"] = _header_goal_flag(df)
    return pd.DataFrame(features, index=df.index)