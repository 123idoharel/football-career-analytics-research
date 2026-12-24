def _numeric_col(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[col], errors='coerce')


def _tier_zscore(df, value_col):
    if value_col not in df.columns or 'tier' not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    values = pd.to_numeric(df[value_col], errors='coerce')
    tiers = df['tier']
    grouped = values.groupby(tiers)
    group_mean = grouped.transform('mean')
    group_std = grouped.transform('std')
    z = (values - group_mean) / group_std.where(group_std != 0)
    return z.replace([np.inf, -np.inf], np.nan)


def _safe_ratio(numerator, denominator):
    denom = denominator.where(denominator > 0)
    result = numerator / denom
    return result.replace([np.inf, -np.inf], np.nan)


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    out['xa_tier_zscore'] = _tier_zscore(df, 'xA per 90')

    out['successful_attacking_tier_zscore'] = _tier_zscore(
        df, 'Successful attacking actions per 90'
    )

    out['average_shot_quality_per_shot'] = _safe_ratio(
        _numeric_col(df, 'xG per 90'),
        _numeric_col(df, 'Shots per 90'),
    )

    out['progressive_pass_share'] = _safe_ratio(
        _numeric_col(df, 'Progressive passes per 90'),
        _numeric_col(df, 'Passes per 90'),
    )

    out['verticality_share_of_forward_passes'] = _safe_ratio(
        _numeric_col(df, 'Vertical passes per 90'),
        _numeric_col(df, 'Forward passes per 90'),
    )

    out['expected_assist_per_key_pass'] = _safe_ratio(
        _numeric_col(df, 'xA per 90'),
        _numeric_col(df, 'Key passes per 90'),
    )

    out['box_touches_tier_zscore'] = _tier_zscore(df, 'Touches in box per 90')

    out['minutes_tier_zscore'] = _tier_zscore(df, 'minutes')

    out['successful_defensive_tier_zscore'] = _tier_zscore(
        df, 'Successful defensive actions per 90'
    )

    return out