def _numeric_series(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors='coerce').astype(float)


def _safe_ratio(numerator, denominator):
    denominator = denominator.where(denominator != 0)
    result = numerator / denominator
    return result.replace([np.inf, -np.inf], np.nan)


def _group_zscore(values, groups):
    grouped = values.groupby(groups)
    mean = grouped.transform('mean')
    std = grouped.transform('std')
    std = std.where((std != 0) & std.notna())
    z = (values - mean) / std
    z = z.where(groups.notna())
    return z.replace([np.inf, -np.inf], np.nan)


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. log_value_per_available_day
    mv = _numeric_series(df, 'mv_season_end_eur')
    inj = _numeric_series(df, 'inj_days_out')
    if mv is not None and inj is not None:
        available_days = 365 - inj
        valid = (mv > 0) & (available_days > 0)
        mv_valid = mv.where(valid)
        av_valid = available_days.where(valid)
        out['log_value_per_available_day'] = np.log(mv_valid) - np.log(av_valid)
    else:
        out['log_value_per_available_day'] = np.nan

    # 2. defensive_duel_win_z_within_club_tier
    duel_win = _numeric_series(df, 'Defensive duels won, %')
    if duel_win is not None and 'club_tier' in df.columns:
        club_tier = df['club_tier']
        out['defensive_duel_win_z_within_club_tier'] = _group_zscore(duel_win, club_tier)
    else:
        out['defensive_duel_win_z_within_club_tier'] = np.nan

    # 3. aerial_share_of_all_duels
    aerial = _numeric_series(df, 'Aerial duels per 90')
    duels = _numeric_series(df, 'Duels per 90')
    if aerial is not None and duels is not None:
        out['aerial_share_of_all_duels'] = _safe_ratio(aerial, duels.where(duels > 0))
    else:
        out['aerial_share_of_all_duels'] = np.nan

    # 4. long_ball_reception_to_launch_ratio
    recv_long = _numeric_series(df, 'Received long passes per 90')
    long_pass = _numeric_series(df, 'Long passes per 90')
    if recv_long is not None and long_pass is not None:
        out['long_ball_reception_to_launch_ratio'] = _safe_ratio(
            recv_long, long_pass.where(long_pass > 0))
    else:
        out['long_ball_reception_to_launch_ratio'] = np.nan

    # 5. successful_final_third_passes_per_90
    ft_passes = _numeric_series(df, 'Passes to final third per 90')
    ft_acc = _numeric_series(df, 'Accurate passes to final third, %')
    if ft_passes is not None and ft_acc is not None:
        out['successful_final_third_passes_per_90'] = ft_passes * ft_acc / 100
    else:
        out['successful_final_third_passes_per_90'] = np.nan

    # 6. long_vs_short_pass_accuracy_gap
    acc_long = _numeric_series(df, 'Accurate long passes, %')
    acc_short = _numeric_series(df, 'Accurate short / medium passes, %')
    if acc_long is not None and acc_short is not None:
        out['long_vs_short_pass_accuracy_gap'] = acc_long - acc_short
    else:
        out['long_vs_short_pass_accuracy_gap'] = np.nan

    # 7. pass_volume_z_within_tier
    passes = _numeric_series(df, 'Passes per 90')
    if passes is not None and 'tier' in df.columns:
        out['pass_volume_z_within_tier'] = _group_zscore(passes, df['tier'])
    else:
        out['pass_volume_z_within_tier'] = np.nan

    # 8. offensive_duels_won_per_90
    off_duels = _numeric_series(df, 'Offensive duels per 90')
    off_won_pct = _numeric_series(df, 'Offensive duels won, %')
    if off_duels is not None and off_won_pct is not None:
        out['offensive_duels_won_per_90'] = off_duels * off_won_pct / 100
    else:
        out['offensive_duels_won_per_90'] = np.nan

    # 9. long_to_overall_pass_length_ratio
    long_len = _numeric_series(df, 'Average long pass length, m')
    avg_len = _numeric_series(df, 'Average pass length, m')
    if long_len is not None and avg_len is not None:
        out['long_to_overall_pass_length_ratio'] = _safe_ratio(
            long_len, avg_len.where(avg_len > 0))
    else:
        out['long_to_overall_pass_length_ratio'] = np.nan

    # 10. interception_share_of_successful_defending
    interceptions = _numeric_series(df, 'Interceptions per 90')
    succ_def = _numeric_series(df, 'Successful defensive actions per 90')
    if interceptions is not None and succ_def is not None:
        out['interception_share_of_successful_defending'] = _safe_ratio(
            interceptions, succ_def.where(succ_def > 0))
    else:
        out['interception_share_of_successful_defending'] = np.nan

    return out