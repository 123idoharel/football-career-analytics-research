SLOTS = [1, 2, 3, 4, 5]


def _num(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _slot_matrix(df, prefix):
    return pd.DataFrame(
        {k: _num(df, f"{prefix}_s{k}") for k in SLOTS},
        index=df.index,
    )


def _nan_col(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. defensive_finishing_gap_observed_mean
    conceded = _slot_matrix(df, "Conceded goals per 90")
    xg_against = _slot_matrix(df, "xG against per 90")
    gaps = conceded - xg_against
    out["defensive_finishing_gap_observed_mean"] = gaps.mean(axis=1, skipna=True)

    # 2. tier_weighted_prevented_goals_observed_mean
    prevented = _slot_matrix(df, "Prevented goals per 90")
    tiers_for_prev = _slot_matrix(df, "tier")
    weighted = prevented * (9 - tiers_for_prev) / 8
    out["tier_weighted_prevented_goals_observed_mean"] = weighted.mean(axis=1, skipna=True)

    # 3. top_tier_exposure_share
    tiers = _slot_matrix(df, "tier")
    observed = tiers.notna().sum(axis=1).astype("float64")
    top = (tiers == 1).sum(axis=1).astype("float64")
    out["top_tier_exposure_share"] = top / observed.where(observed > 0)

    # 4. paid_transfer_share_s1
    paid = _num(df, "tm_prior_paid_transfer_count_s1")
    moves = _num(df, "tm_prior_move_count_s1")
    out["paid_transfer_share_s1"] = paid / moves.where(moves != 0)

    # 5. market_value_log_change_s1_vs_s2
    mv1 = _num(df, "mv_start_eur_s1")
    mv2 = _num(df, "mv_start_eur_s2")
    valid = (mv1 > 0) & (mv2 > 0)
    out["market_value_log_change_s1_vs_s2"] = (
        np.log(mv1.where(valid)) - np.log(mv2.where(valid))
    )

    # 6. clean_sheet_rate_observed_mean
    cs = _slot_matrix(df, "clean_sheet_rate")
    out["clean_sheet_rate_observed_mean"] = cs.mean(axis=1, skipna=True)

    # 7. age_s1_peak_distance_sq
    age = _num(df, "age_s1")
    out["age_s1_peak_distance_sq"] = (age - 28) ** 2

    # 8. shot_quality_faced_per_shot_observed_mean
    xg = _slot_matrix(df, "xG against per 90")
    shots = _slot_matrix(df, "Shots against per 90")
    quality = xg / shots.where(shots > 0)
    out["shot_quality_faced_per_shot_observed_mean"] = quality.mean(axis=1, skipna=True)

    return out