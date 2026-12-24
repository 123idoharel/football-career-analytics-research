def _numeric_column(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors='coerce')


def _band_feature(df, col, bins, labels):
    values = _numeric_column(df, col)
    if values is None:
        return pd.Series(np.nan, index=df.index, dtype=object)
    banded = pd.cut(values, bins=bins, labels=labels, right=True)
    return pd.Series(banded, index=df.index)


def derive_features(df):
    inf = np.inf
    specs = {
        'minutes_workload_band': (
            'minutes',
            [-inf, 900, 2000, 3000, inf],
            ['fringe', 'partial', 'regular', 'heavy'],
        ),
        'injury_severity_band': (
            'inj_days_out',
            [-inf, 0, 30, 90, inf],
            ['none', 'minor', 'moderate', 'major'],
        ),
        'league_strength_band': (
            'tier',
            [-inf, 2, 5, inf],
            ['elite', 'mid_tier', 'lower_tier'],
        ),
        'ball_carrying_profile': (
            'Progressive runs per 90',
            [-inf, 0.45, 1.4, inf],
            ['static', 'occasional_carrier', 'primary_carrier'],
        ),
        'scoring_frequency_band': (
            'Goals per 90',
            [-inf, 0, 0.1, 0.25, inf],
            ['non_scorer', 'occasional_scorer', 'regular_scorer', 'prolific'],
        ),
        'box_delivery_precision_band': (
            'Accurate passes to penalty area, %',
            [-inf, 40, 55, 70, inf],
            ['poor', 'average', 'good', 'elite'],
        ),
        'ground_defending_success_band': (
            'Defensive duels won, %',
            [-inf, 50, 60, inf],
            ['struggling', 'competent', 'dominant'],
        ),
        'attacking_duel_success_band': (
            'Offensive duels won, %',
            [-inf, 35, 50, inf],
            ['low', 'moderate', 'high'],
        ),
    }

    result = {}
    for name, (col, bins, labels) in specs.items():
        result[name] = _band_feature(df, col, bins, labels)

    return pd.DataFrame(result, index=df.index)