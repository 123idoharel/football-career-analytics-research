SLOTS = [1, 2, 3, 4, 5]


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _has_cols(df, cols):
    return all(c in df.columns for c in cols)


def _slot_array(df, template):
    n = len(df)
    out = np.full((n, len(SLOTS)), np.nan, dtype=float)
    for j, k in enumerate(SLOTS):
        c = template.format(k)
        if c in df.columns:
            out[:, j] = pd.to_numeric(df[c], errors="coerce").to_numpy(dtype=float)
    return out


def _row_apply(A, fn):
    return np.array([fn(row) for row in A], dtype=float)


def _slope_row(row):
    t = -np.arange(1, len(SLOTS) + 1, dtype=float)
    m = ~np.isnan(row)
    if m.sum() < 2:
        return np.nan
    x = t[m]
    y = row[m]
    xm = x.mean()
    denom = np.sum((x - xm) ** 2)
    if denom == 0:
        return np.nan
    return np.sum((x - xm) * (y - y.mean())) / denom


def _mean_row(row):
    vals = row[~np.isnan(row)]
    return vals.mean() if vals.size > 0 else np.nan


def _cv_row(row):
    vals = row[~np.isnan(row)]
    if vals.size < 2:
        return np.nan
    mu = vals.mean()
    if mu == 0:
        return np.nan
    return vals.std(ddof=0) / mu


def _starter_share_row(row):
    vals = row[~np.isnan(row)]
    if vals.size == 0:
        return np.nan
    return np.sum(vals >= 1500) / vals.size


def _tier_span_row(row):
    observed = [j for j in range(len(SLOTS)) if not np.isnan(row[j])]
    if len(observed) < 2 or np.isnan(row[0]):
        return np.nan
    oldest_idx = max(observed)
    return row[oldest_idx] - row[0]


def _pen_area_weighted_row_pair(acc_row, vol_row):
    valid = ~np.isnan(acc_row) & ~np.isnan(vol_row)
    if not valid.any():
        return np.nan
    tot = vol_row[valid].sum()
    if tot == 0:
        return np.nan
    return np.sum(acc_row[valid] * vol_row[valid]) / tot


def _pen_area_weighted(acc_A, vol_A):
    n = acc_A.shape[0]
    out = np.full(n, np.nan, dtype=float)
    for i in range(n):
        out[i] = _pen_area_weighted_row_pair(acc_A[i], vol_A[i])
    return out


def _log_momentum(df):
    cs, ce = "mv_season_start_eur_s1", "mv_season_end_eur_s1"
    if not _has_cols(df, [cs, ce]):
        return _nan_series(df)
    s = pd.to_numeric(df[cs], errors="coerce").to_numpy(dtype=float)
    e = pd.to_numeric(df[ce], errors="coerce").to_numpy(dtype=float)
    valid = (~np.isnan(s)) & (~np.isnan(e)) & (s > 0) & (e > 0)
    out = np.full(len(df), np.nan, dtype=float)
    out[valid] = np.log(e[valid]) - np.log(s[valid])
    return pd.Series(out, index=df.index, dtype=float)


def _finishing_overperf(df):
    cg, cx = "Goals per 90_s1", "xG per 90_s1"
    if not _has_cols(df, [cg, cx]):
        return _nan_series(df)
    g = pd.to_numeric(df[cg], errors="coerce")
    x = pd.to_numeric(df[cx], errors="coerce")
    return (g - x).astype(float)


def _age_dev(df):
    c = "age_s1"
    if c not in df.columns:
        return _nan_series(df)
    a = pd.to_numeric(df[c], errors="coerce").astype(float)
    return (a - 26.0) ** 2


def engineer_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. Progressive passes trend slope
    prog_tpl = "Progressive passes per 90_s{}"
    if any(prog_tpl.format(k) in df.columns for k in SLOTS):
        out["prog_pass_trend_slope"] = _row_apply(_slot_array(df, prog_tpl), _slope_row)
    else:
        out["prog_pass_trend_slope"] = np.nan

    # 2. xA observed mean
    xa_tpl = "xA per 90_s{}"
    if any(xa_tpl.format(k) in df.columns for k in SLOTS):
        out["xa_observed_mean"] = _row_apply(_slot_array(df, xa_tpl), _mean_row)
    else:
        out["xa_observed_mean"] = np.nan

    # 3. In-season log momentum of market value
    out["mv_in_season_log_momentum"] = _log_momentum(df).to_numpy()

    # 4. Finishing overperformance (season 1)
    out["finishing_overperformance_s1"] = _finishing_overperf(df).to_numpy()

    # 5. Volume-weighted penalty-area pass accuracy
    acc_tpl = "Accurate passes to penalty area, %_s{}"
    vol_tpl = "Passes to penalty area per 90_s{}"
    if any(acc_tpl.format(k) in df.columns for k in SLOTS) and \
       any(vol_tpl.format(k) in df.columns for k in SLOTS):
        out["pen_area_pass_accuracy_volume_weighted"] = _pen_area_weighted(
            _slot_array(df, acc_tpl), _slot_array(df, vol_tpl)
        )
    else:
        out["pen_area_pass_accuracy_volume_weighted"] = np.nan

    # 6. Pass accuracy consistency (coefficient of variation)
    acc_pass_tpl = "Accurate passes, %_s{}"
    if any(acc_pass_tpl.format(k) in df.columns for k in SLOTS):
        out["pass_accuracy_consistency_cv"] = _row_apply(
            _slot_array(df, acc_pass_tpl), _cv_row
        )
    else:
        out["pass_accuracy_consistency_cv"] = np.nan

    # 7. Regular starter share
    min_tpl = "minutes_s{}"
    if any(min_tpl.format(k) in df.columns for k in SLOTS):
        out["minutes_regular_starter_share"] = _row_apply(
            _slot_array(df, min_tpl), _starter_share_row
        )
    else:
        out["minutes_regular_starter_share"] = np.nan

    # 8. Injury days mean over observed slots
    inj_tpl = "inj_days_out_s{}"
    if any(inj_tpl.format(k) in df.columns for k in SLOTS):
        out["injury_days_mean_observed"] = _row_apply(_slot_array(df, inj_tpl), _mean_row)
    else:
        out["injury_days_mean_observed"] = np.nan

    # 9. League tier movement span
    tier_tpl = "tier_s{}"
    if any(tier_tpl.format(k) in df.columns for k in SLOTS):
        out["league_tier_movement_span"] = _row_apply(
            _slot_array(df, tier_tpl), _tier_span_row
        )
    else:
        out["league_tier_movement_span"] = np.nan

    # 10. Age squared deviation from mid-peak
    out["age_squared_deviation_from_mid_peak"] = _age_dev(df).to_numpy()

    return out