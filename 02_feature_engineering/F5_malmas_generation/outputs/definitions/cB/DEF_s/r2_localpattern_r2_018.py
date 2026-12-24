def _norm(name):
    return ''.join(ch for ch in str(name).lower() if ch.isalnum())


def _resolve(df, *candidates):
    lookup = {}
    for c in df.columns:
        lookup.setdefault(_norm(c), c)
    for cand in candidates:
        key = _norm(cand)
        if key in lookup:
            return lookup[key]
    return None


def _numeric_series(df, *candidates):
    col = _resolve(df, *candidates)
    if col is None:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[col], errors='coerce')


def _group_keys(df, *candidates):
    col = _resolve(df, *candidates)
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

    mv_end = _numeric_series(df, 'mv_end_eur')
    mv_start = _numeric_series(df, 'mv_start_eur')
    club_tier = _group_keys(df, 'club_tier')
    tier = _group_keys(df, 'tier')

    # 1. Percentile rank of end-of-season market value within club tier
    out['mv_end_pct_rank_within_club_tier'] = mv_end.groupby(club_tier).rank(
        pct=True, na_option='keep')

    # 2. Z-score of progressive passes per 90 within league tier
    prog = _numeric_series(df, 'Progressive passes per 90')
    out['progressive_passes_z_within_tier'] = _group_zscore(prog, tier)

    # 3. Long-pass accuracy minus club tier mean
    lp_acc = _numeric_series(df, 'Accurate long passes, %')
    out['long_pass_accuracy_vs_club_tier_mean'] = lp_acc - lp_acc.groupby(club_tier).transform('mean')

    # 4. Log ratio of end over start market value (positive values only)
    valid = (mv_end > 0) & (mv_start > 0)
    ratio = mv_end.where(valid) / mv_start.where(valid)
    out['valuation_change_log_ratio'] = np.log(ratio)

    # 5. Fouls suffered per fouls committed
    fouls_suf = _numeric_series(df, 'Fouls suffered per 90')
    fouls_com = _numeric_series(df, 'Fouls per 90')
    out['fouls_drawn_to_committed_ratio'] = fouls_suf / fouls_com.where(fouls_com > 0)

    # 6. Share of days out from the longest single injury
    inj_max = _numeric_series(df, 'inj_max_days')
    inj_out = _numeric_series(df, 'inj_days_out')
    out['injury_concentration_share'] = inj_max / inj_out.where(inj_out > 0)

    # 7. Share of aerial duels among all duels
    aerial = _numeric_series(df, 'Aerial duels per 90')
    duels = _numeric_series(df, 'Duels per 90')
    out['aerial_share_of_all_duels'] = aerial / duels.where(duels > 0)

    # 8. Z-score of aerial duel win rate within club tier
    aerial_win = _numeric_series(df, 'Aerial duels won, %')
    out['aerial_win_z_within_club_tier'] = _group_zscore(aerial_win, club_tier)

    return pd.DataFrame(out, index=df.index)


def derive_features(df):
    return _derive_features(df)