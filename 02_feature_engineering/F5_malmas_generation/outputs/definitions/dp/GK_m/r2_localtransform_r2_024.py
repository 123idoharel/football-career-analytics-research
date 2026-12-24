def _norm_name(s):
    return " ".join(str(s).strip().lower().split())


def _resolve_column(df, name):
    if name in df.columns:
        return name
    target = _norm_name(name)
    for c in df.columns:
        if _norm_name(c) == target:
            return c
    return None


def _numeric_col(df, name):
    actual = _resolve_column(df, name)
    if actual is None:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[actual], errors="coerce").astype("float64")


def _slot_matrix(df, prefix, slots):
    cols = [f"{prefix}_s{k}" for k in slots]
    arrays = [_numeric_col(df, c).to_numpy(dtype=float) for c in cols]
    return np.column_stack(arrays)


def _recency_weighted_mean(df, prefix):
    vals = _slot_matrix(df, prefix, range(1, 6))
    weights = np.array([0.6 ** (k - 1) for k in range(1, 6)], dtype=float)
    obs = ~np.isnan(vals)
    w = np.where(obs, weights[None, :], 0.0)
    num = np.nansum(vals * w, axis=1)
    den = w.sum(axis=1)
    den_safe = np.where(den > 0, den, 1.0)
    out = np.where(den > 0, num / den_safe, np.nan)
    return pd.Series(out, index=df.index, dtype="float64")


def _conceded_cv(df, prefix):
    vals = _slot_matrix(df, prefix, range(1, 6))
    obs = ~np.isnan(vals)
    cnt = obs.sum(axis=1).astype(float)
    s = np.nansum(vals, axis=1)
    cnt_safe = np.where(cnt > 0, cnt, 1.0)
    m = np.where(cnt > 0, s / cnt_safe, np.nan)
    sq = np.nansum((vals - m[:, None]) ** 2, axis=1)
    sd = np.sqrt(sq / cnt_safe)
    valid = (cnt >= 2) & (m > 0)
    m_safe = np.where(valid, m, 1.0)
    out = np.where(valid, sd / m_safe, np.nan)
    return pd.Series(out, index=df.index, dtype="float64")


def _long_pass_shift(df, prefix):
    s1 = _numeric_col(df, f"{prefix}_s1").to_numpy(dtype=float)
    older = _slot_matrix(df, prefix, range(2, 6))
    obs = ~np.isnan(older)
    cnt = obs.sum(axis=1).astype(float)
    s = np.nansum(older, axis=1)
    cnt_safe = np.where(cnt > 0, cnt, 1.0)
    hist_mean = np.where(cnt > 0, s / cnt_safe, np.nan)
    valid = (~np.isnan(s1)) & (cnt > 0)
    out = np.where(valid, s1 - hist_mean, np.nan)
    return pd.Series(out, index=df.index, dtype="float64")


def derive_goalkeeper_features(df):
    result = pd.DataFrame(index=df.index)

    mv_pre = _numeric_col(df, "mv_pre_transfer_eur").to_numpy(dtype=float)
    mv_s1 = _numeric_col(df, "mv_season_start_eur_s1").to_numpy(dtype=float)
    mv_valid = (~np.isnan(mv_pre)) & (~np.isnan(mv_s1)) & (mv_s1 > 0)
    mv_s1_safe = np.where(mv_valid, mv_s1, 1.0)
    result["market_value_momentum_pre_transfer_vs_s1_start"] = np.where(
        mv_valid, mv_pre / mv_s1_safe, np.nan
    )

    result["save_rate_recency_weighted_mean"] = _recency_weighted_mean(df, "Save rate, %")
    result["xg_against_recency_weighted_mean"] = _recency_weighted_mean(df, "xG against per 90")
    result["exits_per_90_recency_weighted_mean"] = _recency_weighted_mean(df, "Exits per 90")

    short_acc = _numeric_col(df, "Accurate short / medium passes, %_s1").to_numpy(dtype=float)
    long_acc = _numeric_col(df, "Accurate long passes, %_s1").to_numpy(dtype=float)
    gap_valid = (~np.isnan(short_acc)) & (~np.isnan(long_acc))
    result["build_up_accuracy_gap_s1"] = pd.Series(
        np.where(gap_valid, short_acc - long_acc, np.nan), index=df.index, dtype="float64"
    )

    result["conceded_goals_consistency_cv"] = _conceded_cv(df, "Conceded goals per 90")

    result["long_pass_length_recent_vs_history"] = _long_pass_shift(
        df, "Average long pass length, m"
    )

    age_s1 = _numeric_col(df, "age_s1")
    result["age_at_transfer_distance_from_gk_peak"] = (age_s1 + 1 - 29).abs()

    return result