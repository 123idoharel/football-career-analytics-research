def _numeric_col(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype("float64")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _conceded_minus_xg_against_s1(df):
    cols = ["Conceded goals per 90_s1", "xG against per 90_s1"]
    if not _has_columns(df, cols):
        return _nan_series(df)
    conceded = _numeric_col(df, cols[0])
    xg_against = _numeric_col(df, cols[1])
    return conceded - xg_against


def _club_tier_step_at_transfer(df):
    cols = ["club_tier_d", "club_tier_s1"]
    if not _has_columns(df, cols):
        return _nan_series(df)
    tier_d = _numeric_col(df, cols[0])
    tier_s1 = _numeric_col(df, cols[1])
    return tier_d - tier_s1


def _save_rate_recent_vs_history(df):
    cols = [f"Save rate, %_s{k}" for k in range(1, 6)]
    if not _has_columns(df, cols):
        return _nan_series(df)
    s1 = _numeric_col(df, cols[0])
    older = pd.concat([_numeric_col(df, c) for c in cols[1:]], axis=1)
    # mean over observed (non-null) older slots; NaN when none observed
    older_mean = older.mean(axis=1, skipna=True)
    return s1 - older_mean


def _shots_against_workload_recent_vs_history(df):
    cols = [f"Shots against per 90_s{k}" for k in range(1, 6)]
    if not _has_columns(df, cols):
        return _nan_series(df)
    s1 = _numeric_col(df, cols[0])
    older = pd.concat([_numeric_col(df, c) for c in cols[1:]], axis=1)
    baseline = older.mean(axis=1, skipna=True)
    valid = s1.notna() & baseline.notna() & (baseline != 0)
    result = _nan_series(df)
    result.loc[valid] = s1[valid] / baseline[valid]
    return result


def _vertical_pass_share_s1(df):
    cols = ["Vertical passes per 90_s1", "Passes per 90_s1"]
    if not _has_columns(df, cols):
        return _nan_series(df)
    vertical = _numeric_col(df, cols[0])
    passes = _numeric_col(df, cols[1])
    valid = vertical.notna() & passes.notna() & (passes > 0)
    result = _nan_series(df)
    result.loc[valid] = vertical[valid] / passes[valid]
    return result


def _aerial_duel_win_recency_weighted(df):
    won_cols = [f"Aerial duels won, %_s{k}" for k in range(1, 6)]
    per90_cols = [f"Aerial duels per 90_s{k}" for k in range(1, 6)]
    if not _has_columns(df, won_cols + per90_cols):
        return _nan_series(df)
    num = _nan_series(df).fillna(0.0)
    den = _nan_series(df).fillna(0.0)
    for k in range(1, 6):
        won = _numeric_col(df, won_cols[k - 1])
        per90 = _numeric_col(df, per90_cols[k - 1])
        valid = (won.notna() & per90.notna()).astype("float64")
        w = 0.6 ** (k - 1)
        num = num + w * won.fillna(0.0) * valid
        den = den + w * valid
    result = _nan_series(df)
    mask = den > 0
    result.loc[mask] = num[mask] / den[mask]
    return result


def _clean_sheet_rate_consistency(df):
    cols = [f"clean_sheet_rate_s{k}" for k in range(1, 6)]
    if not _has_columns(df, cols):
        return _nan_series(df)
    rates = pd.concat([_numeric_col(df, c) for c in cols], axis=1)
    count = rates.notna().sum(axis=1)
    mean = rates.mean(axis=1, skipna=True)
    std = rates.std(axis=1, skipna=True, ddof=1)
    valid = (count >= 2) & mean.notna() & std.notna() & (mean != 0)
    result = _nan_series(df)
    result.loc[valid] = std[valid] / mean[valid]
    return result


def _market_value_to_peak_fee_ratio(df):
    cols = ["mv_pre_transfer_eur", "tm_prior_max_fee_eur_s1"]
    if not _has_columns(df, cols):
        return _nan_series(df)
    mv = _numeric_col(df, cols[0])
    fee = _numeric_col(df, cols[1])
    valid = mv.notna() & fee.notna() & (fee != 0)
    result = _nan_series(df)
    result.loc[valid] = mv[valid] / fee[valid]
    return result


def derive_goalkeeper_features(df):
    out = pd.DataFrame(index=df.index)
    out["conceded_minus_xg_against_s1"] = _conceded_minus_xg_against_s1(df)
    out["club_tier_step_at_transfer"] = _club_tier_step_at_transfer(df)
    out["save_rate_recent_vs_history"] = _save_rate_recent_vs_history(df)
    out["shots_against_workload_recent_vs_history"] = _shots_against_workload_recent_vs_history(df)
    out["vertical_pass_share_s1"] = _vertical_pass_share_s1(df)
    out["aerial_duel_win_recency_weighted"] = _aerial_duel_win_recency_weighted(df)
    out["clean_sheet_rate_consistency"] = _clean_sheet_rate_consistency(df)
    out["market_value_to_peak_fee_ratio"] = _market_value_to_peak_fee_ratio(df)
    return out