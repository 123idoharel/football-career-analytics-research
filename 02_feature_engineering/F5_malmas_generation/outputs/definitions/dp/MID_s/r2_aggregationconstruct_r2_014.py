def _get_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _safe_divide(numerator, denominator, positive_only=False):
    denom = denominator.copy()
    invalid = denom.isna()
    if positive_only:
        invalid = invalid | (denom <= 0)
    else:
        invalid = invalid | (denom == 0)
    denom = denom.mask(invalid, np.nan)
    return numerator / denom


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype=float)


def _feature_product_rate(df, count_col, pct_col):
    count = _get_numeric(df, count_col)
    pct = _get_numeric(df, pct_col)
    if count is None or pct is None:
        return _nan_series(df.index)
    return count * (pct / 100.0)


def _feature_ratio(df, num_col, den_col, positive_only=True):
    num = _get_numeric(df, num_col)
    den = _get_numeric(df, den_col)
    if num is None or den is None:
        return _nan_series(df.index)
    return _safe_divide(num, den, positive_only=positive_only)


def _feature_pct_rank_within_tier(df, value_col, group_col):
    if value_col not in df.columns or group_col not in df.columns:
        return _nan_series(df.index)
    values = pd.to_numeric(df[value_col], errors="coerce").astype(float)
    groups = df[group_col]
    valid = values.notna() & groups.notna()
    result = _nan_series(df.index)
    if valid.any():
        ranked = values[valid].groupby(groups[valid]).rank(pct=True)
        result.loc[valid] = ranked
    return result


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    out["successful_passes_per_90"] = _feature_product_rate(
        df, "Passes per 90", "Accurate passes, %"
    )

    out["vertical_pass_share"] = _feature_ratio(
        df, "Vertical passes per 90", "Passes per 90", positive_only=True
    )

    out["passes_per_90_pct_within_tier"] = _feature_pct_rank_within_tier(
        df, "Passes per 90", "tier"
    )

    out["xG_per_shot"] = _feature_ratio(
        df, "xG per 90", "Shots per 90", positive_only=True
    )

    out["successful_penalty_area_passes_per_90"] = _feature_product_rate(
        df, "Passes to penalty area per 90", "Accurate passes to penalty area, %"
    )

    out["offensive_duels_won_per_90"] = _feature_product_rate(
        df, "Offensive duels per 90", "Offensive duels won, %"
    )

    out["successful_final_third_passes_per_90"] = _feature_product_rate(
        df, "Passes to final third per 90", "Accurate passes to final third, %"
    )

    out["xA_per_shot_assist"] = _feature_ratio(
        df, "xA per 90", "Shot assists per 90", positive_only=True
    )

    return out