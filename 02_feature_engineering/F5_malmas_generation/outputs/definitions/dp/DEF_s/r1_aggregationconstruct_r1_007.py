def _safe_col(df, col):
    if col not in df.columns:
        raise KeyError(f"Required base column missing: '{col}'")
    return df[col]


def _group_transform(series, keys, func):
    """Apply a groupwise transform, preserving index; NaN keys yield NaN."""
    grouped = series.groupby(keys, dropna=True)
    return grouped.transform(func)


def compute_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. defensive_duel_win_vs_position_mean
    req = ['pos_primary', 'Defensive duels won, %']
    for c in req:
        _safe_col(df, c)
    val = pd.to_numeric(df['Defensive duels won, %'], errors='coerce')
    pos = df['pos_primary']
    pos_mean = _group_transform(val, pos, 'mean')
    out['defensive_duel_win_vs_position_mean'] = (val - pos_mean).where(
        pos.notna() & val.notna()
    )

    # 2. progressive_passes_per90_tier_zscore
    req = ['tier', 'Progressive passes per 90']
    for c in req:
        _safe_col(df, c)
    val = pd.to_numeric(df['Progressive passes per 90'], errors='coerce')
    tier = df['tier']
    g_mean = _group_transform(val, tier, 'mean')
    g_std = _group_transform(val, tier, 'std')
    z = (val - g_mean) / g_std
    out['progressive_passes_per90_tier_zscore'] = z.where(
        (g_std > 0) & val.notna() & tier.notna()
    )

    # 3. long_pass_accuracy_vs_position_mean
    req = ['pos_primary', 'Accurate long passes, %']
    for c in req:
        _safe_col(df, c)
    val = pd.to_numeric(df['Accurate long passes, %'], errors='coerce')
    pos = df['pos_primary']
    pos_mean = _group_transform(val, pos, 'mean')
    out['long_pass_accuracy_vs_position_mean'] = (val - pos_mean).where(
        pos.notna() & val.notna()
    )

    # 4. attacking_output_vs_destination_club_tier_mean
    req = ['club_tier_d', 'Successful attacking actions per 90']
    for c in req:
        _safe_col(df, c)
    val = pd.to_numeric(df['Successful attacking actions per 90'], errors='coerce')
    club = df['club_tier_d']
    club_mean = _group_transform(val, club, 'mean')
    out['attacking_output_vs_destination_club_tier_mean'] = (val - club_mean).where(
        club.notna() & val.notna()
    )

    # 5. minutes_vs_position_median_ratio
    req = ['pos_primary', 'minutes']
    for c in req:
        _safe_col(df, c)
    mins = pd.to_numeric(df['minutes'], errors='coerce')
    pos = df['pos_primary']
    pos_median = _group_transform(mins, pos, 'median')
    ratio = mins / pos_median
    out['minutes_vs_position_median_ratio'] = ratio.where(
        mins.notna() & pos.notna() & (pos_median > 0)
    )

    # 6. dribbles_per90_tier_percentile
    req = ['tier', 'Dribbles per 90']
    for c in req:
        _safe_col(df, c)
    val = pd.to_numeric(df['Dribbles per 90'], errors='coerce')
    tier = df['tier']
    pct = _group_transform(val, tier, lambda s: s.rank(pct=True))
    out['dribbles_per90_tier_percentile'] = pct.where(
        val.notna() & tier.notna()
    )

    # 7. shots_blocked_vs_position_mean
    req = ['pos_primary', 'Shots blocked per 90']
    for c in req:
        _safe_col(df, c)
    val = pd.to_numeric(df['Shots blocked per 90'], errors='coerce')
    pos = df['pos_primary']
    pos_mean = _group_transform(val, pos, 'mean')
    out['shots_blocked_vs_position_mean'] = (val - pos_mean).where(
        pos.notna() & val.notna()
    )

    return out