def _norm_name(s):
    return ' '.join(str(s).lower().replace('_', ' ').split())


def _resolve_col(df, candidates):
    lookup = {}
    for c in df.columns:
        lookup.setdefault(_norm_name(c), c)
    for cand in candidates:
        key = _norm_name(cand)
        if key in lookup:
            return lookup[key]
    return None


def _get_num(df, candidates):
    col = _resolve_col(df, candidates)
    if col is None:
        return None
    return pd.to_numeric(df[col], errors='coerce')


def _get_cat(df, candidates):
    col = _resolve_col(df, candidates)
    if col is None:
        return None
    return df[col]


def _safe_div(num, den, positive_only=True):
    den = den.where(den > 0) if positive_only else den.where(den != 0)
    return num / den


def _xa_per_key_pass(df):
    xa = _get_num(df, ['xA per 90'])
    kp = _get_num(df, ['Key passes per 90'])
    if xa is None or kp is None:
        return None
    return _safe_div(xa, kp)


def _shot_assist_dependence(df):
    sa = _get_num(df, ['Shot assists per 90', 'Shot assists/90'])
    shots = _get_num(df, ['Shots per 90'])
    if sa is None or shots is None:
        return None
    return _safe_div(sa, shots)


def _aerial_share_of_all_duels(df):
    aerial = _get_num(df, ['Aerial duels per 90'])
    duels = _get_num(df, ['Duels per 90'])
    if aerial is None or duels is None:
        return None
    return _safe_div(aerial, duels)


def _progressive_carry_share(df):
    runs = _get_num(df, ['Progressive runs per 90', 'Progressive runs/90'])
    passes = _get_num(df, ['Progressive passes per 90', 'Progressive passes/90'])
    if runs is None or passes is None:
        return None
    total = runs + passes
    return _safe_div(runs, total)


def _market_value_vs_xg_pct_gap_within_tier(df):
    mv = _get_num(df, ['mv_end_eur'])
    xg = _get_num(df, ['xG per 90'])
    tier = _get_cat(df, ['tier'])
    if mv is None or xg is None or tier is None:
        return None
    mv_pct = mv.groupby(tier).rank(pct=True)
    xg_pct = xg.groupby(tier).rank(pct=True)
    return mv_pct - xg_pct


def _successful_through_passes_per_90(df):
    tp = _get_num(df, ['Through passes per 90'])
    acc = _get_num(df, ['Accurate through passes, %', 'Accurate through passes %'])
    if tp is None or acc is None:
        return None
    return tp * acc / 100


def _dribble_share_of_attacking_duels(df):
    dribbles = _get_num(df, ['Dribbles per 90'])
    off_duels = _get_num(df, ['Offensive duels per 90'])
    if dribbles is None or off_duels is None:
        return None
    return _safe_div(dribbles, off_duels)


def _deep_cross_share(df):
    deep = _get_num(df, ['Deep completed crosses per 90'])
    crosses = _get_num(df, ['Crosses per 90'])
    if deep is None or crosses is None:
        return None
    return _safe_div(deep, crosses)


def _penalty_taker_share_of_shots(df):
    pens = _get_num(df, ['Penalties taken'])
    shots = _get_num(df, ['Shots per 90'])
    if pens is None or shots is None:
        return None
    return _safe_div(pens, shots)


def _minutes_ratio_to_tier_median(df):
    minutes = _get_num(df, ['minutes', 'Minutes played', 'Minutes'])
    tier = _get_cat(df, ['tier'])
    if minutes is None or tier is None:
        return None
    tier_median = minutes.groupby(tier).transform('median')
    return _safe_div(minutes, tier_median, positive_only=False)


def _feature_specs():
    return [
        ('xa_per_key_pass', _xa_per_key_pass),
        ('shot_assist_dependence', _shot_assist_dependence),
        ('aerial_share_of_all_duels', _aerial_share_of_all_duels),
        ('progressive_carry_share', _progressive_carry_share),
        ('market_value_vs_xg_pct_gap_within_tier', _market_value_vs_xg_pct_gap_within_tier),
        ('successful_through_passes_per_90', _successful_through_passes_per_90),
        ('dribble_share_of_attacking_duels', _dribble_share_of_attacking_duels),
        ('deep_cross_share', _deep_cross_share),
        ('penalty_taker_share_of_shots', _penalty_taker_share_of_shots),
        ('minutes_ratio_to_tier_median', _minutes_ratio_to_tier_median),
    ]


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    for name, func in _feature_specs():
        result = func(df)
        if result is None:
            out[name] = np.nan
        else:
            out[name] = pd.Series(result, index=df.index).astype(float)
    return out