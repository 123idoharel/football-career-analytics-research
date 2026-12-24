SLOTS = [1, 2, 3, 4, 5]


def _has_all_columns(df, required_cols):
    return all(col in df.columns for col in required_cols)


def _numeric_series(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _slot_frame(df, prefix):
    cols = [f"{prefix}_s{k}" for k in SLOTS]
    return pd.DataFrame({c: _numeric_series(df, c) for c in cols}, index=df.index)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. defensive_finishing_gap_observed_mean
    gap_cols = [f"Conceded goals per 90_s{k}" for k in SLOTS] + \
               [f"xG against per 90_s{k}" for k in SLOTS]
    if _has_all_columns(df, gap_cols):
        conceded = pd.DataFrame(
            {k: _numeric_series(df, f"Conceded goals per 90_s{k}") for k in SLOTS},
            index=df.index,
        )
        xg = pd.DataFrame(
            {k: _numeric_series(df, f"xG against per 90_s{k}") for k in SLOTS},
            index=df.index,
        )
        gaps = conceded - xg  # NaN where either is missing
        out["defensive_finishing_gap_observed_mean"] = gaps.mean(axis=1, skipna=True)
    else:
        out["defensive_finishing_gap_observed_mean"] = _nan_series(df)

    # 2. tier_weighted_prevented_goals_observed_mean
    prev_cols = [f"Prevented goals per 90_s{k}" for k in SLOTS] + \
                [f"tier_s{k}" for k in SLOTS]
    if _has_all_columns(df, prev_cols):
        prevented = pd.DataFrame(
            {k: _numeric_series(df, f"Prevented goals per 90_s{k}") for k in SLOTS},
            index=df.index,
        )
        tiers = pd.DataFrame(
            {k: _numeric_series(df, f"tier_s{k}") for k in SLOTS},
            index=df.index,
        )
        weighted = prevented * (9 - tiers) / 8  # NaN where either is missing
        out["tier_weighted_prevented_goals_observed_mean"] = weighted.mean(axis=1, skipna=True)
    else:
        out["tier_weighted_prevented_goals_observed_mean"] = _nan_series(df)

    # 3. top_tier_exposure_share
    tier_cols = [f"tier_s{k}" for k in SLOTS]
    if _has_all_columns(df, tier_cols):
        tiers = pd.DataFrame(
            {k: _numeric_series(df, f"tier_s{k}") for k in SLOTS},
            index=df.index,
        )
        observed = tiers.notna().sum(axis=1).astype("float64")
        top = (tiers == 1).sum(axis=1).astype("float64")
        out["top_tier_exposure_share"] = (top / observed.where(observed > 0))
    else:
        out["top_tier_exposure_share"] = _nan_series(df)

    # 4. paid_transfer_share_s1
    pt_cols = ["tm_prior_paid_transfer_count_s1", "tm_prior_move_count_s1"]
    if _has_all_columns(df, pt_cols):
        paid = _numeric_series(df, "tm_prior_paid_transfer_count_s1")
        moves = _numeric_series(df, "tm_prior_move_count_s1")
        out["paid_transfer_share_s1"] = paid / moves.where(moves != 0)
    else:
        out["paid_transfer_share_s1"] = _nan_series(df)

    # 5. market_value_log_change_s1_vs_s2
    mv_cols = ["mv_start_eur_s1", "mv_start_eur_s2"]
    if _has_all_columns(df, mv_cols):
        mv1 = _numeric_series(df, "mv_start_eur_s1")
        mv2 = _numeric_series(df, "mv_start_eur_s2")
        valid = (mv1 > 0) & (mv2 > 0)  # NaN comparisons evaluate to False
        out["market_value_log_change_s1_vs_s2"] = (
            np.log(mv1.where(valid)) - np.log(mv2.where(valid))
        )
    else:
        out["market_value_log_change_s1_vs_s2"] = _nan_series(df)

    # 6. clean_sheet_rate_observed_mean
    cs_cols = [f"clean_sheet_rate_s{k}" for k in SLOTS]
    if _has_all_columns(df, cs_cols):
        cs = pd.DataFrame(
            {k: _numeric_series(df, f"clean_sheet_rate_s{k}") for k in SLOTS},
            index=df.index,
        )
        out["clean_sheet_rate_observed_mean"] = cs.mean(axis=1, skipna=True)
    else:
        out["clean_sheet_rate_observed_mean"] = _nan_series(df)

    # 7. age_s1_peak_distance_sq
    if _has_all_columns(df, ["age_s1"]):
        age = _numeric_series(df, "age_s1")
        out["age_s1_peak_distance_sq"] = (age - 28) ** 2
    else:
        out["age_s1_peak_distance_sq"] = _nan_series(df)

    # 8. shot_quality_faced_per_shot_observed_mean
    sq_cols = [f"xG against per 90_s{k}" for k in SLOTS] + \
              [f"Shots against per 90_s{k}" for k in SLOTS]
    if _has_all_columns(df, sq_cols):
        xg = pd.DataFrame(
            {k: _numeric_series(df, f"xG against per 90_s{k}") for k in SLOTS},
            index=df.index,
        )
        shots = pd.DataFrame(
            {k: _numeric_series(df, f"Shots against per 90_s{k}") for k in SLOTS},
            index=df.index,
        )
        quality = xg / shots.where(shots > 0)  # NaN where shots <= 0 or missing
        out["shot_quality_faced_per_shot_observed_mean"] = quality.mean(axis=1, skipna=True)
    else:
        out["shot_quality_faced_per_shot_observed_mean"] = _nan_series(df)

    return out