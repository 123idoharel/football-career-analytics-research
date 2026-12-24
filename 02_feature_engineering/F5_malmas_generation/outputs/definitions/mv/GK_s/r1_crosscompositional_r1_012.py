def _safe_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors='coerce')


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype='float64')


def _positive_log(values):
    return np.log(values.where(values > 0))


def _group_z(values, groups):
    grp = values.groupby(groups)
    mean = grp.transform('mean')
    std = grp.transform('std').replace(0, np.nan)
    z = (values - mean) / std
    return z.where(groups.notna())


def _ratio(numer, denom):
    safe_denom = denom.where(denom > 0)
    return numer / safe_denom


def derive_goalkeeper_features(df):
    out = {}

    # 1. tier_relative_valuation_momentum
    end_v = _safe_numeric(df, 'mv_season_end_eur')
    start_v = _safe_numeric(df, 'mv_season_start_eur')
    tier = df['tier'] if 'tier' in df.columns else None
    if end_v is None or start_v is None or tier is None:
        out['tier_relative_valuation_momentum'] = _nan_series(df)
    else:
        mom = _positive_log(end_v) - _positive_log(start_v)
        tier_median = mom.groupby(tier).transform('median')
        result = mom - tier_median
        out['tier_relative_valuation_momentum'] = result.where(tier.notna())

    # 2. club_tier_relative_log_valuation_z
    club_tier = df['club_tier'] if 'club_tier' in df.columns else None
    if end_v is None or club_tier is None:
        out['club_tier_relative_log_valuation_z'] = _nan_series(df)
    else:
        lv = _positive_log(end_v)
        out['club_tier_relative_log_valuation_z'] = _group_z(lv, club_tier)

    # 3. injury_recurrence_per_1000_minutes
    inj = _safe_numeric(df, 'inj_count')
    minutes = _safe_numeric(df, 'minutes')
    if inj is None or minutes is None:
        out['injury_recurrence_per_1000_minutes'] = _nan_series(df)
    else:
        out['injury_recurrence_per_1000_minutes'] = _ratio(inj * 1000, minutes)

    # 4. forward_pass_share_of_distribution
    fwd = _safe_numeric(df, 'Forward passes per 90')
    passes = _safe_numeric(df, 'Passes per 90')
    if fwd is None or passes is None:
        out['forward_pass_share_of_distribution'] = _nan_series(df)
    else:
        out['forward_pass_share_of_distribution'] = _ratio(fwd, passes)

    # 5. long_vs_short_pass_accuracy_gap
    long_acc = _safe_numeric(df, 'Accurate long passes, %')
    short_acc = _safe_numeric(df, 'Accurate short / medium passes, %')
    if long_acc is None or short_acc is None:
        out['long_vs_short_pass_accuracy_gap'] = _nan_series(df)
    else:
        out['long_vs_short_pass_accuracy_gap'] = long_acc - short_acc

    # 6. long_pass_distance_volume
    long_per90 = _safe_numeric(df, 'Long passes per 90')
    long_len = _safe_numeric(df, 'Average long pass length, m')
    if long_per90 is None or long_len is None:
        out['long_pass_distance_volume'] = _nan_series(df)
    else:
        out['long_pass_distance_volume'] = long_per90 * long_len

    # 7. aerial_duels_won_per_90
    aerial_vol = _safe_numeric(df, 'Aerial duels per 90')
    aerial_win = _safe_numeric(df, 'Aerial duels won, %')
    if aerial_vol is None or aerial_win is None:
        out['aerial_duels_won_per_90'] = _nan_series(df)
    else:
        out['aerial_duels_won_per_90'] = aerial_vol * aerial_win / 100

    # 8. shot_workload_club_tier_z
    shots = _safe_numeric(df, 'Shots against per 90')
    if shots is None or club_tier is None:
        out['shot_workload_club_tier_z'] = _nan_series(df)
    else:
        out['shot_workload_club_tier_z'] = _group_z(shots, club_tier)

    # 9. defensive_actions_per_shot_faced
    def_actions = _safe_numeric(df, 'Successful defensive actions per 90')
    if def_actions is None or shots is None:
        out['defensive_actions_per_shot_faced'] = _nan_series(df)
    else:
        out['defensive_actions_per_shot_faced'] = _ratio(def_actions, shots)

    result = pd.DataFrame(
        {k: pd.Series(v, index=df.index).astype('float64') for k, v in out.items()},
        index=df.index
    )
    return result