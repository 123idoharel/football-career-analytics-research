def _get_numeric_series(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _get_slot_frame(df, template, n_slots=5):
    data = {k: _get_numeric_series(df, template.format(k)) for k in range(1, n_slots + 1)}
    return pd.DataFrame(data, index=df.index, dtype=float)


def _oldest_observed(slots):
    obs = slots.notna().to_numpy()
    idx = np.arange(1, slots.shape[1] + 1)
    oldest = np.where(obs, idx, 0).max(axis=1)  # 0 means no observed slot
    vals = slots.to_numpy(dtype=float)
    out = np.full(len(slots), np.nan)
    has = oldest > 0
    rows = np.arange(len(slots))[has]
    out[has] = vals[rows, oldest[has] - 1]
    n_observed = obs.sum(axis=1)
    return out, oldest, n_observed


def build_derived_features(df):
    result = pd.DataFrame(index=df.index)

    # 1. Valuation gap to career peak fee (log scale), guarded for positivity
    mv = _get_numeric_series(df, "mv_season_end_eur_s1").where(lambda x: x > 0)
    peak = _get_numeric_series(df, "tm_prior_max_fee_eur_s1").where(lambda x: x > 0)
    result["valuation_gap_to_career_peak_fee_log"] = np.log(mv) - np.log(peak)

    # 2. Goals conceded minus xG against (season 1)
    conceded = _get_numeric_series(df, "Conceded goals per 90_s1")
    xga = _get_numeric_series(df, "xG against per 90_s1")
    result["goals_conceded_minus_xg_against_s1"] = conceded - xga

    # 3. Environment rank composite (tier and club quartile)
    tier = _get_numeric_series(df, "tier_s1")
    club_tier = _get_numeric_series(df, "club_tier_s1")
    result["environment_rank_composite_s1"] = (tier - 1) * 4 + club_tier

    # 4. Defensive actions per shot faced
    def_actions = _get_numeric_series(df, "Successful defensive actions per 90_s1")
    shots_against = _get_numeric_series(df, "Shots against per 90_s1").where(lambda x: x > 0)
    result["defensive_actions_per_shot_faced_s1"] = def_actions / shots_against

    # 5. Mean clean sheet rate over observed slots
    cs_slots = _get_slot_frame(df, "clean_sheet_rate_s{}")
    result["clean_sheet_rate_mean_observed"] = cs_slots.mean(axis=1, skipna=True)

    # 6. Change in shots against: s1 minus oldest observed slot
    sa_slots = _get_slot_frame(df, "Shots against per 90_s{}")
    sa_oldest_val, _, sa_n_obs = _oldest_observed(sa_slots)
    sa_s1 = sa_slots[1].to_numpy(dtype=float)
    sa_valid = (sa_n_obs >= 2) & ~np.isnan(sa_s1)
    sa_change = np.full(len(df), np.nan)
    sa_change[sa_valid] = sa_s1[sa_valid] - sa_oldest_val[sa_valid]
    result["shots_against_change_s1_vs_oldest"] = sa_change

    # 7. Club tier movement per year (positive = moved to stronger club quartile)
    ct_slots = _get_slot_frame(df, "club_tier_s{}")
    ct_oldest_val, ct_oldest, ct_n_obs = _oldest_observed(ct_slots)
    ct_s1 = ct_slots[1].to_numpy(dtype=float)
    ct_steps = ct_oldest - 1
    ct_valid = (ct_n_obs >= 2) & ~np.isnan(ct_s1) & (ct_steps > 0)
    ct_move = np.full(len(df), np.nan)
    ct_move[ct_valid] = (ct_oldest_val[ct_valid] - ct_s1[ct_valid]) / ct_steps[ct_valid]
    result["club_tier_movement_observed"] = ct_move

    # 8. Career moves per year of age
    move_count = _get_numeric_series(df, "tm_prior_move_count_s1")
    age = _get_numeric_series(df, "age_s1").where(lambda x: x > 0)
    result["career_moves_per_year_of_age"] = move_count / age

    # 9. Forward pass share
    fwd = _get_numeric_series(df, "Forward passes per 90_s1")
    passes = _get_numeric_series(df, "Passes per 90_s1").where(lambda x: x > 0)
    result["forward_pass_share_s1"] = fwd / passes

    return result