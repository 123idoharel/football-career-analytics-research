def _safe_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _check_columns(df, required):
    missing = [c for c in required if c not in df.columns]
    return missing


def compute_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # log_mv_end_level_s1
    if not _check_columns(df, ["mv_end_eur_s1"]):
        x = _safe_numeric(df, "mv_end_eur_s1")
        valid = x.where(x > 0)
        out["log_mv_end_level_s1"] = np.log(valid)
    else:
        out["log_mv_end_level_s1"] = np.nan

    # log1p_career_peak_fee_s1
    if not _check_columns(df, ["tm_prior_max_fee_eur_s1"]):
        x = _safe_numeric(df, "tm_prior_max_fee_eur_s1")
        valid = x.where(x >= 0)
        out["log1p_career_peak_fee_s1"] = np.log1p(valid)
    else:
        out["log1p_career_peak_fee_s1"] = np.nan

    # age_distance_from_prime_s1
    if not _check_columns(df, ["age_s1"]):
        x = _safe_numeric(df, "age_s1")
        out["age_distance_from_prime_s1"] = (x - 27) ** 2
    else:
        out["age_distance_from_prime_s1"] = np.nan

    # is_top_quartile_club_s1
    if not _check_columns(df, ["club_tier_s1"]):
        x = _safe_numeric(df, "club_tier_s1")
        flag = pd.Series(np.nan, index=df.index, dtype="float64")
        flag = flag.mask(x == 1, 1.0)
        flag = flag.mask(x.isin([2, 3, 4]), 0.0)
        out["is_top_quartile_club_s1"] = flag
    else:
        out["is_top_quartile_club_s1"] = np.nan

    # log1p_injury_days_out_s1
    if not _check_columns(df, ["inj_days_out_s1"]):
        x = _safe_numeric(df, "inj_days_out_s1")
        valid = x.where(x >= 0)
        out["log1p_injury_days_out_s1"] = np.log1p(valid)
    else:
        out["log1p_injury_days_out_s1"] = np.nan

    # log1p_prior_club_moves_s1
    if not _check_columns(df, ["tm_prior_move_count_s1"]):
        x = _safe_numeric(df, "tm_prior_move_count_s1")
        valid = x.where(x >= 0)
        out["log1p_prior_club_moves_s1"] = np.log1p(valid)
    else:
        out["log1p_prior_club_moves_s1"] = np.nan

    # is_tall_defender_height
    if not _check_columns(df, ["height"]):
        x = _safe_numeric(df, "height")
        flag = pd.Series(np.nan, index=df.index, dtype="float64")
        flag = flag.mask(x >= 188, 1.0)
        flag = flag.mask(x < 188, 0.0)
        out["is_tall_defender_height"] = flag
    else:
        out["is_tall_defender_height"] = np.nan

    # log1p_paid_transfer_count_s1
    if not _check_columns(df, ["tm_prior_paid_transfer_count_s1"]):
        x = _safe_numeric(df, "tm_prior_paid_transfer_count_s1")
        valid = x.where(x >= 0)
        out["log1p_paid_transfer_count_s1"] = np.log1p(valid)
    else:
        out["log1p_paid_transfer_count_s1"] = np.nan

    return out