def _numeric_column(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors='coerce')
    return pd.Series(np.nan, index=df.index, dtype='float64')


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _group_zscore(df, value_col, group_col):
    if not _has_columns(df, [value_col, group_col]):
        return pd.Series(np.nan, index=df.index, dtype='float64')
    vals = _numeric_column(df, value_col)
    grp = df[group_col]
    group_mean = vals.groupby(grp).transform('mean')
    group_std = vals.groupby(grp).transform('std')
    z = (vals - group_mean) / group_std
    valid = group_std.notna() & (group_std != 0) & vals.notna() & group_mean.notna()
    return z.where(valid)


def _log_momentum_ratio(df, num_col, den_col):
    if not _has_columns(df, [num_col, den_col]):
        return pd.Series(np.nan, index=df.index, dtype='float64')
    num = _numeric_column(df, num_col)
    den = _numeric_column(df, den_col)
    valid = (num > 0) & (den > 0)
    safe_ratio = (num / den).where(valid)
    return pd.Series(np.log(safe_ratio), index=df.index, dtype='float64')


def _product_with_pct(df, volume_col, pct_col):
    if not _has_columns(df, [volume_col, pct_col]):
        return pd.Series(np.nan, index=df.index, dtype='float64')
    volume = _numeric_column(df, volume_col)
    pct = _numeric_column(df, pct_col)
    return volume * (pct / 100.0)


def _share(df, numer_col, denom_col):
    if not _has_columns(df, [numer_col, denom_col]):
        return pd.Series(np.nan, index=df.index, dtype='float64')
    numer = _numeric_column(df, numer_col)
    denom = _numeric_column(df, denom_col)
    valid = denom > 0
    return (numer / denom).where(valid)


def derive_features(df):
    out = {}

    out['progressive_passes_position_zscore'] = _group_zscore(
        df, 'Progressive passes per 90', 'pos_primary'
    )

    out['market_value_momentum_log_ratio'] = _log_momentum_ratio(
        df, 'mv_pre_transfer_eur', 'mv_season_start_eur'
    )

    out['effective_progressive_passes_per_90'] = _product_with_pct(
        df, 'Progressive passes per 90', 'Accurate progressive passes, %'
    )

    out['effective_crosses_per_90'] = _product_with_pct(
        df, 'Crosses per 90', 'Accurate crosses, %'
    )

    out['effective_penalty_area_passes_per_90'] = _product_with_pct(
        df, 'Passes to penalty area per 90', 'Accurate passes to penalty area, %'
    )

    out['forward_pass_directness_share'] = _share(
        df, 'Forward passes per 90', 'Passes per 90'
    )

    out['aerial_duels_position_zscore'] = _group_zscore(
        df, 'Aerial duels per 90', 'pos_primary'
    )

    return pd.DataFrame(out, index=df.index)