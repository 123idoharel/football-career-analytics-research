def _numeric_col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors='coerce')
    return pd.Series(np.nan, index=df.index, dtype=float)


def _group_key(df, name):
    if name in df.columns:
        return df[name]
    return pd.Series(np.nan, index=df.index, dtype=object)


def _group_zscore(values, keys):
    g = values.groupby(keys)
    mean = g.transform('mean')
    std = g.transform('std')
    cnt = g.transform('count')
    valid = (cnt > 1) & (std > 0)
    return (values - mean) / std.where(valid)


def _derive_features(df):
    out = {}

    # 1. Percentile rank of end-of-season market value within club tier
    mv_end = _numeric_col(df, 'mv_end_eur')
    club_tier = _group_key(df, 'club_tier')
    if 'mv_end_eur' in df.columns and 'club_tier' in df.columns:
        out['mv_end_pct_rank_within_club_tier'] = mv_end.groupby(club_tier).rank(
            pct=True, na_option='keep')
    else:
        out['mv_end_pct_rank_within_club_tier'] = pd.Series(np.nan, index=df.index, dtype=float)

    # 2. Z-score of progressive passes per 90 within league tier
    prog = _numeric_col(df, 'Progressive passes per 90')
    tier = _group_key(df, 'tier')
    if 'Progressive passes per 90' in df.columns and 'tier' in df.columns:
        out['progressive_passes_z_within_tier'] = _group_zscore(prog, tier)
    else:
        out['progressive_passes_z_within_tier'] = pd.Series(np.nan, index=df.index, dtype=float)

    # 3. Long-pass accuracy minus club tier mean
    lp_acc = _numeric_col(df, 'Accurate long passes, %')
    if 'Accurate long passes, %' in df.columns and 'club_tier' in df.columns:
        out['long_pass_accuracy_vs_club_tier_mean'] = lp_acc - lp_acc.groupby(club_tier).transform('mean')
    else:
        out['long_pass_accuracy_vs_club_tier_mean'] = pd.Series(np.nan, index=df.index, dtype=float)

    # 4. Log ratio of end over start market value (positive values only)
    mv_start = _numeric_col(df, 'mv_start_eur')
    if 'mv_start_eur' in df.columns and 'mv_end_eur' in df.columns:
        valid = (mv_end > 0) & (mv_start > 0)
        ratio = mv_end.where(valid) / mv_start.where(valid)
        out['valuation_change_log_ratio'] = np.log(ratio)
    else:
        out['valuation_change_log_ratio'] = pd.Series(np.nan, index=df.index, dtype=float)

    # 5. Fouls suffered per fouls committed
    fouls_suf = _numeric_col(df, 'Fouls suffered per 90')
    fouls_com = _numeric_col(df, 'Fouls per 90')
    if 'Fouls suffered per 90' in df.columns and 'Fouls per 90' in df.columns:
        out['fouls_drawn_to_committed_ratio'] = fouls_suf / fouls_com.where(fouls_com > 0)
    else:
        out['fouls_drawn_to_committed_ratio'] = pd.Series(np.nan, index=df.index, dtype=float)

    # 6. Share of days out from the longest single injury
    inj_max = _numeric_col(df, 'inj_max_days')
    inj_out = _numeric_col(df, 'inj_days_out')
    if 'inj_max_days' in df.columns and 'inj_days_out' in df.columns:
        out['injury_concentration_share'] = inj_max / inj_out.where(inj_out > 0)
    else:
        out['injury_concentration_share'] = pd.Series(np.nan, index=df.index, dtype=float)

    # 7. Share of aerial duels among all duels
    aerial = _numeric_col(df, 'Aerial duels per 90')
    duels = _numeric_col(df, 'Duels per 90')
    if 'Aerial duels per 90' in df.columns and 'Duels per 90' in df.columns:
        out['aerial_share_of_all_duels'] = aerial / duels.where(duels > 0)
    else:
        out['aerial_share_of_all_duels'] = pd.Series(np.nan, index=df.index, dtype=float)

    # 8. Z-score of aerial duel win rate within club tier
    aerial_win = _numeric_col(df, 'Aerial duels won, %')
    if 'Aerial duels won, %' in df.columns and 'club_tier' in df.columns:
        out['aerial_win_z_within_club_tier'] = _group_zscore(aerial_win, club_tier)
    else:
        out['aerial_win_z_within_club_tier'] = pd.Series(np.nan, index=df.index, dtype=float)

    return pd.DataFrame(out, index=df.index)


def derive_features(df):
    return _derive_features(df)