def _numeric_col(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _slot_matrix(df, prefix, n_slots=5):
    cols = [_numeric_col(df, f"{prefix}_s{k}") for k in range(1, n_slots + 1)]
    return pd.concat(cols, axis=1)


def _mean_observed(df, prefix):
    mat = _slot_matrix(df, prefix)
    return mat.mean(axis=1, skipna=True)


def _pooled_xg_per_shot(df):
    xg = _slot_matrix(df, "xG per 90")
    shots = _slot_matrix(df, "Shots per 90")
    mask = xg.notna() & shots.notna()
    sum_xg = xg.where(mask).sum(axis=1, min_count=1)
    sum_shots = shots.where(mask).sum(axis=1, min_count=1)
    return sum_xg / sum_shots.where(sum_shots > 0)


def _aerial_wins_per90_mean(df):
    duels = _slot_matrix(df, "Aerial duels per 90")
    pct = _slot_matrix(df, "Aerial duels won, %")
    products = duels * pct / 100.0
    return products.mean(axis=1, skipna=True)


def _valuation_to_peak_ratio(df):
    mv = _numeric_col(df, "mv_start_eur_s1")
    tm = _numeric_col(df, "tm_prior_max_fee_eur_s1")
    valid = mv.notna() & tm.notna() & (tm > 0)
    return mv / tm.where(valid)


def _age_distance_from_peak(df):
    age = _numeric_col(df, "age_s1")
    return (age - 27).abs()


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    out["valuation_to_career_peak_fee_ratio"] = _valuation_to_peak_ratio(df)
    out["pooled_xg_per_shot_observed"] = _pooled_xg_per_shot(df)
    out["aerial_wins_per90_mean_observed"] = _aerial_wins_per90_mean(df)
    out["box_touches_per90_mean_observed"] = _mean_observed(df, "Touches in box per 90")
    out["successful_attacking_actions_mean_observed"] = _mean_observed(
        df, "Successful attacking actions per 90"
    )
    out["age_distance_from_peak"] = _age_distance_from_peak(df)
    out["progressive_runs_per90_mean_observed"] = _mean_observed(
        df, "Progressive runs per 90"
    )
    out["shots_on_target_pct_mean_observed"] = _mean_observed(
        df, "Shots on target, %"
    )

    return out