def _to_numeric_series(df, col):
    return pd.to_numeric(df[col], errors='coerce')


def _columns_exist(df, cols):
    return all(c in df.columns for c in cols)


def _group_mean(values, keys):
    return values.groupby(keys).transform('mean')


def _group_std(values, keys):
    return values.groupby(keys).transform('std')


def _safe_zscore_within_group(values, keys):
    mean = _group_mean(values, keys)
    std = _group_std(values, keys)
    std = std.where(std > 0)
    return (values - mean) / std


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # def_duel_win_vs_tier_mean
    if _columns_exist(df, ['tier', 'Defensive duels won, %']):
        duel_win = _to_numeric_series(df, 'Defensive duels won, %')
        tier = df['tier']
        out['def_duel_win_vs_tier_mean'] = duel_win - _group_mean(duel_win, tier)

    # succ_def_actions_z_within_club_tier
    if _columns_exist(df, ['club_tier', 'Successful defensive actions per 90']):
        succ_def = _to_numeric_series(df, 'Successful defensive actions per 90')
        out['succ_def_actions_z_within_club_tier'] = _safe_zscore_within_group(
            succ_def, df['club_tier']
        )

    # market_value_log_change_season
    if _columns_exist(df, ['mv_start_eur', 'mv_end_eur']):
        mv_start = _to_numeric_series(df, 'mv_start_eur')
        mv_end = _to_numeric_series(df, 'mv_end_eur')
        valid = (mv_start > 0) & (mv_end > 0)
        start_valid = mv_start.where(valid)
        end_valid = mv_end.where(valid)
        out['market_value_log_change_season'] = np.log(end_valid / start_valid)

    # defensive_share_of_duels
    if _columns_exist(df, ['Defensive duels per 90', 'Duels per 90']):
        def_duels = _to_numeric_series(df, 'Defensive duels per 90')
        duels = _to_numeric_series(df, 'Duels per 90')
        out['defensive_share_of_duels'] = def_duels / duels.where(duels > 0)

    # prog_pass_accuracy_z_within_club_tier
    if _columns_exist(df, ['club_tier', 'Accurate progressive passes, %']):
        prog_acc = _to_numeric_series(df, 'Accurate progressive passes, %')
        out['prog_pass_accuracy_z_within_club_tier'] = _safe_zscore_within_group(
            prog_acc, df['club_tier']
        )

    # aerial_duels_won_per_90
    if _columns_exist(df, ['Aerial duels per 90', 'Aerial duels won, %']):
        aerial_per90 = _to_numeric_series(df, 'Aerial duels per 90')
        aerial_pct = _to_numeric_series(df, 'Aerial duels won, %')
        out['aerial_duels_won_per_90'] = aerial_per90 * aerial_pct / 100

    # attacking_actions_vs_tier_mean
    if _columns_exist(df, ['tier', 'Successful attacking actions per 90']):
        att_actions = _to_numeric_series(df, 'Successful attacking actions per 90')
        out['attacking_actions_vs_tier_mean'] = att_actions - _group_mean(
            att_actions, df['tier']
        )

    # minutes_per_appearance
    if _columns_exist(df, ['minutes', 'matches']):
        minutes = _to_numeric_series(df, 'minutes')
        matches = _to_numeric_series(df, 'matches')
        out['minutes_per_appearance'] = minutes / matches.where(matches > 0)

    # injury_days_per_1000_minutes
    if _columns_exist(df, ['inj_days_out', 'minutes']):
        inj_days = _to_numeric_series(df, 'inj_days_out')
        minutes = _to_numeric_series(df, 'minutes')
        out['injury_days_per_1000_minutes'] = inj_days / (
            minutes.where(minutes > 0) / 1000
        )

    return out