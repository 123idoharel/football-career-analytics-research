def _find_col(df, must, exclude=()):
    best = None
    for c in df.columns:
        n = str(c).lower()
        if all(m in n for m in must) and not any(e in n for e in exclude):
            if best is None or len(str(c)) < len(str(best)):
                best = c
    return best


def _pick(df, *specs):
    for must, exclude in specs:
        col = _find_col(df, must, exclude)
        if col is not None:
            return col
    return None


def _numeric(df, *specs):
    col = _pick(df, *specs)
    if col is None:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[col], errors='coerce')


def _keys(df, *specs):
    col = _pick(df, *specs)
    if col is None:
        return pd.Series(np.nan, index=df.index, dtype=object)
    return df[col]


def _group_zscore(values, keys):
    g = values.groupby(keys)
    mean = g.transform('mean')
    std = g.transform('std')
    cnt = g.transform('count')
    valid = (cnt > 1) & (std > 0)
    return (values - mean) / std.where(valid)


def _derive_features(df):
    out = {}

    mv_end = _numeric(df, (['mv', 'end'], []), (['end', 'value'], []))
    mv_start = _numeric(df, (['mv', 'start'], []), (['start', 'value'], []))
    club_tier = _keys(df, (['club', 'tier'], []))
    tier = _keys(df, (['tier'], ['club']))

    out['mv_end_pct_rank_within_club_tier'] = mv_end.groupby(club_tier).rank(
        pct=True, na_option='keep')

    prog = _numeric(df, (['progressive', 'pass'], []))
    out['progressive_passes_z_within_tier'] = _group_zscore(prog, tier)

    lp_acc = _numeric(df, (['accurate', 'long', 'pass'], ['number']),
                      (['long', 'pass'], ['number']))
    out['long_pass_accuracy_vs_club_tier_mean'] = lp_acc - lp_acc.groupby(club_tier).transform('mean')

    valid = (mv_end > 0) & (mv_start > 0)
    ratio = mv_end.where(valid) / mv_start.where(valid)
    out['valuation_change_log_ratio'] = np.log(ratio)

    fouls_suf = _numeric(df, (['foul', 'suffer'], []), (['foul', 'drawn'], []))
    fouls_com = _numeric(df, (['foul'], ['suffer', 'drawn', 'won']))
    out['fouls_drawn_to_committed_ratio'] = fouls_suf / fouls_com.where(fouls_com > 0)

    inj_max = _numeric(df, (['inj', 'max'], []), (['max', 'day'], ['duel']))
    inj_out = _numeric(df, (['inj', 'out'], []), (['day', 'out'], ['duel']))
    out['injury_concentration_share'] = inj_max / inj_out.where(inj_out > 0)

    aerial = _numeric(df, (['aerial', '90'], ['won', 'win', '%']),
                      (['aerial'], ['won', 'win', '%', 'pct']))
    duels = _numeric(df, (['duel', '90'], ['aerial', 'won', '%']),
                     (['duel'], ['aerial', 'won', '%', 'pct']))
    out['aerial_share_of_all_duels'] = aerial / duels.where(duels > 0)

    aerial_win = _numeric(df, (['aerial', 'won'], []), (['aerial', 'win'], []))
    out['aerial_win_z_within_club_tier'] = _group_zscore(aerial_win, club_tier)

    return pd.DataFrame(out, index=df.index)


def derive_features(df):
    return _derive_features(df)