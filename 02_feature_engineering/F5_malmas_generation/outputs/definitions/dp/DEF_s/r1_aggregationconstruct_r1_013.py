def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _numeric(df, col):
    return pd.to_numeric(df[col], errors='coerce')


def _tier_centered(df, col):
    x = _numeric(df, col)
    tier_mean = x.groupby(df['tier']).transform('mean')
    return x - tier_mean


def _tier_z(df, col):
    x = _numeric(df, col)
    g = x.groupby(df['tier'])
    mean = g.transform('mean')
    std = g.transform('std')
    std = std.where(std > 0)
    return (x - mean) / std


def _tier_median_ratio(df, col):
    x = _numeric(df, col)
    med = x.groupby(df['tier']).transform('median')
    med = med.where(med > 0)
    return x / med


def _safe_ratio(numer, denom):
    denom = denom.where(denom > 0)
    return numer / denom


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # pass_accuracy_vs_tier_mean
    if _has_columns(df, ['tier', 'Accurate passes, %']):
        out['pass_accuracy_vs_tier_mean'] = _tier_centered(df, 'Accurate passes, %')
    else:
        out['pass_accuracy_vs_tier_mean'] = pd.Series(float('nan'), index=df.index)

    # defensive_duel_success_vs_tier_mean
    if _has_columns(df, ['tier', 'Defensive duels won, %']):
        out['defensive_duel_success_vs_tier_mean'] = _tier_centered(df, 'Defensive duels won, %')
    else:
        out['defensive_duel_success_vs_tier_mean'] = pd.Series(float('nan'), index=df.index)

    # progressive_pass_z_within_tier
    if _has_columns(df, ['tier', 'Progressive passes per 90']):
        out['progressive_pass_z_within_tier'] = _tier_z(df, 'Progressive passes per 90')
    else:
        out['progressive_pass_z_within_tier'] = pd.Series(float('nan'), index=df.index)

    # aerial_win_rate_vs_tier_mean
    if _has_columns(df, ['tier', 'Aerial duels won, %']):
        out['aerial_win_rate_vs_tier_mean'] = _tier_centered(df, 'Aerial duels won, %')
    else:
        out['aerial_win_rate_vs_tier_mean'] = pd.Series(float('nan'), index=df.index)

    # minutes_share_of_tier_median
    if _has_columns(df, ['tier', 'minutes']):
        out['minutes_share_of_tier_median'] = _tier_median_ratio(df, 'minutes')
    else:
        out['minutes_share_of_tier_median'] = pd.Series(float('nan'), index=df.index)

    # fouls_vs_tier_mean
    if _has_columns(df, ['tier', 'Fouls per 90']):
        out['fouls_vs_tier_mean'] = _tier_centered(df, 'Fouls per 90')
    else:
        out['fouls_vs_tier_mean'] = pd.Series(float('nan'), index=df.index)

    # long_pass_share_of_passing
    if _has_columns(df, ['Long passes per 90', 'Passes per 90']):
        long_p = _numeric(df, 'Long passes per 90')
        total_p = _numeric(df, 'Passes per 90')
        out['long_pass_share_of_passing'] = _safe_ratio(long_p, total_p)
    else:
        out['long_pass_share_of_passing'] = pd.Series(float('nan'), index=df.index)

    # destination_position_strength_index
    if _has_columns(df, ['club_tier_d', 'tier_d']):
        club_tier_d = _numeric(df, 'club_tier_d')
        tier_d = _numeric(df, 'tier_d')
        out['destination_position_strength_index'] = (9 - tier_d) + (5 - club_tier_d)
    else:
        out['destination_position_strength_index'] = pd.Series(float('nan'), index=df.index)

    return out