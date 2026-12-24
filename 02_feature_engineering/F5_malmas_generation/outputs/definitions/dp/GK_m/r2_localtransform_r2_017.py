SLOT_WEIGHTS = np.array([0.6 ** 0, 0.6 ** 1, 0.6 ** 2, 0.6 ** 3, 0.6 ** 4], dtype=float)


def _to_float_series(df, column_name):
    if column_name in df.columns:
        return pd.to_numeric(df[column_name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _weighted_mean_from_slots(slot_series_list):
    matrix = np.column_stack([s.to_numpy(dtype=float) for s in slot_series_list])
    observed = ~np.isnan(matrix)
    filled = np.where(observed, matrix, 0.0)
    numerator = (filled * SLOT_WEIGHTS).sum(axis=1)
    denominator = (observed * SLOT_WEIGHTS).sum(axis=1)
    result = np.full(matrix.shape[0], np.nan, dtype=float)
    valid = denominator > 0
    result[valid] = numerator[valid] / denominator[valid]
    return result


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    save_rate_slots = [
        _to_float_series(df, "Save rate, %_s1"),
        _to_float_series(df, "Save rate, %_s2"),
        _to_float_series(df, "Save rate, %_s3"),
        _to_float_series(df, "Save rate, %_s4"),
        _to_float_series(df, "Save rate, %_s5"),
    ]
    xg_against_slots = [
        _to_float_series(df, "xG against per 90_s1"),
        _to_float_series(df, "xG against per 90_s2"),
        _to_float_series(df, "xG against per 90_s3"),
        _to_float_series(df, "xG against per 90_s4"),
        _to_float_series(df, "xG against per 90_s5"),
    ]
    prevented_slots = [
        _to_float_series(df, "Prevented goals per 90_s1"),
        _to_float_series(df, "Prevented goals per 90_s2"),
        _to_float_series(df, "Prevented goals per 90_s3"),
        _to_float_series(df, "Prevented goals per 90_s4"),
        _to_float_series(df, "Prevented goals per 90_s5"),
    ]
    exits_slots = [
        _to_float_series(df, "Exits per 90_s1"),
        _to_float_series(df, "Exits per 90_s2"),
        _to_float_series(df, "Exits per 90_s3"),
        _to_float_series(df, "Exits per 90_s4"),
        _to_float_series(df, "Exits per 90_s5"),
    ]

    out["save_rate_recency_weighted_mean"] = _weighted_mean_from_slots(save_rate_slots)
    out["xg_against_recency_weighted_mean"] = _weighted_mean_from_slots(xg_against_slots)
    out["prevented_goals_recency_weighted_mean"] = _weighted_mean_from_slots(prevented_slots)
    out["exits_per_90_recency_weighted_mean"] = _weighted_mean_from_slots(exits_slots)

    mv_pre = _to_float_series(df, "mv_pre_transfer_eur")
    mv_start = _to_float_series(df, "mv_season_start_eur_s1")
    out["market_value_pre_transfer_to_season_start_ratio"] = mv_pre / mv_start.where(mv_start != 0)

    paid = _to_float_series(df, "tm_prior_paid_transfer_count_s1")
    moves = _to_float_series(df, "tm_prior_move_count_s1")
    out["paid_transfer_share_s1"] = paid / moves.where(moves > 0)

    age = _to_float_series(df, "age_s1")
    out["prior_moves_per_year_of_age_s1"] = moves / age.where(age > 0)

    return out