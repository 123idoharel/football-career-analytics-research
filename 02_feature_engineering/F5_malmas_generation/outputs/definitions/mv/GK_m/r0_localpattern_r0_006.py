def _slot_matrix(df, base):
    n = len(df)
    M = np.full((n, 5), np.nan)
    for k in range(1, 6):
        col = f"{base}_s{k}"
        if col in df.columns:
            s = pd.to_numeric(df[col], errors="coerce")
            M[:, k - 1] = s.to_numpy(dtype="float64", na_value=np.nan)
    return M


def _row_apply(M, fn):
    n = M.shape[0]
    out = np.full(n, np.nan)
    for i in range(n):
        val = fn(M[i])
        if val is not None and np.isfinite(val):
            out[i] = val
    return out


def _ols_slope(y):
    idx = np.where(~np.isnan(y))[0]
    if idx.size < 2:
        return np.nan
    x = (idx + 1).astype("float64")
    yy = y[idx]
    xm = x.mean()
    ym = yy.mean()
    sxx = np.sum((x - xm) ** 2)
    if sxx == 0:
        return np.nan
    return np.sum((x - xm) * (yy - ym)) / sxx


def _mv_momentum(row):
    valid = ~np.isnan(row)
    valid_pos = np.zeros(row.shape, dtype=bool)
    valid_pos[valid] = row[valid] > 0
    obs = np.where(valid_pos)[0]
    if obs.size < 2 or not valid_pos[0]:
        return np.nan
    k_old = obs.max() + 1
    steps = max(k_old - 1, 1)
    return (np.log(row[0]) - np.log(row[k_old - 1])) / steps


def _sr_recent_vs_history(row):
    if np.isnan(row[0]):
        return np.nan
    older = row[1:]
    older = older[~np.isnan(older)]
    if older.size == 0:
        return np.nan
    return row[0] - older.mean()


def _sr_std(row):
    vals = row[~np.isnan(row)]
    if vals.size < 2:
        return np.nan
    return np.std(vals, ddof=1)


def _tier_movement(row):
    if np.isnan(row[0]):
        return np.nan
    obs = np.where(~np.isnan(row))[0]
    if obs.size < 2:
        return np.nan
    k_old = obs.max() + 1
    steps = k_old - 1
    return (row[k_old - 1] - row[0]) / steps


def _mean_or_nan(vals):
    if vals.size == 0:
        return np.nan
    return vals.mean()


def derive_features(df):
    n = len(df)
    out = pd.DataFrame(index=df.index)

    # 1. mv_log_momentum_observed
    mv = _slot_matrix(df, "mv_season_end_eur")
    out["mv_log_momentum_observed"] = _row_apply(mv, _mv_momentum)

    # 2. save rate features
    sr = _slot_matrix(df, "Save rate, %")
    out["save_rate_trend_slope"] = _row_apply(sr, _ols_slope)
    out["save_rate_recent_vs_history"] = _row_apply(sr, _sr_recent_vs_history)
    out["save_rate_consistency_std"] = _row_apply(sr, _sr_std)

    # 3. prevented goals career mean
    pg = _slot_matrix(df, "Prevented goals per 90")
    out["prevented_goals_career_mean"] = _row_apply(
        pg, lambda r: _mean_or_nan(r[~np.isnan(r)])
    )

    # 4. league tier movement
    tier = _slot_matrix(df, "tier")
    out["league_tier_movement"] = _row_apply(tier, _tier_movement)

    # 5. minutes / matches features
    mins = _slot_matrix(df, "minutes")
    mats = _slot_matrix(df, "matches")
    n_rows = n
    avg_mpa = np.full(n_rows, np.nan)
    mean_min = np.full(n_rows, np.nan)
    for i in range(n_rows):
        m_row = mins[i]
        a_row = mats[i]
        qual = ~np.isnan(m_row) & ~np.isnan(a_row)
        qual_pos = np.zeros(qual.shape, dtype=bool)
        qual_pos[qual] = a_row[qual] > 0
        if qual_pos.any():
            denom = a_row[qual_pos].sum()
            if denom > 0:
                avg_mpa[i] = m_row[qual_pos].sum() / denom
        mv_ok = m_row[~np.isnan(m_row)]
        if mv_ok.size > 0:
            mean_min[i] = mv_ok.mean()
    out["average_minutes_per_appearance_observed"] = avg_mpa
    out["mean_minutes_observed"] = mean_min

    # 6. cumulative injury days
    inj = _slot_matrix(df, "inj_days_out")
    out["injury_days_out_cumulative_observed"] = _row_apply(
        inj, lambda r: r[~np.isnan(r)].sum() if np.any(~np.isnan(r)) else np.nan
    )

    # 7. long pass share
    lp = _slot_matrix(df, "Long passes per 90")
    tp = _slot_matrix(df, "Passes per 90")
    share = np.full((n, 5), np.nan)
    both = ~np.isnan(lp) & ~np.isnan(tp)
    pos = np.zeros((n, 5), dtype=bool)
    pos[both] = tp[both] > 0
    share[pos] = lp[pos] / tp[pos]
    out["long_pass_share_mean_observed"] = _row_apply(
        share, lambda r: _mean_or_nan(r[~np.isnan(r)])
    )

    # 8. aerial duel win trend slope
    aer = _slot_matrix(df, "Aerial duels won, %")
    out["aerial_duel_win_trend_slope"] = _row_apply(aer, _ols_slope)

    return out