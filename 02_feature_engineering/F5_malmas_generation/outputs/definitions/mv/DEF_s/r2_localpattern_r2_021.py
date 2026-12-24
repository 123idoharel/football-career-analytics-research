def _numeric_col(df, name):
    if name not in df.columns:
        return None
    return pd.to_numeric(df[name], errors='coerce')


def _group_z(values, groups):
    grp_mean = values.groupby(groups).transform('mean')
    grp_std = values.groupby(groups).transform('std')
    grp_std = grp_std.where(grp_std > 0)
    return (values - grp_mean) / grp_std


def _safe_ratio(numerator, denominator):
    denominator = denominator.where(denominator > 0)
    return numerator / denominator


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    def nan_series():
        return pd.Series(np.nan, index=df.index, dtype='float64')

    # Successful defensive actions per 90 -> z within club_tier
    sda = _numeric_col(df, 'Successful defensive actions per 90')
    club_tier = df['club_tier'] if 'club_tier' in df.columns else None
    if sda is not None and club_tier is not None:
        out['defensive_output_z_within_club_tier'] = _group_z(sda, club_tier)
    else:
        out['defensive_output_z_within_club_tier'] = nan_series()

    # Aerial duels won, % -> z within tier
    awp = _numeric_col(df, 'Aerial duels won, %')
    tier = df['tier'] if 'tier' in df.columns else None
    if awp is not None and tier is not None:
        out['aerial_duel_win_z_within_tier'] = _group_z(awp, tier)
    else:
        out['aerial_duel_win_z_within_tier'] = nan_series()

    # Aerial share of duels
    aer = _numeric_col(df, 'Aerial duels per 90')
    duels = _numeric_col(df, 'Duels per 90')
    if aer is not None and duels is not None:
        out['aerial_share_of_duels'] = _safe_ratio(aer, duels)
    else:
        out['aerial_share_of_duels'] = nan_series()

    # Forward pass share
    fwd = _numeric_col(df, 'Forward passes per 90')
    passes = _numeric_col(df, 'Passes per 90')
    if fwd is not None and passes is not None:
        out['forward_pass_share'] = _safe_ratio(fwd, passes)
    else:
        out['forward_pass_share'] = nan_series()

    # Sliding tackle share of defensive actions
    slide = _numeric_col(df, 'Sliding tackles per 90')
    if slide is not None and sda is not None:
        out['sliding_tackle_share_of_defensive_actions'] = _safe_ratio(slide, sda)
    else:
        out['sliding_tackle_share_of_defensive_actions'] = nan_series()

    # Progressive runs to progressive passes ratio
    prog_runs = _numeric_col(df, 'Progressive runs per 90')
    prog_passes = _numeric_col(df, 'Progressive passes per 90')
    if prog_runs is not None and prog_passes is not None:
        out['progressive_runs_to_progressive_passes_ratio'] = _safe_ratio(prog_runs, prog_passes)
    else:
        out['progressive_runs_to_progressive_passes_ratio'] = nan_series()

    # Completed passes to final third per 90
    ft_passes = _numeric_col(df, 'Passes to final third per 90')
    ft_acc = _numeric_col(df, 'Accurate passes to final third, %')
    if ft_passes is not None and ft_acc is not None:
        out['completed_passes_to_final_third_per_90'] = ft_passes * ft_acc / 100
    else:
        out['completed_passes_to_final_third_per_90'] = nan_series()

    # Deep completions z within tier
    deep = _numeric_col(df, 'Deep completions per 90')
    if deep is not None and tier is not None:
        out['deep_completions_z_within_tier'] = _group_z(deep, tier)
    else:
        out['deep_completions_z_within_tier'] = nan_series()

    return out