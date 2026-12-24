def _safe_numeric(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype("float64")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def build_derived_features(df):
    result = pd.DataFrame(index=df.index)

    # market_value_end_log_pct_rank_s1
    if "mv_end_eur_s1" in df.columns:
        mv = _safe_numeric(df, "mv_end_eur_s1")
        log_mv = pd.Series(np.nan, index=df.index, dtype="float64")
        pos = mv > 0
        log_mv.loc[pos] = np.log(mv.loc[pos])
        result["market_value_end_log_pct_rank_s1"] = log_mv.rank(pct=True)
    else:
        result["market_value_end_log_pct_rank_s1"] = np.nan

    # paid_transfer_share_s1
    if "tm_prior_paid_transfer_count_s1" in df.columns and "tm_prior_move_count_s1" in df.columns:
        paid = _safe_numeric(df, "tm_prior_paid_transfer_count_s1")
        moves = _safe_numeric(df, "tm_prior_move_count_s1")
        denom = moves.where(moves != 0)
        result["paid_transfer_share_s1"] = paid / denom
    else:
        result["paid_transfer_share_s1"] = np.nan

    # career_moves_per_career_year_s1
    if "tm_prior_move_count_s1" in df.columns and "age_s1" in df.columns:
        moves = _safe_numeric(df, "tm_prior_move_count_s1")
        age = _safe_numeric(df, "age_s1")
        career_years = (age - 16).where(lambda s: s > 0)
        result["career_moves_per_career_year_s1"] = moves / career_years
    else:
        result["career_moves_per_career_year_s1"] = np.nan

    # aerial_duels_won_per90_mean_observed
    aerial_products = []
    for k in range(1, 6):
        vol_col = f"Aerial duels per 90_s{k}"
        pct_col = f"Aerial duels won, %_s{k}"
        if vol_col in df.columns and pct_col in df.columns:
            vol = _safe_numeric(df, vol_col)
            pct = _safe_numeric(df, pct_col)
            aerial_products.append(vol * pct / 100.0)
    if aerial_products:
        result["aerial_duels_won_per90_mean_observed"] = pd.concat(
            aerial_products, axis=1
        ).mean(axis=1, skipna=True)
    else:
        result["aerial_duels_won_per90_mean_observed"] = np.nan

    # prevented_goals_dispersion_observed
    pg_cols = [f"Prevented goals per 90_s{k}" for k in range(1, 6)]
    pg_present = [c for c in pg_cols if c in df.columns]
    if pg_present:
        pg_vals = pd.concat([_safe_numeric(df, c) for c in pg_present], axis=1)
        counts = pg_vals.notna().sum(axis=1)
        pg_std = pg_vals.std(axis=1, ddof=0, skipna=True)
        result["prevented_goals_dispersion_observed"] = pg_std.where(counts >= 2)
    else:
        result["prevented_goals_dispersion_observed"] = np.nan

    # tier_weighted_save_rate_s1
    if "Save rate, %_s1" in df.columns and "tier_s1" in df.columns:
        save = _safe_numeric(df, "Save rate, %_s1")
        tier = _safe_numeric(df, "tier_s1")
        save_clipped = save.clip(lower=60.5, upper=78.42)
        result["tier_weighted_save_rate_s1"] = save_clipped * (9 - tier) / 8.0
    else:
        result["tier_weighted_save_rate_s1"] = np.nan

    # age_s1_peak_distance_sq
    if "age_s1" in df.columns:
        age_sq = _safe_numeric(df, "age_s1")
        result["age_s1_peak_distance_sq"] = (age_sq - 28) ** 2
    else:
        result["age_s1_peak_distance_sq"] = np.nan

    return result