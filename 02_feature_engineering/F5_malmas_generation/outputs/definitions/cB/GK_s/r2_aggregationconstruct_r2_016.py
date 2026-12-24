def _numeric_col(df, name):
    if name not in df.columns:
        return None
    return pd.to_numeric(df[name], errors='coerce')


def _tier_deviation(df, value_col):
    values = _numeric_col(df, value_col)
    if values is None or 'tier' not in df.columns:
        return None
    tier_median = values.groupby(df['tier']).transform('median')
    return values - tier_median


def _safe_ratio(numerator, denominator):
    if numerator is None or denominator is None:
        return None
    return numerator / denominator.where(denominator > 0)


def derive_goalkeeper_features(df):
    out = pd.DataFrame(index=df.index)

    # aerial_duels_per_90_tier_deviation
    feat = _tier_deviation(df, 'Aerial duels per 90')
    out['aerial_duels_per_90_tier_deviation'] = feat if feat is not None else np.nan

    # completed_long_passes_per_90
    lp = _numeric_col(df, 'Long passes per 90')
    lp_acc = _numeric_col(df, 'Accurate long passes, %')
    if lp is not None and lp_acc is not None:
        out['completed_long_passes_per_90'] = lp * lp_acc / 100
    else:
        out['completed_long_passes_per_90'] = np.nan

    # clean_sheets_per_goal_conceded
    cs = _numeric_col(df, 'clean_sheet_rate')
    conceded = _numeric_col(df, 'Conceded goals per 90')
    if cs is not None and conceded is not None:
        out['clean_sheets_per_goal_conceded'] = _safe_ratio(
            cs, conceded.where(conceded > 0)
        )
    else:
        out['clean_sheets_per_goal_conceded'] = np.nan

    # market_value_per_appearance
    mv = _numeric_col(df, 'mv_end_eur')
    matches = _numeric_col(df, 'matches')
    if mv is not None and matches is not None:
        out['market_value_per_appearance'] = _safe_ratio(mv, matches)
    else:
        out['market_value_per_appearance'] = np.nan

    # age_relative_to_tier_median
    feat = _tier_deviation(df, 'age')
    out['age_relative_to_tier_median'] = feat if feat is not None else np.nan

    # aerial_win_pct_tier_deviation
    feat = _tier_deviation(df, 'Aerial duels won, %')
    out['aerial_win_pct_tier_deviation'] = feat if feat is not None else np.nan

    # forward_pass_share_of_passes
    fwd = _numeric_col(df, 'Forward passes per 90')
    passes = _numeric_col(df, 'Passes per 90')
    if fwd is not None and passes is not None:
        out['forward_pass_share_of_passes'] = _safe_ratio(fwd, passes)
    else:
        out['forward_pass_share_of_passes'] = np.nan

    # pass_volume_tier_deviation
    feat = _tier_deviation(df, 'Passes per 90')
    out['pass_volume_tier_deviation'] = feat if feat is not None else np.nan

    # injury_spells_per_appearance
    inj = _numeric_col(df, 'inj_count')
    if inj is not None and matches is not None:
        out['injury_spells_per_appearance'] = _safe_ratio(inj, matches)
    else:
        out['injury_spells_per_appearance'] = np.nan

    return out