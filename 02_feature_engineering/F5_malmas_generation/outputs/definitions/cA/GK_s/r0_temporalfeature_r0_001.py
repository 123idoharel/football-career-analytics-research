def _numeric_col(df, col):
    return pd.to_numeric(df[col], errors='coerce').astype(float)


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _safe_ratio(numerator, denominator):
    denom = denominator.where(denominator > 0)
    return numerator / denom


def _feat_mv_season_growth_ratio(df):
    start = _numeric_col(df, 'mv_start_eur')
    end = _numeric_col(df, 'mv_end_eur')
    return _safe_ratio(end - start, start)


def _feat_competitive_level_rank(df):
    tier = _numeric_col(df, 'tier')
    club_tier = _numeric_col(df, 'club_tier')
    return (tier - 1) * 4 + club_tier


def _feat_prevented_goals_share_of_xg_faced(df):
    prevented = _numeric_col(df, 'Prevented goals per 90')
    xg_against = _numeric_col(df, 'xG against per 90')
    return _safe_ratio(prevented, xg_against)


def _feat_completed_long_passes_per_90(df):
    long_passes = _numeric_col(df, 'Long passes per 90')
    accuracy = _numeric_col(df, 'Accurate long passes, %')
    return long_passes * accuracy / 100


def _feat_minutes_per_appearance(df):
    minutes = _numeric_col(df, 'minutes')
    matches = _numeric_col(df, 'matches')
    return _safe_ratio(minutes, matches)


def _feat_mean_injury_spell_days(df):
    days_out = _numeric_col(df, 'inj_days_out')
    count = _numeric_col(df, 'inj_count')
    return _safe_ratio(days_out, count)


def _feat_exits_per_shot_against(df):
    exits = _numeric_col(df, 'Exits per 90')
    shots = _numeric_col(df, 'Shots against per 90')
    return _safe_ratio(exits, shots)


def _feat_log_mv_start_vs_tier_peers(df):
    mv = _numeric_col(df, 'mv_start_eur')
    tier = _numeric_col(df, 'tier')
    log_mv = np.log(mv.where(mv > 0))
    tier_mean_log = log_mv.groupby(tier).transform('mean')
    return log_mv - tier_mean_log


def _feat_short_pass_share_of_total(df):
    short = _numeric_col(df, 'Short / medium passes per 90')
    total = _numeric_col(df, 'Passes per 90')
    return _safe_ratio(short, total)


def _feat_aerial_duels_won_per_90(df):
    duels = _numeric_col(df, 'Aerial duels per 90')
    won_pct = _numeric_col(df, 'Aerial duels won, %')
    return duels * won_pct / 100


def _build_feature_specs():
    return [
        ('mv_season_growth_ratio', ['mv_start_eur', 'mv_end_eur'], _feat_mv_season_growth_ratio),
        ('competitive_level_rank', ['tier', 'club_tier'], _feat_competitive_level_rank),
        ('prevented_goals_share_of_xg_faced', ['Prevented goals per 90', 'xG against per 90'], _feat_prevented_goals_share_of_xg_faced),
        ('completed_long_passes_per_90', ['Long passes per 90', 'Accurate long passes, %'], _feat_completed_long_passes_per_90),
        ('minutes_per_appearance', ['minutes', 'matches'], _feat_minutes_per_appearance),
        ('mean_injury_spell_days', ['inj_days_out', 'inj_count'], _feat_mean_injury_spell_days),
        ('exits_per_shot_against', ['Exits per 90', 'Shots against per 90'], _feat_exits_per_shot_against),
        ('log_mv_start_vs_tier_peers', ['mv_start_eur', 'tier'], _feat_log_mv_start_vs_tier_peers),
        ('short_pass_share_of_total', ['Short / medium passes per 90', 'Passes per 90'], _feat_short_pass_share_of_total),
        ('aerial_duels_won_per_90', ['Aerial duels per 90', 'Aerial duels won, %'], _feat_aerial_duels_won_per_90),
    ]


def derive_features(df):
    specs = _build_feature_specs()
    out = pd.DataFrame(index=df.index)
    for name, base_cols, func in specs:
        if _has_columns(df, base_cols):
            out[name] = func(df).reindex(df.index)
        else:
            out[name] = np.nan
    return out