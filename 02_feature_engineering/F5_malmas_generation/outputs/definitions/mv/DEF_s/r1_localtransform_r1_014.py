def _numeric_series(df, col):
    return pd.to_numeric(df[col], errors='coerce')


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _z_within_group(df, value_col, group_col):
    x = _numeric_series(df, value_col)
    grouped = x.groupby(df[group_col])
    group_mean = grouped.transform('mean')
    group_std = grouped.transform('std')
    group_std = group_std.where(group_std > 0)
    return (x - group_mean) / group_std


def _product_pct(df, value_col, pct_col):
    return _numeric_series(df, value_col) * _numeric_series(df, pct_col) / 100


def _safe_ratio(df, num_col, den_col):
    num = _numeric_series(df, num_col)
    den = _numeric_series(df, den_col)
    return num / den.where(den > 0)


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    specs = [
        ('age_z_within_tier', ['age', 'tier'],
         lambda d: _z_within_group(d, 'age', 'tier')),
        ('successful_progressive_carries_per_90',
         ['Progressive runs per 90', 'Successful dribbles, %'],
         lambda d: _product_pct(d, 'Progressive runs per 90', 'Successful dribbles, %')),
        ('accurate_crosses_per_90',
         ['Crosses per 90', 'Accurate crosses, %'],
         lambda d: _product_pct(d, 'Crosses per 90', 'Accurate crosses, %')),
        ('successful_final_third_entries_per_90',
         ['Passes to final third per 90', 'Accurate passes to final third, %'],
         lambda d: _product_pct(d, 'Passes to final third per 90',
                                'Accurate passes to final third, %')),
        ('sliding_tackle_share_of_defensive_actions',
         ['Sliding tackles per 90', 'Successful defensive actions per 90'],
         lambda d: _safe_ratio(d, 'Sliding tackles per 90',
                               'Successful defensive actions per 90')),
        ('fouls_per_defensive_duel',
         ['Fouls per 90', 'Defensive duels per 90'],
         lambda d: _safe_ratio(d, 'Fouls per 90', 'Defensive duels per 90')),
        ('pass_completion_z_within_tier',
         ['Accurate passes, %', 'tier'],
         lambda d: _z_within_group(d, 'Accurate passes, %', 'tier')),
        ('progressive_passes_z_within_tier',
         ['Progressive passes per 90', 'tier'],
         lambda d: _z_within_group(d, 'Progressive passes per 90', 'tier')),
        ('attacking_actions_z_within_club_tier',
         ['Successful attacking actions per 90', 'club_tier'],
         lambda d: _z_within_group(d, 'Successful attacking actions per 90', 'club_tier')),
        ('shot_block_share_of_defensive_actions',
         ['Shots blocked per 90', 'Successful defensive actions per 90'],
         lambda d: _safe_ratio(d, 'Shots blocked per 90',
                               'Successful defensive actions per 90')),
    ]

    for name, required, compute in specs:
        if _has_columns(df, required):
            out[name] = compute(df).astype(float)
        else:
            out[name] = np.nan

    return out