SLOT_NUMBERS = [1, 2, 3, 4, 5]


def _find_slot_columns(df, stem):
    found = {}
    cols = list(df.columns)
    prefix = stem + "_s"
    for c in cols:
        if not isinstance(c, str) or not c.startswith(prefix):
            continue
        suffix = c[len(prefix):]
        if suffix.isdigit():
            k = int(suffix)
            if k in SLOT_NUMBERS and k not in found:
                found[k] = c
    return found


def _slot_matrix(df, stem):
    n = len(df)
    arr = np.full((n, len(SLOT_NUMBERS)), np.nan, dtype=float)
    slots = _find_slot_columns(df, stem)
    for j, k in enumerate(SLOT_NUMBERS):
        if k in slots:
            arr[:, j] = pd.to_numeric(df[slots[k]], errors="coerce").to_numpy(dtype=float)
    return arr


def _dribble_success_weighted(succ, drib):
    n = succ.shape[0]
    out = np.full(n, np.nan, dtype=float)
    for i in range(n):
        s = succ[i]
        d = drib[i]
        m = ~np.isnan(s) & ~np.isnan(d)
        if not m.any():
            continue
        den = d[m].sum()
        if den <= 0:
            continue
        out[i] = np.sum(s[m] / 100.0 * d[m]) / den
    return out


def _trend_slope(mat):
    n = mat.shape[0]
    out = np.full(n, np.nan, dtype=float)
    ks = np.array(SLOT_NUMBERS, dtype=float)
    for i in range(n):
        y = mat[i]
        m = ~np.isnan(y)
        if m.sum() < 2:
            continue
        x = -ks[m]
        out[i] = np.polyfit(x, y[m], 1)[0]
    return out


def _prog_recent_vs_mean(mat):
    n = mat.shape[0]
    out = np.full(n, np.nan, dtype=float)
    for i in range(n):
        s1 = mat[i, 0]
        if np.isnan(s1):
            continue
        obs = mat[i][~np.isnan(mat[i])]
        if obs.size == 0:
            continue
        mean = obs.mean()
        if mean <= 0:
            continue
        out[i] = s1 / mean
    return out


def _peak_gap(mat):
    n = mat.shape[0]
    out = np.full(n, np.nan, dtype=float)
    for i in range(n):
        s1 = mat[i, 0]
        if np.isnan(s1):
            continue
        obs = mat[i][~np.isnan(mat[i])]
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


def _fouls_drawn_share(suf, com):
    n = suf.shape[0]
    out = np.full(n, np.nan, dtype=float)
    for i in range(n):
        s = suf[i]
        f = com[i]
        m = ~np.isnan(s) & ~np.isnan(f)
        if not m.any():
            continue
        num = s[m].sum()
        den = num + f[m].sum()
        if den <= 0:
            continue
        out[i] = num / den
    return out


def _injury_ratio(minutes, inj):
    n = minutes.shape[0]
    out = np.full(n, np.nan, dtype=float)
    for i in range(n):
        mi = minutes[i]
        ij = inj[i]
        m = ~np.isnan(mi) & ~np.isnan(ij)
        if not m.any():
            continue
        inj_sum = ij[m].sum()
        den = mi[m].sum() / 90.0 + inj_sum
        if den <= 0:
            continue
        out[i] = inj_sum / den
    return out


def _tier_change_vs_oldest(mat):
    n = mat.shape[0]
    out = np.full(n, np.nan, dtype=float)
    for i in range(n):
        t = mat[i]
        if np.isnan(t[0]):
            continue
        idx = np.where(~np.isnan(t))[0]
        k_old = idx.max()
        out[i] = t[0] - t[k_old]
    return out


def _non_penalty_goal_share(df):
    n = len(df)
    out = np.full(n, np.nan, dtype=float)
    cols = set(df.columns)
    np_col = "Non-penalty goals per 90_s1"
    g_col = "Goals per 90_s1"
    if np_col not in cols or g_col not in cols:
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
    n = len(df)
    result = {}

    succ_drib = _slot_matrix(df, "Successful dribbles, %")
    drib90 = _slot_matrix(df, "Dribbles per 90")
    result["dribble_success_weighted_by_volume_obs"] = _dribble_success_weighted(
        succ_drib, drib90
    )

    result["dribble_success_trend_slope"] = _trend_slope(succ_drib)

    result["prog_pass_accuracy_recent_vs_own_mean"] = _prog_recent_vs_mean(
        _slot_matrix(df, "Accurate progressive passes, %")
    )

    result["attacking_actions_peak_gap_obs"] = _peak_gap(
        _slot_matrix(df, "Successful attacking actions per 90")
    )

    result["defensive_duel_win_range_obs"] = _range_obs(
        _slot_matrix(df, "Defensive duels won, %")
    )

    result["penalty_area_pass_accuracy_cv_obs"] = _cv_obs(
        _slot_matrix(df, "Accurate passes to penalty area, %")
    )

    result["fouls_drawn_share_obs"] = _fouls_drawn_share(
        _slot_matrix(df, "Fouls suffered per 90"),
        _slot_matrix(df, "Fouls per 90"),
    )

    result["minutes_lost_to_injury_ratio_obs"] = _injury_ratio(
        _slot_matrix(df, "minutes"),
        _slot_matrix(df, "inj_days_out"),
    )

    result["competition_tier_change_s1_vs_oldest_obs"] = _tier_change_vs_oldest(
        _slot_matrix(df, "tier")
    )

    result["non_penalty_goals_share_of_goals_s1"] = _non_penalty_goal_share(df)

    return pd.DataFrame(result, index=df.index)