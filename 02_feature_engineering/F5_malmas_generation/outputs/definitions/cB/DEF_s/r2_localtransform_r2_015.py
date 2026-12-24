def _to_num(s):
    return pd.to_numeric(s, errors='coerce')


def _has_cols(df, cols):
    return all(c in df.columns for c in cols)


def _minutes_pct_rank_within_club_tier(df):
    m = _to_num(df['minutes'])
    return m.groupby(df['club_tier']).rank(pct=True, na_option='keep')


def _log_mv_start_z_within_club_tier(df):
    mv = _to_num(df['mv_start_eur'])
    lv = np.log(mv.where(mv > 0))
    g = lv.groupby(df['club_tier'])
    mean = g.transform('mean')
    std = g.transform('std')
    cnt = g.transform('count')
    std = std.where(cnt > 1).replace(0, np.nan)
    return (lv - mean) / std


def _successful_dribbles_per_90(df):
    d = _to_num(df['Dribbles per 90'])
    p = _to_num(df['Successful dribbles, %'])
    return d * p / 100


def _fouls_suffered_to_committed_ratio(df):
    suffered = _to_num(df['Fouls suffered per 90'])
    committed = _to_num(df['Fouls per 90'])
    return suffered / committed.where(committed > 0)


def _long_pass_length_gap(df):
    long_len = _to_num(df['Average long pass length, m'])
    avg_len = _to_num(df['Average pass length, m'])
    return long_len - avg_len


def _forward_pass_share(df):
    fwd = _to_num(df['Forward passes per 90'])
    passes = _to_num(df['Passes per 90'])
    return fwd / passes.where(passes > 0)


def _touches_in_box_pct_rank_within_tier(df):
    t = _to_num(df['Touches in box per 90'])
    return t.groupby(df['tier']).rank(pct=True, na_option='keep')


def _aerial_duels_volume_pct_rank_within_tier(df):
    a = _to_num(df['Aerial duels per 90'])
    return a.groupby(df['tier']).rank(pct=True, na_option='keep')


def derive_features(df):
    specs = [
        (['minutes', 'club_tier'], 'minutes_pct_rank_within_club_tier',
         _minutes_pct_rank_within_club_tier),
        (['mv_start_eur', 'club_tier'], 'log_mv_start_z_within_club_tier',
         _log_mv_start_z_within_club_tier),
        (['Dribbles per 90', 'Successful dribbles, %'], 'successful_dribbles_per_90',
         _successful_dribbles_per_90),
        (['Fouls suffered per 90', 'Fouls per 90'], 'fouls_suffered_to_committed_ratio',
         _fouls_suffered_to_committed_ratio),
        (['Average long pass length, m', 'Average pass length, m'], 'long_pass_length_gap',
         _long_pass_length_gap),
        (['Forward passes per 90', 'Passes per 90'], 'forward_pass_share',
         _forward_pass_share),
        (['Touches in box per 90', 'tier'], 'touches_in_box_pct_rank_within_tier',
         _touches_in_box_pct_rank_within_tier),
        (['Aerial duels per 90', 'tier'], 'aerial_duels_volume_pct_rank_within_tier',
         _aerial_duels_volume_pct_rank_within_tier),
    ]

    data = {}
    for required, name, func in specs:
        if not _has_cols(df, required):
            continue
        data[name] = pd.Series(func(df), index=df.index, name=name)

    if not data:
        return pd.DataFrame(index=df.index)

    return pd.DataFrame(data, index=df.index)