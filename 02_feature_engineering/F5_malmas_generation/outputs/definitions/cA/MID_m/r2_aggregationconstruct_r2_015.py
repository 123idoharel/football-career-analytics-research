SLOTS = (1, 2, 3, 4, 5)


def _numeric_array(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)


def _slot_pairs(df, a_base, b_base, slots=SLOTS):
    pairs = []
    for k in slots:
        a = _numeric_array(df, f"{a_base}_s{k}")
        b = _numeric_array(df, f"{b_base}_s{k}")
        if a is not None and b is not None:
            pairs.append((a, b))
    return pairs


def _volume_weighted_rate(df, rate_base, vol_base, n):
    pairs = _slot_pairs(df, rate_base, vol_base)
    res = np.full(n, np.nan)
    if not pairs:
        return res
    num = np.zeros(n)
    den = np.zeros(n)
    seen = np.zeros(n, dtype=bool)
    for rate, vol in pairs:
        m = ~np.isnan(rate) & ~np.isnan(vol)
        num[m] += rate[m] * vol[m]
        den[m] += vol[m]
        seen |= m
    ok = seen & (den > 0)
    res[ok] = num[ok] / den[ok]
    return res


def _obs_mean(arrays, n):
    res = np.full(n, np.nan)
    if not arrays:
        return res
    st = np.vstack(arrays)
    valid = ~np.isnan(st)
    total = np.where(valid, st, 0.0).sum(axis=0)
    cnt = valid.sum(axis=0)
    ok = cnt > 0
    res[ok] = total[ok] / cnt[ok]
    return res


def _single_ratio(df, num_col, den_col, n):
    res = np.full(n, np.nan)
    a = _numeric_array(df, num_col)
    b = _numeric_array(df, den_col)
    if a is None or b is None:
        return res
    m = ~np.isnan(a) & ~np.isnan(b) & (b > 0)
    res[m] = a[m] / b[m]
    return res


def _mean_diff(df, a_base, b_base, n):
    pairs = _slot_pairs(df, a_base, b_base)
    return _obs_mean([a - b for a, b in pairs], n)


def _tier_mean(df, n):
    arrays = []
    for k in SLOTS:
        arr = _numeric_array(df, f"tier_s{k}")
        if arr is not None:
            arrays.append(arr)
    return _obs_mean(arrays, n)


def _slot_mean(df, base, n):
    arrays = []
    for k in SLOTS:
        arr = _numeric_array(df, f"{base}_s{k}")
        if arr is not None:
            arrays.append(arr)
    return _obs_mean(arrays, n)


def derive_features(df):
    n = len(df)
    out = {}

    out["paid_transfer_share_s1"] = _single_ratio(
        df, "tm_prior_paid_transfer_count_s1", "tm_prior_move_count_s1", n
    )

    out["penalty_area_pass_accuracy_volume_weighted_obs"] = _volume_weighted_rate(
        df, "Accurate passes to penalty area, %", "Passes to penalty area per 90", n
    )

    out["defensive_duel_win_rate_volume_weighted_obs"] = _volume_weighted_rate(
        df, "Defensive duels won, %", "Defensive duels per 90", n
    )

    out["net_fouls_drawn_per90_mean_obs"] = _mean_diff(
        df, "Fouls suffered per 90", "Fouls per 90", n
    )

    out["goals_minus_xg_per90_mean_obs"] = _mean_diff(
        df, "Goals per 90", "xG per 90", n
    )

    out["long_pass_accuracy_volume_weighted_obs"] = _volume_weighted_rate(
        df, "Accurate long passes, %", "Long passes per 90", n
    )

    out["competition_tier_mean_obs"] = _tier_mean(df, n)

    out["long_receive_share_s1"] = _single_ratio(
        df, "Received long passes per 90_s1", "Received passes per 90_s1", n
    )

    out["successful_defensive_actions_mean_obs"] = _slot_mean(
        df, "Successful defensive actions per 90", n
    )

    out["cross_accuracy_volume_weighted_obs"] = _volume_weighted_rate(
        df, "Accurate crosses, %", "Crosses per 90", n
    )

    return pd.DataFrame(out, index=df.index)