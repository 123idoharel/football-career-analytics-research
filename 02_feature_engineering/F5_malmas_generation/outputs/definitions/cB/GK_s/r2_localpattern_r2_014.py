def _tier_series(df):
    return df['tier']


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _prevented_goals_tier_percentile(df):
    col = 'Prevented goals per 90'
    return df.groupby('tier')[col].rank(pct=True)


def _aerial_duels_tier_percentile(df):
    col = 'Aerial duels per 90'
    return df.groupby('tier')[col].rank(pct=True)


def _aerial_win_rate_tier_deviation(df):
    col = 'Aerial duels won, %'
    tier_median = df.groupby('tier')[col].transform('median')
    return df[col] - tier_median


def _vertical_accuracy_tier_percentile(df):
    col = 'Accurate vertical passes, %'
    return df.groupby('tier')[col].rank(pct=True)


def _short_pass_accuracy_lower_tail_gap(df):
    col = 'Accurate short / medium passes, %'
    p25 = df.groupby('tier')[col].transform(lambda s: s.quantile(0.25))
    return (p25 - df[col]).clip(lower=0)


def _clean_sheet_overperformance_vs_tier(df):
    cs = 'clean_sheet_rate'
    xg = 'xG against per 90'
    cs_dev = df[cs] - df.groupby('tier')[cs].transform('median')
    xg_dev = df[xg] - df.groupby('tier')[xg].transform('median')
    return cs_dev - xg_dev


def derive_goalkeeper_features(df):
    specs = [
        ('prevented_goals_tier_percentile', ['tier', 'Prevented goals per 90'], _prevented_goals_tier_percentile),
        ('aerial_duels_tier_percentile', ['tier', 'Aerial duels per 90'], _aerial_duels_tier_percentile),
        ('aerial_win_rate_tier_deviation', ['tier', 'Aerial duels won, %'], _aerial_win_rate_tier_deviation),
        ('vertical_accuracy_tier_percentile', ['tier', 'Accurate vertical passes, %'], _vertical_accuracy_tier_percentile),
        ('short_pass_accuracy_lower_tail_gap', ['tier', 'Accurate short / medium passes, %'], _short_pass_accuracy_lower_tail_gap),
        ('clean_sheet_overperformance_vs_tier', ['tier', 'clean_sheet_rate', 'xG against per 90'], _clean_sheet_overperformance_vs_tier),
    ]

    result = {}
    for name, required, func in specs:
        if _has_columns(df, required):
            result[name] = pd.to_numeric(func(df), errors='coerce')
        else:
            result[name] = pd.Series(np.nan, index=df.index, dtype='float64')

    return pd.DataFrame(result, index=df.index)