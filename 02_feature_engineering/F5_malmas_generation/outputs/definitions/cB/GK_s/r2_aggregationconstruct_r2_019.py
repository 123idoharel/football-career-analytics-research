def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _to_float(series):
    return pd.to_numeric(series, errors='coerce').astype(float)


def _tier_median_deviation(df, col):
    values = _to_float(df[col])
    tier_median = values.groupby(df['tier']).transform('median')
    return (values - tier_median).astype(float)


def _safe_divide(numerator, denominator):
    denom = denominator.where(denominator > 0)
    return (numerator / denom).astype(float)


def derive_goalkeeper_features(df):
    result = {}

    if _has_columns(df, ['tier', 'Aerial duels per 90']):
        result['aerial_duels_per_90_tier_deviation'] = _tier_median_deviation(
            df, 'Aerial duels per 90'
        )

    if _has_columns(df, ['Long passes per 90', 'Accurate long passes, %']):
        long_passes = _to_float(df['Long passes per 90'])
        long_pass_acc = _to_float(df['Accurate long passes, %'])
        result['completed_long_passes_per_90'] = (
            long_passes * long_pass_acc / 100.0
        ).astype(float)

    if _has_columns(df, ['clean_sheet_rate', 'Conceded goals per 90']):
        clean_sheet_rate = _to_float(df['clean_sheet_rate'])
        conceded = _to_float(df['Conceded goals per 90'])
        result['clean_sheets_per_goal_conceded'] = _safe_divide(
            clean_sheet_rate, conceded
        )

    if _has_columns(df, ['mv_end_eur', 'matches']):
        mv_end = _to_float(df['mv_end_eur'])
        matches = _to_float(df['matches'])
        mv_per_app = _safe_divide(mv_end, matches)
        mv_per_app = mv_per_app.where(mv_end.notna())
        result['market_value_per_appearance'] = mv_per_app.astype(float)

    if _has_columns(df, ['tier', 'age']):
        result['age_relative_to_tier_median'] = _tier_median_deviation(df, 'age')

    if _has_columns(df, ['tier', 'Aerial duels won, %']):
        result['aerial_win_pct_tier_deviation'] = _tier_median_deviation(
            df, 'Aerial duels won, %'
        )

    if _has_columns(df, ['Forward passes per 90', 'Passes per 90']):
        fwd_passes = _to_float(df['Forward passes per 90'])
        total_passes = _to_float(df['Passes per 90'])
        result['forward_pass_share_of_passes'] = _safe_divide(
            fwd_passes, total_passes
        )

    if _has_columns(df, ['tier', 'Passes per 90']):
        result['pass_volume_tier_deviation'] = _tier_median_deviation(
            df, 'Passes per 90'
        )

    if _has_columns(df, ['inj_count', 'matches']):
        inj_count = _to_float(df['inj_count'])
        matches = _to_float(df['matches'])
        result['injury_spells_per_appearance'] = _safe_divide(inj_count, matches)

    return pd.DataFrame(result, index=df.index)