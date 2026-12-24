def _numeric(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors='coerce')
    return pd.Series(np.nan, index=df.index, dtype='float64')


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _zscore_within_group(df, group_col, value_col):
    if not _has_columns(df, [group_col, value_col]):
        return pd.Series(np.nan, index=df.index, dtype='float64')
    values = _numeric(df, value_col)
    groups = df[group_col]
    grouped = values.groupby(groups)
    group_mean = grouped.transform('mean')
    group_std = grouped.transform('std')
    safe_std = group_std.where(group_std > 0)
    return (values - group_mean) / safe_std


def _safe_ratio(numerator, denominator):
    safe_denominator = denominator.where(denominator > 0)
    return numerator / safe_denominator


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # goals_minus_xg_per90
    if _has_columns(df, ['Goals per 90', 'xG per 90']):
        out['goals_minus_xg_per90'] = (
            _numeric(df, 'Goals per 90') - _numeric(df, 'xG per 90')
        )
    else:
        out['goals_minus_xg_per90'] = np.nan

    # xa_per_key_pass
    if _has_columns(df, ['xA per 90', 'Key passes per 90']):
        out['xa_per_key_pass'] = _safe_ratio(
            _numeric(df, 'xA per 90'), _numeric(df, 'Key passes per 90')
        )
    else:
        out['xa_per_key_pass'] = np.nan

    # progressive_passes_z_in_tier
    out['progressive_passes_z_in_tier'] = _zscore_within_group(
        df, 'tier', 'Progressive passes per 90'
    )

    # smart_passes_z_in_tier
    out['smart_passes_z_in_tier'] = _zscore_within_group(
        df, 'tier', 'Smart passes per 90'
    )

    # defensive_actions_z_in_club_tier
    out['defensive_actions_z_in_club_tier'] = _zscore_within_group(
        df, 'club_tier', 'Successful defensive actions per 90'
    )

    # completed_progressive_passes_per90
    if _has_columns(df, ['Progressive passes per 90', 'Accurate progressive passes, %']):
        out['completed_progressive_passes_per90'] = (
            _numeric(df, 'Progressive passes per 90')
            * _numeric(df, 'Accurate progressive passes, %') / 100
        )
    else:
        out['completed_progressive_passes_per90'] = np.nan

    # minutes_per_appearance
    if _has_columns(df, ['minutes', 'matches']):
        out['minutes_per_appearance'] = _safe_ratio(
            _numeric(df, 'minutes'), _numeric(df, 'matches')
        )
    else:
        out['minutes_per_appearance'] = np.nan

    # injury_concentration_ratio
    if _has_columns(df, ['inj_max_days', 'inj_days_out']):
        out['injury_concentration_ratio'] = _safe_ratio(
            _numeric(df, 'inj_max_days'), _numeric(df, 'inj_days_out')
        )
    else:
        out['injury_concentration_ratio'] = np.nan

    # net_fouls_drawn_per90
    if _has_columns(df, ['Fouls suffered per 90', 'Fouls per 90']):
        out['net_fouls_drawn_per90'] = (
            _numeric(df, 'Fouls suffered per 90') - _numeric(df, 'Fouls per 90')
        )
    else:
        out['net_fouls_drawn_per90'] = np.nan

    return out