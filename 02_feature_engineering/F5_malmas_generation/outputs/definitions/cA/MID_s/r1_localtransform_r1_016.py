def _numeric_or_none(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors='coerce').astype(float)


def _missing_columns(df, cols):
    return [c for c in cols if c not in df.columns]


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _percentile_within_tier(df, value_col):
    if _missing_columns(df, ['tier', value_col]):
        return _nan_series(df)
    values = _numeric_or_none(df, value_col)
    tmp = pd.DataFrame({'tier': df['tier'], 'value': values}, index=df.index)
    return tmp.groupby('tier')['value'].rank(pct=True).astype(float)


def _product_percent(df, rate_col, pct_col):
    if _missing_columns(df, [rate_col, pct_col]):
        return _nan_series(df)
    rate = _numeric_or_none(df, rate_col)
    pct = _numeric_or_none(df, pct_col)
    return rate * pct / 100.0


def _share(df, numerator_col, denominator_col):
    if _missing_columns(df, [numerator_col, denominator_col]):
        return _nan_series(df)
    num = _numeric_or_none(df, numerator_col)
    den = _numeric_or_none(df, denominator_col)
    den = den.where(den > 0)
    return num / den


def _log_zscore_within_tier(df, value_col):
    if _missing_columns(df, ['tier', value_col]):
        return _nan_series(df)
    values = _numeric_or_none(df, value_col)
    logged = np.log1p(values.clip(lower=0))
    tmp = pd.DataFrame({'tier': df['tier'], 'value': logged}, index=df.index)
    grouped = tmp.groupby('tier')['value']
    group_mean = grouped.transform('mean')
    group_std = grouped.transform('std')
    group_std = group_std.where(group_std > 0)
    z = (logged - group_mean) / group_std
    return z.replace([np.inf, -np.inf], np.nan).astype(float)


def _net_duel_wins(df):
    required = [
        'Offensive duels per 90', 'Offensive duels won, %',
        'Defensive duels per 90', 'Defensive duels won, %'
    ]
    if _missing_columns(df, required):
        return _nan_series(df)
    off_wins = _numeric_or_none(df, 'Offensive duels per 90') * _numeric_or_none(df, 'Offensive duels won, %') / 100.0
    def_wins = _numeric_or_none(df, 'Defensive duels per 90') * _numeric_or_none(df, 'Defensive duels won, %') / 100.0
    return off_wins - def_wins


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    out['key_pass_percentile_within_tier'] = _percentile_within_tier(df, 'Key passes per 90')

    out['long_pass_share_of_passing'] = _share(df, 'Long passes per 90', 'Passes per 90')

    out['successful_through_passes_per90'] = _product_percent(
        df, 'Through passes per 90', 'Accurate through passes, %'
    )

    out['aerial_duels_won_per90'] = _product_percent(
        df, 'Aerial duels per 90', 'Aerial duels won, %'
    )

    out['defensive_duel_win_percentile_within_tier'] = _percentile_within_tier(
        df, 'Defensive duels won, %'
    )

    out['log_interceptions_zscore_within_tier'] = _log_zscore_within_tier(
        df, 'Interceptions per 90'
    )

    out['six_yard_cross_share'] = _share(
        df, 'Crosses to goalie box per 90', 'Crosses per 90'
    )

    out['shots_on_target_per90'] = _product_percent(
        df, 'Shots per 90', 'Shots on target, %'
    )

    out['net_duel_wins_per90_offense_minus_defense'] = _net_duel_wins(df)

    return out