def _get_slot(df, base, k):
    col = f"{base}_s{k}"
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype=float)


def _has_columns(df, bases):
    missing = []
    for base in bases:
        for k in range(1, 6):
            if f"{base}_s{k}" not in df.columns:
                missing.append(f"{base}_s{k}")
    return missing


def _slope_row(values):
    # values: array of 5 entries for slots s1..s5
    idx = np.where(~np.isnan(values))[0]
    if len(idx) < 2:
        return np.nan
    t = (6 - (idx + 1)).astype(float)
    if np.ptp(t) == 0:
        return np.nan
    y = values[idx].astype(float)
    return float(np.polyfit(t, y, 1)[0])


def derive_goalkeeper_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. Workload-weighted save rate (share)
    num = pd.Series(0.0, index=df.index)
    den = pd.Series(0.0, index=df.index)
    joint_any = pd.Series(False, index=df.index)
    for k in range(1, 6):
        s = _get_slot(df, "Save rate, %", k)
        w = _get_slot(df, "Shots against per 90", k)
        m = s.notna() & w.notna()
        num = num + (s * w).where(m, 0.0)
        den = den + w.where(m, 0.0)
        joint_any = joint_any | m
    valid = joint_any & (den > 0)
    out["save_rate_shots_weighted_obs"] = (num / den.replace(0, np.nan) / 100.0).where(valid)

    # 2. Competition tier ascent (oldest observed minus most recent)
    tier_s1 = _get_slot(df, "tier", 1)
    tier_oldest = pd.Series(np.nan, index=df.index, dtype=float)
    obs_count = pd.Series(0, index=df.index, dtype=int)
    for k in range(1, 6):
        v = _get_slot(df, "tier", k)
        tier_oldest = v.where(v.notna(), tier_oldest)
        obs_count = obs_count + v.notna().astype(int)
    valid = tier_s1.notna() & tier_oldest.notna() & (obs_count >= 2)
    out["competition_tier_ascent_oldest_to_s1"] = (tier_oldest - tier_s1).where(valid)

    # 3. Prevented goals trend slope (OLS on time index t = 6 - k)
    pg_matrix = np.column_stack(
        [_get_slot(df, "Prevented goals per 90", k).to_numpy(dtype=float) for k in range(1, 6)]
    )
    slopes = [_slope_row(pg_matrix[i]) for i in range(pg_matrix.shape[0])]
    out["prevented_goals_trend_slope_obs"] = pd.Series(slopes, index=df.index, dtype=float)

    # 4. Best (minimum) club tier observed
    club_slots = pd.concat(
        [_get_slot(df, "club_tier", k) for k in range(1, 6)], axis=1
    )
    out["best_club_tier_observed"] = club_slots.min(axis=1, skipna=True).astype(float)

    # 5. Long pass share of distribution
    long_num = pd.Series(0.0, index=df.index)
    pass_den = pd.Series(0.0, index=df.index)
    joint_any = pd.Series(False, index=df.index)
    for k in range(1, 6):
        lp = _get_slot(df, "Long passes per 90", k)
        p = _get_slot(df, "Passes per 90", k)
        m = lp.notna() & p.notna()
        long_num = long_num + lp.where(m, 0.0)
        pass_den = pass_den + p.where(m, 0.0)
        joint_any = joint_any | m
    valid = joint_any & (pass_den > 0)
    out["long_pass_share_of_distribution_obs"] = (long_num / pass_den.replace(0, np.nan)).where(valid)

    # 6. Short vs long pass accuracy gap (mean over jointly observed slots)
    gap_sum = pd.Series(0.0, index=df.index)
    gap_cnt = pd.Series(0, index=df.index, dtype=int)
    for k in range(1, 6):
        lng = _get_slot(df, "Accurate long passes, %", k)
        sht = _get_slot(df, "Accurate short / medium passes, %", k)
        m = lng.notna() & sht.notna()
        gap_sum = gap_sum + (sht - lng).where(m, 0.0)
        gap_cnt = gap_cnt + m.astype(int)
    out["long_vs_short_pass_accuracy_gap_obs"] = (gap_sum / gap_cnt.replace(0, np.nan)).where(gap_cnt > 0)

    # 7. Regular starter seasons count
    count = pd.Series(0, index=df.index, dtype=int)
    any_joint = pd.Series(False, index=df.index)
    for k in range(1, 6):
        mt = _get_slot(df, "matches", k)
        mn = _get_slot(df, "minutes", k)
        both = mt.notna() & mn.notna()
        any_joint = any_joint | both
        count = count + ((mt >= 20) & (mn >= 1500) & both).astype(int)
    out["regular_starter_seasons_count_obs"] = count.astype(float).where(any_joint)

    return out[[
        "save_rate_shots_weighted_obs",
        "competition_tier_ascent_oldest_to_s1",
        "prevented_goals_trend_slope_obs",
        "best_club_tier_observed",
        "long_pass_share_of_distribution_obs",
        "long_vs_short_pass_accuracy_gap_obs",
        "regular_starter_seasons_count_obs",
    ]]