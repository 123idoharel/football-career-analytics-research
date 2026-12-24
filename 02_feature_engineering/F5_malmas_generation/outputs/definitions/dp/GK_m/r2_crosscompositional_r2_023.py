def _resolve_column(df, candidates):
    cols = list(df.columns)
    normalized = {str(c).strip().lower(): c for c in cols}
    for cand in candidates:
        if cand in df.columns:
            return cand
        key = str(cand).strip().lower()
        if key in normalized:
            return normalized[key]
    return None


def _numeric_column(df, candidates):
    if isinstance(candidates, str):
        candidates = [candidates]
    resolved = _resolve_column(df, candidates)
    if resolved is None:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[resolved], errors="coerce").astype("float64")


def _safe_divide(numerator, denominator):
    denominator = denominator.where(denominator > 0)
    return numerator / denominator


def _save_rate_matrix(df):
    cols = [[f"Save rate, %_s{k}"] for k in range(1, 6)]
    return pd.concat([_numeric_column(df, c) for c in cols], axis=1)


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # club_level_step_up
    club_tier_d = _numeric_column(df, ["club_tier_d"])
    club_tier_s1 = _numeric_column(df, ["club_tier_s1"])
    out["club_level_step_up"] = club_tier_s1 - club_tier_d

    # prevented_goals_per_xg_faced_s1
    prevented = _numeric_column(df, ["Prevented goals per 90_s1"])
    xg_against = _numeric_column(df, ["xG against per 90_s1"])
    out["prevented_goals_per_xg_faced_s1"] = _safe_divide(prevented, xg_against)

    # league_tier_step_up
    tier_d = _numeric_column(df, ["tier_d"])
    tier_s1 = _numeric_column(df, ["tier_s1"])
    out["league_tier_step_up"] = tier_s1 - tier_d

    # market_value_to_peak_fee_ratio
    mv = _numeric_column(df, ["mv_pre_transfer_eur"])
    peak_fee = _numeric_column(df, ["tm_prior_max_fee_eur_s1"])
    out["market_value_to_peak_fee_ratio"] = _safe_divide(mv, peak_fee)

    # save rate features
    save_all = _save_rate_matrix(df)
    save_s1 = save_all.iloc[:, 0]
    older = save_all.iloc[:, 1:]
    older_mean = older.mean(axis=1, skipna=True)
    older_count = older.notna().sum(axis=1)
    contrast = save_s1 - older_mean
    valid_contrast = save_s1.notna() & (older_count > 0)
    out["save_rate_recent_vs_history_contrast"] = contrast.where(valid_contrast)

    observed_count = save_all.notna().sum(axis=1)
    mean_all = save_all.mean(axis=1, skipna=True)
    sd_all = save_all.std(axis=1, skipna=True, ddof=0)
    positive_mean = mean_all.where(mean_all > 0)
    cv = sd_all / positive_mean
    out["save_rate_consistency_cv"] = cv.where(observed_count >= 2)

    # minutes_per_appearance_s1
    minutes = _numeric_column(df, ["minutes_s1"])
    matches = _numeric_column(df, ["matches_s1"])
    out["minutes_per_appearance_s1"] = _safe_divide(minutes, matches)

    # build_up_accuracy_gap_s1
    short_acc = _numeric_column(df, ["Accurate short / medium passes, %_s1"])
    long_acc = _numeric_column(df, ["Accurate long passes, %_s1"])
    out["build_up_accuracy_gap_s1"] = short_acc - long_acc

    return out