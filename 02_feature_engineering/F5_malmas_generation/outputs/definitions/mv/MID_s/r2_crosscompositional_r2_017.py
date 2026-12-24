def _get_numeric_column(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors='coerce')
    return pd.Series(np.nan, index=df.index, dtype=float)


def _get_key_column(df, name):
    if name in df.columns:
        return df[name]
    return pd.Series(np.nan, index=df.index, dtype=object)


def _group_pct_rank_within(values, keys):
    ranked = values.groupby(keys).rank(pct=True, na_option='keep')
    counts = values.groupby(keys).transform('count')
    return ranked.where(counts > 1)


def _has_columns(df, names):
    return all(n in df.columns for n in names)


def derive_features(df):
    out_cols = [
        'progression_price_gap_within_tier',
        'tier_relative_valuation_per_minute_pct',
        'age_tier_log_valuation_residual',
        'creative_price_gap_within_tier',
        'availability_adjusted_minutes',
        'final_ball_volume_quality',
        'ball_winning_volume_quality',
    ]
    result = {name: pd.Series(np.nan, index=df.index, dtype=float) for name in out_cols}

    tier = _get_key_column(df, 'tier')
    mv = _get_numeric_column(df, 'mv_season_end_eur')
    minutes = _get_numeric_column(df, 'minutes')
    age = _get_key_column(df, 'age')

    # 1. Progressive passing standing vs valuation standing within tier
    if _has_columns(df, ['tier', 'Progressive passes per 90', 'mv_season_end_eur']):
        prog = _get_numeric_column(df, 'Progressive passes per 90')
        prog_pct = _group_pct_rank_within(prog, tier)
        val_pct = _group_pct_rank_within(mv, tier)
        result['progression_price_gap_within_tier'] = (
            (prog_pct - val_pct).where(prog_pct.notna() & val_pct.notna())
        )

    # 2. Valuation per league minute ranked within tier
    if _has_columns(df, ['tier', 'mv_season_end_eur', 'minutes']):
        vpm = mv / minutes.where(minutes > 0)
        result['tier_relative_valuation_per_minute_pct'] = _group_pct_rank_within(vpm, tier)

    # 3. Log valuation residual vs same age and tier mean
    if _has_columns(df, ['tier', 'age', 'mv_season_end_eur']):
        lv = np.log(mv.where(mv > 0))
        group_mean = lv.groupby([tier, age]).transform('mean')
        result['age_tier_log_valuation_residual'] = lv - group_mean

    # 4. Expected-assist standing vs valuation standing within tier
    if _has_columns(df, ['tier', 'xA per 90', 'mv_season_end_eur']):
        xa = _get_numeric_column(df, 'xA per 90')
        xa_pct = _group_pct_rank_within(xa, tier)
        val_pct = _group_pct_rank_within(mv, tier)
        result['creative_price_gap_within_tier'] = (
            (xa_pct - val_pct).where(xa_pct.notna() & val_pct.notna())
        )

    # 5. Minutes scaled by share of season not injured
    if _has_columns(df, ['minutes', 'inj_days_out']):
        inj = _get_numeric_column(df, 'inj_days_out')
        avail = 1 - inj.clip(lower=0, upper=365) / 365
        result['availability_adjusted_minutes'] = minutes * avail

    # 6. Key passes times penalty-area pass accuracy
    if _has_columns(df, ['Key passes per 90', 'Accurate passes to penalty area, %']):
        kp = _get_numeric_column(df, 'Key passes per 90')
        acc = _get_numeric_column(df, 'Accurate passes to penalty area, %')
        result['final_ball_volume_quality'] = kp * acc / 100

    # 7. Interceptions times defensive duel success rate
    if _has_columns(df, ['Interceptions per 90', 'Defensive duels won, %']):
        icp = _get_numeric_column(df, 'Interceptions per 90')
        ddw = _get_numeric_column(df, 'Defensive duels won, %')
        result['ball_winning_volume_quality'] = icp * ddw / 100

    return pd.DataFrame(result, index=df.index)[out_cols]