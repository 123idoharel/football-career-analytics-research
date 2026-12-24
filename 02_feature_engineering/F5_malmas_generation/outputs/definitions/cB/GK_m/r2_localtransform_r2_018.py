def _col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_cols(df, prefix):
    return [_col(df, f"{prefix}_s{k}") for k in range(1, 6)]


def _joint_sums(a_list, b_list, index):
    A = pd.Series(0.0, index=index, dtype=float)
    B = pd.Series(0.0, index=index, dtype=float)
    n = pd.Series(0, index=index, dtype=int)
    for a, b in zip(a_list, b_list):
        valid = a.notna() & b.notna()
        A = A + a.where(valid, 0.0)
        B = B + b.where(valid, 0.0)
        n = n + valid.astype(int)
    return A, B, n


def _ratio(num, den, ok):
    d = den.where(ok & (den != 0))
    return num / d


def build_derived_features(df):
    idx = df.index
    out = {}

    # 1. prevented_goals_tier_weighted_obs
    prev = _slot_cols(df, "Prevented goals per 90")
    tier = _slot_cols(df, "tier")
    weights = [9.0 - t for t in tier]
    prod = [p * w for p, w in zip(prev, weights)]
    num1, den1, n1 = _joint_sums(prod, weights, idx)
    out["prevented_goals_tier_weighted_obs"] = _ratio(num1, den1, (n1 > 0) & (den1 > 0))

    # 2. availability_adjusted_minutes_share_obs
    minutes = _slot_cols(df, "minutes")
    inj = _slot_cols(df, "inj_days_out")
    mins_sum, inj_sum, n2 = _joint_sums(minutes, inj, idx)
    den2 = mins_sum + inj_sum
    out["availability_adjusted_minutes_share_obs"] = _ratio(mins_sum, den2, (n2 > 0) & (den2 > 0))

    # 3. vertical_pass_accuracy_volume_weighted_obs
    acc = _slot_cols(df, "Accurate vertical passes, %")
    vp = _slot_cols(df, "Vertical passes per 90")
    acc_vp = [a * v for a, v in zip(acc, vp)]
    num3, den3, n3 = _joint_sums(acc_vp, vp, idx)
    out["vertical_pass_accuracy_volume_weighted_obs"] = _ratio(num3, den3, (n3 > 0) & (den3 > 0)) / 100.0

    # 4. in_season_market_revaluation_log_s1
    mv_start = _col(df, "mv_start_eur_s1")
    mv_end = _col(df, "mv_end_eur_s1")
    valid4 = (mv_start > 0) & (mv_end > 0)
    log_end = np.log(mv_end.where(valid4))
    log_start = np.log(mv_start.where(valid4))
    out["in_season_market_revaluation_log_s1"] = (log_end - log_start).where(valid4)

    # 5. forward_pass_orientation_share_obs
    fwd = _slot_cols(df, "Forward passes per 90")
    passes = _slot_cols(df, "Passes per 90")
    num5, den5, n5 = _joint_sums(fwd, passes, idx)
    out["forward_pass_orientation_share_obs"] = _ratio(num5, den5, (n5 > 0) & (den5 > 0))

    # 6. prevented_goals_volatility_obs
    prev_df = pd.concat(prev, axis=1)
    out["prevented_goals_volatility_obs"] = prev_df.std(axis=1, ddof=1)

    # 7. exits_per_shot_faced_pooled_obs
    exits = _slot_cols(df, "Exits per 90")
    shots = _slot_cols(df, "Shots against per 90")
    num7, den7, n7 = _joint_sums(exits, shots, idx)
    out["exits_per_shot_faced_pooled_obs"] = _ratio(num7, den7, (n7 > 0) & (den7 > 0))

    # 8. defensive_actions_per_shot_faced_pooled_obs
    def_actions = _slot_cols(df, "Successful defensive actions per 90")
    num8, den8, n8 = _joint_sums(def_actions, shots, idx)
    out["defensive_actions_per_shot_faced_pooled_obs"] = _ratio(num8, den8, (n8 > 0) & (den8 > 0))

    return pd.DataFrame(out, index=idx)