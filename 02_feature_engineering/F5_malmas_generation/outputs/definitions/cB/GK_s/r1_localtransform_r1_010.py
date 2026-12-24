def _numeric_col(df, col):
    return pd.to_numeric(df[col], errors='coerce')


def _safe_ratio(numerator, denominator):
    denom_clean = denominator.where(denominator > 0)
    return numerator / denom_clean


def _tier_median_deviation(df, value_col, group_col):
    values = _numeric_col(df, value_col)
    groups = df[group_col]
    tier_median = values.groupby(groups).transform('median')
    return values - tier_median


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    feature_specs = [
        {
            "name": "vertical_pass_share_of_passes",
            "base_columns": ["Vertical passes per 90", "Passes per 90"],
            "compute": lambda d: _safe_ratio(
                _numeric_col(d, 'Vertical passes per 90'),
                _numeric_col(d, 'Passes per 90')
            ),
        },
        {
            "name": "forward_pass_share_of_passes",
            "base_columns": ["Forward passes per 90", "Passes per 90"],
            "compute": lambda d: _safe_ratio(
                _numeric_col(d, 'Forward passes per 90'),
                _numeric_col(d, 'Passes per 90')
            ),
        },
        {
            "name": "saves_per_90",
            "base_columns": ["Shots against per 90", "Save rate, %"],
            "compute": lambda d: (
                _numeric_col(d, 'Shots against per 90')
                * _numeric_col(d, 'Save rate, %') / 100
            ),
        },
        {
            "name": "injury_spell_concentration",
            "base_columns": ["inj_max_days", "inj_days_out"],
            "compute": lambda d: _safe_ratio(
                _numeric_col(d, 'inj_max_days'),
                _numeric_col(d, 'inj_days_out')
            ),
        },
        {
            "name": "aerial_duels_won_per_90",
            "base_columns": ["Aerial duels per 90", "Aerial duels won, %"],
            "compute": lambda d: (
                _numeric_col(d, 'Aerial duels per 90')
                * _numeric_col(d, 'Aerial duels won, %') / 100
            ),
        },
        {
            "name": "save_rate_deviation_from_tier_median",
            "base_columns": ["Save rate, %", "tier"],
            "compute": lambda d: _tier_median_deviation(d, 'Save rate, %', 'tier'),
        },
    ]

    for spec in feature_specs:
        missing = [c for c in spec["base_columns"] if c not in df.columns]
        if missing:
            out[spec["name"]] = np.nan
            continue
        result = spec["compute"](df)
        out[spec["name"]] = pd.Series(result, index=df.index).astype(float)

    return out