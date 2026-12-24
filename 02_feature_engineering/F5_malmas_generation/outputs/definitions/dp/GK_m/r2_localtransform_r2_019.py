SLOT_WEIGHTS = np.array([0.6 ** 0, 0.6 ** 1, 0.6 ** 2, 0.6 ** 3, 0.6 ** 4], dtype=float)


def _normalise_name(name):
    return "".join(str(name).lower().split())


def _resolve_column(df, candidate):
    if candidate in df.columns:
        return candidate
    target = _normalise_name(candidate)
    for col in df.columns:
        if _normalise_name(col) == target:
            return col
    return None


def _to_float_series(df, column_name):
    resolved = _resolve_column(df, column_name)
    if resolved is not None:
        return pd.to_numeric(df[resolved], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_series(df, base_name):
    return [_to_float_series(df, f"{base_name}_s{k}") for k in range(1, 6)]


def _weighted_mean_from_slots(slot_series_list, index):
    if len(slot_series_list) == 0:
        return pd.Series(np.nan, index=index, dtype=float)
    matrix = np.column_stack([s.to_numpy(dtype=float) for s in slot_series_list])
    observed = ~np.isnan(matrix)
    filled = np.where(observed, matrix, 0.0)
    numerator = (filled * SLOT_WEIGHTS).sum(axis=1)
    denominator = (observed * SLOT_WEIGHTS).sum(axis=1)
    result = np.full(matrix.shape[0], np.nan, dtype=float)
    valid = denominator > 0
    result[valid] = numerator[valid] / denominator[valid]
    return pd.Series(result, index=index, dtype=float)


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    save_rate_slots = _slot_series(df, "Save rate, %")
    xg_against_slots = _slot_series(df, "xG against per 90")
    prevented_slots = _slot_series(df, "Prevented goals per 90")
    exits_slots = _slot_series(df, "Exits per 90")

    out["save_rate_recency_weighted_mean"] = _weighted_mean_from_slots(save_rate_slots, df.index)
    out["xg_against_recency_weighted_mean"] = _weighted_mean_from_slots(xg_against_slots, df.index)
    out["prevented_goals_recency_weighted_mean"] = _weighted_mean_from_slots(prevented_slots, df.index)
    out["exits_per_90_recency_weighted_mean"] = _weighted_mean_from_slots(exits_slots, df.index)

    mv_pre = _to_float_series(df, "mv_pre_transfer_eur")
    mv_start = _to_float_series(df, "mv_season_start_eur_s1")
    out["market_value_pre_transfer_to_season_start_ratio"] = mv_pre / mv_start.where(mv_start != 0)

    paid = _to_float_series(df, "tm_prior_paid_transfer_count_s1")
    moves = _to_float_series(df, "tm_prior_move_count_s1")
    out["paid_transfer_share_s1"] = paid / moves.where(moves > 0)

    age = _to_float_series(df, "age_s1")
    out["prior_moves_per_year_of_age_s1"] = moves / age.where(age > 0)

    return out