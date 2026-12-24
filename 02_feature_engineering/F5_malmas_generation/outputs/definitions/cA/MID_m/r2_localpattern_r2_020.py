SLOT_NUMBERS = [1, 2, 3, 4, 5]


def _slot_columns(prefix):
    return [f"{prefix}_s{k}" for k in SLOT_NUMBERS]


def _present_set(df):
    return set(df.columns)


def _all_present(present, columns):
    return all(c in present for c in columns)


def _slot_matrix(df, present, prefix):
    cols = _slot_columns(prefix)
    arr = np.full((len(df), len(SLOT_NUMBERS)), np.nan, dtype=float)
    for j, c in enumerate(cols):
        if c in present:
            arr[:, j] = pd.to_numeric(df[c], errors="coerce").to_numpy(dtype=float)
    return arr


def _dribble_success_weighted(succ_pct, dribbles):
    n = succ_pct.shape[0]
    out = np.full(n, np.nan, dtype=float)
    for i in range(n):
        s = succ_pct[i]
        d = dribbles[i]
        m = ~np.isnan(s) & ~np.isnan(d)
        if not m.any():
            continue
        den = d[m].sum()
        if den <= 0:
            continue
        out[i] = np.sum(s[m] / 100.0 * d[m]) / den
    return out


def _dribble_success_trend_slope(succ_pct):
    n = succ_pct.shape[0]
    out = np.full(n, np.nan, dtype=float)
    ks = np.array(SLOT_NUMBERS, dtype=float)
    for i in range(n):
        y = succ_pct[i]
        m = ~np.isnan(y)
        if m.sum() < 2:
            continue
        x = -ks[m]
        out[i] = np.polyfit(x, y[m], 1)[0]
    return out


def _prog_pass_recent_vs_mean(prog_pct):
    n = prog_pct.shape[0]
    out = np.full(n, np.nan, dtype=float)
    for i in range(n):
        s1 = prog_pct[i, 0]
        if np.isnan(s1):
            continue
        obs = prog_pct[i][~np.isnan(prog_pct[i])]
        if obs.size == 0:
            continue
        mean = obs.mean()
        if mean <= 0:
            continue
        out[i] = s1 / mean
    return out


def _attacking_peak_gap(att_per90):
    n = att_per90.shape[0]
    out = np.full(n, np.nan, dtype=float)
    for i in range(n):
        s1 = att_per90[i, 0]
        if np.isnan(s1):
            continue
        obs = att_per90[i][~np.isnan(att_per90[i])]
        out[i] = obs.max() - s1
    return out


def _range_obs(mat):
    n = mat.shape[0]
    out = np.full(n, np.nan, dtype=float)
    for i in range(n):
        obs = mat[i][~np.isnan(mat[i])]
        if obs.size < 2:
            continue
        out[i] = obs.max() - obs.min()
    return out


def _cv_obs(mat):
    n = mat.shape[0]
    out = np.full(n, np.nan, dtype=float)
    for i in range(n):
        obs = mat[i][~np.isnan(mat[i])]
        if obs.size < 2:
            continue
        mean = obs.mean()
        if mean <= 0:
            continue
        out[i] = obs.std(ddof=1) / mean
    return out


def _fouls_drawn_share(fouls_suffered, fouls_committed):
    n = fouls_suffered.shape[0]
    out = np.full(n, np.nan, dtype=float)
    for i in range(n):
        s = fouls_suffered[i]
        f = fouls_committed[i]
        m = ~np.isnan(s) & ~np.isnan(f)
        if not m.any():
            continue
        num = s[m].sum()
        den = num + f[m].sum()
        if den <= 0:
            continue
        out[i] = num / den
    return out


def _injury_ratio(minutes, inj_days):
    n = minutes.shape[0]
    out = np.full(n, np.nan, dtype=float)
    for i in range(n):
        mi = minutes[i]
        inj = inj_days[i]
        m = ~np.isnan(mi) & ~np.isnan(inj)
        if not m.any():
            continue
        inj_sum = inj[m].sum()
        den = mi[m].sum() / 90.0 + inj_sum
        if den <= 0:
            continue
        out[i] = inj_sum / den
    return out


def _tier_change_vs_oldest(tier):
    n = tier.shape[0]
    out = np.full(n, np.nan, dtype=float)
    for i in range(n):
        t = tier[i]
        if np.isnan(t[0]):
            continue
        idx = np.where(~np.isnan(t))[0]
        k_old = idx.max()
        out[i] = t[0] - t[k_old]
    return out


def _non_penalty_goal_share(df, present):
    n = len(df)
    out = np.full(n, np.nan, dtype=float)
    np_col = "Non-penalty goals per 90_s1"
    g_col = "Goals per 90_s1"
    if np_col not in present or g_col not in present:
        return out
    np_goals = pd.to_numeric(df[np_col], errors="coerce").to_numpy(dtype=float)
    goals = pd.to_numeric(df[g_col], errors="coerce").to_numpy(dtype=float)
    for i in range(n):
        g = goals[i]
        p = np_goals[i]
        if np.isnan(g) or np.isnan(p) or g <= 0:
            continue
        out[i] = p / g
    return out


def derive_features(df):
    present = _present_set(df)
    n = len(df)
    result = {}

    req_drib_succ = _slot_columns("Successful dribbles, %")
    req_drib = _slot_columns("Dribbles per 90")

    if _all_present(present, req_drib_succ + req_drib):
        result["dribble_success_weighted_by_volume_obs"] = _dribble_success_weighted(
            _slot_matrix(df, present, "Successful dribbles, %"),
            _slot_matrix(df, present, "Dribbles per 90"),
        )
    else:
        result["dribble_success_weighted_by_volume_obs"] = np.full(n, np.nan)

    if _all_present(present, req_drib_succ):
        result["dribble_success_trend_slope"] = _dribble_success_trend_slope(
            _slot_matrix(df, present, "Successful dribbles, %")
        )
    else:
        result["dribble_success_trend_slope"] = np.full(n, np.nan)

    req_prog = _slot_columns("Accurate progressive passes, %")
    if _all_present(present, req_prog):
        result["prog_pass_accuracy_recent_vs_own_mean"] = _prog_pass_recent_vs_mean(
            _slot_matrix(df, present, "Accurate progressive passes, %")
        )
    else:
        result["prog_pass_accuracy_recent_vs_own_mean"] = np.full(n, np.nan)

    req_att = _slot_columns("Successful attacking actions per 90")
    if _all_present(present, req_att):
        result["attacking_actions_peak_gap_obs"] = _attacking_peak_gap(
            _slot_matrix(df, present, "Successful attacking actions per 90")
        )
    else:
        result["attacking_actions_peak_gap_obs"] = np.full(n, np.nan)

    req_duel = _slot_columns("Defensive duels won, %")
    if _all_present(present, req_duel):
        result["defensive_duel_win_range_obs"] = _range_obs(
            _slot_matrix(df, present, "Defensive duels won, %")
        )
    else:
        result["defensive_duel_win_range_obs"] = np.full(n, np.nan)

    req_pen = _slot_columns("Accurate passes to penalty area, %")
    if _all_present(present, req_pen):
        result["penalty_area_pass_accuracy_cv_obs"] = _cv_obs(
            _slot_matrix(df, present, "Accurate passes to penalty area, %")
        )
    else:
        result["penalty_area_pass_accuracy_cv_obs"] = np.full(n, np.nan)

    req_fs = _slot_columns("Fouls suffered per 90")
    req_fc = _slot_columns("Fouls per 90")
    if _all_present(present, req_fs + req_fc):
        result["fouls_drawn_share_obs"] = _fouls_drawn_share(
            _slot_matrix(df, present, "Fouls suffered per 90"),
            _slot_matrix(df, present, "Fouls per 90"),
        )
    else:
        result["fouls_drawn_share_obs"] = np.full(n, np.nan)

    req_min = _slot_columns("minutes")
    req_inj = _slot_columns("inj_days_out")
    if _all_present(present, req_min + req_inj):
        result["minutes_lost_to_injury_ratio_obs"] = _injury_ratio(
            _slot_matrix(df, present, "minutes"),
            _slot_matrix(df, present, "inj_days_out"),
        )
    else:
        result["minutes_lost_to_injury_ratio_obs"] = np.full(n, np.nan)

    req_tier = _slot_columns("tier")
    if _all_present(present, req_tier):
        result["competition_tier_change_s1_vs_oldest_obs"] = _tier_change_vs_oldest(
            _slot_matrix(df, present, "tier")
        )
    else:
        result["competition_tier_change_s1_vs_oldest_obs"] = np.full(n, np.nan)

    result["non_penalty_goals_share_of_goals_s1"] = _non_penalty_goal_share(df, present)

    return pd.DataFrame(result, index=df.index)