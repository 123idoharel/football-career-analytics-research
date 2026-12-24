def _to_num(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype=float)


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _defensive_success_x_duel_win_rate_s1(df):
    cols = [
        "Successful defensive actions per 90_s1",
        "Defensive duels per 90_s1",
        "Defensive duels won, %_s1",
    ]
    out = _nan_series(df.index)
    if not _has_columns(df, cols):
        return out
    a = _to_num(df, cols[0])
    b = _to_num(df, cols[1])
    c = _to_num(df, cols[2])
    valid = a.notna() & b.notna() & c.notna() & (b > 0)
    out[valid] = (a[valid] / b[valid]) * (c[valid] / 100.0)
    return out


def _competitive_step_composite_change_s2_to_s1(df):
    cols = ["tier_s1", "tier_s2", "club_tier_s1", "club_tier_s2"]
    out = _nan_series(df.index)
    if not _has_columns(df, cols):
        return out
    t1 = _to_num(df, "tier_s1")
    t2 = _to_num(df, "tier_s2")
    c1 = _to_num(df, "club_tier_s1")
    c2 = _to_num(df, "club_tier_s2")
    valid = t1.notna() & t2.notna() & c1.notna() & c2.notna()
    out[valid] = (((t2[valid] - t1[valid]) / 7.0) + ((c2[valid] - c1[valid]) / 3.0)) / 2.0
    return out


def _availability_adjusted_age_load_s1(df):
    cols = ["minutes_s1", "inj_days_out_s1", "age_s1"]
    out = _nan_series(df.index)
    if not _has_columns(df, cols):
        return out
    m = _to_num(df, "minutes_s1")
    inj = _to_num(df, "inj_days_out_s1")
    age = _to_num(df, "age_s1")
    total = m + inj
    valid = m.notna() & inj.notna() & age.notna() & (total > 0) & (age > 0)
    out[valid] = (m[valid] / total[valid]) / age[valid]
    return out


def _all_round_duel_profile_mean_observed(df):
    prefixes = [
        "Defensive duels won, %",
        "Offensive duels won, %",
        "Aerial duels won, %",
    ]
    out = _nan_series(df.index)
    slot_map = {}
    for col in df.columns:
        if not isinstance(col, str) or "_s" not in col:
            continue
        prefix, suffix = col.rsplit("_s", 1)
        if suffix.isdigit() and prefix in prefixes:
            slot_map.setdefault(int(suffix), []).append(col)
    if not slot_map:
        return out
    slot_means = []
    for k in sorted(slot_map):
        vals = pd.concat([_to_num(df, c) for c in slot_map[k]], axis=1)
        slot_means.append(vals.mean(axis=1, skipna=True))
    stacked = pd.concat(slot_means, axis=1)
    return stacked.mean(axis=1, skipna=True).astype(float)


def _peak_fee_realisation_ratio_s1(df):
    cols = ["tm_prior_max_fee_eur_s1", "mv_season_end_eur_s1"]
    out = _nan_series(df.index)
    if not _has_columns(df, cols):
        return out
    tm = _to_num(df, "tm_prior_max_fee_eur_s1")
    mv = _to_num(df, "mv_season_end_eur_s1")
    valid = tm.notna() & mv.notna() & (tm > 0) & (mv > 0)
    out[valid] = np.log(tm[valid] / mv[valid])
    return out


def engineer_derived_features(df):
    features = {
        "defensive_success_x_duel_win_rate_s1": _defensive_success_x_duel_win_rate_s1(df),
        "competitive_step_composite_change_s2_to_s1": _competitive_step_composite_change_s2_to_s1(df),
        "availability_adjusted_age_load_s1": _availability_adjusted_age_load_s1(df),
        "all_round_duel_profile_mean_observed": _all_round_duel_profile_mean_observed(df),
        "peak_fee_realisation_ratio_s1": _peak_fee_realisation_ratio_s1(df),
    }
    return pd.DataFrame(features, index=df.index)