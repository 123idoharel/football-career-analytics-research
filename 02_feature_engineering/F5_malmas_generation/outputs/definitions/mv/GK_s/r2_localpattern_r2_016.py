def _num_col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors='coerce').astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _tier_col(df):
    if 'tier' in df.columns:
        return df['tier']
    return pd.Series(np.nan, index=df.index, dtype=float)


def _missing_mask(*series):
    mask = pd.Series(False, index=series[0].index)
    for s in series:
        mask = mask | s.isna()
    return mask


def compute_keeper_derived_features(df):
    out = pd.DataFrame(index=df.index)
    tier = _tier_col(df)

    # 1. minutes_tier_percentile
    minutes = _num_col(df, 'minutes')
    pct = minutes.groupby(tier).rank(pct=True)
    pct = pct.mask(_missing_mask(minutes, tier))
    out['minutes_tier_percentile'] = pct.astype(float)

    # 2. low_volume_high_save_flag
    shots = _num_col(df, 'Shots against per 90')
    save = _num_col(df, 'Save rate, %')
    shots_med = shots.groupby(tier).transform('median')
    save_q75 = save.groupby(tier).transform(lambda s: s.quantile(0.75))
    flag = ((shots <= shots_med) & (save > save_q75)).astype(float)
    flag = flag.mask(_missing_mask(shots, save, tier))
    out['low_volume_high_save_flag'] = flag

    # 3. clean_sheet_tier_deviation
    cs = _num_col(df, 'clean_sheet_rate')
    cs_med = cs.groupby(tier).transform('median')
    dev = cs - cs_med
    dev = dev.mask(_missing_mask(cs, tier))
    out['clean_sheet_tier_deviation'] = dev.astype(float)

    # 4. shot_stopping_tier_bottom_decile_flag
    pg = _num_col(df, 'Prevented goals per 90')
    pg_p10 = pg.groupby(tier).transform(lambda s: s.quantile(0.10))
    pg_flag = (pg <= pg_p10).astype(float)
    pg_flag = pg_flag.mask(_missing_mask(pg, tier))
    out['shot_stopping_tier_bottom_decile_flag'] = pg_flag

    # 5. xg_against_tier_zscore
    xg = _num_col(df, 'xG against per 90')
    g = xg.groupby(tier)
    xg_mean = g.transform('mean')
    xg_std = g.transform('std').replace(0, np.nan)
    z = (xg - xg_mean) / xg_std
    z = z.replace([np.inf, -np.inf], np.nan)
    z = z.mask(_missing_mask(xg, tier))
    out['xg_against_tier_zscore'] = z.astype(float)

    # 6. start_valuation_missing_flag
    mv = _num_col(df, 'mv_season_start_eur')
    out['start_valuation_missing_flag'] = mv.isna().astype(float)

    # 7. young_keeper_flag
    age = _num_col(df, 'age')
    young = (age <= 23).astype(float)
    young = young.mask(age.isna())
    out['young_keeper_flag'] = young

    return out