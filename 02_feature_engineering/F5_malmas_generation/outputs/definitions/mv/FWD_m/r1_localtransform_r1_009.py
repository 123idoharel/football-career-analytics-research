def _get_numeric_column(df, col_name):
    if col_name in df.columns:
        return pd.to_numeric(df[col_name], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _get_slot_frame(df, template, slots):
    data = {}
    for k in slots:
        col_name = template.format(k=k)
        data[col_name] = _get_numeric_column(df, col_name)
    return pd.DataFrame(data, index=df.index)


def _median_observed(slot_frame):
    return slot_frame.median(axis=1, skipna=True)


def _cv_observed(slot_frame):
    observed = slot_frame.notna().sum(axis=1)
    mean = slot_frame.mean(axis=1, skipna=True)
    std = slot_frame.std(axis=1, skipna=True, ddof=0)
    valid = (observed >= 2) & (mean != 0)
    return (std / mean).where(valid)


def _elite_share_observed(slot_frame, threshold):
    observed = slot_frame.notna().sum(axis=1)
    elite = (slot_frame >= threshold).sum(axis=1).astype("float64")
    return (elite / observed).where(observed > 0)


def generate_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # aerial_wins_per_90_s1
    aerial_per90 = _get_numeric_column(df, "Aerial duels per 90_s1")
    aerial_won_pct = _get_numeric_column(df, "Aerial duels won, %_s1")
    out["aerial_wins_per_90_s1"] = aerial_per90 * aerial_won_pct / 100.0

    # non_penalty_goal_rate_median_observed
    npg = _get_slot_frame(df, "Non-penalty goals per 90_s{k}", range(1, 6))
    out["non_penalty_goal_rate_median_observed"] = _median_observed(npg)

    # goal rate features
    goals = _get_slot_frame(df, "Goals per 90_s{k}", range(1, 6))
    out["goal_rate_cv_observed"] = _cv_observed(goals)
    out["elite_scoring_season_share_observed"] = _elite_share_observed(goals, 0.61)

    # league_adjusted_club_standing_s1
    club_tier = _get_numeric_column(df, "club_tier_s1")
    tier = _get_numeric_column(df, "tier_s1")
    out["league_adjusted_club_standing_s1"] = (tier - 1) * 4 + club_tier

    # box_touch_rate_median_observed
    box = _get_slot_frame(df, "Touches in box per 90_s{k}", range(1, 6))
    out["box_touch_rate_median_observed"] = _median_observed(box)

    # offensive_duel_win_deviation_s1
    duel = _get_slot_frame(df, "Offensive duels won, %_s{k}", range(1, 6))
    duel_s1 = duel["Offensive duels won, %_s1"]
    prior = duel[[f"Offensive duels won, %_s{k}" for k in range(2, 6)]]
    prior_median = prior.median(axis=1, skipna=True)
    out["offensive_duel_win_deviation_s1"] = duel_s1 - prior_median

    # high_volume_shooter_flag_s1
    shots = _get_numeric_column(df, "Shots per 90_s1")
    sot_pct = _get_numeric_column(df, "Shots on target, %_s1")
    both_observed = shots.notna() & sot_pct.notna()
    flag = ((shots > 3.29) & (sot_pct >= 33.33)).astype("float64")
    out["high_volume_shooter_flag_s1"] = flag.where(both_observed)

    # key_pass_rate_median_observed
    kp = _get_slot_frame(df, "Key passes per 90_s{k}", range(1, 6))
    out["key_pass_rate_median_observed"] = _median_observed(kp)

    return out