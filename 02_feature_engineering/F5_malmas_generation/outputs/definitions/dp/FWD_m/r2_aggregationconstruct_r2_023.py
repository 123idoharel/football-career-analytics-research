def _col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slots(df, base, slots=range(1, 6)):
    return pd.DataFrame(
        {k: _col(df, f"{base}_s{k}") for k in slots},
        index=df.index,
    )


def build_derived_features(df):
    out = {}

    # 1. tier_adjusted_xg_s1
    xg_s1 = _col(df, "xG per 90_s1")
    tier_s1 = _col(df, "tier_s1")
    tier_d = _col(df, "tier_d")
    out["tier_adjusted_xg_s1"] = xg_s1 * tier_s1 / tier_d.where(tier_d > 0)

    # 2. market_value_to_career_peak_fee_ratio
    mv = _col(df, "mv_pre_transfer_eur")
    peak_fee = _col(df, "tm_prior_max_fee_eur_s1")
    out["market_value_to_career_peak_fee_ratio"] = mv / peak_fee.where(peak_fee > 0)

    # 3. dribble_progression_share_mean
    prog = _slots(df, "Progressive runs per 90")
    drib = _slots(df, "Dribbles per 90")
    prog_share = prog / drib.where(drib > 0)
    out["dribble_progression_share_mean"] = prog_share.mean(axis=1, skipna=True)

    # 4. shots_on_target_per90_mean
    shots = _slots(df, "Shots per 90")
    sot_pct = _slots(df, "Shots on target, %")
    out["shots_on_target_per90_mean"] = (shots * sot_pct / 100.0).mean(axis=1, skipna=True)

    # 5. defensive_duel_wins_per90_mean
    def_duels = _slots(df, "Defensive duels per 90")
    def_won_pct = _slots(df, "Defensive duels won, %")
    out["defensive_duel_wins_per90_mean"] = (
        def_duels * def_won_pct / 100.0
    ).mean(axis=1, skipna=True)

    # 6. xg_per_box_touch_mean
    xg_all = _slots(df, "xG per 90")
    touches = _slots(df, "Touches in box per 90")
    xg_mean = xg_all.mean(axis=1, skipna=True)
    touches_mean = touches.mean(axis=1, skipna=True)
    out["xg_per_box_touch_mean"] = xg_mean / touches_mean.where(touches_mean != 0)

    # 7. dribble_success_recent_vs_history
    dribble_succ = _slots(df, "Successful dribbles, %")
    s1_success = dribble_succ[1]
    older_mean = dribble_succ[[2, 3, 4, 5]].mean(axis=1, skipna=True)
    out["dribble_success_recent_vs_history"] = s1_success - older_mean

    # 8. completed_crosses_per90_mean
    crosses = _slots(df, "Crosses per 90")
    acc_cross_pct = _slots(df, "Accurate crosses, %")
    out["completed_crosses_per90_mean"] = (
        crosses * acc_cross_pct / 100.0
    ).mean(axis=1, skipna=True)

    # 9. penalty_goal_dependence
    goals = _slots(df, "Goals per 90")
    npg = _slots(df, "Non-penalty goals per 90")
    both = goals.notna() & npg.notna()
    diff_sum = (goals - npg).where(both).sum(axis=1, min_count=1)
    goals_sum = goals.where(both).sum(axis=1, min_count=1)
    out["penalty_goal_dependence"] = diff_sum / goals_sum.where(goals_sum != 0)

    return pd.DataFrame(out, index=df.index)