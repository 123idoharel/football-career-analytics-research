def _numeric(df, col):
    return pd.to_numeric(df[col], errors='coerce')


def _safe_divide(numerator, denominator):
    # Zero or negative denominators become NaN instead of raising or producing inf.
    denominator = denominator.where(denominator > 0)
    return numerator / denominator


def _tier_deviation(df, col):
    values = _numeric(df, col)
    tier_median = values.groupby(df['tier']).transform('median')
    return values - tier_median


def _market_value_per_90(df):
    mv = _numeric(df, 'mv_end_eur')
    minutes = _numeric(df, 'minutes')
    return _safe_divide(mv * 90, minutes)


def _forward_pass_share(df):
    forward = _numeric(df, 'Forward passes per 90')
    passes = _numeric(df, 'Passes per 90')
    return _safe_divide(forward, passes)


def _minutes_per_injury_spell(df):
    minutes = _numeric(df, 'minutes')
    inj = _numeric(df, 'inj_count')
    return _safe_divide(minutes, inj + 1)


def _clean_sheet_per_goal_conceded(df):
    cs = _numeric(df, 'clean_sheet_rate')
    conceded = _numeric(df, 'Conceded goals per 90')
    return _safe_divide(cs, conceded)


def _feature_specs():
    return [
        ('aerial_duels_tier_deviation', ['tier', 'Aerial duels per 90'],
         lambda df: _tier_deviation(df, 'Aerial duels per 90')),
        ('market_value_per_90_minutes', ['mv_end_eur', 'minutes'],
         _market_value_per_90),
        ('forward_pass_share', ['Forward passes per 90', 'Passes per 90'],
         _forward_pass_share),
        ('long_pass_accuracy_tier_deviation', ['tier', 'Accurate long passes, %'],
         lambda df: _tier_deviation(df, 'Accurate long passes, %')),
        ('height_tier_deviation', ['tier', 'height'],
         lambda df: _tier_deviation(df, 'height')),
        ('minutes_per_injury_spell', ['minutes', 'inj_count'],
         _minutes_per_injury_spell),
        ('clean_sheet_per_goal_conceded', ['clean_sheet_rate', 'Conceded goals per 90'],
         _clean_sheet_per_goal_conceded),
        ('pass_volume_tier_deviation', ['tier', 'Passes per 90'],
         lambda df: _tier_deviation(df, 'Passes per 90')),
    ]


def derive_features(df):
    result = pd.DataFrame(index=df.index)
    for name, base_columns, compute in _feature_specs():
        missing = [c for c in base_columns if c not in df.columns]
        if missing:
            continue
        result[name] = compute(df)
    return result