def _numeric_col(df, name):
    if name not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[name], errors="coerce").astype(float)


def _slot_matrix(df, prefix, slots=(1, 2, 3, 4, 5)):
    return pd.DataFrame(
        {k: _numeric_col(df, f"{prefix}_s{k}") for k in slots},
        index=df.index,
    )


def _observed_pairs(row_values, slots):
    pairs = []
    for k in slots:
        v = row_values[k]
        if not np.isnan(v):
            pairs.append((k, float(v)))
    return pairs


def _slope_from_pairs(pairs):
    if len(pairs) < 2:
        return np.nan
    t = np.array([-k for k, _ in pairs], dtype=float)
    x = np.array([v for _, v in pairs], dtype=float)
    t_mean = t.mean()
    x_mean = x.mean()
    var_t = np.sum((t - t_mean) ** 2) / (len(t) - 1)
    if var_t == 0 or np.isnan(var_t):
        return np.nan
    cov_tx = np.sum((t - t_mean) * (x - x_mean)) / (len(t) - 1)
    return cov_tx / var_t


def _max_shift_from_pairs(pairs):
    if len(pairs) < 2:
        return np.nan
    vals = [v for _, v in pairs]
    diffs = [abs(vals[i + 1] - vals[i]) for i in range(len(vals) - 1)]
    return float(max(diffs))


def build_derived_features(df):
    slots = (1, 2, 3, 4, 5)
    out = pd.DataFrame(index=df.index)

    # 1. z-score of xG per 90 in most recent season vs own observed history
    xg = _slot_matrix(df, "xG per 90", slots)
    xg_vals = xg.to_numpy(dtype=float)
    z_out = np.full(len(df), np.nan)
    for i in range(len(df)):
        row = xg_vals[i]
        obs = row[~np.isnan(row)]
        s1 = row[0]
        if len(obs) >= 2 and not np.isnan(s1):
            std = np.std(obs, ddof=1)
            if std > 0:
                z_out[i] = (s1 - obs.mean()) / std
    out["xg_per90_s1_zscore_vs_own_history"] = z_out

    # 2. Share of observed seasons with elite goals per 90 rate
    gp = _slot_matrix(df, "Goals per 90", slots).to_numpy(dtype=float)
    observed_n = np.sum(~np.isnan(gp), axis=1)
    elite_n = np.sum(gp >= 0.38, axis=1)  # NaN comparisons are False
    with np.errstate(invalid="ignore", divide="ignore"):
        share = np.where(observed_n >= 1, elite_n / observed_n, np.nan)
    out["elite_scoring_season_share_observed"] = share

    # 3. Goals per 90 divided by touches in box per 90 (season 1)
    g1 = _numeric_col(df, "Goals per 90_s1")
    tb1 = _numeric_col(df, "Touches in box per 90_s1")
    ratio = g1 / tb1
    ratio[(tb1 == 0) | tb1.isna() | g1.isna()] = np.nan
    out["goals_per_box_touch_s1"] = ratio

    # 4. Share of observed seasons with high dribble volume and success rate
    dr = _slot_matrix(df, "Dribbles per 90", slots).to_numpy(dtype=float)
    sp = _slot_matrix(df, "Successful dribbles, %", slots).to_numpy(dtype=float)
    both = ~np.isnan(dr) & ~np.isnan(sp)
    denom = np.sum(both, axis=1)
    hit = both & (dr >= 4.94) & (sp >= 50)
    numer = np.sum(hit, axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        regime = np.where((denom > 0) & (numer > 0), numer / denom, np.nan)
    out["elite_dribble_regime_share_observed"] = regime

    # 5. Max absolute shift in dribble volume between consecutive observed seasons
    shift_out = np.full(len(df), np.nan)
    for i in range(len(df)):
        pairs = _observed_pairs(dr[i], slots)
        shift_out[i] = _max_shift_from_pairs(pairs)
    out["dribble_volume_max_shift_observed"] = shift_out

    # 6. OLS slope of box touches vs t = -k over observed seasons
    bt = _slot_matrix(df, "Touches in box per 90", slots).to_numpy(dtype=float)
    slope_out = np.full(len(df), np.nan)
    for i in range(len(df)):
        pairs = _observed_pairs(bt[i], slots)
        slope_out[i] = _slope_from_pairs(pairs)
    out["box_touch_trend_slope_observed"] = slope_out

    # 7. Aerial duels won per 90 (absolute count proxy) for season 1
    ad1 = _numeric_col(df, "Aerial duels per 90_s1")
    adw1 = _numeric_col(df, "Aerial duels won, %_s1")
    out["aerial_duels_won_per_90_s1"] = ad1 * adw1 / 100.0

    # 8. Career-phase age band for season 1
    age = _numeric_col(df, "age_s1")
    band_vals = np.select(
        [age < 24, age < 29, age < 33],
        ["<=23", "24-28", "29-32"],
        default=">=33",
    )
    band = pd.Series(band_vals, index=df.index, dtype=object)
    band[age.isna()] = np.nan
    out["age_band_s1"] = band

    return out