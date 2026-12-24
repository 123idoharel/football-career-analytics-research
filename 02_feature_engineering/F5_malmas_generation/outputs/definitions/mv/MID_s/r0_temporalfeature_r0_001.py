def _get_numeric_column(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors='coerce')
    return pd.Series(np.nan, index=df.index, dtype='float64')


def _safe_ratio(numerator, denominator):
    den = denominator.where(denominator > 0)
    return numerator / den


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    mv_start = _get_numeric_column(df, 'mv_season_start_eur')
    mv_end = _get_numeric_column(df, 'mv_season_end_eur')
    start = mv_start.where(mv_start > 0)
    end = mv_end.where(mv_end > 0)
    out['mv_season_log_change'] = np.log(end) - np.log(start)

    tier = _get_numeric_column(df, 'tier')
    club_tier = _get_numeric_column(df, 'club_tier')
    out['competitive_position_score'] = (tier - 1) * 4 + club_tier

    inj_days = _get_numeric_column(df, 'inj_days_out')
    inj_count = _get_numeric_column(df, 'inj_count')
    out['injury_days_per_spell'] = _safe_ratio(inj_days, inj_count)

    minutes = _get_numeric_column(df, 'minutes')
    matches = _get_numeric_column(df, 'matches')
    out['minutes_per_appearance'] = _safe_ratio(minutes, matches)

    goals_p90 = _get_numeric_column(df, 'Goals per 90')
    xg_p90 = _get_numeric_column(df, 'xG per 90')
    out['goal_overperformance_per_90'] = goals_p90 - xg_p90

    xa_p90 = _get_numeric_column(df, 'xA per 90')
    key_passes_p90 = _get_numeric_column(df, 'Key passes per 90')
    out['xA_per_key_pass'] = _safe_ratio(xa_p90, key_passes_p90)

    def_duels_p90 = _get_numeric_column(df, 'Defensive duels per 90')
    duels_p90 = _get_numeric_column(df, 'Duels per 90')
    out['defensive_duel_share'] = _safe_ratio(def_duels_p90, duels_p90)

    prog_runs = _get_numeric_column(df, 'Progressive runs per 90')
    prog_passes = _get_numeric_column(df, 'Progressive passes per 90')
    prog_total = prog_runs + prog_passes
    out['progression_carry_share'] = _safe_ratio(prog_runs, prog_total)

    return out