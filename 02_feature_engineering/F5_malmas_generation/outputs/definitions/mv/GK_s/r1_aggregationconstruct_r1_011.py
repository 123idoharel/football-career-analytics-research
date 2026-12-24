def _numeric_col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors='coerce').astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _raw_col(df, name):
    if name in df.columns:
        return df[name]
    return pd.Series(np.nan, index=df.index, dtype=object)


def _tier_deviation(values, groups):
    med = values.groupby(groups).transform('median')
    return values - med


def _safe_ratio(numer, denom):
    return pd.Series(
        np.where(denom > 0, numer / denom, np.nan),
        index=numer.index,
        dtype=float,
    )


def derive_features(df):
    out = {}

    tier = _raw_col(df, 'tier')

    # shots_against_tier_workload_deviation
    shots = _numeric_col(df, 'Shots against per 90')
    out['shots_against_tier_workload_deviation'] = _tier_deviation(
        shots.where(tier.notna()), tier
    ).where(tier.notna() & shots.notna())

    # log_valuation_club_tier_deviation
    club_tier = _raw_col(df, 'club_tier')
    mv = _numeric_col(df, 'mv_season_end_eur')
    lv = np.log(mv.where(mv > 0))
    lv = pd.Series(lv, index=df.index, dtype=float)
    dev = lv - lv.groupby(club_tier).transform('median')
    out['log_valuation_club_tier_deviation'] = dev.where(
        club_tier.notna() & lv.notna()
    )

    # long_pass_share_of_passing
    long_passes = _numeric_col(df, 'Long passes per 90')
    passes = _numeric_col(df, 'Passes per 90')
    out['long_pass_share_of_passing'] = _safe_ratio(long_passes, passes).where(
        long_passes.notna()
    )

    # vertical_directness_ratio
    vertical = _numeric_col(df, 'Vertical passes per 90')
    forward = _numeric_col(df, 'Forward passes per 90')
    out['vertical_directness_ratio'] = _safe_ratio(vertical, forward).where(
        vertical.notna()
    )

    # exits_tier_deviation
    exits = _numeric_col(df, 'Exits per 90')
    out['exits_tier_deviation'] = _tier_deviation(
        exits.where(tier.notna()), tier
    ).where(tier.notna() & exits.notna())

    # defensive_actions_tier_deviation
    def_actions = _numeric_col(df, 'Successful defensive actions per 90')
    out['defensive_actions_tier_deviation'] = _tier_deviation(
        def_actions.where(tier.notna()), tier
    ).where(tier.notna() & def_actions.notna())

    # aerial_duels_won_per_90
    aerial = _numeric_col(df, 'Aerial duels per 90')
    aerial_pct = _numeric_col(df, 'Aerial duels won, %')
    out['aerial_duels_won_per_90'] = aerial * aerial_pct / 100

    # season_unavailability_share
    inj = _numeric_col(df, 'inj_days_out')
    out['season_unavailability_share'] = inj / 365

    # age_tier_median_deviation
    age = _numeric_col(df, 'age')
    out['age_tier_median_deviation'] = _tier_deviation(
        age.where(tier.notna()), tier
    ).where(tier.notna() & age.notna())

    # long_pass_length_tier_median_gap
    pass_len = _numeric_col(df, 'Average long pass length, m')
    out['long_pass_length_tier_median_gap'] = _tier_deviation(
        pass_len.where(tier.notna()), tier
    ).where(tier.notna() & pass_len.notna())

    return pd.DataFrame(out, index=df.index)