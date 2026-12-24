def _col_or_nan(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors='coerce')
    return pd.Series(np.nan, index=df.index, dtype=float)


def _has_cols(df, cols):
    return all(c in df.columns for c in cols)


def _group_zscore(values, groups):
    grp = values.groupby(groups)
    mean = grp.transform('mean')
    sd = grp.transform('std')
    z = (values - mean) / sd.where(sd > 0)
    return z.replace([np.inf, -np.inf], np.nan)


def _safe_ratio(num, den):
    den_clean = den.where((den > 0) & np.isfinite(den))
    out = num / den_clean
    return out.where(np.isfinite(num) & np.isfinite(den_clean))


def derive_features(df):
    out = {}

    # log_mv_start_tier_zscore
    if _has_cols(df, ['mv_start_eur', 'tier']):
        mv = _col_or_nan(df, 'mv_start_eur')
        log_v = np.log(mv.where(mv > 0))
        out['log_mv_start_tier_zscore'] = _group_zscore(log_v, df['tier'])
    else:
        out['log_mv_start_tier_zscore'] = pd.Series(np.nan, index=df.index, dtype=float)

    # minutes_tier_zscore
    if _has_cols(df, ['minutes', 'tier']):
        minutes = _col_or_nan(df, 'minutes')
        out['minutes_tier_zscore'] = _group_zscore(minutes, df['tier'])
    else:
        out['minutes_tier_zscore'] = pd.Series(np.nan, index=df.index, dtype=float)

    # defensive_to_progressive_ratio
    if _has_cols(df, ['Successful defensive actions per 90', 'Progressive passes per 90']):
        num = _col_or_nan(df, 'Successful defensive actions per 90')
        den = _col_or_nan(df, 'Progressive passes per 90')
        out['defensive_to_progressive_ratio'] = _safe_ratio(num, den)
    else:
        out['defensive_to_progressive_ratio'] = pd.Series(np.nan, index=df.index, dtype=float)

    # aerial_share_of_duel_workload
    if _has_cols(df, ['Aerial duels per 90', 'Duels per 90']):
        num = _col_or_nan(df, 'Aerial duels per 90')
        den = _col_or_nan(df, 'Duels per 90')
        out['aerial_share_of_duel_workload'] = _safe_ratio(num, den)
    else:
        out['aerial_share_of_duel_workload'] = pd.Series(np.nan, index=df.index, dtype=float)

    # completed_progressive_passes_per_90
    if _has_cols(df, ['Progressive passes per 90', 'Accurate progressive passes, %']):
        prog = _col_or_nan(df, 'Progressive passes per 90')
        acc = _col_or_nan(df, 'Accurate progressive passes, %')
        val = prog * acc / 100.0
        out['completed_progressive_passes_per_90'] = val.where(np.isfinite(prog) & np.isfinite(acc))
    else:
        out['completed_progressive_passes_per_90'] = pd.Series(np.nan, index=df.index, dtype=float)

    # pass_accuracy_club_tier_zscore
    if _has_cols(df, ['Accurate passes, %', 'club_tier']):
        acc_pass = _col_or_nan(df, 'Accurate passes, %')
        out['pass_accuracy_club_tier_zscore'] = _group_zscore(acc_pass, df['club_tier'])
    else:
        out['pass_accuracy_club_tier_zscore'] = pd.Series(np.nan, index=df.index, dtype=float)

    # shot_block_share_of_defensive_actions
    if _has_cols(df, ['Shots blocked per 90', 'Successful defensive actions per 90']):
        num = _col_or_nan(df, 'Shots blocked per 90')
        den = _col_or_nan(df, 'Successful defensive actions per 90')
        out['shot_block_share_of_defensive_actions'] = _safe_ratio(num, den)
    else:
        out['shot_block_share_of_defensive_actions'] = pd.Series(np.nan, index=df.index, dtype=float)

    # long_pass_share_of_passing
    if _has_cols(df, ['Long passes per 90', 'Passes per 90']):
        num = _col_or_nan(df, 'Long passes per 90')
        den = _col_or_nan(df, 'Passes per 90')
        out['long_pass_share_of_passing'] = _safe_ratio(num, den)
    else:
        out['long_pass_share_of_passing'] = pd.Series(np.nan, index=df.index, dtype=float)

    # yellow_cards_per_foul
    if _has_cols(df, ['Yellow cards per 90', 'Fouls per 90']):
        num = _col_or_nan(df, 'Yellow cards per 90')
        den = _col_or_nan(df, 'Fouls per 90')
        out['yellow_cards_per_foul'] = _safe_ratio(num, den)
    else:
        out['yellow_cards_per_foul'] = pd.Series(np.nan, index=df.index, dtype=float)

    return pd.DataFrame(out, index=df.index)