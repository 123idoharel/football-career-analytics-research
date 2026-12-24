_SLOTS_5 = [1, 2, 3, 4, 5]
_SLOTS_3 = [1, 2, 3]


def _has_all(df, cols):
    return all(c in df.columns for c in cols)


def _as_float(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_matrix(df, template, slots):
    data = {}
    for k in slots:
        col = template.format(k=k)
        if col in df.columns:
            data[k] = _as_float(df, col)
        else:
            data[k] = _nan_series(df)
    return pd.DataFrame(data, index=df.index, dtype=float)


def _safe_log_ratio(a, b):
    mask = (a > 0) & (b > 0)
    ratio = a.where(mask) / b.where(mask)
    return np.log(ratio.where(mask))


def _row_slope(Y, t):
    M = Y.notna().values.astype(float)
    y = np.nan_to_num(Y.values.astype(float))
    tt = np.asarray(t, dtype=float)[None, :]
    n = M.sum(axis=1)
    st = (M * tt).sum(axis=1)
    sy = (M * y).sum(axis=1)
    stt = (M * tt * tt).sum(axis=1)
    sty = (M * tt * y).sum(axis=1)
    denom = n * stt - st ** 2
    valid = (n >= 2) & (denom > 0)
    safe_denom = np.where(valid, denom, 1.0)
    slope = np.where(valid, (n * sty - st * sy) / safe_denom, np.nan)
    return pd.Series(slope, index=Y.index, dtype=float)


def _row_cv(Y):
    M = Y.notna().values.astype(float)
    y = np.nan_to_num(Y.values.astype(float))
    n = M.sum(axis=1)
    s = (M * y).sum(axis=1)
    mean = np.where(n > 0, s / np.where(n > 0, n, 1.0), np.nan)
    ss = (M * (y - np.nan_to_num(mean)[:, None]) ** 2).sum(axis=1)
    var = ss / np.where(n > 1, n - 1, 1.0)
    std = np.sqrt(var)
    valid = (n >= 2) & (mean > 0)
    safe_mean = np.where(valid, mean, 1.0)
    cv = np.where(valid, std / safe_mean, np.nan)
    return pd.Series(cv, index=Y.index, dtype=float)


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. Momentum between the two most recent season-end valuations
    if _has_all(df, ["mv_season_end_eur_s1", "mv_season_end_eur_s2"]):
        out["mv_log_momentum_s1_s2"] = _safe_log_ratio(
            _as_float(df, "mv_season_end_eur_s1"),
            _as_float(df, "mv_season_end_eur_s2"),
        )
    else:
        out["mv_log_momentum_s1_s2"] = _nan_series(df)

    # 2. Career peak prior fee relative to current valuation
    if _has_all(df, ["tm_prior_max_fee_eur_s1", "mv_season_end_eur_s1"]):
        out["career_peak_fee_to_current_mv_log"] = _safe_log_ratio(
            _as_float(df, "tm_prior_max_fee_eur_s1"),
            _as_float(df, "mv_season_end_eur_s1"),
        )
    else:
        out["career_peak_fee_to_current_mv_log"] = _nan_series(df)

    # 3. Defensive duels won, % : mean and trend slope over observed slots
    duel_won = _slot_matrix(df, "Defensive duels won, %_s{k}", _SLOTS_5)
    out["def_duel_win_mean_observed"] = duel_won.mean(axis=1)
    out["def_duel_win_trend_slope"] = _row_slope(duel_won, [-k for k in _SLOTS_5])

    # 4. Successful progressive passes per 90 (volume x completion share)
    pp = _slot_matrix(df, "Progressive passes per 90_s{k}", _SLOTS_3)
    pp_acc = _slot_matrix(df, "Accurate progressive passes, %_s{k}", _SLOTS_3)
    out["successful_progressive_passes_per90_mean"] = (pp * pp_acc / 100.0).mean(axis=1)

    # 5. Aerial wins per 90 (duel volume x win share)
    aer = _slot_matrix(df, "Aerial duels per 90_s{k}", _SLOTS_3)
    aer_won = _slot_matrix(df, "Aerial duels won, %_s{k}", _SLOTS_3)
    out["aerial_wins_per90_mean"] = (aer * aer_won / 100.0).mean(axis=1)

    # 6. Most recent minutes relative to mean observed minutes
    mins = _slot_matrix(df, "minutes_s{k}", _SLOTS_5)
    m_bar = mins.mean(axis=1)
    cur = mins[1]
    valid = cur.notna() & (m_bar > 0)
    out["minutes_recent_share_of_observed"] = (cur / m_bar.where(valid)).where(valid)

    # 7. Mean injury days out over observed slots
    inj = _slot_matrix(df, "inj_days_out_s{k}", _SLOTS_5)
    out["inj_days_out_mean_observed"] = inj.mean(axis=1)

    # 8. League tier step between consecutive seasons (positive = step up)
    if _has_all(df, ["tier_s1", "tier_s2"]):
        out["tier_step_up_s2_to_s1"] = _as_float(df, "tier_s2") - _as_float(df, "tier_s1")
    else:
        out["tier_step_up_s2_to_s1"] = _nan_series(df)

    # 9. Coefficient of variation of defensive duels per 90
    duel_p90 = _slot_matrix(df, "Defensive duels per 90_s{k}", _SLOTS_5)
    out["def_duel_volume_consistency_cv"] = _row_cv(duel_p90)

    return out