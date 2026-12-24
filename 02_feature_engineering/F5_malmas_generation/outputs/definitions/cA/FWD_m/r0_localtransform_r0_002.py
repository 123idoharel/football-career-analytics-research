_SLOTS = [1, 2, 3, 4, 5]


def _col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_matrix(df, prefix):
    return np.column_stack(
        [_col(df, f"{prefix}_s{k}").to_numpy() for k in _SLOTS]
    )


def _masked_mean(mat):
    mask = ~np.isnan(mat)
    n = mask.sum(axis=1)
    s = np.where(mask, mat, 0.0).sum(axis=1)
    out = np.full(mat.shape[0], np.nan)
    ok = n > 0
    out[ok] = s[ok] / n[ok]
    return out


def _slope_vs_time(mat):
    # time index for slot k is -k (s1 = -1, most recent)
    x = -np.array(_SLOTS, dtype=float)[None, :] * np.ones_like(mat)
    mask = ~np.isnan(mat)
    y0 = np.where(mask, mat, 0.0)
    x0 = np.where(mask, x, 0.0)
    n = mask.sum(axis=1).astype(float)
    sx = x0.sum(axis=1)
    sy = y0.sum(axis=1)
    sxy = (x0 * y0).sum(axis=1)
    sxx = (x0 * x0).sum(axis=1)
    num = n * sxy - sx * sy
    den = n * sxx - sx * sx
    ok = (n >= 2) & (den != 0)
    out = np.full(mat.shape[0], np.nan)
    out[ok] = num[ok] / den[ok]
    return out


def _safe_ratio(num, den, valid_extra=None):
    num = np.asarray(num, dtype=float)
    den = np.asarray(den, dtype=float)
    ok = ~np.isnan(num) & ~np.isnan(den) & (den != 0)
    if valid_extra is not None:
        ok = ok & valid_extra
    out = np.full(num.shape, np.nan)
    out[ok] = num[ok] / den[ok]
    return out


def _coef_of_variation(mat):
    mask = ~np.isnan(mat)
    n = mask.sum(axis=1).astype(float)
    y0 = np.where(mask, mat, 0.0)
    safe_n = np.where(n > 0, n, 1.0)
    mean = y0.sum(axis=1) / safe_n
    dev = np.where(mask, mat - mean[:, None], 0.0)
    safe_nm1 = np.where(n > 1, n - 1, 1.0)
    var = (dev ** 2).sum(axis=1) / safe_nm1
    sd = np.sqrt(var)
    ok = (n >= 2) & (mean != 0)
    out = np.full(mat.shape[0], np.nan)
    out[ok] = sd[ok] / mean[ok]
    return out


def _masked_max(mat):
    mask = ~np.isnan(mat)
    n = mask.sum(axis=1)
    filled = np.where(mask, mat, -np.inf)
    mx = filled.max(axis=1)
    out = np.full(mat.shape[0], np.nan)
    ok = n > 0
    out[ok] = mx[ok]
    return out


def build_career_trend_features(df):
    index = df.index
    n_rows = len(df)

    xg = _slot_matrix(df, "xG per 90")
    goals = _slot_matrix(df, "Goals per 90")
    xa = _slot_matrix(df, "xA per 90")
    duels_p90 = _slot_matrix(df, "Offensive duels per 90")
    duels_pct = _slot_matrix(df, "Offensive duels won, %")
    minutes = _slot_matrix(df, "minutes")
    matches = _slot_matrix(df, "matches")
    inj = _slot_matrix(df, "inj_days_out")

    out = pd.DataFrame(index=index)

    out["xg_per90_trend_slope"] = _slope_vs_time(xg)

    out["finishing_overperformance_mean"] = _masked_mean(goals - xg)

    out["aerial_or_ground_duel_volume_won"] = _masked_mean(
        duels_p90 * (duels_pct / 100.0)
    )

    mpa = np.full(matches.shape, np.nan)
    for j in range(matches.shape[1]):
        mpa[:, j] = _safe_ratio(minutes[:, j], matches[:, j])
    out["minutes_per_appearance_mean"] = _masked_mean(mpa)

    out["injury_days_out_mean"] = _masked_mean(inj)

    tier_s1 = _col(df, "tier_s1").to_numpy()
    tier_s2 = _col(df, "tier_s2").to_numpy()
    out["tier_step_up_from_prior_season"] = tier_s2 - tier_s1

    mv = _col(df, "mv_end_eur_s1").to_numpy()
    fee = _col(df, "tm_prior_max_fee_eur_s1").to_numpy()
    out["market_value_to_career_peak_fee_ratio"] = _safe_ratio(
        mv, fee, valid_extra=(fee > 0)
    )

    out["chance_creation_volatility"] = _coef_of_variation(xa)

    out["peak_xg_per90_observed"] = _masked_max(xg)

    out.index = index
    return out