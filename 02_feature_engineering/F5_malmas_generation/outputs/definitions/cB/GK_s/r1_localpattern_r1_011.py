def _get_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors='coerce')


def _get_tier(df):
    if 'tier' not in df.columns:
        return None
    return df['tier']


def _tier_transform(values, tier, how):
    if tier is None:
        return pd.Series(np.nan, index=values.index, dtype=float)
    return values.groupby(tier).transform(how)


def _long_pass_distance(df):
    lp = _get_numeric(df, 'Long passes per 90')
    dist = _get_numeric(df, 'Average long pass length, m')
    if lp is None or dist is None:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return (lp * dist).astype(float)


def _vertical_pass_share(df):
    vp = _get_numeric(df, 'Vertical passes per 90')
    tot = _get_numeric(df, 'Passes per 90')
    if vp is None or tot is None:
        return pd.Series(np.nan, index=df.index, dtype=float)
    share = np.where(tot > 0, vp / tot, np.nan)
    return pd.Series(share, index=df.index, dtype=float)


def _exits_log_tier_deviation(df):
    ex = _get_numeric(df, 'Exits per 90')
    tier = _get_tier(df)
    if ex is None:
        return pd.Series(np.nan, index=df.index, dtype=float)
    lv = np.log(ex.where(ex > 0))
    lv = pd.Series(lv, index=df.index, dtype=float)
    med = _tier_transform(lv, tier, 'median')
    return (lv - med).astype(float)


def _pass_accuracy_tier_deviation(df):
    acc = _get_numeric(df, 'Accurate passes, %')
    tier = _get_tier(df)
    if acc is None:
        return pd.Series(np.nan, index=df.index, dtype=float)
    med = _tier_transform(acc, tier, 'median')
    return (acc - med).astype(float)


def _successful_short_medium_passes(df):
    sp = _get_numeric(df, 'Short / medium passes per 90')
    acc = _get_numeric(df, 'Accurate short / medium passes, %')
    if sp is None or acc is None:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return (sp * acc / 100.0).astype(float)


def _successful_aerial_duels(df):
    ad = _get_numeric(df, 'Aerial duels per 90')
    won = _get_numeric(df, 'Aerial duels won, %')
    if ad is None or won is None:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return (ad * won / 100.0).astype(float)


def _long_term_injury_flag(df):
    inj = _get_numeric(df, 'inj_max_days')
    if inj is None:
        return pd.Series(np.nan, index=df.index, dtype=object)
    flag = pd.Series(
        np.where(inj >= 90, 'long_term', 'short_term_or_none'),
        index=df.index,
        dtype=object,
    )
    return flag.where(inj.notna(), np.nan)


def _low_vertical_accuracy_tail_flag(df):
    acc = _get_numeric(df, 'Accurate vertical passes, %')
    tier = _get_tier(df)
    if acc is None or tier is None:
        return pd.Series(np.nan, index=df.index, dtype=object)
    p25 = acc.groupby(tier).transform(lambda s: s.quantile(0.25))
    flag = pd.Series(
        np.where(acc < p25, 'below_tier_p25', 'at_or_above'),
        index=df.index,
        dtype=object,
    )
    valid = acc.notna() & p25.notna()
    return flag.where(valid, np.nan)


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out['long_pass_distance_per_90'] = _long_pass_distance(df)
    out['vertical_pass_share_of_passes'] = _vertical_pass_share(df)
    out['exits_per_90_log_tier_deviation'] = _exits_log_tier_deviation(df)
    out['pass_accuracy_tier_deviation'] = _pass_accuracy_tier_deviation(df)
    out['successful_short_medium_passes_per_90'] = _successful_short_medium_passes(df)
    out['successful_aerial_duels_per_90'] = _successful_aerial_duels(df)
    out['long_term_injury_flag'] = _long_term_injury_flag(df)
    out['low_vertical_accuracy_tail_flag'] = _low_vertical_accuracy_tail_flag(df)
    return out