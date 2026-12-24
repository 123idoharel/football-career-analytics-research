def _numeric_column(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_matrix(df, prefix, slots=(1, 2, 3, 4, 5)):
    cols = [_numeric_column(df, f"{prefix}_s{k}").to_numpy(dtype=float) for k in slots]
    return np.column_stack(cols) if len(cols) else np.empty((len(df), 0))


def _row_slope(values, slots):
    mask = ~np.isnan(values)
    if mask.sum() < 2:
        return np.nan
    x = -np.asarray(slots, dtype=float)[mask]
    y = values[mask]
    return float(np.polyfit(x, y, 1)[0])


def _safe_divide(numerator, denominator):
    result = numerator / denominator.where(denominator != 0)
    return result.replace([np.inf, -np.inf], np.nan)


def derive_features(df):
    index = df.index
    slots = (1, 2, 3, 4, 5)
    out = {}

    # save_rate_trend_slope
    save_matrix = _slot_matrix(df, "Save rate, %", slots)
    if save_matrix.shape[1] > 0:
        out["save_rate_trend_slope"] = pd.Series(
            [_row_slope(save_matrix[i], slots) for i in range(len(df))],
            index=index, dtype=float,
        )
    else:
        out["save_rate_trend_slope"] = pd.Series(np.nan, index=index, dtype=float)

    # prevented_to_xg_ratio_s1
    prevented = _numeric_column(df, "Prevented goals per 90_s1")
    xg_against = _numeric_column(df, "xG against per 90_s1")
    out["prevented_to_xg_ratio_s1"] = _safe_divide(prevented, xg_against)

    # tier_step_up_s1_s2
    tier_s1 = _numeric_column(df, "tier_s1")
    tier_s2 = _numeric_column(df, "tier_s2")
    out["tier_step_up_s1_s2"] = tier_s2 - tier_s1

    # club_tier_mean_observed
    club_tier_matrix = _slot_matrix(df, "club_tier", slots)
    if club_tier_matrix.shape[1] > 0:
        out["club_tier_mean_observed"] = pd.DataFrame(
            club_tier_matrix, index=index
        ).mean(axis=1, skipna=True)
    else:
        out["club_tier_mean_observed"] = pd.Series(np.nan, index=index, dtype=float)

    # mv_start_log_momentum_s1_s2
    mv_s1 = _numeric_column(df, "mv_start_eur_s1")
    mv_s2 = _numeric_column(df, "mv_start_eur_s2")
    mv_s1_pos = mv_s1.where(mv_s1 > 0)
    mv_s2_pos = mv_s2.where(mv_s2 > 0)
    mv_ratio = mv_s1_pos / mv_s2_pos
    out["mv_start_log_momentum_s1_s2"] = pd.Series(
        np.log(mv_ratio.to_numpy(dtype=float)), index=index, dtype=float
    )

    # injury_days_share_observed
    inj_matrix = _slot_matrix(df, "inj_days_out", slots)
    if inj_matrix.shape[1] > 0:
        inj_df = pd.DataFrame(inj_matrix, index=index)
        inj_sum = inj_df.sum(axis=1, min_count=1)
        inj_count = inj_df.notna().sum(axis=1)
        out["injury_days_share_observed"] = (inj_sum / (365.0 * inj_count)).where(inj_count > 0)
    else:
        out["injury_days_share_observed"] = pd.Series(np.nan, index=index, dtype=float)

    # minutes_per_match_observed
    minutes_matrix = _slot_matrix(df, "minutes", slots)
    matches_matrix = _slot_matrix(df, "matches", slots)
    if minutes_matrix.shape[1] > 0 and matches_matrix.shape[1] > 0:
        minutes_sum = pd.DataFrame(minutes_matrix, index=index).sum(axis=1, min_count=1)
        matches_sum = pd.DataFrame(matches_matrix, index=index).sum(axis=1, min_count=1)
        out["minutes_per_match_observed"] = _safe_divide(minutes_sum, matches_sum)
    else:
        out["minutes_per_match_observed"] = pd.Series(np.nan, index=index, dtype=float)

    # long_pass_share_accuracy_s1
    long_passes = _numeric_column(df, "Long passes per 90_s1")
    passes = _numeric_column(df, "Passes per 90_s1")
    accuracy = _numeric_column(df, "Accurate long passes, %_s1")
    out["long_pass_share_accuracy_s1"] = _safe_divide(long_passes, passes) * (accuracy / 100.0)

    # save_rate_consistency_observed
    if save_matrix.shape[1] > 0:
        save_df = pd.DataFrame(save_matrix, index=index)
        save_std = save_df.std(axis=1, ddof=0, skipna=True)
        save_count = save_df.notna().sum(axis=1)
        out["save_rate_consistency_observed"] = save_std.where(save_count >= 2)
    else:
        out["save_rate_consistency_observed"] = pd.Series(np.nan, index=index, dtype=float)

    # career_move_rate_s1
    moves = _numeric_column(df, "tm_prior_move_count_s1")
    age = _numeric_column(df, "age_s1")
    out["career_move_rate_s1"] = _safe_divide(moves, age)

    return pd.DataFrame(out, index=index)