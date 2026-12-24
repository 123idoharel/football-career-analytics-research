def _numeric_column(df, col_name):
    if col_name not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col_name], errors="coerce").astype("float64")


def _positive_log(series):
    positive = series.where(series > 0)
    return np.log(positive)


def _safe_divide(numerator, denominator, valid_mask):
    result = pd.Series(np.nan, index=numerator.index, dtype="float64")
    mask = valid_mask & numerator.notna() & denominator.notna()
    result.loc[mask] = numerator.loc[mask] / denominator.loc[mask]
    return result


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. mv_drawdown_from_peak_log
    mv_cols = [f"mv_season_end_eur_s{k}" for k in range(1, 6)]
    mv_slots = [_numeric_column(df, c) for c in mv_cols]
    mv_logs = pd.concat([_positive_log(s) for s in mv_slots], axis=1)
    mv_logs.columns = mv_cols
    mv_peak = mv_logs.max(axis=1, skipna=True)
    out["mv_drawdown_from_peak_log"] = mv_logs["mv_season_end_eur_s1"] - mv_peak

    # 2. last_fee_to_current_value_log
    fee = _numeric_column(df, "tm_prior_last_paid_fee_eur_s1")
    mv1 = _numeric_column(df, "mv_season_end_eur_s1")
    out["last_fee_to_current_value_log"] = (
        _positive_log(fee) - _positive_log(mv1)
    )

    # 3. paid_transfer_share_s1
    paid_cnt = _numeric_column(df, "tm_prior_paid_transfer_count_s1")
    move_cnt = _numeric_column(df, "tm_prior_move_count_s1")
    out["paid_transfer_share_s1"] = _safe_divide(
        paid_cnt, move_cnt, move_cnt > 0
    )

    # 4. injury_spell_concentration_s1
    inj_max = _numeric_column(df, "inj_max_days_s1")
    inj_out = _numeric_column(df, "inj_days_out_s1")
    out["injury_spell_concentration_s1"] = _safe_divide(
        inj_max, inj_out, inj_out > 0
    )

    # 5. strength_adjusted_box_passing_s1
    box_passes = _numeric_column(df, "Passes to penalty area per 90_s1")
    tier = _numeric_column(df, "tier_s1")
    tier_valid = tier.between(1, 8)
    adjusted = box_passes * (9 - tier)
    out["strength_adjusted_box_passing_s1"] = adjusted.where(
        box_passes.notna() & tier.notna() & tier_valid
    )

    # 6. injury_recent_vs_career_ratio
    inj_cols = [f"inj_days_out_s{k}" for k in range(1, 6)]
    inj_slots = [_numeric_column(df, c) for c in inj_cols]
    inj_obs = pd.concat(inj_slots, axis=1)
    inj_obs.columns = inj_cols
    inj_career_mean = inj_obs.mean(axis=1, skipna=True)
    inj_s1 = inj_obs["inj_days_out_s1"]
    ratio = (inj_s1 + 1) / (inj_career_mean + 1)
    out["injury_recent_vs_career_ratio"] = ratio.where(
        inj_s1.notna() & inj_career_mean.notna()
    )

    # 7. aerial_volume_observed_mean
    aerial_cols = [f"Aerial duels per 90_s{k}" for k in range(1, 6)]
    aerial_slots = [_numeric_column(df, c) for c in aerial_cols]
    aerial_obs = pd.concat(aerial_slots, axis=1)
    aerial_obs.columns = aerial_cols
    out["aerial_volume_observed_mean"] = aerial_obs.mean(axis=1, skipna=True)

    # 8. defensive_actions_per_duel_s1
    def_actions = _numeric_column(df, "Successful defensive actions per 90_s1")
    def_duels = _numeric_column(df, "Defensive duels per 90_s1")
    out["defensive_actions_per_duel_s1"] = _safe_divide(
        def_actions, def_duels, def_duels > 0
    )

    return out