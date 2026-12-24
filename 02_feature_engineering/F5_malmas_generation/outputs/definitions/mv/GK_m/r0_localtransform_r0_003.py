SLOTS = [1, 2, 3, 4, 5]

REQUIRED_BASE = {
    "save_rate": "Save rate, %_s{}",
    "shots": "Shots against per 90_s{}",
    "prev_goals": "Prevented goals per 90_s{}",
    "passes": "Passes per 90_s{}",
    "long_passes": "Long passes per 90_s{}",
    "minutes": "minutes_s{}",
    "inj_days": "inj_days_out_s{}",
    "club_tier": "club_tier_s{}",
    "mv": "mv_season_end_eur_s{}",
}


def _slot_frame(df, pattern):
    out = pd.DataFrame(index=df.index, columns=SLOTS, dtype=float)
    for k in SLOTS:
        name = pattern.format(k)
        if name in df.columns:
            out[k] = pd.to_numeric(df[name], errors="coerce").astype(float)
        else:
            out[k] = np.nan
    return out


def _slot_array(frame):
    return frame[SLOTS].to_numpy(dtype=float)


def _missing_columns(df):
    missing = []
    for pattern in REQUIRED_BASE.values():
        for k in SLOTS:
            name = pattern.format(k)
            if name not in df.columns:
                missing.append(name)
    return missing


def derive_features(df):
    index = df.index
    result = pd.DataFrame(index=index)

    sr = _slot_frame(df, REQUIRED_BASE["save_rate"])
    shots = _slot_frame(df, REQUIRED_BASE["shots"])
    prev = _slot_frame(df, REQUIRED_BASE["prev_goals"])
    passes = _slot_frame(df, REQUIRED_BASE["passes"])
    long_p = _slot_frame(df, REQUIRED_BASE["long_passes"])
    minutes = _slot_frame(df, REQUIRED_BASE["minutes"])
    inj = _slot_frame(df, REQUIRED_BASE["inj_days"])
    tier = _slot_frame(df, REQUIRED_BASE["club_tier"])
    mv = _slot_frame(df, REQUIRED_BASE["mv"])

    sr_arr = _slot_array(sr)
    shots_arr = _slot_array(shots)
    tier_arr = _slot_array(tier)
    mv_arr = _slot_array(mv)

    # 1. Mean of observed save rates (no imputation)
    result["save_rate_mean_observed"] = sr[SLOTS].mean(axis=1, skipna=True)

    # 2. Trend slope over observed slots, t = -k (more recent => larger t)
    n = len(index)
    slope = np.full(n, np.nan)
    for i in range(n):
        y = sr_arr[i]
        mask = ~np.isnan(y)
        if mask.sum() >= 2:
            t = -np.array(SLOTS, dtype=float)[mask]
            slope[i] = np.polyfit(t, y[mask], 1)[0]
    result["save_rate_trend_slope"] = slope

    # 3. Workload-weighted save rate
    weighted = np.full(n, np.nan)
    for i in range(n):
        y = sr_arr[i]
        w = shots_arr[i]
        mask = (~np.isnan(y)) & (~np.isnan(w))
        if mask.any():
            denom = w[mask].sum()
            if denom > 0:
                weighted[i] = (y[mask] * w[mask]).sum() / denom
    result["save_rate_shots_weighted"] = weighted

    # 4. Season-to-season volatility (sample std, ddof=1)
    result["save_rate_consistency_std"] = sr[SLOTS].std(axis=1, ddof=1, skipna=True)

    # 5. Mean prevented goals per 90 over observed slots
    result["prevented_goals_mean_observed"] = prev[SLOTS].mean(axis=1, skipna=True)

    # 6. Mean long-pass share over valid slots (passes > 0)
    valid_passes = passes.where(passes > 0)
    ratio = long_p.where(passes > 0) / valid_passes
    result["long_pass_share_mean_observed"] = ratio[SLOTS].mean(axis=1, skipna=True)

    # 7. Mean minutes over observed slots
    result["minutes_mean_observed"] = minutes[SLOTS].mean(axis=1, skipna=True)

    # 8. Injury days per observed season
    inj_total = inj[SLOTS].sum(axis=1, min_count=1)
    inj_count = inj[SLOTS].notna().sum(axis=1)
    result["injury_days_per_observed_season"] = inj_total / inj_count.where(inj_count > 0)

    # 9. Club tier change: slot 1 minus oldest observed slot
    tier_change = np.full(n, np.nan)
    for i in range(n):
        row = tier_arr[i]
        observed = [j for j in range(5) if not np.isnan(row[j])]
        if len(observed) >= 2 and not np.isnan(row[0]):
            oldest = observed[-1]
            tier_change[i] = row[0] - row[oldest]
    result["club_tier_change_s1_vs_oldest"] = tier_change

    # 10. Log market value growth from oldest positive observed slot to slot 1
    mv_growth = np.full(n, np.nan)
    for i in range(n):
        row = mv_arr[i]
        positive = [j for j in range(5) if not np.isnan(row[j]) and row[j] > 0]
        if len(positive) >= 2 and not np.isnan(row[0]) and row[0] > 0:
            oldest = positive[-1]
            mv_growth[i] = np.log(row[0]) - np.log(row[oldest])
    result["log_market_value_growth_observed"] = mv_growth

    return result