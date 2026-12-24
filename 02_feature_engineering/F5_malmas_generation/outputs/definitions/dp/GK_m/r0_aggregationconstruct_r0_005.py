def _numeric_series(df, name):
    if name not in df.columns:
        return None
    return pd.to_numeric(df[name], errors="coerce")


def _safe_ratio(num, den):
    den = den.where(den != 0)
    return num / den


def _get_slot_columns(df, base):
    prefix = f"{base}_s"
    slots = {}
    for c in df.columns:
        if isinstance(c, str) and c.startswith(prefix):
            suffix = c[len(prefix):]
            if suffix.isdigit():
                slots[int(suffix)] = c
    return dict(sorted(slots.items()))


def _slot_matrix(df, base):
    slots = _get_slot_columns(df, base)
    if not slots:
        return None, None
    ks = list(slots.keys())
    M = np.column_stack([
        pd.to_numeric(df[slots[k]], errors="coerce").to_numpy(dtype=float)
        for k in ks
    ])
    t = -np.array(ks, dtype=float)
    return M, t


def _observed_stats(M):
    mask = ~np.isnan(M)
    n = mask.sum(axis=1)
    vals = np.where(mask, M, 0.0)
    return mask, n, vals


def _slot_mean(M):
    mask, n, vals = _observed_stats(M)
    s = vals.sum(axis=1)
    n_safe = np.maximum(n, 1)
    return np.where(n > 0, s / n_safe, np.nan)


def _slot_sum(M):
    mask, n, vals = _observed_stats(M)
    s = vals.sum(axis=1)
    return np.where(n > 0, s, np.nan), n


def _slot_std_ddof0(M):
    mask, n, vals = _observed_stats(M)
    n_safe = np.maximum(n, 1)
    mean = vals.sum(axis=1) / n_safe
    mean_safe = np.where(n > 0, mean, 0.0)
    dev = np.where(mask, vals - mean_safe[:, None], 0.0)
    var = (dev ** 2).sum(axis=1) / n_safe
    std = np.sqrt(var)
    return np.where(n >= 2, std, np.nan)


def _slot_slope(M, t):
    mask, n, vals = _observed_stats(M)
    tb = np.broadcast_to(t, M.shape)
    tm = np.where(mask, tb, 0.0)
    n_f = n.astype(float)
    sum_t = tm.sum(axis=1)
    sum_y = vals.sum(axis=1)
    sum_tt = (tm * tb).sum(axis=1)
    sum_ty = (tm * vals).sum(axis=1)
    denom = n_f * sum_tt - sum_t ** 2
    valid = (n >= 2) & (denom != 0)
    denom_safe = np.where(valid, denom, 1.0)
    slope = (n_f * sum_ty - sum_t * sum_y) / denom_safe
    return np.where(valid, slope, np.nan)


def _missing(df, names):
    return [c for c in names if c not in df.columns]


def derive_keeper_features(df):
    out = pd.DataFrame(index=df.index)
    nan_series = pd.Series(np.nan, index=df.index, dtype=float)

    # 1. save_rate_vs_tier_cohort_s1
    sr_col, tier_col = "Save rate, %_s1", "tier_s1"
    if not _missing(df, [sr_col, tier_col]):
        sr = _numeric_series(df, sr_col)
        tier = df[tier_col]
        cohort_mean = sr.groupby(tier).transform("mean")
        feat = sr - cohort_mean
        feat = feat.where(sr.notna() & tier.notna())
        out["save_rate_vs_tier_cohort_s1"] = feat.astype(float)
    else:
        out["save_rate_vs_tier_cohort_s1"] = nan_series

    # 2. save_rate_trend_slope
    M, t = _slot_matrix(df, "Save rate, %")
    out["save_rate_trend_slope"] = (
        pd.Series(_slot_slope(M, t), index=df.index) if M is not None else nan_series
    )

    # 3. prevented_goals_mean_observed
    M, _ = _slot_matrix(df, "Prevented goals per 90")
    out["prevented_goals_mean_observed"] = (
        pd.Series(_slot_mean(M), index=df.index) if M is not None else nan_series
    )

    # 4. prevented_share_of_xg_s1
    pg_col, xg_col = "Prevented goals per 90_s1", "xG against per 90_s1"
    if not _missing(df, [pg_col, xg_col]):
        pg = _numeric_series(df, pg_col)
        xg = _numeric_series(df, xg_col)
        out["prevented_share_of_xg_s1"] = _safe_ratio(pg, xg).astype(float)
    else:
        out["prevented_share_of_xg_s1"] = nan_series

    # 5. save_rate_consistency_observed
    M, _ = _slot_matrix(df, "Save rate, %")
    out["save_rate_consistency_observed"] = (
        pd.Series(_slot_std_ddof0(M), index=df.index) if M is not None else nan_series
    )

    # 6. sweeper_intensity_per_shot_s1
    ex_col, sh_col = "Exits per 90_s1", "Shots against per 90_s1"
    if not _missing(df, [ex_col, sh_col]):
        ex = _numeric_series(df, ex_col)
        sh = _numeric_series(df, sh_col)
        out["sweeper_intensity_per_shot_s1"] = _safe_ratio(ex, sh).astype(float)
    else:
        out["sweeper_intensity_per_shot_s1"] = nan_series

    # 7. long_ball_share_s1
    lp_col, p_col = "Long passes per 90_s1", "Passes per 90_s1"
    if not _missing(df, [lp_col, p_col]):
        lp = _numeric_series(df, lp_col)
        p = _numeric_series(df, p_col)
        out["long_ball_share_s1"] = _safe_ratio(lp, p).astype(float)
    else:
        out["long_ball_share_s1"] = nan_series

    # 8. tier_step_into_new_club
    td_col, ts1_col = "tier_d", "tier_s1"
    if not _missing(df, [td_col, ts1_col]):
        td = _numeric_series(df, td_col)
        ts1 = _numeric_series(df, ts1_col)
        out["tier_step_into_new_club"] = (td - ts1).astype(float)
    else:
        out["tier_step_into_new_club"] = nan_series

    # 9. injury_days_out_per_observed_season
    M, _ = _slot_matrix(df, "inj_days_out")
    if M is not None:
        total, n = _slot_sum(M)
        n_safe = np.maximum(n, 1)
        avg = np.where(n > 0, total / n_safe, np.nan)
        out["injury_days_out_per_observed_season"] = pd.Series(avg, index=df.index)
    else:
        out["injury_days_out_per_observed_season"] = nan_series

    return out