def _to_numeric(df, col):
    return pd.to_numeric(df[col], errors='coerce')


def _tier_median_deviation(values, tiers):
    return values - values.groupby(tiers).transform('median')


def derive_goalkeeper_features(df):
    out = pd.DataFrame(index=df.index)

    def has_columns(cols):
        return all(c in df.columns for c in cols)

    def missing_feature(name):
        out[name] = np.nan

    # 1. mv_end_tier_log_deviation
    name = 'mv_end_tier_log_deviation'
    if has_columns(['mv_end_eur', 'tier']):
        mv = _to_numeric(df, 'mv_end_eur')
        lv = np.log(mv.where(mv > 0))
        out[name] = _tier_median_deviation(lv, df['tier'])
    else:
        missing_feature(name)

    # 2. aerial_duels_tier_deviation
    name = 'aerial_duels_tier_deviation'
    if has_columns(['Aerial duels per 90', 'tier']):
        aerial = _to_numeric(df, 'Aerial duels per 90')
        out[name] = _tier_median_deviation(aerial, df['tier'])
    else:
        missing_feature(name)

    # 3. height_aerial_presence_index
    name = 'height_aerial_presence_index'
    if has_columns(['height', 'Aerial duels per 90', 'tier']):
        height = _to_numeric(df, 'height')
        aerial = _to_numeric(df, 'Aerial duels per 90')
        h_dev = _tier_median_deviation(height, df['tier'])
        out[name] = h_dev * aerial
    else:
        missing_feature(name)

    # 4. exits_per_xg_against
    name = 'exits_per_xg_against'
    if has_columns(['Exits per 90', 'xG against per 90']):
        exits = _to_numeric(df, 'Exits per 90')
        xga = _to_numeric(df, 'xG against per 90')
        out[name] = exits / xga.where(xga > 0)
    else:
        missing_feature(name)

    # 5. save_rate_tier_deviation
    name = 'save_rate_tier_deviation'
    if has_columns(['Save rate, %', 'tier']):
        save_rate = _to_numeric(df, 'Save rate, %')
        out[name] = _tier_median_deviation(save_rate, df['tier'])
    else:
        missing_feature(name)

    # 6. clean_sheet_tier_deviation
    name = 'clean_sheet_tier_deviation'
    if has_columns(['clean_sheet_rate', 'tier']):
        cs = _to_numeric(df, 'clean_sheet_rate')
        out[name] = _tier_median_deviation(cs, df['tier'])
    else:
        missing_feature(name)

    # 7. playing_time_share_vs_injury
    name = 'playing_time_share_vs_injury'
    if has_columns(['minutes', 'inj_days_out']):
        minutes = _to_numeric(df, 'minutes')
        inj = _to_numeric(df, 'inj_days_out')
        denom = minutes + inj
        out[name] = minutes / denom.where(denom > 0)
    else:
        missing_feature(name)

    return out