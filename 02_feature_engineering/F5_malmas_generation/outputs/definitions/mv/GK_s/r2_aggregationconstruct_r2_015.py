def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _tier_relative_deviation(df, value_col, tier_col="tier", valid_mask=None):
    tier = df[tier_col].reset_index(drop=True)
    vals = pd.to_numeric(df[value_col], errors="coerce").reset_index(drop=True)
    if valid_mask is not None:
        vals = vals.where(valid_mask.reset_index(drop=True))
    tier_median = vals.groupby(tier).transform("median")
    return vals - tier_median


def _tier_percentile(df, value_col, tier_col="tier"):
    tier = df[tier_col].reset_index(drop=True)
    vals = pd.to_numeric(df[value_col], errors="coerce").reset_index(drop=True)
    return vals.groupby(tier).rank(pct=True)


def derive_goalkeeper_features(df):
    out = {}
    n = len(df)

    if _has_columns(df, ["tier", "valuation_momentum_log_ratio"]):
        out["momentum_tier_relative"] = _tier_relative_deviation(
            df, "valuation_momentum_log_ratio", "tier"
        ).to_numpy()

    if _has_columns(df, ["tier", "xG against per 90"]):
        out["xg_against_tier_deviation"] = _tier_relative_deviation(
            df, "xG against per 90", "tier"
        ).to_numpy()

    if _has_columns(df, ["tier", "height"]):
        height = pd.to_numeric(df["height"], errors="coerce")
        valid_height = (height > 0).reset_index(drop=True)
        out["height_tier_deviation"] = _tier_relative_deviation(
            df, "height", "tier", valid_mask=valid_height
        ).to_numpy()

    if _has_columns(df, ["tier", "Accurate long passes, %"]):
        out["long_pass_accuracy_tier_percentile"] = _tier_percentile(
            df, "Accurate long passes, %", "tier"
        ).to_numpy()

    if _has_columns(df, ["tier", "Passes per 90"]):
        out["passes_per_90_tier_percentile"] = _tier_percentile(
            df, "Passes per 90", "tier"
        ).to_numpy()

    if _has_columns(df, ["inj_max_days"]):
        inj = pd.to_numeric(df["inj_max_days"], errors="coerce").reset_index(drop=True)
        flag = (inj >= 28).astype(float).where(inj.notna())
        out["long_injury_flag"] = flag.to_numpy()

    if not out:
        return pd.DataFrame(index=df.index)

    return pd.DataFrame(out, index=df.index)