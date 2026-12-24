def _numeric_column(df, col_name):
    if col_name in df.columns:
        return pd.to_numeric(df[col_name], errors='coerce').astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _safe_divide(numerator, denominator):
    denom = denominator.where(denominator > 0)
    return numerator / denom


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    fouls_committed = _numeric_column(df, 'Fouls per 90')
    fouls_suffered = _numeric_column(df, 'Fouls suffered per 90')
    def_duels = _numeric_column(df, 'Defensive duels per 90')

    out['fouls_committed_per_defensive_duel'] = _safe_divide(fouls_committed, def_duels)

    out['fouls_drawn_to_committed_ratio'] = _safe_divide(fouls_suffered, fouls_committed)

    pen_passes = _numeric_column(df, 'Passes to penalty area per 90')
    pen_acc = _numeric_column(df, 'Accurate passes to penalty area, %')
    out['completed_passes_to_penalty_area_per_90'] = pen_passes * pen_acc / 100

    long_passes = _numeric_column(df, 'Long passes per 90')
    long_acc = _numeric_column(df, 'Accurate long passes, %')
    out['completed_long_passes_per_90'] = long_passes * long_acc / 100

    deep_crosses = _numeric_column(df, 'Deep completed crosses per 90')
    crosses = _numeric_column(df, 'Crosses per 90')
    out['deep_cross_quality_ratio'] = _safe_divide(deep_crosses, crosses)

    inj_days = _numeric_column(df, 'inj_days_out')
    matches = _numeric_column(df, 'matches')
    out['injury_days_per_appearance'] = _safe_divide(inj_days, matches)

    prog_acc = _numeric_column(df, 'Accurate progressive passes, %')
    if 'tier' in df.columns:
        tier = df['tier']
        grp = prog_acc.groupby(tier)
        group_mean = grp.transform('mean')
        group_std = grp.transform('std')
        z = (prog_acc - group_mean) / group_std.where(group_std > 0)
        out['progressive_pass_accuracy_z_within_tier'] = z.where(prog_acc.notna())
    else:
        out['progressive_pass_accuracy_z_within_tier'] = pd.Series(
            np.nan, index=df.index, dtype=float
        )

    valuation = _numeric_column(df, 'mv_season_end_eur')
    minutes = _numeric_column(df, 'minutes')
    valid_val = valuation.where(valuation > 0)
    valid_min = minutes.where(minutes > 0)
    out['log_valuation_per_minute'] = np.log(valid_val) - np.log(valid_min)

    return out