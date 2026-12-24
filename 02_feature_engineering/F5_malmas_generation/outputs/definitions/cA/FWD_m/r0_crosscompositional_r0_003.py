def _col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_frame(df, template, slots=(1, 2, 3, 4, 5)):
    return pd.DataFrame(
        {k: _col(df, template.format(k)) for k in slots},
        index=df.index,
        dtype=float,
    )


def _finishing_overperformance(df):
    goals = _slot_frame(df, "Goals per 90_s{}")
    xg = _slot_frame(df, "xG per 90_s{}")
    d = goals - xg
    mean_d = d.mean(axis=1)
    return mean_d.rename("finishing_overperformance_mean")


def _finishing_consistency(df):
    goals = _slot_frame(df, "Goals per 90_s{}")
    xg = _slot_frame(df, "xG per 90_s{}")
    d = goals - xg
    n_obs = d.notna().sum(axis=1)
    mean_d = d.mean(axis=1)
    std_d = d.std(axis=1)
    result = mean_d / (std_d + 1e-6)
    result = result.where(n_obs >= 2)
    return result.rename("finishing_overperformance_consistency")


def _tier_adjusted_goal_contribution(df):
    goals = _col(df, "Goals per 90_s1")
    xa = _col(df, "xA per 90_s1")
    tier = _col(df, "tier_s1")
    result = (goals + xa) * tier
    return result.rename("tier_adjusted_goal_contribution_s1")


def _creation_to_finishing_balance(df):
    xa = _col(df, "xA per 90_s1")
    xg = _col(df, "xG per 90_s1")
    result = xa / (xg + 1e-6)
    result = result.where(xg.notna())
    return result.rename("creation_to_finishing_balance_s1")


def _market_value_per_xg_contribution(df):
    mv = _col(df, "mv_end_eur_s1")
    xg = _col(df, "xG per 90_s1")
    xa = _col(df, "xA per 90_s1")
    denom = xg + xa
    result = mv / (denom + 1e-6)
    result = result.where(denom > 0)
    return result.rename("market_value_per_expected_goal_contribution_s1")


def _successful_dribbles_into_box(df):
    dribbles = _col(df, "Dribbles per 90_s1")
    success_pct = _col(df, "Successful dribbles, %_s1")
    touches_box = _col(df, "Touches in box per 90_s1")
    # Primary transform as specified; touches/(touches+1e-6) guards the ratio.
    result = dribbles * (success_pct / 100.0) * (touches_box / (touches_box + 1e-6))
    return result.rename("successful_dribbles_into_box_s1")


def _minutes_per_match_matrix(df):
    minutes = _slot_frame(df, "minutes_s{}")
    matches = _slot_frame(df, "matches_s{}")
    return minutes / (matches + 1e-6)


def _mean_minutes_per_match(df):
    m = _minutes_per_match_matrix(df)
    return m.mean(axis=1).rename("mean_minutes_per_match_observed")


def _minutes_per_match_trend(df):
    m = _minutes_per_match_matrix(df)
    M = m.values
    mask = ~np.isnan(M)
    x = np.arange(1, M.shape[1] + 1, dtype=float)
    xb = np.broadcast_to(x, M.shape)
    y0 = np.where(mask, M, 0.0)

    n = mask.sum(axis=1).astype(float)
    sx = (mask * xb).sum(axis=1)
    sy = y0.sum(axis=1)
    sxy = (mask * xb * y0).sum(axis=1)
    sxx = (mask * xb * xb).sum(axis=1)

    numer = n * sxy - sx * sy
    denom = n * sxx - sx ** 2
    denom = np.where(denom != 0, denom, np.nan)
    slope = numer / denom
    # Reverse sign so that a rising role over later seasons is positive.
    result = -slope
    result = np.where(n >= 2, result, np.nan)
    return pd.Series(result, index=df.index, name="minutes_per_match_trend")


def _paid_move_share(df):
    paid = _col(df, "tm_prior_paid_transfer_count_s1")
    moves = _col(df, "tm_prior_move_count_s1")
    result = paid / (moves + 1e-6)
    return result.rename("paid_move_share_s1")


def build_derived_features(df):
    parts = [
        _finishing_overperformance(df),
        _finishing_consistency(df),
        _tier_adjusted_goal_contribution(df),
        _creation_to_finishing_balance(df),
        _market_value_per_xg_contribution(df),
        _successful_dribbles_into_box(df),
        _mean_minutes_per_match(df),
        _minutes_per_match_trend(df),
        _paid_move_share(df),
    ]
    out = pd.concat(parts, axis=1)
    out.index = df.index
    return out