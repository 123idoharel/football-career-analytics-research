SLOTS = [1, 2, 3, 4, 5]
OLDEST_TO_NEWEST = [5, 4, 3, 2, 1]


def _get_col(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_frame(df, prefix, slots=SLOTS):
    return pd.DataFrame(
        {k: _get_col(df, f"{prefix}_s{k}") for k in slots},
        index=df.index,
        dtype=float,
    )


def _sign_change_rate(row_values):
    vals = [v for v in row_values if not np.isnan(v)]
    n = len(vals)
    if n < 2:
        return np.nan
    changes = sum((a > 0) != (b > 0) for a, b in zip(vals, vals[1:]))
    return changes / (n - 1)


def derive_goalkeeper_features(df):
    idx = df.index

    pg = _slot_frame(df, "Prevented goals per 90")
    tier = _slot_frame(df, "tier")
    sr = _slot_frame(df, "Save rate, %")
    cs = _slot_frame(df, "clean_sheet_rate")
    minutes = _slot_frame(df, "minutes")
    exits = _slot_frame(df, "Exits per 90")

    pg_obs = pg.notna()
    pg_obs_count = pg_obs.sum(axis=1)

    # 1. Count of observed seasons with prevented goals per 90 >= 0.20
    elite_count = ((pg >= 0.20) & pg_obs).sum(axis=1).astype(float)
    prevented_goals_elite_season_count = elite_count.where(pg_obs_count > 0)

    # 2. Latest season minus nanmean of prior seasons (s2..s5)
    v1 = pg[1]
    prior = pg[[2, 3, 4, 5]]
    prior_count = prior.notna().sum(axis=1)
    prior_mean = prior.sum(axis=1) / prior_count.where(prior_count > 0)
    prevented_goals_latest_vs_prior_deviation = (v1 - prior_mean).where(
        v1.notna() & (prior_count > 0)
    )

    # 3. Tier-weighted observed mean
    valid = pg.notna() & tier.notna()
    weighted = (pg * (9 - tier) / 8).where(valid)
    valid_count = valid.sum(axis=1)
    tier_weighted_prevented_goals_observed_mean = (
        weighted.sum(axis=1) / valid_count.where(valid_count > 0)
    )

    # 4. Sign change rate, oldest observed to newest observed
    pg_ordered = pg[OLDEST_TO_NEWEST].to_numpy(dtype=float)
    sign_change = np.array(
        [_sign_change_rate(row) for row in pg_ordered], dtype=float
    )
    prevented_goals_sign_change_rate = pd.Series(sign_change, index=idx, dtype=float)

    # 5. Share of seasons with save rate >= 75
    sr_obs = sr.notna()
    sr_obs_count = sr_obs.sum(axis=1)
    sr_elite = ((sr >= 75) & sr_obs).sum(axis=1)
    save_rate_elite_season_share = (
        sr_elite / sr_obs_count.where(sr_obs_count > 0)
    ).astype(float)

    # 6. Range of clean sheet rate over observed values
    cs_obs_count = cs.notna().sum(axis=1)
    cs_range = cs.max(axis=1) - cs.min(axis=1)
    clean_sheet_rate_range_observed = cs_range.where(cs_obs_count >= 2)

    # 7. In-season market value log change (season 1)
    mv_end = _get_col(df, "mv_end_eur_s1")
    mv_start = _get_col(df, "mv_start_eur_s1")
    mv_valid = (mv_end > 0) & (mv_start > 0)
    in_season_market_value_log_change_s1 = (
        np.log(mv_end.where(mv_valid)) - np.log(mv_start.where(mv_valid))
    ).astype(float)

    # 8. Share of seasons with at least 2700 minutes
    min_obs = minutes.notna()
    min_obs_count = min_obs.sum(axis=1)
    full_count = ((minutes >= 2700) & min_obs).sum(axis=1)
    full_season_share_observed = (
        full_count / min_obs_count.where(min_obs_count > 0)
    ).astype(float)

    # 9. Peak exits per 90 across observed seasons
    exits_per90_peak_observed = exits.max(axis=1).astype(float)

    result = pd.DataFrame(
        {
            "prevented_goals_elite_season_count": prevented_goals_elite_season_count,
            "prevented_goals_latest_vs_prior_deviation": prevented_goals_latest_vs_prior_deviation,
            "tier_weighted_prevented_goals_observed_mean": tier_weighted_prevented_goals_observed_mean,
            "prevented_goals_sign_change_rate": prevented_goals_sign_change_rate,
            "save_rate_elite_season_share": save_rate_elite_season_share,
            "clean_sheet_rate_range_observed": clean_sheet_rate_range_observed,
            "in_season_market_value_log_change_s1": in_season_market_value_log_change_s1,
            "full_season_share_observed": full_season_share_observed,
            "exits_per90_peak_observed": exits_per90_peak_observed,
        },
        index=idx,
    )
    return result.astype(float)