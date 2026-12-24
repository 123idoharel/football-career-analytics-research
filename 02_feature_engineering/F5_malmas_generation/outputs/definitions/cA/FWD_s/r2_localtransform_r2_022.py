def _numeric_col(df, col):
    return pd.to_numeric(df[col], errors='coerce')


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _safe_div(num, den, positive_only=True):
    den = den.where(den > 0) if positive_only else den.where(den != 0)
    return num / den


def _xa_per_key_pass(df):
    xa = _numeric_col(df, 'xA per 90')
    kp = _numeric_col(df, 'Key passes per 90')
    return _safe_div(xa, kp)


def _shot_assist_dependence(df):
    sa = _numeric_col(df, 'Shot assists per 90')
    shots = _numeric_col(df, 'Shots per 90')
    return _safe_div(sa, shots)


def _aerial_share_of_all_duels(df):
    aerial = _numeric_col(df, 'Aerial duels per 90')
    duels = _numeric_col(df, 'Duels per 90')
    return _safe_div(aerial, duels)


def _progressive_carry_share(df):
    runs = _numeric_col(df, 'Progressive runs per 90')
    passes = _numeric_col(df, 'Progressive passes per 90')
    total = runs + passes
    return _safe_div(runs, total)


def _market_value_vs_xg_pct_gap_within_tier(df):
    mv = _numeric_col(df, 'mv_end_eur')
    xg = _numeric_col(df, 'xG per 90')
    tier = df['tier']
    mv_pct = mv.groupby(tier).rank(pct=True)
    xg_pct = xg.groupby(tier).rank(pct=True)
    return mv_pct - xg_pct


def _successful_through_passes_per_90(df):
    tp = _numeric_col(df, 'Through passes per 90')
    acc = _numeric_col(df, 'Accurate through passes, %')
    return tp * acc / 100


def _dribble_share_of_attacking_duels(df):
    dribbles = _numeric_col(df, 'Dribbles per 90')
    off_duels = _numeric_col(df, 'Offensive duels per 90')
    return _safe_div(dribbles, off_duels)


def _deep_cross_share(df):
    deep = _numeric_col(df, 'Deep completed crosses per 90')
    crosses = _numeric_col(df, 'Crosses per 90')
    return _safe_div(deep, crosses)


def _penalty_taker_share_of_shots(df):
    pens = _numeric_col(df, 'Penalties taken')
    shots = _numeric_col(df, 'Shots per 90')
    return _safe_div(pens, shots)


def _minutes_ratio_to_tier_median(df):
    minutes = _numeric_col(df, 'minutes')
    tier = df['tier']
    tier_median = minutes.groupby(tier).transform('median')
    return _safe_div(minutes, tier_median, positive_only=False)


def _feature_specs():
    return [
        ('xa_per_key_pass', ['xA per 90', 'Key passes per 90'], _xa_per_key_pass),
        ('shot_assist_dependence', ['Shot assists per 90', 'Shots per 90'], _shot_assist_dependence),
        ('aerial_share_of_all_duels', ['Aerial duels per 90', 'Duels per 90'], _aerial_share_of_all_duels),
        ('progressive_carry_share', ['Progressive runs per 90', 'Progressive passes per 90'], _progressive_carry_share),
        ('market_value_vs_xg_pct_gap_within_tier', ['mv_end_eur', 'xG per 90', 'tier'], _market_value_vs_xg_pct_gap_within_tier),
        ('successful_through_passes_per_90', ['Through passes per 90', 'Accurate through passes, %'], _successful_through_passes_per_90),
        ('dribble_share_of_attacking_duels', ['Dribbles per 90', 'Offensive duels per 90'], _dribble_share_of_attacking_duels),
        ('deep_cross_share', ['Deep completed crosses per 90', 'Crosses per 90'], _deep_cross_share),
        ('penalty_taker_share_of_shots', ['Penalties taken', 'Shots per 90'], _penalty_taker_share_of_shots),
        ('minutes_ratio_to_tier_median', ['minutes', 'tier'], _minutes_ratio_to_tier_median),
    ]


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    for name, base_cols, func in _feature_specs():
        if _has_columns(df, base_cols):
            out[name] = func(df).reindex(df.index)
        else:
            out[name] = np.nan
    return out