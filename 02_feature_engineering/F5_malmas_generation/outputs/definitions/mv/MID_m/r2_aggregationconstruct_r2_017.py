def _get_numeric(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _positive_log(series):
    positive = series.where(series > 0)
    return pd.Series(np.log(positive.to_numpy(dtype=float)), index=series.index, dtype=float)


def _safe_divide(numerator, denominator, valid_mask):
    denom = denominator.where(valid_mask)
    return numerator / denom


def _season_cols(prefix, suffixes):
    return [f"{prefix}{s}" for s in suffixes]


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. mv_log_gap_to_career_peak_fee
    mv_s1 = _get_numeric(df, "mv_season_end_eur_s1")
    prior_fee = _get_numeric(df, "tm_prior_max_fee_eur_s1")
    log_mv_s1 = _positive_log(mv_s1)
    log_fee = _positive_log(prior_fee)
    out["mv_log_gap_to_career_peak_fee"] = log_mv_s1 - log_fee

    # 2. mv_log_drawdown_from_observed_peak
    mv_cols = _season_cols("mv_season_end_eur_s", ["1", "2", "3", "4", "5"])
    log_mv_all = pd.concat(
        [_positive_log(_get_numeric(df, c)) for c in mv_cols], axis=1
    )
    log_mv_all.columns = mv_cols
    observed_peak = log_mv_all.max(axis=1, skipna=True)
    drawdown = log_mv_all[mv_cols[0]] - observed_peak
    out["mv_log_drawdown_from_observed_peak"] = drawdown.where(log_mv_all[mv_cols[0]].notna())

    # 3. xa_per90_recent_minus_history_mean
    xa_s1 = _get_numeric(df, "xA per 90_s1")
    xa_hist_cols = _season_cols("xA per 90_s", ["2", "3", "4", "5"])
    xa_hist = pd.concat(
        [_get_numeric(df, c) for c in xa_hist_cols], axis=1
    )
    xa_hist.columns = xa_hist_cols
    hist_mean = xa_hist.mean(axis=1, skipna=True)
    hist_observed = xa_hist.notna().sum(axis=1) >= 1
    out["xa_per90_recent_minus_history_mean"] = (xa_s1 - hist_mean).where(
        xa_s1.notna() & hist_observed
    )

    # 4. completed_box_passes_per90_s1
    box_passes = _get_numeric(df, "Passes to penalty area per 90_s1")
    box_acc = _get_numeric(df, "Accurate passes to penalty area, %_s1")
    out["completed_box_passes_per90_s1"] = box_passes * box_acc / 100.0

    # 5. injury_spell_severity_s1
    inj_days = _get_numeric(df, "inj_max_days_s1")
    inj_count = _get_numeric(df, "inj_count_s1")
    inj_valid = inj_count > 0
    out["injury_spell_severity_s1"] = _safe_divide(inj_days, inj_count, inj_valid)

    # 6. offensive_share_of_duels_s1
    off_duels = _get_numeric(df, "Offensive duels per 90_s1")
    duels = _get_numeric(df, "Duels per 90_s1")
    out["offensive_share_of_duels_s1"] = _safe_divide(off_duels, duels, duels > 0)

    # 7. tackle_share_of_ball_winning_s1
    slides = _get_numeric(df, "Sliding tackles per 90_s1")
    intercepts = _get_numeric(df, "Interceptions per 90_s1")
    ball_win_total = slides + intercepts
    out["tackle_share_of_ball_winning_s1"] = _safe_divide(
        slides, ball_win_total, ball_win_total > 0
    )

    # 8. creative_output_per_log_valuation_s1
    xg_s1 = _get_numeric(df, "xG per 90_s1")
    xa_val = _get_numeric(df, "xA per 90_s1")
    creative_total = xg_s1 + xa_val
    all_present = xg_s1.notna() & xa_val.notna() & mv_s1.notna()
    log_valid = mv_s1 > 1
    denom_log = pd.Series(
        np.log(mv_s1.where(log_valid).to_numpy(dtype=float)),
        index=df.index,
        dtype=float,
    )
    out["creative_output_per_log_valuation_s1"] = (creative_total / denom_log).where(
        all_present & log_valid
    )

    # 9. long_pass_share_of_distribution_s1
    long_passes = _get_numeric(df, "Long passes per 90_s1")
    passes = _get_numeric(df, "Passes per 90_s1")
    out["long_pass_share_of_distribution_s1"] = _safe_divide(
        long_passes, passes, passes > 0
    )

    return out