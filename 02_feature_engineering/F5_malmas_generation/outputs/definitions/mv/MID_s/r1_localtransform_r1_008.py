def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _tier_relative_pct_rank(df, col):
    out = _nan_series(df)
    if not _has_columns(df, [col, "tier"]):
        return out
    vals = pd.to_numeric(df[col], errors="coerce")
    valid = vals.notna() & df["tier"].notna()
    if not valid.any():
        return out
    sub = pd.DataFrame({"v": vals[valid], "t": df.loc[valid, "tier"]})
    group_sizes = sub.groupby("t")["v"].transform("size")
    ranks = sub.groupby("t")["v"].rank(pct=True)
    ranks = ranks.where(group_sizes >= 2)
    out.loc[sub.index] = ranks.astype(float)
    return out


def _safe_ratio(df, numerator, denominator):
    out = _nan_series(df)
    if not _has_columns(df, [numerator, denominator]):
        return out
    num = pd.to_numeric(df[numerator], errors="coerce")
    den = pd.to_numeric(df[denominator], errors="coerce")
    den_safe = den.where(den > 0)
    return (num / den_safe).astype(float)


def _recurrent_injury_flag(df, col):
    out = _nan_series(df)
    if not _has_columns(df, [col]):
        return out
    vals = pd.to_numeric(df[col], errors="coerce")
    flag = (vals >= 2).astype(float)
    return flag.where(vals.notna())


def _winsorise_upper_p95(df, col):
    out = _nan_series(df)
    if not _has_columns(df, [col]):
        return out
    vals = pd.to_numeric(df[col], errors="coerce").astype(float)
    if vals.notna().sum() == 0:
        return vals
    upper = vals.quantile(0.95)
    return vals.clip(upper=upper)


def derive_features(df):
    features = {}

    features["tier_relative_progressive_pass_pct"] = _tier_relative_pct_rank(
        df, "Progressive passes per 90"
    )
    features["long_pass_share"] = _safe_ratio(
        df, "Long passes per 90", "Passes per 90"
    )
    features["defensive_duel_share"] = _safe_ratio(
        df, "Defensive duels per 90", "Duels per 90"
    )
    features["recurrent_injury_flag"] = _recurrent_injury_flag(df, "inj_count")
    features["tier_relative_smart_pass_pct"] = _tier_relative_pct_rank(
        df, "Smart passes per 90"
    )
    features["tier_relative_xa_pct"] = _tier_relative_pct_rank(df, "xA per 90")
    features["accelerations_winsorised_p95"] = _winsorise_upper_p95(
        df, "Accelerations per 90"
    )

    return pd.DataFrame(features, index=df.index)