def _tier_zscore(values, tier):
    grp = values.groupby(tier)
    mean = grp.transform("mean")
    std = grp.transform("std")
    safe_std = std.where(std > 0)
    z = (values - mean) / safe_std
    return z.replace([np.inf, -np.inf], np.nan)


def build_features(df):
    feature_names = ["tier_rel_defensive_actions_z"]
    required = ["Successful defensive actions per 90", "tier"]
    out = pd.DataFrame(index=df.index)

    missing = [c for c in required if c not in df.columns]
    if missing:
        for name in feature_names:
            out[name] = np.nan
        return out

    values = pd.to_numeric(df["Successful defensive actions per 90"], errors="coerce")
    tier = df["tier"]

    out["tier_rel_defensive_actions_z"] = _tier_zscore(values, tier)
    return out[feature_names]