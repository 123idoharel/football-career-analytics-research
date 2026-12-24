def _get_numeric_column(df, col_name):
    if col_name in df.columns:
        return pd.to_numeric(df[col_name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _log_valuation_to_peak_fee_ratio_s1(df):
    mv = _get_numeric_column(df, "mv_start_eur_s1")
    fee = _get_numeric_column(df, "tm_prior_max_fee_eur_s1")
    valid = (mv > 0) & (fee > 0)
    mv_v = mv.where(valid)
    fee_v = fee.where(valid)
    return np.log(mv_v / fee_v)


def _xa_per_shot_assist_s1(df):
    xa = _get_numeric_column(df, "xA per 90_s1")
    shot_assists = _get_numeric_column(df, "Shot assists per 90_s1")
    den = shot_assists.where(shot_assists > 0)
    return xa / den


def _club_tier_ascent_s2_to_s1(df):
    t1 = _get_numeric_column(df, "club_tier_s1")
    t2 = _get_numeric_column(df, "club_tier_s2")
    return t2 - t1


def _minutes_s1_to_career_peak_ratio(df):
    minute_cols = [f"minutes_s{k}" for k in range(1, 6)]
    existing = [c for c in minute_cols if c in df.columns]
    m1 = _get_numeric_column(df, "minutes_s1")
    if existing:
        all_minutes = pd.concat(
            [pd.to_numeric(df[c], errors="coerce").astype(float) for c in existing],
            axis=1,
        )
        peak = all_minutes.max(axis=1, skipna=True)
    else:
        peak = pd.Series(np.nan, index=df.index, dtype=float)
    valid = m1.notna() & (peak > 0)
    return m1.where(valid) / peak.where(valid)


def _headed_goal_share_s1(df):
    head = _get_numeric_column(df, "Head goals per 90_s1")
    goals = _get_numeric_column(df, "Goals per 90_s1")
    den = goals.where(goals > 0)
    return head / den


def _aerial_duels_won_per90_s1(df):
    duels = _get_numeric_column(df, "Aerial duels per 90_s1")
    won_pct = _get_numeric_column(df, "Aerial duels won, %_s1")
    return duels * won_pct / 100.0


def _career_moves_per_career_year(df):
    moves = _get_numeric_column(df, "tm_prior_move_count_s1")
    age = _get_numeric_column(df, "age_s1")
    valid = moves.notna() & (age > 17)
    career_years = (age - 17).where(valid)
    return moves.where(valid) / career_years


def _xg_per_box_touch_s1(df):
    xg = _get_numeric_column(df, "xG per 90_s1")
    touches = _get_numeric_column(df, "Touches in box per 90_s1")
    den = touches.where(touches > 0)
    return xg / den


def _successful_dribbles_per90_s1(df):
    dribbles = _get_numeric_column(df, "Dribbles per 90_s1")
    success_pct = _get_numeric_column(df, "Successful dribbles, %_s1")
    return dribbles * success_pct / 100.0


def compute_derived_features(df):
    result = pd.DataFrame(index=df.index)
    result["log_valuation_to_peak_fee_ratio_s1"] = _log_valuation_to_peak_fee_ratio_s1(df)
    result["xa_per_shot_assist_s1"] = _xa_per_shot_assist_s1(df)
    result["club_tier_ascent_s2_to_s1"] = _club_tier_ascent_s2_to_s1(df)
    result["minutes_s1_to_career_peak_ratio"] = _minutes_s1_to_career_peak_ratio(df)
    result["headed_goal_share_s1"] = _headed_goal_share_s1(df)
    result["aerial_duels_won_per90_s1"] = _aerial_duels_won_per90_s1(df)
    result["career_moves_per_career_year"] = _career_moves_per_career_year(df)
    result["xg_per_box_touch_s1"] = _xg_per_box_touch_s1(df)
    result["successful_dribbles_per90_s1"] = _successful_dribbles_per90_s1(df)
    return result