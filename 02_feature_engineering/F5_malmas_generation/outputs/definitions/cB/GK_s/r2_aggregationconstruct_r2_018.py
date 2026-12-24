def _get_numeric(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors='coerce').astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _tier_median_deviation(df, col):
    values = _get_numeric(df, col)
    if 'tier' not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    tier_median = values.groupby(df['tier']).transform('median')
    return (values - tier_median).astype(float)


def _safe_divide(numerator, denominator):
    denom = denominator.where(denominator > 0)
    return (numerator / denom).astype(float)


def derive_goalkeeper_features(df):
    result = {}

    result['aerial_duels_per_90_tier_deviation'] = _tier_median_deviation(
        df, 'Aerial duels per 90'
    )

    long_passes = _get_numeric(df, 'Long passes per 90')
    long_pass_acc = _get_numeric(df, 'Accurate long passes, %')
    result['completed_long_passes_per_90'] = (
        long_passes * long_pass_acc / 100.0
    ).astype(float)

    clean_sheet_rate = _get_numeric(df, 'clean_sheet_rate')
    conceded = _get_numeric(df, 'Conceded goals per 90')
    result['clean_sheets_per_goal_conceded'] = _safe_divide(
        clean_sheet_rate, conceded
    )

    mv_end = _get_numeric(df, 'mv_end_eur')
    matches = _get_numeric(df, 'matches')
    result['market_value_per_appearance'] = _safe_divide(mv_end, matches)

    result['age_relative_to_tier_median'] = _tier_median_deviation(df, 'age')

    result['aerial_win_pct_tier_deviation'] = _tier_median_deviation(
        df, 'Aerial duels won, %'
    )

    fwd_passes = _get_numeric(df, 'Forward passes per 90')
    total_passes = _get_numeric(df, 'Passes per 90')
    result['forward_pass_share_of_passes'] = _safe_divide(fwd_passes, total_passes)

    result['pass_volume_tier_deviation'] = _tier_median_deviation(
        df, 'Passes per 90'
    )

    inj_count = _get_numeric(df, 'inj_count')
    result['injury_spells_per_appearance'] = _safe_divide(inj_count, matches)

    return pd.DataFrame(result, index=df.index)