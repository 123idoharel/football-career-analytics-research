def _get_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors='coerce').astype(float)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _tier_column(df, col):
    if col not in df.columns:
        return None
    return df[col]


def _tier_median_deviation(values, tier):
    out = _nan_series(values.index.to_frame()) if False else pd.Series(np.nan, index=values.index, dtype=float)
    if values is None or tier is None:
        return out
    mask = values.notna() & tier.notna()
    if mask.any():
        medians = values[mask].groupby(tier[mask]).transform('median')
        out.loc[mask] = values[mask] - medians
    return out


def _tier_percentile(values, tier):
    out = pd.Series(np.nan, index=values.index, dtype=float)
    if values is None or tier is None:
        return out
    mask = values.notna() & tier.notna()
    if mask.any():
        ranks = values[mask].groupby(tier[mask]).rank(pct=True)
        out.loc[mask] = ranks
    return out


def derive_goalkeeper_features(df):
    result = pd.DataFrame(index=df.index)

    # 1. Longest injury share of days out
    inj_max = _get_numeric(df, 'inj_max_days')
    inj_out = _get_numeric(df, 'inj_days_out')
    if inj_max is not None and inj_out is not None:
        valid = (inj_out > 0) & np.isfinite(inj_max)
        ratio = pd.Series(np.nan, index=df.index, dtype=float)
        ratio[valid] = inj_max[valid] / inj_out[valid]
        result['longest_injury_share_of_days_out'] = ratio
    else:
        result['longest_injury_share_of_days_out'] = np.nan

    # 2. xG against per shot faced
    shots_ag = _get_numeric(df, 'Shots against per 90')
    xg_ag = _get_numeric(df, 'xG against per 90')
    if shots_ag is not None and xg_ag is not None:
        ratio = pd.Series(np.nan, index=df.index, dtype=float)
        valid = shots_ag > 0
        ratio[valid] = xg_ag[valid] / shots_ag[valid]
        result['xg_against_per_shot_faced'] = ratio
    else:
        result['xg_against_per_shot_faced'] = np.nan

    # 3. Age minus tier median age
    tier = _tier_column(df, 'tier')
    age = _get_numeric(df, 'age')
    if age is not None and tier is not None:
        result['age_minus_tier_median_age'] = _tier_median_deviation(age, tier)
    else:
        result['age_minus_tier_median_age'] = np.nan

    # 4. Long pass length tier deviation
    lp = _get_numeric(df, 'Average long pass length, m')
    if lp is not None and tier is not None:
        result['long_pass_length_tier_deviation'] = _tier_median_deviation(lp, tier)
    else:
        result['long_pass_length_tier_deviation'] = np.nan

    # 5. Aerial involvement tier percentile
    aerial = _get_numeric(df, 'Aerial duels per 90')
    if aerial is not None and tier is not None:
        result['aerial_involvement_tier_percentile'] = _tier_percentile(aerial, tier)
    else:
        result['aerial_involvement_tier_percentile'] = np.nan

    # 6. Defensive actions club tier percentile
    club_tier = _tier_column(df, 'club_tier')
    def_actions = _get_numeric(df, 'Successful defensive actions per 90')
    if def_actions is not None and club_tier is not None:
        result['defensive_actions_club_tier_percentile'] = _tier_percentile(def_actions, club_tier)
    else:
        result['defensive_actions_club_tier_percentile'] = np.nan

    # 7. Injury days out per appearance
    matches = _get_numeric(df, 'matches')
    if inj_out is not None and matches is not None:
        ratio = pd.Series(np.nan, index=df.index, dtype=float)
        valid = matches > 0
        ratio[valid] = inj_out[valid] / matches[valid]
        result['injury_days_out_per_appearance'] = ratio
    else:
        result['injury_days_out_per_appearance'] = np.nan

    # 8. Shots against tier deviation
    if shots_ag is not None and tier is not None:
        result['shots_against_tier_deviation'] = _tier_median_deviation(shots_ag, tier)
    else:
        result['shots_against_tier_deviation'] = np.nan

    return result