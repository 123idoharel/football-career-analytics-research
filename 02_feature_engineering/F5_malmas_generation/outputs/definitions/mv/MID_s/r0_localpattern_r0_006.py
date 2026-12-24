def _num(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors='coerce').astype(float)


def _nan_col(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _safe_div(num, den):
    den = den.where(den > 0)
    return num / den


def _tier_percentile(df, value_col, tier_col):
    out = _nan_col(df)
    if value_col not in df.columns or tier_col not in df.columns:
        return out
    vals = pd.to_numeric(df[value_col], errors='coerce').astype(float)
    tiers = df[tier_col]
    for t in tiers.dropna().unique():
        mask = tiers == t
        out.loc[mask] = vals[mask].rank(pct=True)
    return out


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # finishing_overperformance_np
    g = _num(df, 'Non-penalty goals per 90')
    xg = _num(df, 'xG per 90')
    if g is None or xg is None:
        out['finishing_overperformance_np'] = _nan_col(df)
    else:
        out['finishing_overperformance_np'] = g - xg

    # creation_overperformance
    a = _num(df, 'Assists per 90')
    xa = _num(df, 'xA per 90')
    if a is None or xa is None:
        out['creation_overperformance'] = _nan_col(df)
    else:
        out['creation_overperformance'] = a - xa

    # smart_pass_tier_percentile
    if 'Smart passes per 90' in df.columns and 'tier' in df.columns:
        out['smart_pass_tier_percentile'] = _tier_percentile(df, 'Smart passes per 90', 'tier')
    else:
        out['smart_pass_tier_percentile'] = _nan_col(df)

    # flank_crossing_asymmetry
    left = _num(df, 'Crosses from left flank per 90')
    right = _num(df, 'Crosses from right flank per 90')
    if left is None or right is None:
        out['flank_crossing_asymmetry'] = _nan_col(df)
    else:
        total = left + right
        total = total.where(total != 0)
        out['flank_crossing_asymmetry'] = (left - right) / total

    # six_yard_cross_share
    box = _num(df, 'Crosses to goalie box per 90')
    crosses = _num(df, 'Crosses per 90')
    if box is None or crosses is None:
        out['six_yard_cross_share'] = _nan_col(df)
    else:
        out['six_yard_cross_share'] = _safe_div(box, crosses)

    # high_shot_volume_tail_flag
    shots = _num(df, 'Shots per 90')
    if shots is None:
        out['high_shot_volume_tail_flag'] = _nan_col(df)
    else:
        out['high_shot_volume_tail_flag'] = (shots >= 2.6).astype(float).where(shots.notna())

    # low_sample_conversion_flag
    conv = _num(df, 'Goal conversion, %')
    if shots is None or conv is None:
        out['low_sample_conversion_flag'] = _nan_col(df)
    else:
        cond = (shots < 0.7) & conv.notna()
        out['low_sample_conversion_flag'] = cond.astype(float).where(shots.notna())

    # non_dribbler_regime_flag
    drib = _num(df, 'Dribbles per 90')
    if drib is None:
        out['non_dribbler_regime_flag'] = _nan_col(df)
    else:
        out['non_dribbler_regime_flag'] = (drib == 0).astype(float).where(drib.notna())

    # long_ball_share
    long_p = _num(df, 'Long passes per 90')
    passes = _num(df, 'Passes per 90')
    if long_p is None or passes is None:
        out['long_ball_share'] = _nan_col(df)
    else:
        out['long_ball_share'] = _safe_div(long_p, passes)

    # season_start_valuation_missing_flag
    if 'mv_season_start_eur' in df.columns:
        out['season_start_valuation_missing_flag'] = df['mv_season_start_eur'].isna().astype(float)
    else:
        out['season_start_valuation_missing_flag'] = _nan_col(df)

    return out