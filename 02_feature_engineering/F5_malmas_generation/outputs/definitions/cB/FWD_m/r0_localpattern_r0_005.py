MAX_SLOTS = 10


def _existing_slots(df, prefix):
    return [k for k in range(1, MAX_SLOTS + 1) if f"{prefix}_s{k}" in df.columns]


def _slot_array(df, prefix, k):
    return pd.to_numeric(df[f"{prefix}_s{k}"], errors="coerce").to_numpy(dtype=float)


def _all_present(df, cols):
    return all(c in df.columns for c in cols)


def _mv_log_growth(df):
    ks = _existing_slots(df, "mv_start_eur")
    arr = {k: _slot_array(df, "mv_start_eur", k) for k in ks}
    out = np.full(len(df), np.nan)
    for i in range(len(df)):
        obs = [k for k in ks if np.isfinite(arr[k][i]) and arr[k][i] > 0]
        if len(obs) >= 2:
            k_new, k_old = min(obs), max(obs)
            out[i] = np.log(arr[k_new][i]) - np.log(arr[k_old][i])
    return out


def _goals_per90_slope(df):
    ks = _existing_slots(df, "Goals per 90")
    arr = {k: _slot_array(df, "Goals per 90", k) for k in ks}
    out = np.full(len(df), np.nan)
    for i in range(len(df)):
        obs = [k for k in ks if np.isfinite(arr[k][i])]
        if len(obs) >= 2:
            x = np.array([-k for k in obs], dtype=float)
            y = np.array([arr[k][i] for k in obs], dtype=float)
            out[i] = np.polyfit(x, y, 1)[0]
    return out


def _finishing_over_xg(df):
    ks = sorted(set(_existing_slots(df, "Goals per 90")) & set(_existing_slots(df, "xG per 90")))
    g = {k: _slot_array(df, "Goals per 90", k) for k in ks}
    x = {k: _slot_array(df, "xG per 90", k) for k in ks}
    out = np.full(len(df), np.nan)
    for i in range(len(df)):
        d = [g[k][i] - x[k][i] for k in ks if np.isfinite(g[k][i]) and np.isfinite(x[k][i])]
        if d:
            out[i] = float(np.mean(d))
    return out


def _availability_share(df):
    ks = _existing_slots(df, "inj_days_out")
    arr = {k: _slot_array(df, "inj_days_out", k) for k in ks}
    out = np.full(len(df), np.nan)
    for i in range(len(df)):
        a = [1.0 - min(arr[k][i], 365.0) / 365.0 for k in ks if np.isfinite(arr[k][i])]
        if a:
            out[i] = float(np.mean(a))
    return out


def _tier_ascent(df):
    ks = _existing_slots(df, "tier")
    arr = {k: _slot_array(df, "tier", k) for k in ks}
    out = np.full(len(df), np.nan)
    for i in range(len(df)):
        obs = [k for k in ks if np.isfinite(arr[k][i])]
        if len(obs) >= 2:
            k_oldest, k_recent = max(obs), min(obs)
            out[i] = arr[k_oldest][i] - arr[k_recent][i]
    return out


def _minutes_per_match(df):
    ks = sorted(set(_existing_slots(df, "minutes")) & set(_existing_slots(df, "matches")))
    mi = {k: _slot_array(df, "minutes", k) for k in ks}
    ma = {k: _slot_array(df, "matches", k) for k in ks}
    out = np.full(len(df), np.nan)
    for i in range(len(df)):
        m = []
        for k in ks:
            mins, mts = mi[k][i], ma[k][i]
            if np.isfinite(mins) and np.isfinite(mts) and mts > 0:
                m.append(mins / mts)
        if m:
            out[i] = float(np.mean(m))
    return out


def _shot_volume_cv(df):
    ks = _existing_slots(df, "Shots per 90")
    arr = {k: _slot_array(df, "Shots per 90", k) for k in ks}
    out = np.full(len(df), np.nan)
    for i in range(len(df)):
        v = np.array([arr[k][i] for k in ks if np.isfinite(arr[k][i])], dtype=float)
        if v.size >= 2:
            mu = v.mean()
            if mu > 0:
                out[i] = v.std(ddof=0) / mu
    return out


def _valuation_to_peak(df):
    ks_mv = _existing_slots(df, "mv_start_eur")
    mv = {k: _slot_array(df, "mv_start_eur", k) for k in ks_mv}
    fee = {k: _slot_array(df, "tm_prior_max_fee_eur", k) for k in _existing_slots(df, "tm_prior_max_fee_eur")}
    out = np.full(len(df), np.nan)
    for i in range(len(df)):
        obs = [k for k in ks_mv if np.isfinite(mv[k][i])]
        if not obs:
            continue
        k = min(obs)  # most recent observed season
        f = fee.get(k)
        if f is None:
            continue
        if mv[k][i] > 0 and np.isfinite(f[i]) and f[i] > 0:
            out[i] = mv[k][i] / f[i]
    return out


def _paid_move_share(df):
    ks_paid = _existing_slots(df, "tm_prior_paid_transfer_count")
    paid = {k: _slot_array(df, "tm_prior_paid_transfer_count", k) for k in ks_paid}
    moves = {k: _slot_array(df, "tm_prior_move_count", k) for k in _existing_slots(df, "tm_prior_move_count")}
    out = np.full(len(df), np.nan)
    for i in range(len(df)):
        obs = [k for k in ks_paid if np.isfinite(paid[k][i])]
        if not obs:
            continue
        k = min(obs)  # most recent observed season
        mv_arr = moves.get(k)
        if mv_arr is None:
            continue
        if np.isfinite(mv_arr[i]) and mv_arr[i] > 0:
            out[i] = paid[k][i] / mv_arr[i]
    return out


def _attacking_output_mean(df):
    ks = sorted(set(_existing_slots(df, "xG per 90")) & set(_existing_slots(df, "xA per 90")))
    xg = {k: _slot_array(df, "xG per 90", k) for k in ks}
    xa = {k: _slot_array(df, "xA per 90", k) for k in ks}
    out = np.full(len(df), np.nan)
    for i in range(len(df)):
        o = [xg[k][i] + xa[k][i] for k in ks if np.isfinite(xg[k][i]) and np.isfinite(xa[k][i])]
        if o:
            out[i] = float(np.mean(o))
    return out


def _safe(df, required, fn):
    if not _all_present(df, required):
        return np.full(len(df), np.nan)
    return fn(df)


def derive_player_career_features(df):
    feats = {
        "mv_log_growth_observed": _safe(df, ["mv_start_eur_s1"], _mv_log_growth),
        "goals_per90_trend_slope": _safe(df, ["Goals per 90_s1"], _goals_per90_slope),
        "finishing_over_xg_mean_observed": _safe(
            df, ["Goals per 90_s1", "xG per 90_s1"], _finishing_over_xg
        ),
        "availability_share_observed": _safe(df, ["inj_days_out_s1"], _availability_share),
        "tier_ascent_observed": _safe(df, ["tier_s1"], _tier_ascent),
        "minutes_per_match_observed_mean": _safe(
            df, ["minutes_s1", "matches_s1"], _minutes_per_match
        ),
        "shot_volume_cv_observed": _safe(df, ["Shots per 90_s1"], _shot_volume_cv),
        "valuation_to_career_peak_ratio": _safe(
            df, ["mv_start_eur_s1", "tm_prior_max_fee_eur_s1"], _valuation_to_peak
        ),
        "paid_move_share_of_career": _safe(
            df, ["tm_prior_paid_transfer_count_s1", "tm_prior_move_count_s1"], _paid_move_share
        ),
        "attacking_output_mean_observed": _safe(
            df, ["xG per 90_s1", "xA per 90_s1"], _attacking_output_mean
        ),
    }
    return pd.DataFrame(
        {k: pd.Series(v, index=df.index, dtype=float) for k, v in feats.items()},
        index=df.index,
    )