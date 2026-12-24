def _numeric_series(df, col):
    return pd.to_numeric(df[col], errors='coerce').astype(float)


def _columns_present(df, cols):
    return all(c in df.columns for c in cols)


def _aerial_target_profile_flag(df):
    a = _numeric_series(df, 'Aerial duels per 90')
    w = _numeric_series(df, 'Aerial duels won, %')
    valid = a.notna() & w.notna()
    flag = ((a >= 7.14) & (w >= 40)).astype(float)
    return flag.where(valid)


def _cold_shooter_flag(df):
    s = _numeric_series(df, 'Shots per 90')
    g = _numeric_series(df, 'Non-penalty goals per 90')
    valid = s.notna() & g.notna()
    flag = ((s >= 1.82) & (g == 0)).astype(float)
    return flag.where(valid)


def _deep_completion_to_box_touch_ratio(df):
    d = _numeric_series(df, 'Deep completions per 90')
    t = _numeric_series(df, 'Touches in box per 90')
    valid = d.notna() & t.notna() & (t > 0)
    denom = t.where(t > 0)
    return (d / denom).where(valid)


def _box_pass_accuracy_gated(df):
    acc = _numeric_series(df, 'Accurate passes to penalty area, %')
    p = _numeric_series(df, 'Passes to penalty area per 90')
    return acc.where(p >= 2.5)


def _crossing_accuracy_gated(df):
    acc = _numeric_series(df, 'Accurate crosses, %')
    c = _numeric_series(df, 'Crosses per 90')
    return acc.where(c >= 2.29)


def _fouls_drawn_share(df):
    fs = _numeric_series(df, 'Fouls suffered per 90')
    fc = _numeric_series(df, 'Fouls per 90')
    total = fs + fc
    valid = total.notna() & (total > 0)
    denom = total.where(total > 0)
    return (fs / denom).where(valid)


def _pre_assist_chain_share(df):
    a2 = _numeric_series(df, 'Second assists per 90')
    a3 = _numeric_series(df, 'Third assists per 90')
    a1 = _numeric_series(df, 'Assists per 90')
    total = a2 + a3 + a1
    valid = total.notna() & (total > 0)
    denom = total.where(total > 0)
    return ((a2 + a3) / denom).where(valid)


def _elite_progressive_pass_accuracy_gated(df):
    acc = _numeric_series(df, 'Accurate progressive passes, %')
    p = _numeric_series(df, 'Progressive passes per 90')
    return acc.where(p >= 4.12)


def derive_features(df):
    feature_specs = [
        (
            'aerial_target_profile_flag',
            ['Aerial duels per 90', 'Aerial duels won, %'],
            _aerial_target_profile_flag,
        ),
        (
            'cold_shooter_flag',
            ['Shots per 90', 'Non-penalty goals per 90'],
            _cold_shooter_flag,
        ),
        (
            'deep_completion_to_box_touch_ratio',
            ['Deep completions per 90', 'Touches in box per 90'],
            _deep_completion_to_box_touch_ratio,
        ),
        (
            'box_pass_accuracy_gated',
            ['Accurate passes to penalty area, %', 'Passes to penalty area per 90'],
            _box_pass_accuracy_gated,
        ),
        (
            'crossing_accuracy_gated',
            ['Crosses per 90', 'Accurate crosses, %'],
            _crossing_accuracy_gated,
        ),
        (
            'fouls_drawn_share',
            ['Fouls suffered per 90', 'Fouls per 90'],
            _fouls_drawn_share,
        ),
        (
            'pre_assist_chain_share',
            ['Second assists per 90', 'Third assists per 90', 'Assists per 90'],
            _pre_assist_chain_share,
        ),
        (
            'elite_progressive_pass_accuracy_gated',
            ['Accurate progressive passes, %', 'Progressive passes per 90'],
            _elite_progressive_pass_accuracy_gated,
        ),
    ]

    result = {}
    for name, required_cols, func in feature_specs:
        if not _columns_present(df, required_cols):
            continue
        result[name] = func(df)

    return pd.DataFrame(result, index=df.index)