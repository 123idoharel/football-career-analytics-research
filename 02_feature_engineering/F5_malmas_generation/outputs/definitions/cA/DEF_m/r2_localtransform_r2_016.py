def _get_col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _strict_positive(series):
    return series.where(series > 0)


def _mean_over_slots(df, prefix, slots=(1, 2, 3, 4, 5)):
    cols = [_get_col(df, f"{prefix}_s{k}") for k in slots]
    stacked = pd.concat(cols, axis=1)
    return stacked.mean(axis=1, skipna=True)


def derive_features(df):
    out = {}

    # 1. Log of end-of-season market valuation
    mv_end = _get_col(df, "mv_end_eur_s1")
    out["log_mv_end_eur_s1"] = np.log(_strict_positive(mv_end))

    # 2. Most recent defensive duel win rate minus mean of other observed slots
    duel_cols = {k: _get_col(df, f"Defensive duels won, %_s{k}") for k in range(1, 6)}
    s1 = duel_cols[1]
    others = pd.concat([duel_cols[k] for k in range(2, 6)], axis=1)
    other_count = others.notna().sum(axis=1)
    other_mean = others.mean(axis=1, skipna=True)
    valid = s1.notna() & (other_count >= 1)
    out["defensive_duel_win_s1_vs_career_mean"] = (s1 - other_mean).where(valid)

    # 3. Log intraseason valuation change
    mv_start = _get_col(df, "mv_start_eur_s1")
    out["log_intraseason_valuation_change_s1"] = (
        np.log(_strict_positive(mv_end)) - np.log(_strict_positive(mv_start))
    )

    # 4. Last paid fee relative to career peak fee
    last_fee = _get_col(df, "tm_prior_last_paid_fee_eur_s1")
    max_fee = _get_col(df, "tm_prior_max_fee_eur_s1")
    out["last_fee_to_career_peak_fee_ratio_s1"] = last_fee / _strict_positive(max_fee)

    # 5. Successful passes into penalty area per 90
    pp90 = _get_col(df, "Passes to penalty area per 90_s1")
    pacc = _get_col(df, "Accurate passes to penalty area, %_s1")
    out["successful_passes_to_penalty_area_per_90_s1"] = pp90 * pacc / 100.0

    # 6. Sliding tackle share of defensive duels
    slide90 = _get_col(df, "Sliding tackles per 90_s1")
    duels90 = _get_col(df, "Defensive duels per 90_s1")
    out["sliding_tackle_share_of_defensive_duels_s1"] = slide90 / _strict_positive(duels90)

    # 7. Mean competition tier over observed slots
    out["mean_competition_tier_observed"] = _mean_over_slots(df, "tier")

    # 8. Mean defensive duel volume over observed slots
    out["defensive_duel_volume_mean_observed"] = _mean_over_slots(df, "Defensive duels per 90")

    # 9. Mean progressive pass accuracy over observed slots
    out["progressive_pass_accuracy_mean_observed"] = _mean_over_slots(
        df, "Accurate progressive passes, %"
    )

    # 10. Attacking duels won per 90
    off90 = _get_col(df, "Offensive duels per 90_s1")
    off_pct = _get_col(df, "Offensive duels won, %_s1")
    out["offensive_duels_won_per_90_s1"] = off90 * off_pct / 100.0

    return pd.DataFrame(out, index=df.index)