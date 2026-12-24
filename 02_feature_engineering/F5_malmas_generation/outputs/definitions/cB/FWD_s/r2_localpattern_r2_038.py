def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _safe_ratio(num, den):
    den_pos = den.where(den > 0)
    return num / den_pos


def _shot_volume_efficiency_quadrant(df):
    vol_col, conv_col = 'Shots per 90', 'Goal conversion, %'
    vol = pd.to_numeric(df[vol_col], errors='coerce')
    conv = pd.to_numeric(df[conv_col], errors='coerce')
    med_vol = vol.median()
    med_conv = conv.median()

    valid = vol.notna() & conv.notna()
    hi_vol = vol >= med_vol
    hi_conv = conv >= med_conv

    out = pd.Series(np.nan, index=df.index, dtype=object)
    out.loc[valid & hi_vol & hi_conv] = 'high_vol_high_conv'
    out.loc[valid & hi_vol & ~hi_conv] = 'high_vol_low_conv'
    out.loc[valid & ~hi_vol & hi_conv] = 'low_vol_high_conv'
    out.loc[valid & ~hi_vol & ~hi_conv] = 'low_vol_low_conv'
    return out.rename('shot_volume_efficiency_quadrant')


def _elite_output_cluster_flag(df):
    xg = pd.to_numeric(df['xG per 90'], errors='coerce')
    sot = pd.to_numeric(df['Shots on target, %'], errors='coerce')
    touches = pd.to_numeric(df['Touches in box per 90'], errors='coerce')

    valid = xg.notna() & sot.notna() & touches.notna()
    cond = (
        (xg >= xg.quantile(0.90))
        & (sot >= sot.quantile(0.50))
        & (touches >= touches.quantile(0.75))
    )
    flag = cond.astype(float).where(valid, np.nan)
    return flag.rename('elite_output_cluster_flag')


def _upper_tail_metric_count(df):
    metric_cols = [
        'Goals per 90',
        'xG per 90',
        'xA per 90',
        'Key passes per 90',
        'Touches in box per 90',
    ]
    values = {c: pd.to_numeric(df[c], errors='coerce') for c in metric_cols}
    valid = pd.Series(True, index=df.index)
    for c in metric_cols:
        valid &= values[c].notna()

    count = pd.Series(0.0, index=df.index)
    for c in metric_cols:
        series = values[c]
        p90 = series.quantile(0.90)
        count += (series > p90).astype(float).where(series.notna(), 0.0)

    count = count.where(valid, np.nan)
    return count.rename('upper_tail_metric_count')


def _aerial_duel_share_of_total(df):
    aerial = pd.to_numeric(df['Aerial duels per 90'], errors='coerce')
    duels = pd.to_numeric(df['Duels per 90'], errors='coerce')
    return _safe_ratio(aerial, duels).rename('aerial_duel_share_of_total')


def _flank_crossing_asymmetry(df):
    acc_l = pd.to_numeric(df['Accurate crosses from left flank, %'], errors='coerce')
    acc_r = pd.to_numeric(df['Accurate crosses from right flank, %'], errors='coerce')
    vol_l = pd.to_numeric(df['Crosses from left flank per 90'], errors='coerce')
    vol_r = pd.to_numeric(df['Crosses from right flank per 90'], errors='coerce')

    both_used = (vol_l > 0) & (vol_r > 0)
    diff = (acc_l - acc_r).abs()
    return diff.where(both_used, np.nan).rename('flank_crossing_asymmetry')


def _long_pass_share_of_passes(df):
    long_p = pd.to_numeric(df['Long passes per 90'], errors='coerce')
    passes = pd.to_numeric(df['Passes per 90'], errors='coerce')
    return _safe_ratio(long_p, passes).rename('long_pass_share_of_passes')


def _cross_share_of_passes(df):
    crosses = pd.to_numeric(df['Crosses per 90'], errors='coerce')
    passes = pd.to_numeric(df['Passes per 90'], errors='coerce')
    return _safe_ratio(crosses, passes).rename('cross_share_of_passes')


def _injury_burden_concentration(df):
    max_days = pd.to_numeric(df['inj_max_days'], errors='coerce')
    days_out = pd.to_numeric(df['inj_days_out'], errors='coerce')
    return _safe_ratio(max_days, days_out).rename('injury_burden_concentration')


def f(df):
    feature_specs = [
        (['Shots per 90', 'Goal conversion, %'], _shot_volume_efficiency_quadrant),
        (['xG per 90', 'Shots on target, %', 'Touches in box per 90'], _elite_output_cluster_flag),
        (['Goals per 90', 'xG per 90', 'xA per 90', 'Key passes per 90', 'Touches in box per 90'],
         _upper_tail_metric_count),
        (['Aerial duels per 90', 'Duels per 90'], _aerial_duel_share_of_total),
        (['Accurate crosses from left flank, %', 'Accurate crosses from right flank, %',
          'Crosses from left flank per 90', 'Crosses from right flank per 90'],
         _flank_crossing_asymmetry),
        (['Long passes per 90', 'Passes per 90'], _long_pass_share_of_passes),
        (['Crosses per 90', 'Passes per 90'], _cross_share_of_passes),
        (['inj_max_days', 'inj_days_out'], _injury_burden_concentration),
    ]

    result = {}
    for required, builder in feature_specs:
        if not _has_columns(df, required):
            continue
        series = builder(df)
        series.index = df.index
        result[series.name] = series

    return pd.DataFrame(result, index=df.index)