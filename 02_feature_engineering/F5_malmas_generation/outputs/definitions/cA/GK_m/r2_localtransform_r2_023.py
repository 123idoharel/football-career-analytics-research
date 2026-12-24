def _numeric_column(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _market_value_end_log_pct_rank_s1(df):
    out = pd.Series(np.nan, index=df.index, dtype="float64")
    if not _has_columns(df, ["mv_end_eur_s1"]):
        return out
    mv = _numeric_column(df, "mv_end_eur_s1")
    valid = mv > 0
    log_mv = pd.Series(np.nan, index=df.index, dtype="float64")
    log_mv[valid] = np.log(mv[valid])
    return log_mv.rank(pct=True)


def _paid_transfer_share_s1(df):
    out = pd.Series(np.nan, index=df.index, dtype="float64")
    if not _has_columns(df, ["tm_prior_paid_transfer_count_s1", "tm_prior_move_count_s1"]):
        return out
    paid = _numeric_column(df, "tm_prior_paid_transfer_count_s1")
    moves = _numeric_column(df, "tm_prior_move_count_s1")
    denom = moves.where(moves != 0)
    return paid / denom


def _career_moves_per_career_year_s1(df):
    out = pd.Series(np.nan, index=df.index, dtype="float64")
    if not _has_columns(df, ["tm_prior_move_count_s1", "age_s1"]):
        return out
    moves = _numeric_column(df, "tm_prior_move_count_s1")
    age = _numeric_column(df, "age_s1")
    career_years = age - 16
    denom = career_years.where(career_years > 0)
    return moves / denom


def _aerial_duels_won_per90_mean_observed(df):
    out = pd.Series(np.nan, index=df.index, dtype="float64")
    products = []
    for k in range(1, 6):
        vol_col = f"Aerial duels per 90_s{k}"
        pct_col = f"Aerial duels won, %_s{k}"
        if not _has_columns(df, [vol_col, pct_col]):
            continue
        vol = _numeric_column(df, vol_col)
        pct = _numeric_column(df, pct_col)
        products.append(vol * pct / 100.0)
    if not products:
        return out
    prod_df = pd.concat(products, axis=1)
    return prod_df.mean(axis=1, skipna=True)


def _prevented_goals_dispersion_observed(df):
    out = pd.Series(np.nan, index=df.index, dtype="float64")
    cols = [f"Prevented goals per 90_s{k}" for k in range(1, 6)]
    present = [c for c in cols if c in df.columns]
    if not present:
        return out
    vals = pd.concat([_numeric_column(df, c) for c in present], axis=1)
    counts = vals.notna().sum(axis=1)
    std = vals.std(axis=1, ddof=0, skipna=True)
    return std.where(counts >= 2)


def _tier_weighted_save_rate_s1(df):
    out = pd.Series(np.nan, index=df.index, dtype="float64")
    if not _has_columns(df, ["Save rate, %_s1", "tier_s1"]):
        return out
    save = _numeric_column(df, "Save rate, %_s1")
    tier = _numeric_column(df, "tier_s1")
    save_clipped = save.clip(lower=60.5, upper=78.42)
    return save_clipped * (9 - tier) / 8.0


def _age_s1_peak_distance_sq(df):
    out = pd.Series(np.nan, index=df.index, dtype="float64")
    if not _has_columns(df, ["age_s1"]):
        return out
    age = _numeric_column(df, "age_s1")
    return (age - 28) ** 2


def build_derived_features(df):
    result = pd.DataFrame(index=df.index)
    result["market_value_end_log_pct_rank_s1"] = _market_value_end_log_pct_rank_s1(df)
    result["paid_transfer_share_s1"] = _paid_transfer_share_s1(df)
    result["career_moves_per_career_year_s1"] = _career_moves_per_career_year_s1(df)
    result["aerial_duels_won_per90_mean_observed"] = _aerial_duels_won_per90_mean_observed(df)
    result["prevented_goals_dispersion_observed"] = _prevented_goals_dispersion_observed(df)
    result["tier_weighted_save_rate_s1"] = _tier_weighted_save_rate_s1(df)
    result["age_s1_peak_distance_sq"] = _age_s1_peak_distance_sq(df)
    return result