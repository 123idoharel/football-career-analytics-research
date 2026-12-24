def _get_slots(df, base, max_slots=5):
    cols = {}
    for k in range(1, max_slots + 1):
        name = f"{base}_s{k}"
        if name in df.columns:
            cols[k] = pd.to_numeric(df[name], errors="coerce").astype(float)
        else:
            cols[k] = pd.Series(np.nan, index=df.index, dtype=float)
    return pd.DataFrame(cols, index=df.index)


def _self_zscore(slots):
    s1 = slots[1]
    mean = slots.mean(axis=1)
    std = slots.std(axis=1, ddof=1)
    std = std.where(std > 0)
    return (s1 - mean) / std


def _build_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. Progressive passes per 90: self z-score, log-ratio, CV
    ppm = _get_slots(df, "Progressive passes per 90")
    ppm_mean = ppm.mean(axis=1)
    ppm_std = ppm.std(axis=1, ddof=1)  # NaN when fewer than 2 observed slots

    out["prog_passes_self_zscore_s1"] = _self_zscore(ppm)

    s1_pos = ppm[1].where(ppm[1] > 0)
    older_mean = ppm[[2, 3, 4, 5]].mean(axis=1)
    older_pos = older_mean.where(older_mean > 0)
    ratio = s1_pos / older_pos
    out["prog_passes_recent_vs_baseline_log_ratio"] = np.log(ratio)

    mean_pos = ppm_mean.where(ppm_mean > 0)
    out["prog_passes_coefficient_of_variation"] = ppm_std / mean_pos

    # 2. Defensive duels won, %: gap to personal peak
    ddw = _get_slots(df, "Defensive duels won, %")
    peak = ddw.max(axis=1)  # NaN if no observed slot
    out["def_duel_won_gap_to_peak"] = (peak - ddw[1]).where(ddw[1].notna())

    # 3. Touches in box per 90: self z-score
    tib = _get_slots(df, "Touches in box per 90")
    out["touches_in_box_self_zscore_s1"] = _self_zscore(tib)

    # 4. Progressive runs vs passes: carry share in latest season
    prr = _get_slots(df, "Progressive runs per 90")
    ppp = _get_slots(df, "Progressive passes per 90")
    runs_s1 = prr[1]
    passes_s1 = ppp[1]
    denom = runs_s1 + passes_s1
    denom = denom.where(denom > 0)
    out["carry_to_pass_progression_share_s1"] = runs_s1 / denom

    # 5. Passes per 90: robust local outlier score (median / IQR)
    pp = _get_slots(df, "Passes per 90")
    n_obs = pp.notna().sum(axis=1)
    median = pp.median(axis=1)
    q75 = pp.quantile(0.75, axis=1)
    q25 = pp.quantile(0.25, axis=1)
    iqr = q75 - q25
    iqr = iqr.where((iqr > 0) & (n_obs >= 3))
    out["passes_volume_local_outlier_score"] = (pp[1] - median) / iqr

    return out


def build_derived_features(df):
    return _build_features(df)