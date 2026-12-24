def _norm(name):
    return "".join(ch for ch in str(name).lower() if ch.isalnum())


def _resolve_column(df, candidates):
    lookup = {}
    for col in df.columns:
        lookup.setdefault(_norm(col), col)
    for cand in candidates:
        key = _norm(cand)
        if key in lookup:
            return lookup[key]
    return None


def _get_numeric(df, candidates):
    col = _resolve_column(df, candidates)
    if col is None:
        return None
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _pct_rank_within_group(values, group):
    tmp = pd.DataFrame({"v": values.values, "g": group.values}, index=values.index)
    ranked = tmp.groupby("g")["v"].rank(pct=True)
    return ranked.reindex(values.index).astype(float)


def _logit_clipped(series):
    p = series.clip(lower=0.01, upper=0.99)
    return np.log(p / (1.0 - p))


def compute_derived_features(df):
    out = pd.DataFrame(index=df.index)

    tier_raw = _get_numeric(df, ["tier_s1"])
    if tier_raw is None:
        tier_raw = _resolve_column(df, ["tier_s1"])
        tier = df[tier_raw] if tier_raw is not None else None
    else:
        tier = tier_raw
    if tier is not None:
        tier = pd.Series(tier.values, index=df.index)

    # 1. mv_end_log_pct_rank_within_tier_s1
    mv_end = _get_numeric(df, ["mv_end_eur_s1"])
    if mv_end is not None and tier is not None:
        mv_end_log = np.log(mv_end.where(mv_end > 0))
        out["mv_end_log_pct_rank_within_tier_s1"] = _pct_rank_within_group(mv_end_log, tier)

    # 2. defensive_gap_pct_rank_within_tier_s1
    conceded = _get_numeric(df, ["Conceded goals per 90_s1"])
    xga = _get_numeric(df, ["xG against per 90_s1"])
    if conceded is not None and xga is not None and tier is not None:
        gap = conceded - xga
        out["defensive_gap_pct_rank_within_tier_s1"] = _pct_rank_within_group(gap, tier)

    # 3. shot_workload_pct_rank_within_tier_s1
    shots = _get_numeric(df, ["Shots against per 90_s1"])
    if shots is not None and tier is not None:
        out["shot_workload_pct_rank_within_tier_s1"] = _pct_rank_within_group(shots, tier)

    # 4. pass_accuracy_logit_mean_observed
    logit_cols = []
    for k in range(1, 6):
        s = _get_numeric(df, [f"Accurate passes, %_s{k}"])
        if s is not None:
            logit_cols.append(_logit_clipped(s / 100.0))
    if logit_cols:
        out["pass_accuracy_logit_mean_observed"] = pd.concat(logit_cols, axis=1).mean(axis=1, skipna=True)

    # 5. age_s1_peak_distance_sq
    age = _get_numeric(df, ["age_s1"])
    if age is not None:
        out["age_s1_peak_distance_sq"] = (age - 28.0) ** 2

    # 6. mv_start_log_change_s2_to_s1
    mv_s1 = _get_numeric(df, ["mv_start_eur_s1"])
    mv_s2 = _get_numeric(df, ["mv_start_eur_s2"])
    if mv_s1 is not None and mv_s2 is not None:
        valid = (mv_s1 > 0) & (mv_s2 > 0)
        out["mv_start_log_change_s2_to_s1"] = (
            np.log(mv_s1.where(valid)) - np.log(mv_s2.where(valid))
        ).astype(float)

    # 7. clean_sheet_rate_range_observed
    cs_cols = []
    for k in range(1, 6):
        s = _get_numeric(df, [f"Clean sheet rate_s{k}", f"clean_sheet_rate_s{k}"])
        if s is not None:
            cs_cols.append(s)
    if cs_cols:
        cs_df = pd.concat(cs_cols, axis=1)
        cs_count = cs_df.notna().sum(axis=1)
        cs_range = cs_df.max(axis=1, skipna=True) - cs_df.min(axis=1, skipna=True)
        out["clean_sheet_rate_range_observed"] = cs_range.where(cs_count >= 2).astype(float)

    # 8. effective_long_pass_reach_career_mean
    reach_cols = []
    for k in range(1, 6):
        length = _get_numeric(df, [f"Average long pass length, m_s{k}"])
        acc = _get_numeric(df, [f"Accurate long passes, %_s{k}"])
        if length is not None and acc is not None:
            both = length.notna() & acc.notna()
            reach_cols.append((length * (acc / 100.0)).where(both))
    if reach_cols:
        out["effective_long_pass_reach_career_mean"] = pd.concat(reach_cols, axis=1).mean(axis=1, skipna=True)

    # 9. save_rate_s1_pct_rank_within_tier
    save_rate = _get_numeric(df, ["Save rate, %_s1"])
    if save_rate is not None and tier is not None:
        out["save_rate_s1_pct_rank_within_tier"] = _pct_rank_within_group(save_rate, tier)

    # 10. paid_transfer_share_of_moves_s1
    paid = _get_numeric(df, ["tm_prior_paid_transfer_count_s1"])
    moves = _get_numeric(df, ["tm_prior_move_count_s1"])
    if paid is not None and moves is not None:
        out["paid_transfer_share_of_moves_s1"] = (paid / moves.where(moves != 0)).astype(float)

    return out