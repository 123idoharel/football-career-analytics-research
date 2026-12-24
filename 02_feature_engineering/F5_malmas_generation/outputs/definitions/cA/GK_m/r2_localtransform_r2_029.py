SLOTS = [1, 2, 3, 4, 5]


def _series_or_nan(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype("float64")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _slot_frame(df, prefix):
    return pd.DataFrame(
        {k: _series_or_nan(df, prefix + "_s" + str(k)) for k in SLOTS},
        index=df.index,
    )


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    f_gap = "defensive_finishing_gap_observed_mean"
    conceded = _slot_frame(df, "Conceded goals per 90")
    xg_against = _slot_frame(df, "xG against per 90")
    out[f_gap] = (conceded - xg_against).mean(axis=1, skipna=True)

    f_tier_prev = "tier_weighted_prevented_goals_observed_mean"
    prevented = _slot_frame(df, "Prevented goals per 90")
    tiers = _slot_frame(df, "tier")
    out[f_tier_prev] = (prevented * (9 - tiers) / 8).mean(axis=1, skipna=True)

    f_top = "top_tier_exposure_share"
    observed_count = tiers.notna().sum(axis=1).astype("float64")
    top_count = (tiers == 1).sum(axis=1).astype("float64")
    out[f_top] = top_count / observed_count.where(observed_count > 0)

    f_paid = "paid_transfer_share_s1"
    paid = _series_or_nan(df, "tm_prior_paid_transfer_count_s1")
    moves = _series_or_nan(df, "tm_prior_move_count_s1")
    out[f_paid] = paid / moves.where(moves != 0)

    f_mv = "market_value_log_change_s1_vs_s2"
    mv1 = _series_or_nan(df, "mv_start_eur_s1")
    mv2 = _series_or_nan(df, "mv_start_eur_s2")
    valid = (mv1 > 0) & (mv2 > 0)
    out[f_mv] = np.log(mv1.where(valid)) - np.log(mv2.where(valid))

    f_cs = "clean_sheet_rate_observed_mean"
    clean = _slot_frame(df, "clean_sheet_rate")
    out[f_cs] = clean.mean(axis=1, skipna=True)

    f_age = "age_s1_peak_distance_sq"
    age = _series_or_nan(df, "age_s1")
    out[f_age] = (age - 28) ** 2

    f_quality = "shot_quality_faced_per_shot_observed_mean"
    xg_faced = _slot_frame(df, "xG against per 90")
    shots_faced = _slot_frame(df, "Shots against per 90")
    quality = xg_faced / shots_faced.where(shots_faced > 0)
    out[f_quality] = quality.mean(axis=1, skipna=True)

    return out