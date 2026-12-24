XG90_COLS = ["xG per 90_s1", "xG per 90_s2", "xG per 90_s3", "xG per 90_s4", "xG per 90_s5"]
GOALS90_COLS = ["Goals per 90_s1", "Goals per 90_s2", "Goals per 90_s3", "Goals per 90_s4", "Goals per 90_s5"]
TIER_COLS = ["tier_s1", "tier_s2"]
MV_COLS = ["mv_start_eur_s1", "mv_start_eur_s2"]
INJ_COLS = ["inj_days_out_s1", "inj_days_out_s2", "inj_days_out_s3", "inj_days_out_s4", "inj_days_out_s5"]
MINUTES_COLS = ["minutes_s1", "minutes_s2", "minutes_s3", "minutes_s4", "minutes_s5"]
DUELS_COLS = ["Offensive duels won, %_s1", "Offensive duels won, %_s2", "Offensive duels won, %_s3", "Offensive duels won, %_s4", "Offensive duels won, %_s5"]
XA90_COLS = ["xA per 90_s1", "xA per 90_s2", "xA per 90_s3", "xA per 90_s4", "xA per 90_s5"]


def _slot_frame(df, cols):
    # Returns a float frame with the requested slot columns.
    # Missing base columns are represented as all-NaN columns.
    data = {}
    for c in cols:
        if c in df.columns:
            data[c] = pd.to_numeric(df[c], errors="coerce").astype("float64")
        else:
            data[c] = pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.DataFrame(data, index=df.index)


def _observed_slope(values, index):
    # Row-wise OLS slope of observed values against x = -k (k = 1..K).
    n_rows, n_slots = values.shape
    x = -np.arange(1, n_slots + 1, dtype="float64")
    mask = ~np.isnan(values)
    y0 = np.where(mask, values, 0.0)
    xs = np.broadcast_to(x, values.shape)
    cnt = mask.sum(axis=1)
    safe_cnt = np.maximum(cnt, 1)
    mx = np.where(mask, xs, 0.0).sum(axis=1) / safe_cnt
    my = y0.sum(axis=1) / safe_cnt
    dx = np.where(mask, xs - mx[:, None], 0.0)
    dy = np.where(mask, y0 - my[:, None], 0.0)
    cov = (dx * dy).sum(axis=1)
    var = (dx * dx).sum(axis=1)
    valid = (cnt >= 2) & (var > 0)
    slope = np.full(n_rows, np.nan, dtype="float64")
    np.divide(cov, var, out=slope, where=valid)
    return pd.Series(slope, index=index, dtype="float64")


def derive_features(df):
    index = df.index
    out = {}

    # xG per 90 trend slope (observed slots only)
    xg = _slot_frame(df, XG90_COLS)
    out["xg90_trend_slope_observed"] = _observed_slope(xg.to_numpy(dtype="float64"), index)

    # Goals per 90 coefficient of variation (observed slots only)
    goals = _slot_frame(df, GOALS90_COLS)
    g_cnt = goals.notna().sum(axis=1)
    g_mean = goals.mean(axis=1, skipna=True)
    g_std = goals.std(axis=1, ddof=1, skipna=True)
    g_denom = g_mean.where(g_mean.abs() > 0)
    out["goals90_cv_observed"] = (g_std / g_denom).where(g_cnt >= 2)

    # Tier step (s2 - s1)
    tier = _slot_frame(df, TIER_COLS)
    out["tier_step_up_s2_to_s1"] = tier["tier_s2"] - tier["tier_s1"]

    # Log momentum of season-start market value
    mv = _slot_frame(df, MV_COLS)
    mv1 = mv["mv_start_eur_s1"].where(mv["mv_start_eur_s1"] > 0)
    mv2 = mv["mv_start_eur_s2"].where(mv["mv_start_eur_s2"] > 0)
    out["mv_start_log_momentum_s1_s2"] = np.log(mv1) - np.log(mv2)

    # Injury days out mean over observed seasons
    inj = _slot_frame(df, INJ_COLS)
    out["inj_days_out_mean_observed"] = inj.mean(axis=1, skipna=True)

    # Minutes s1 share of observed peak
    minutes = _slot_frame(df, MINUTES_COLS)
    peak = minutes.max(axis=1, skipna=True)
    peak_safe = peak.where(peak != 0)
    out["minutes_s1_share_of_observed_peak"] = minutes["minutes_s1"] / peak_safe

    # xG per 90 observed mean ability
    out["xg90_observed_mean_ability"] = xg.mean(axis=1, skipna=True)

    # Offensive duels won: s1 minus mean of s2..s5
    duels = _slot_frame(df, DUELS_COLS)
    older_mean = duels[DUELS_COLS[1:]].mean(axis=1, skipna=True)
    out["off_duels_won_form_vs_history"] = duels[DUELS_COLS[0]] - older_mean

    # xA per 90 trend slope (observed slots only)
    xa = _slot_frame(df, XA90_COLS)
    out["xa90_trend_slope_observed"] = _observed_slope(xa.to_numpy(dtype="float64"), index)

    result = pd.DataFrame(
        {name: pd.Series(values, index=index).astype("float64") for name, values in out.items()},
        index=index,
    )
    return result