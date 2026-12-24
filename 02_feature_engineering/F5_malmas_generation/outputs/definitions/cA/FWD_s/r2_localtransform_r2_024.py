def _has_cols(df, cols):
    return all(c in df.columns for c in cols)


def _num(df, col):
    return pd.to_numeric(df[col], errors='coerce')


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    if _has_cols(df, ['xA per 90', 'Key passes per 90']):
        xa = _num(df, 'xA per 90')
        kp = _num(df, 'Key passes per 90')
        out['xa_per_key_pass'] = (xa / kp.where(kp > 0)).astype(float)
    else:
        out['xa_per_key_pass'] = np.nan

    if _has_cols(df, ['Shot assists per 90', 'Shots per 90']):
        sa = _num(df, 'Shot assists per 90')
        shots = _num(df, 'Shots per 90')
        out['shot_assist_dependence'] = (sa / shots.where(shots > 0)).astype(float)
    else:
        out['shot_assist_dependence'] = np.nan

    if _has_cols(df, ['Aerial duels per 90', 'Duels per 90']):
        aerial = _num(df, 'Aerial duels per 90')
        duels = _num(df, 'Duels per 90')
        out['aerial_share_of_all_duels'] = (aerial / duels.where(duels > 0)).astype(float)
    else:
        out['aerial_share_of_all_duels'] = np.nan

    if _has_cols(df, ['Progressive runs per 90', 'Progressive passes per 90']):
        runs = _num(df, 'Progressive runs per 90')
        passes = _num(df, 'Progressive passes per 90')
        total = runs + passes
        out['progressive_carry_share'] = (runs / total.where(total > 0)).astype(float)
    else:
        out['progressive_carry_share'] = np.nan

    if _has_cols(df, ['mv_end_eur', 'xG per 90', 'tier']):
        mv = _num(df, 'mv_end_eur')
        xg = _num(df, 'xG per 90')
        tier = df['tier']
        mv_pct = mv.groupby(tier).rank(pct=True)
        xg_pct = xg.groupby(tier).rank(pct=True)
        out['market_value_vs_xg_pct_gap_within_tier'] = (mv_pct - xg_pct).astype(float)
    else:
        out['market_value_vs_xg_pct_gap_within_tier'] = np.nan

    if _has_cols(df, ['Through passes per 90', 'Accurate through passes, %']):
        tp = _num(df, 'Through passes per 90')
        acc = _num(df, 'Accurate through passes, %')
        out['successful_through_passes_per_90'] = (tp * acc / 100).astype(float)
    else:
        out['successful_through_passes_per_90'] = np.nan

    if _has_cols(df, ['Dribbles per 90', 'Offensive duels per 90']):
        drib = _num(df, 'Dribbles per 90')
        off = _num(df, 'Offensive duels per 90')
        out['dribble_share_of_attacking_duels'] = (drib / off.where(off > 0)).astype(float)
    else:
        out['dribble_share_of_attacking_duels'] = np.nan

    if _has_cols(df, ['Deep completed crosses per 90', 'Crosses per 90']):
        deep = _num(df, 'Deep completed crosses per 90')
        crosses = _num(df, 'Crosses per 90')
        out['deep_cross_share'] = (deep / crosses.where(crosses > 0)).astype(float)
    else:
        out['deep_cross_share'] = np.nan

    if _has_cols(df, ['Penalties taken', 'Shots per 90']):
        pens = _num(df, 'Penalties taken')
        shots = _num(df, 'Shots per 90')
        out['penalty_taker_share_of_shots'] = (pens / shots.where(shots > 0)).astype(float)
    else:
        out['penalty_taker_share_of_shots'] = np.nan

    if _has_cols(df, ['minutes', 'tier']):
        minutes = _num(df, 'minutes')
        tier = df['tier']
        tier_median = minutes.groupby(tier).transform('median')
        out['minutes_ratio_to_tier_median'] = (minutes / tier_median.where(tier_median != 0)).astype(float)
    else:
        out['minutes_ratio_to_tier_median'] = np.nan

    return out