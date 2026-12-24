def _to_num(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _all_present(df, cols):
    return all(c in df.columns for c in cols)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_matrix(df, prefix, n_slots=5):
    cols = [f"{prefix}_s{k}" for k in range(1, n_slots + 1)]
    return pd.DataFrame({k: _to_num(df, c) for k, c in zip(range(1, n_slots + 1), cols)}, index=df.index)


def _box_arrival_mean_obs(df):
    base = ["Touches in box per 90_s%d" % k for k in range(1, 6)]
    if not _all_present(df, base):
        return _nan_series(df)
    m = pd.DataFrame({k: _to_num(df, base[k - 1]) for k in range(1, 6)}, index=df.index)
    return m.mean(axis=1, skipna=True)


def _offensive_duel_win_trend_slope(df):
    base = ["Offensive duels won, %%_s%d" % k for k in range(1, 6)]
    if not _all_present(df, base):
        return _nan_series(df)
    m = pd.DataFrame({k: _to_num(df, base[k - 1]) for k in range(1, 6)}, index=df.index)
    x_all = -np.arange(1, 6, dtype=float)
    out = np.full(len(df), np.nan, dtype=float)
    vals = m.to_numpy()
    for i in range(vals.shape[0]):
        y = vals[i]
        mask = ~np.isnan(y)
        if mask.sum() >= 2:
            out[i] = np.polyfit(x_all[mask], y[mask], 1)[0]
    return pd.Series(out, index=df.index, dtype=float)


def _defensive_action_volume_mean_obs(df):
    base = ["Successful defensive actions per 90_s%d" % k for k in range(1, 6)]
    if not _all_present(df, base):
        return _nan_series(df)
    m = pd.DataFrame({k: _to_num(df, base[k - 1]) for k in range(1, 6)}, index=df.index)
    return m.mean(axis=1, skipna=True)


def _log_peak_fee_premium_s1(df):
    base = ["tm_prior_max_fee_eur_s1", "mv_start_eur_s1"]
    if not _all_present(df, base):
        return _nan_series(df)
    peak = _to_num(df, base[0]).where(lambda s: s > 0)
    mv = _to_num(df, base[1]).where(lambda s: s > 0)
    ratio = peak / mv
    ratio = ratio.where(ratio > 0)
    return pd.Series(np.log(ratio.to_numpy()), index=df.index, dtype=float)


def _paid_transfer_share_s1(df):
    base = ["tm_prior_paid_transfer_count_s1", "tm_prior_move_count_s1"]
    if not _all_present(df, base):
        return _nan_series(df)
    num = _to_num(df, base[0])
    den = _to_num(df, base[1]).where(lambda s: s > 0)
    return num / den


def _long_pass_share_s1(df):
    base = ["Long passes per 90_s1", "Passes per 90_s1"]
    if not _all_present(df, base):
        return _nan_series(df)
    num = _to_num(df, base[0])
    den = _to_num(df, base[1]).where(lambda s: s > 0)
    return num / den


def _aerial_duels_won_per90_mean_obs(df):
    cols = []
    for k in range(1, 6):
        cols += ["Aerial duels per 90_s%d" % k, "Aerial duels won, %%_s%d" % k]
    if not _all_present(df, cols):
        return _nan_series(df)
    won = {}
    for k in range(1, 6):
        per90 = _to_num(df, "Aerial duels per 90_s%d" % k)
        pct = _to_num(df, "Aerial duels won, %%_s%d" % k)
        won[k] = per90 * pct / 100.0
    return pd.DataFrame(won, index=df.index).mean(axis=1, skipna=True)


def _smart_pass_accuracy_mean_obs(df):
    base = ["Accurate smart passes, %%_s%d" % k for k in range(1, 6)]
    if not _all_present(df, base):
        return _nan_series(df)
    m = pd.DataFrame({k: _to_num(df, base[k - 1]) for k in range(1, 6)}, index=df.index)
    return m.mean(axis=1, skipna=True)


def _box_pass_volume_recent_ratio(df):
    base = ["Passes to penalty area per 90_s%d" % k for k in range(1, 6)]
    if not _all_present(df, base):
        return _nan_series(df)
    m = pd.DataFrame({k: _to_num(df, base[k - 1]) for k in range(1, 6)}, index=df.index)
    s1 = m[1]
    hist_mean = m.mean(axis=1, skipna=True).where(lambda s: s > 0)
    return s1 / hist_mean


def compute_derived_features(df):
    out = pd.DataFrame(index=df.index)
    out["box_arrival_mean_obs"] = _box_arrival_mean_obs(df)
    out["offensive_duel_win_trend_slope"] = _offensive_duel_win_trend_slope(df)
    out["defensive_action_volume_mean_obs"] = _defensive_action_volume_mean_obs(df)
    out["log_peak_fee_premium_s1"] = _log_peak_fee_premium_s1(df)
    out["paid_transfer_share_s1"] = _paid_transfer_share_s1(df)
    out["long_pass_share_s1"] = _long_pass_share_s1(df)
    out["aerial_duels_won_per90_mean_obs"] = _aerial_duels_won_per90_mean_obs(df)
    out["smart_pass_accuracy_mean_obs"] = _smart_pass_accuracy_mean_obs(df)
    out["box_pass_volume_recent_ratio"] = _box_pass_volume_recent_ratio(df)
    return out