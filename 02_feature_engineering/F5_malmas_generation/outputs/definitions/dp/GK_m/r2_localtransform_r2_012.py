SLOT_WEIGHTS = np.array([0.6 ** (k - 1) for k in range(1, 6)], dtype=float)


def _numeric_column(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _recency_weighted_mean(df, base_prefix):
    cols = [f"{base_prefix}_s{k}" for k in range(1, 6)]
    matrix = np.column_stack([_numeric_column(df, c).to_numpy() for c in cols])
    observed = ~np.isnan(matrix)
    num = np.nansum(matrix * SLOT_WEIGHTS, axis=1)
    den = (observed * SLOT_WEIGHTS).sum(axis=1)
    result = np.full(matrix.shape[0], np.nan, dtype=float)
    valid = den > 0
    result[valid] = num[valid] / den[valid]
    return pd.Series(result, index=df.index, dtype=float)


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    out["save_rate_recency_weighted_mean"] = _recency_weighted_mean(df, "Save rate, %")
    out["xg_against_recency_weighted_mean"] = _recency_weighted_mean(df, "xG against per 90")
    out["prevented_goals_recency_weighted_mean"] = _recency_weighted_mean(df, "Prevented goals per 90")
    out["exits_per_90_recency_weighted_mean"] = _recency_weighted_mean(df, "Exits per 90")

    mv_pre = _numeric_column(df, "mv_pre_transfer_eur")
    mv_start = _numeric_column(df, "mv_season_start_eur_s1")
    safe_start = mv_start.where(mv_start != 0)
    out["market_value_pre_transfer_to_season_start_ratio"] = mv_pre / safe_start

    paid = _numeric_column(df, "tm_prior_paid_transfer_count_s1")
    moves = _numeric_column(df, "tm_prior_move_count_s1")
    safe_moves = moves.where(moves > 0)
    out["paid_transfer_share_s1"] = paid / safe_moves

    age = _numeric_column(df, "age_s1")
    safe_age = age.where(age > 0)
    out["prior_moves_per_year_of_age_s1"] = moves / safe_age

    return out