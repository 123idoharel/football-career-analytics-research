_SLOT_AGES = np.arange(1, 6, dtype=float)


def _slot_matrix(df, base):
    n = len(df)
    m = np.full((n, 5), np.nan, dtype=float)
    for i in range(5):
        col = f"{base}_s{i + 1}"
        if col in df.columns:
            m[:, i] = pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
    return m


def _ols_slope(ages, y):
    mask = ~np.isnan(y)
    if mask.sum() < 2:
        return np.nan
    a = ages[mask]
    v = y[mask]
    a_mean = a.mean()
    v_mean = v.mean()
    den = ((a - a_mean) ** 2).sum()
    if den == 0:
        return np.nan
    return float(((a - a_mean) * (v - v_mean)).sum() / den)


def _row_mean(m):
    count = (~np.isnan(m)).sum(axis=1)
    sums = np.nansum(m, axis=1)
    out = np.full(m.shape[0], np.nan)
    ok = count > 0
    out[ok] = sums[ok] / count[ok]
    return out


def _entry_point_helpers_unused():
    return None


def _feature_mv_log_growth(df):
    m = _slot_matrix(df, "mv_season_end_eur")
    out = np.full(m.shape[0], np.nan)
    with np.errstate(divide="ignore", invalid="ignore"):
        valid = (~np.isnan(m)) & (m > 0)
        logm = np.where(valid, np.log(np.where(valid, m, 1.0)), np.nan)
    for i in range(m.shape[0]):
        slope = _ols_slope(_SLOT_AGES, logm[i])
        out[i] = -slope if not np.isnan(slope) else np.nan
    return out


def _feature_xg_mean(df):
    m = _slot_matrix(df, "xG per 90")
    return _row_mean(m)


def _feature_xg_recent_vs_history(df):
    m = _slot_matrix(df, "xG per 90")
    s1 = m[:, 0]
    older = m[:, 1:]
    older_mean = _row_mean(older)
    out = np.full(m.shape[0], np.nan)
    ok = (~np.isnan(s1)) & (~np.isnan(older_mean))
    out[ok] = s1[ok] - older_mean[ok]
    return out


def _feature_tier_net_movement(df):
    m = _slot_matrix(df, "tier")
    n = m.shape[0]
    out = np.full(n, np.nan)
    for i in range(n):
        s1 = m[i, 0]
        observed_idx = np.where(~np.isnan(m[i]))[0]
        if np.isnan(s1) or observed_idx.size < 2:
            continue
        earliest = m[i, observed_idx.max()]
        out[i] = earliest - s1
    return out


def _feature_goals_trend(df):
    m = _slot_matrix(df, "Goals per 90")
    out = np.full(m.shape[0], np.nan)
    for i in range(m.shape[0]):
        slope = _ols_slope(_SLOT_AGES, m[i])
        out[i] = -slope if not np.isnan(slope) else np.nan
    return out


def _feature_dribble_cv(df):
    m = _slot_matrix(df, "Successful dribbles, %")
    n = m.shape[0]
    out = np.full(n, np.nan)
    for i in range(n):
        vals = m[i][~np.isnan(m[i])]
        if vals.size < 2:
            continue
        mu = vals.mean()
        if mu == 0:
            continue
        sd = np.sqrt(((vals - mu) ** 2).sum() / (vals.size - 1))
        out[i] = sd / mu
    return out


def _feature_sot_mean(df):
    m = _slot_matrix(df, "Shots on target, %")
    return _row_mean(m)


def _feature_minutes_mean(df):
    m = _slot_matrix(df, "minutes")
    return _row_mean(m)


def _feature_injury_mean(df):
    m = _slot_matrix(df, "inj_days_out")
    return _row_mean(m)


def _feature_duel_trend(df):
    m = _slot_matrix(df, "Offensive duels won, %")
    out = np.full(m.shape[0], np.nan)
    # Time axis is negated age so that a positive slope means improvement over time.
    time_axis = -_SLOT_AGES
    for i in range(m.shape[0]):
        slope = _ols_slope(time_axis, m[i])
        out[i] = slope
    return out


def compute_derived_features(df):
    out = pd.DataFrame(index=df.index)
    out["mv_end_log_growth_per_season"] = _feature_mv_log_growth(df)
    out["xg_per90_mean_observed"] = _feature_xg_mean(df)
    out["xg_per90_recent_vs_history"] = _feature_xg_recent_vs_history(df)
    out["tier_net_movement"] = _feature_tier_net_movement(df)
    out["goals_per90_trend_slope"] = _feature_goals_trend(df)
    out["dribble_success_consistency"] = _feature_dribble_cv(df)
    out["shots_on_target_mean_observed"] = _feature_sot_mean(df)
    out["minutes_workload_mean_observed"] = _feature_minutes_mean(df)
    out["injury_days_mean_observed"] = _feature_injury_mean(df)
    out["offensive_duel_win_trend_slope"] = _feature_duel_trend(df)
    return out