def _numeric_col(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _key_col(df, col):
    if col in df.columns:
        return df[col]
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _clean_inf(s):
    return s.replace([np.inf, -np.inf], np.nan)


def _group_median(values, keys):
    return values.groupby(keys).transform("median")


def _group_mean(values, keys):
    return values.groupby(keys).transform("mean")


def _group_std(values, keys):
    return values.groupby(keys).transform("std")


def _zscore_within(values, keys):
    mean = _group_mean(values, keys)
    std = _group_std(values, keys)
    std = std.where(std != 0)
    return _clean_inf((values - mean) / std)


def _pct_rank_within(values, keys):
    frame = pd.DataFrame({"v": values, "k": keys}, index=values.index)
    return frame.groupby("k")["v"].rank(pct=True, na_option="keep")


def build_derived_features(df):
    out = {}

    tier = _key_col(df, "tier")
    club_tier = _key_col(df, "club_tier")

    # 1. mv_end_log_rel_tier_median
    mv = _numeric_col(df, "mv_season_end_eur")
    mv_pos = mv.where(mv > 0)
    mv_log = np.log(mv_pos)
    out["mv_end_log_rel_tier_median"] = mv_log - _group_median(mv_log, tier)

    # 2. finishing_overperf_rel_tier
    goals = _numeric_col(df, "Goals per 90")
    xg = _numeric_col(df, "xG per 90")
    finishing_resid = goals - xg
    out["finishing_overperf_rel_tier"] = finishing_resid - _group_mean(finishing_resid, tier)

    # 3. xG_per90_z_within_club_tier
    out["xG_per90_z_within_club_tier"] = _zscore_within(xg, club_tier)

    # 4. xA_per_shot_assist_rel_tier
    xa = _numeric_col(df, "xA per 90")
    sa = _numeric_col(df, "Shot assists per 90")
    sa_pos = sa.where(sa > 0)
    xa_per_sa = _clean_inf(xa / sa_pos)
    out["xA_per_shot_assist_rel_tier"] = xa_per_sa - _group_median(xa_per_sa, tier)

    # 5. minutes_share_of_tier_mean
    minutes = _numeric_col(df, "minutes")
    tier_mean_minutes = _group_mean(minutes, tier)
    tier_mean_minutes = tier_mean_minutes.where(tier_mean_minutes != 0)
    out["minutes_share_of_tier_mean"] = _clean_inf(minutes / tier_mean_minutes)

    # 6. key_pass_pct_rank_within_club_tier
    key_passes = _numeric_col(df, "Key passes per 90")
    out["key_pass_pct_rank_within_club_tier"] = _pct_rank_within(key_passes, club_tier)

    # 7. dribble_success_z_within_tier
    dribble_succ = _numeric_col(df, "Successful dribbles, %")
    dribbles = _numeric_col(df, "Dribbles per 90")
    attempt_mask = dribbles > 0
    dribble_succ_eligible = dribble_succ.where(attempt_mask)
    out["dribble_success_z_within_tier"] = _zscore_within(dribble_succ_eligible, tier)

    # 8. off_duel_win_pct_rank_within_club_tier
    off_duels = _numeric_col(df, "Offensive duels won, %")
    out["off_duel_win_pct_rank_within_club_tier"] = _pct_rank_within(off_duels, club_tier)

    # 9. box_touch_z_within_tier
    box_touches = _numeric_col(df, "Touches in box per 90")
    out["box_touch_z_within_tier"] = _zscore_within(box_touches, tier)

    return pd.DataFrame(out, index=df.index)