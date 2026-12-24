def _slot_matrix(df, base):
    n = len(df)
    cols = []
    for k in range(1, 6):
        name = f"{base}_s{k}"
        if name in df.columns:
            cols.append(pd.to_numeric(df[name], errors="coerce").to_numpy(dtype=float))
        else:
            cols.append(np.full(n, np.nan))
    if n == 0:
        return np.empty((0, 5), dtype=float)
    return np.column_stack(cols)


def _base_available(df, base):
    return any(f"{base}_s{k}" in df.columns for k in range(1, 6))


def _feat_prevented_drop_from_peak(pg):
    out = []
    for row in pg:
        obs = row[np.isfinite(row)]
        if obs.size == 0 or not np.isfinite(row[0]):
            out.append(np.nan)
        else:
            out.append(float(np.max(obs) - row[0]))
    return out


def _feat_save_rate_slope(sr):
    t_all = np.array([-(k) for k in range(1, 6)], dtype=float)
    out = []
    for row in sr:
        m = np.isfinite(row)
        if m.sum() < 2:
            out.append(np.nan)
            continue
        slope = np.polyfit(t_all[m], row[m], 1)[0]
        out.append(float(slope))
    return out


def _feat_prevented_mean(pg):
    out = []
    for row in pg:
        obs = row[np.isfinite(row)]
        out.append(float(np.mean(obs)) if obs.size > 0 else np.nan)
    return out


def _feat_share_positive(pg):
    out = []
    for row in pg:
        obs = row[np.isfinite(row)]
        if obs.size == 0:
            out.append(np.nan)
        else:
            out.append(float(np.sum(obs > 0) / obs.size))
    return out


def _feat_mv_log_growth(mv):
    out = []
    for row in mv:
        valid_idx = [i for i in range(5) if np.isfinite(row[i]) and row[i] > 0]
        if len(valid_idx) < 2:
            out.append(np.nan)
            continue
        k_new = min(valid_idx)
        k_old = max(valid_idx)
        out.append(float(math.log(row[k_new]) - math.log(row[k_old])))
    return out


def _feat_tier_change(tier):
    out = []
    for row in tier:
        valid_idx = [i for i in range(5) if np.isfinite(row[i])]
        if len(valid_idx) < 2:
            out.append(np.nan)
            continue
        k_new = min(valid_idx)
        k_old = max(valid_idx)
        out.append(float(row[k_old] - row[k_new]))
    return out


def _feat_starter_share(minutes, matches):
    out = []
    for m_row, g_row in zip(minutes, matches):
        vals = []
        for m, g in zip(m_row, g_row):
            if np.isfinite(m) and np.isfinite(g) and g > 0:
                denom = g * 90.0
                if denom != 0:
                    vals.append(m / denom)
        out.append(float(np.mean(vals)) if vals else np.nan)
    return out


def _feat_injury_mean(inj):
    out = []
    for row in inj:
        obs = row[np.isfinite(row)]
        out.append(float(np.mean(obs)) if obs.size > 0 else np.nan)
    return out


def _feat_save_rate_cv(sr):
    out = []
    for row in sr:
        obs = row[np.isfinite(row)]
        if obs.size < 2:
            out.append(np.nan)
            continue
        mu = float(np.mean(obs))
        if mu == 0:
            out.append(np.nan)
            continue
        out.append(float(np.std(obs, ddof=0) / mu))
    return out


def _feat_long_pass_share(long_p, passes):
    out = []
    for l_row, p_row in zip(long_p, passes):
        vals = []
        for l, p in zip(l_row, p_row):
            if np.isfinite(l) and np.isfinite(p) and p > 0:
                vals.append(l / p)
        out.append(float(np.mean(vals)) if vals else np.nan)
    return out


def derive_goalkeeper_features(df):
    n = len(df)
    out = pd.DataFrame(index=df.index)

    if n == 0:
        for name in [
            "prevented_goals_drop_from_peak",
            "save_rate_trend_slope",
            "prevented_goals_mean_observed",
            "share_seasons_positive_prevented_goals",
            "market_value_log_growth_observed",
            "competition_tier_change_observed",
            "starter_share_observed",
            "injury_days_out_mean_observed",
            "save_rate_coefficient_of_variation_observed",
            "long_pass_share_observed",
        ]:
            out[name] = pd.Series(dtype=float)
        return out

    pg_base = "Prevented goals per 90"
    sr_base = "Save rate, %"
    mv_base = "mv_start_eur"
    tier_base = "tier"
    min_base = "minutes"
    mat_base = "matches"
    inj_base = "inj_days_out"
    lp_base = "Long passes per 90"
    pp_base = "Passes per 90"

    if _base_available(df, pg_base):
        pg = _slot_matrix(df, pg_base)
        out["prevented_goals_drop_from_peak"] = _feat_prevented_drop_from_peak(pg)
        out["prevented_goals_mean_observed"] = _feat_prevented_mean(pg)
        out["share_seasons_positive_prevented_goals"] = _feat_share_positive(pg)
    else:
        out["prevented_goals_drop_from_peak"] = np.nan
        out["prevented_goals_mean_observed"] = np.nan
        out["share_seasons_positive_prevented_goals"] = np.nan

    if _base_available(df, sr_base):
        sr = _slot_matrix(df, sr_base)
        out["save_rate_trend_slope"] = _feat_save_rate_slope(sr)
        out["save_rate_coefficient_of_variation_observed"] = _feat_save_rate_cv(sr)
    else:
        out["save_rate_trend_slope"] = np.nan
        out["save_rate_coefficient_of_variation_observed"] = np.nan

    if _base_available(df, mv_base):
        mv = _slot_matrix(df, mv_base)
        out["market_value_log_growth_observed"] = _feat_mv_log_growth(mv)
    else:
        out["market_value_log_growth_observed"] = np.nan

    if _base_available(df, tier_base):
        tier = _slot_matrix(df, tier_base)
        out["competition_tier_change_observed"] = _feat_tier_change(tier)
    else:
        out["competition_tier_change_observed"] = np.nan

    if _base_available(df, min_base) and _base_available(df, mat_base):
        minutes = _slot_matrix(df, min_base)
        matches = _slot_matrix(df, mat_base)
        out["starter_share_observed"] = _feat_starter_share(minutes, matches)
    else:
        out["starter_share_observed"] = np.nan

    if _base_available(df, inj_base):
        inj = _slot_matrix(df, inj_base)
        out["injury_days_out_mean_observed"] = _feat_injury_mean(inj)
    else:
        out["injury_days_out_mean_observed"] = np.nan

    if _base_available(df, lp_base) and _base_available(df, pp_base):
        lp = _slot_matrix(df, lp_base)
        pp = _slot_matrix(df, pp_base)
        out["long_pass_share_observed"] = _feat_long_pass_share(lp, pp)
    else:
        out["long_pass_share_observed"] = np.nan

    ordered = [
        "prevented_goals_drop_from_peak",
        "save_rate_trend_slope",
        "prevented_goals_mean_observed",
        "share_seasons_positive_prevented_goals",
        "market_value_log_growth_observed",
        "competition_tier_change_observed",
        "starter_share_observed",
        "injury_days_out_mean_observed",
        "save_rate_coefficient_of_variation_observed",
        "long_pass_share_observed",
    ]
    return out[ordered]