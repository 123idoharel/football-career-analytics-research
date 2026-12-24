def _safe_ratio(num, den):
    num = pd.to_numeric(num, errors="coerce")
    den = pd.to_numeric(den, errors="coerce")
    out = pd.Series(np.nan, index=num.index, dtype=float)
    valid = num.notna() & den.notna() & (den > 0)
    out.loc[valid] = num.loc[valid] / den.loc[valid]
    return out


def _tier_percentile(values, tier):
    values = pd.to_numeric(values, errors="coerce")
    out = pd.Series(np.nan, index=values.index, dtype=float)
    valid = values.notna() & tier.notna()
    if valid.any():
        out.loc[valid] = values[valid].groupby(tier[valid]).rank(pct=True)
    return out


def _tier_iqr_outlier_flag(values, tier):
    values = pd.to_numeric(values, errors="coerce")
    out = pd.Series(np.nan, index=values.index, dtype=float)
    valid = values.notna() & tier.notna()
    if valid.any():
        s = values[valid]
        t = tier[valid]
        q1 = s.groupby(t).transform(lambda x: x.quantile(0.25))
        q3 = s.groupby(t).transform(lambda x: x.quantile(0.75))
        iqr = q3 - q1
        flag = ((s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)).astype(float)
        out.loc[valid] = flag
    return out


def create_goalkeeper_features(df):
    required = [
        "inj_max_days", "inj_days_out", "minutes", "tier", "Exits per 90",
        "Vertical passes per 90", "Forward passes per 90",
        "Accurate long passes, %", "Prevented goals per 90", "Passes per 90",
    ]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required base columns: {missing}")

    tier = df["tier"]
    result = pd.DataFrame(index=df.index)

    inj_days_out = pd.to_numeric(df["inj_days_out"], errors="coerce")
    inj_max_days = pd.to_numeric(df["inj_max_days"], errors="coerce")
    result["longest_injury_share_of_days_out"] = np.where(
        inj_days_out > 0, inj_max_days / inj_days_out, np.nan
    )

    result["minutes_tier_percentile"] = _tier_percentile(df["minutes"], tier)

    result["exits_per_90_tier_percentile"] = _tier_percentile(df["Exits per 90"], tier)

    result["vertical_share_of_forward_passes"] = _safe_ratio(
        df["Vertical passes per 90"], df["Forward passes per 90"]
    )

    result["long_pass_accuracy_tier_percentile"] = _tier_percentile(
        df["Accurate long passes, %"], tier
    )

    result["prevented_goals_tier_iqr_outlier_flag"] = _tier_iqr_outlier_flag(
        df["Prevented goals per 90"], tier
    )

    result["passes_per_90_tier_percentile"] = _tier_percentile(df["Passes per 90"], tier)

    return result