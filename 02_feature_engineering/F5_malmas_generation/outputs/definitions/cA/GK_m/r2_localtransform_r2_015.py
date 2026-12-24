def _get_series(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _get_first_available(df, candidates):
    for col in candidates:
        if col in df.columns:
            return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _pct_rank_within_group(values, group):
    tmp = pd.DataFrame({"v": values, "g": group}, index=values.index)
    ranked = tmp.groupby("g")["v"].rank(pct=True)
    return ranked.reindex(values.index).astype(float)


def _logit_clipped(series):
    p = series.clip(lower=0.01, upper=0.99)
    return np.log(p / (1.0 - p))


def compute_derived_features(df):
    out = pd.DataFrame(index=df.index)

    tier = df["tier_s1"] if "tier_s1" in df.columns else pd.Series(np.nan, index=df.index)

    # 1. mv_end_log_pct_rank_within_tier_s1
    mv_end = _get_series(df, "mv_end_eur_s1")
    mv_end_valid = mv_end.where(mv_end > 0)
    mv_end_log = np.log(mv_end_valid)
    out["mv_end_log_pct_rank_within_tier_s1"] = _pct_rank_within_group(mv_end_log, tier)

    # 2. defensive_gap_pct_rank_within_tier_s1
    conceded = _get_series(df, "Conceded goals per 90_s1")
    xga = _get_series(df, "xG against per 90_s1")
    gap = conceded - xga
    out["defensive_gap_pct_rank_within_tier_s1"] = _pct_rank_within_group(gap, tier)

    # 3. shot_workload_pct_rank_within_tier_s1
    shots = _get_series(df, "Shots against per 90_s1")
    out["shot_workload_pct_rank_within_tier_s1"] = _pct_rank_within_group(shots, tier)

    # 4. pass_accuracy_logit_mean_observed
    logit_cols = []
    for k in range(1, 6):
        s = _get_series(df, f"Accurate passes, %_s{k}") / 100.0
        logit_cols.append(_logit_clipped(s))
    logit_df = pd.concat(logit_cols, axis=1)
    out["pass_accuracy_logit_mean_observed"] = logit_df.mean(axis=1, skipna=True)

    # 5. age_s1_peak_distance_sq
    age = _get_series(df, "age_s1")
    out["age_s1_peak_distance_sq"] = (age - 28.0) ** 2

    # 6. mv_start_log_change_s2_to_s1
    mv_s1 = _get_series(df, "mv_start_eur_s1")
    mv_s2 = _get_series(df, "mv_start_eur_s2")
    valid = (mv_s1 > 0) & (mv_s2 > 0)
    log_change = np.log(mv_s1.where(valid)) - np.log(mv_s2.where(valid))
    out["mv_start_log_change_s2_to_s1"] = log_change.astype(float)

    # 7. clean_sheet_rate_range_observed
    cs_cols = []
    for k in range(1, 6):
        s = _get_first_available(
            df,
            [f"clean_sheet_rate_s{k}", f"Clean sheet rate_s{k}"],
        )
        cs_cols.append(s)
    cs_df = pd.concat(cs_cols, axis=1)
    cs_count = cs_df.notna().sum(axis=1)
    cs_range = cs_df.max(axis=1, skipna=True) - cs_df.min(axis=1, skipna=True)
    out["clean_sheet_rate_range_observed"] = cs_range.where(cs_count >= 2).astype(float)

    # 8. effective_long_pass_reach_career_mean
    reach_cols = []
    for k in range(1, 6):
        length = _get_series(df, f"Average long pass length, m_s{k}")
        acc = _get_series(df, f"Accurate long passes, %_s{k}")
        both = length.notna() & acc.notna()
        x_k = (length * (acc / 100.0)).where(both)
        reach_cols.append(x_k)
    reach_df = pd.concat(reach_cols, axis=1)
    out["effective_long_pass_reach_career_mean"] = reach_df.mean(axis=1, skipna=True)

    # 9. save_rate_s1_pct_rank_within_tier
    save_rate = _get_series(df, "Save rate, %_s1")
    out["save_rate_s1_pct_rank_within_tier"] = _pct_rank_within_group(save_rate, tier)

    # 10. paid_transfer_share_of_moves_s1
    paid = _get_series(df, "tm_prior_paid_transfer_count_s1")
    moves = _get_series(df, "tm_prior_move_count_s1")
    moves_valid = moves.where(moves != 0)
    out["paid_transfer_share_of_moves_s1"] = (paid / moves_valid).astype(float)

    return out[[
        "mv_end_log_pct_rank_within_tier_s1",
        "defensive_gap_pct_rank_within_tier_s1",
        "shot_workload_pct_rank_within_tier_s1",
        "pass_accuracy_logit_mean_observed",
        "age_s1_peak_distance_sq",
        "mv_start_log_change_s2_to_s1",
        "clean_sheet_rate_range_observed",
        "effective_long_pass_reach_career_mean",
        "save_rate_s1_pct_rank_within_tier",
        "paid_transfer_share_of_moves_s1",
    ]]