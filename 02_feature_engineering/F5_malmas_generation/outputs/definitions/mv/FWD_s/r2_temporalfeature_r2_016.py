def _num(df, col):
    return pd.to_numeric(df[col], errors='coerce').astype(float)


def _has_cols(df, cols):
    return all(c in df.columns for c in cols)


def _clean_inf(s):
    return s.replace([np.inf, -np.inf], np.nan)


def _penalty_goal_share(df):
    goals = _num(df, 'Goals per 90')
    np_goals = _num(df, 'Non-penalty goals per 90')
    ratio = (goals - np_goals) / goals
    return _clean_inf(ratio.where(goals > 0))


def _headed_goal_share(df):
    goals = _num(df, 'Goals per 90')
    head = _num(df, 'Head goals per 90')
    ratio = head / goals
    return _clean_inf(ratio.where(goals > 0))


def _successful_progressive_passes_per90(df):
    volume = _num(df, 'Progressive passes per 90')
    acc = _num(df, 'Accurate progressive passes, %')
    return volume * acc / 100


def _successful_final_third_passes_per90(df):
    volume = _num(df, 'Passes to final third per 90')
    acc = _num(df, 'Accurate passes to final third, %')
    return volume * acc / 100


def _defensive_duels_won_per90(df):
    volume = _num(df, 'Defensive duels per 90')
    won = _num(df, 'Defensive duels won, %')
    return volume * won / 100


def _pre_assist_involvement_per90(df):
    second = _num(df, 'Second assists per 90')
    third = _num(df, 'Third assists per 90')
    return second + third


def _direct_play_ratio(df):
    long_p = _num(df, 'Long passes per 90')
    passes = _num(df, 'Passes per 90')
    ratio = long_p / passes
    return _clean_inf(ratio.where(passes > 0))


def _box_touches_z_within_tier_age(df):
    x = _num(df, 'Touches in box per 90')
    tier = df['tier']
    age = df['age']
    grouper = [tier, age]
    g = x.groupby(grouper)
    grp_mean = g.transform('mean')
    grp_std = g.transform('std')
    grp_count = g.transform('count')
    valid = (grp_count >= 5) & (grp_std > 0) & x.notna()
    z = (x - grp_mean) / grp_std
    return _clean_inf(z.where(valid))


def _injury_days_per_match(df):
    inj = _num(df, 'inj_days_out')
    matches = _num(df, 'matches')
    ratio = inj / matches
    return _clean_inf(ratio.where(matches > 0))


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    specs = [
        ('penalty_goal_share',
         ['Goals per 90', 'Non-penalty goals per 90'],
         _penalty_goal_share),
        ('headed_goal_share',
         ['Head goals per 90', 'Goals per 90'],
         _headed_goal_share),
        ('successful_progressive_passes_per90',
         ['Progressive passes per 90', 'Accurate progressive passes, %'],
         _successful_progressive_passes_per90),
        ('successful_final_third_passes_per90',
         ['Passes to final third per 90', 'Accurate passes to final third, %'],
         _successful_final_third_passes_per90),
        ('defensive_duels_won_per90',
         ['Defensive duels per 90', 'Defensive duels won, %'],
         _defensive_duels_won_per90),
        ('pre_assist_involvement_per90',
         ['Second assists per 90', 'Third assists per 90'],
         _pre_assist_involvement_per90),
        ('direct_play_ratio',
         ['Long passes per 90', 'Passes per 90'],
         _direct_play_ratio),
        ('box_touches_z_within_tier_age',
         ['Touches in box per 90', 'tier', 'age'],
         _box_touches_z_within_tier_age),
        ('injury_days_per_match',
         ['inj_days_out', 'matches'],
         _injury_days_per_match),
    ]

    for name, required, func in specs:
        if _has_cols(df, required):
            out[name] = func(df).reindex(df.index)
        else:
            out[name] = np.nan

    return out