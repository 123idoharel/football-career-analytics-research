def _numeric_series(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _group_zscore(values, keys):
    out = pd.Series(np.nan, index=values.index, dtype=float)
    valid = values.notna() & keys.notna()
    if valid.sum() == 0:
        return out
    sub_v = values[valid]
    sub_k = keys[valid]
    grp_mean = sub_v.groupby(sub_k).transform("mean")
    grp_std = sub_v.groupby(sub_k).transform("std")
    z = (sub_v - grp_mean) / grp_std
    z = z.where(grp_std.notna() & (grp_std != 0))
    out.loc[valid] = z.astype(float)
    return out


def _group_pct_rank(values, keys):
    out = pd.Series(np.nan, index=values.index, dtype=float)
    valid = values.notna() & keys.notna()
    if valid.sum() == 0:
        return out
    ranked = values[valid].groupby(keys[valid]).rank(pct=True)
    out.loc[valid] = ranked.astype(float)
    return out


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. smart_passes_tier_zscore
    name = "smart_passes_tier_zscore"
    req = ["Smart passes per 90", "tier"]
    if _has_columns(df, req):
        x = _numeric_series(df, "Smart passes per 90")
        out[name] = _group_zscore(x, df["tier"])
    else:
        out[name] = np.nan

    # 2. progressive_passes_tier_percentile
    name = "progressive_passes_tier_percentile"
    req = ["Progressive passes per 90", "tier"]
    if _has_columns(df, req):
        x = _numeric_series(df, "Progressive passes per 90")
        out[name] = _group_pct_rank(x, df["tier"])
    else:
        out[name] = np.nan

    # 3. passing_volume_club_tier_quantile
    name = "passing_volume_club_tier_quantile"
    req = ["Passes per 90", "club_tier"]
    if _has_columns(df, req):
        x = _numeric_series(df, "Passes per 90")
        out[name] = _group_pct_rank(x, df["club_tier"])
    else:
        out[name] = np.nan

    # 4. completed_through_passes_per_90_log1p
    name = "completed_through_passes_per_90_log1p"
    req = ["Through passes per 90", "Accurate through passes, %"]
    if _has_columns(df, req):
        vol = _numeric_series(df, "Through passes per 90")
        pct = _numeric_series(df, "Accurate through passes, %")
        completed = vol * pct / 100.0
        completed = completed.where(completed >= 0)
        out[name] = np.log1p(completed).astype(float)
    else:
        out[name] = np.nan

    # 5. defensive_share_of_duels
    name = "defensive_share_of_duels"
    req = ["Defensive duels per 90", "Offensive duels per 90"]
    if _has_columns(df, req):
        d = _numeric_series(df, "Defensive duels per 90")
        o = _numeric_series(df, "Offensive duels per 90")
        denom = d + o
        denom = denom.where(denom != 0)
        out[name] = (d / denom).astype(float)
    else:
        out[name] = np.nan

    # 6. aerial_volume_outlier_flag
    name = "aerial_volume_outlier_flag"
    req = ["Aerial duels per 90"]
    if _has_columns(df, req):
        a = _numeric_series(df, "Aerial duels per 90")
        flag = (a > 6.293).astype(float)
        out[name] = flag.where(a.notna())
    else:
        out[name] = np.nan

    # 7. injury_burden_outlier_flag
    name = "injury_burden_outlier_flag"
    req = ["inj_days_out", "inj_count"]
    if _has_columns(df, req):
        days = _numeric_series(df, "inj_days_out")
        cnt = _numeric_series(df, "inj_count")
        flag = ((days > 109.2) | (cnt >= 3)).astype(float)
        both_present = days.notna() & cnt.notna()
        out[name] = flag.where(both_present)
    else:
        out[name] = np.nan

    return out