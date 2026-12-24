def _num(series):
    return pd.to_numeric(series, errors="coerce").to_numpy(dtype=float)


def _safe_div(num, den, valid=None):
    num = np.asarray(num, dtype=float)
    den = np.asarray(den, dtype=float)
    ok = np.isfinite(num) & np.isfinite(den) & (den != 0)
    if valid is not None:
        ok = ok & np.asarray(valid, dtype=bool)
    out = np.full(num.shape, np.nan, dtype=float)
    out[ok] = num[ok] / den[ok]
    return out


def _slot_cols(df, base):
    prefix = base + "_s"
    found = {}
    for c in df.columns:
        if isinstance(c, str) and c.startswith(prefix):
            suffix = c[len(prefix):]
            if suffix.isdigit():
                found[int(suffix)] = c
    return dict(sorted(found.items()))


def _slot_matrix(df, base):
    slots = _slot_cols(df, base)
    if not slots:
        return None, []
    ks = list(slots.keys())
    mat = np.column_stack([_num(df[slots[k]]) for k in ks])
    return mat, ks


def _mask_stats(mat):
    mask = np.isfinite(mat)
    n = mask.sum(axis=1).astype(float)
    s = np.where(mask, mat, 0.0).sum(axis=1)
    mean = _safe_div(s, n, n > 0)
    return mask, n, s, mean


def derive_features(df):
    idx = df.index
    n_rows = len(idx)

    def has(*cols):
        return all(c in df.columns for c in cols)

    def nan_series():
        return pd.Series(np.full(n_rows, np.nan), index=idx, dtype=float)

    def to_series(arr):
        return pd.Series(np.asarray(arr, dtype=float), index=idx)

    result = {}

    # 1. injury_concentration_s1
    if has("inj_max_days_s1", "inj_days_out_s1"):
        mx = _num(df["inj_max_days_s1"])
        tot = _num(df["inj_days_out_s1"])
        result["injury_concentration_s1"] = to_series(_safe_div(mx, tot, tot > 0))
    else:
        result["injury_concentration_s1"] = nan_series()

    # 2. penalty_goal_share_s1
    if has("Goals per 90_s1", "Non-penalty goals per 90_s1"):
        g = _num(df["Goals per 90_s1"])
        ng = _num(df["Non-penalty goals per 90_s1"])
        result["penalty_goal_share_s1"] = to_series(_safe_div(g - ng, g, g > 0))
    else:
        result["penalty_goal_share_s1"] = nan_series()

    # 3. defensive_duels_won_volume_mean_obs
    base_d = "Defensive duels per 90"
    base_p = "Defensive duels won, %"
    slots_d = _slot_cols(df, base_d)
    slots_p = _slot_cols(df, base_p)
    common_ks = sorted(set(slots_d) & set(slots_p))
    if common_ks:
        won_cols = []
        for k in common_ks:
            d = _num(df[slots_d[k]])
            p = _num(df[slots_p[k]])
            won_cols.append(d * p / 100.0)
        won = np.column_stack(won_cols)
        _, n, s, mean = _mask_stats(won)
        result["defensive_duels_won_volume_mean_obs"] = to_series(mean)
    else:
        result["defensive_duels_won_volume_mean_obs"] = nan_series()

    # 4. interceptions_cv_obs
    mat, _ = _slot_matrix(df, "PAdj Interceptions")
    if mat is not None:
        mask, n, s, mean = _mask_stats(mat)
        dev = np.where(mask, mat - mean[:, None], 0.0)
        var = _safe_div((dev ** 2).sum(axis=1), n - 1, n >= 2)
        sd = np.sqrt(var)
        cv = _safe_div(sd, mean, (n >= 2) & (mean > 0))
        result["interceptions_cv_obs"] = to_series(cv)
    else:
        result["interceptions_cv_obs"] = nan_series()

    # 5. yellow_cards_mean_obs
    mat, _ = _slot_matrix(df, "Yellow cards per 90")
    if mat is not None:
        _, _, _, mean = _mask_stats(mat)
        result["yellow_cards_mean_obs"] = to_series(mean)
    else:
        result["yellow_cards_mean_obs"] = nan_series()

    # 6. accelerations_mean_obs
    mat, _ = _slot_matrix(df, "Accelerations per 90")
    if mat is not None:
        _, _, _, mean = _mask_stats(mat)
        result["accelerations_mean_obs"] = to_series(mean)
    else:
        result["accelerations_mean_obs"] = nan_series()

    # 7. forward_pass_directness_s1
    if has("Forward passes per 90_s1", "Passes per 90_s1"):
        fp = _num(df["Forward passes per 90_s1"])
        p = _num(df["Passes per 90_s1"])
        result["forward_pass_directness_s1"] = to_series(_safe_div(fp, p, p > 0))
    else:
        result["forward_pass_directness_s1"] = nan_series()

    # 8. pass_accuracy_recent_deviation
    mat, ks = _slot_matrix(df, "Accurate passes, %")
    if mat is not None and 1 in ks:
        s1 = mat[:, ks.index(1)]
        _, n, _, mean = _mask_stats(mat)
        dev = np.where(np.isfinite(s1) & (n > 0), s1 - mean, np.nan)
        result["pass_accuracy_recent_deviation"] = to_series(dev)
    else:
        result["pass_accuracy_recent_deviation"] = nan_series()

    # 9. successful_attacking_actions_trend_slope
    mat, ks = _slot_matrix(df, "Successful attacking actions per 90")
    if mat is not None:
        mask = np.isfinite(mat)
        n = mask.sum(axis=1).astype(float)
        sx = np.zeros(n_rows)
        sy = np.zeros(n_rows)
        sxy = np.zeros(n_rows)
        sxx = np.zeros(n_rows)
        for j, k in enumerate(ks):
            x = float(-k)
            y = np.where(mask[:, j], mat[:, j], 0.0)
            m = mask[:, j].astype(float)
            sx += m * x
            sy += y
            sxy += y * x
            sxx += m * x * x
        num = n * sxy - sx * sy
        den = n * sxx - sx ** 2
        slope = _safe_div(num, den, (n >= 2) & (den != 0))
        result["successful_attacking_actions_trend_slope"] = to_series(slope)
    else:
        result["successful_attacking_actions_trend_slope"] = nan_series()

    return pd.DataFrame(result, index=idx)