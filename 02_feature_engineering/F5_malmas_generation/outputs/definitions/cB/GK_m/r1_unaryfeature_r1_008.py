def _num(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _safe_ratio(num, den):
    out = pd.Series(np.nan, index=num.index, dtype=float)
    mask = num.notna() & den.notna() & (den > 0)
    out[mask] = num[mask] / den[mask]
    return out


def build_derived_features(df):
    idx = df.index
    out = pd.DataFrame(index=idx)

    # 1. gk_save_rate_above_expected_obs
    slot_vals = {}
    for k in range(1, 6):
        sr = _num(df, f"Save rate, %_s{k}")
        xg = _num(df, f"xG against per 90_s{k}")
        sh = _num(df, f"Shots against per 90_s{k}")
        valid = sr.notna() & xg.notna() & sh.notna() & (sh > 0)
        v = pd.Series(np.nan, index=idx, dtype=float)
        v[valid] = (sr[valid] / 100.0 - (1.0 - xg[valid] / sh[valid])) * 100.0
        slot_vals[k] = v
    out["gk_save_rate_above_expected_obs"] = pd.DataFrame(slot_vals, index=idx).mean(axis=1, skipna=True)

    # 2. gk_saves_per_90_obs_mean
    slot_vals = {}
    for k in range(1, 6):
        sr = _num(df, f"Save rate, %_s{k}")
        sh = _num(df, f"Shots against per 90_s{k}")
        valid = sr.notna() & sh.notna()
        v = pd.Series(np.nan, index=idx, dtype=float)
        v[valid] = sh[valid] * sr[valid] / 100.0
        slot_vals[k] = v
    out["gk_saves_per_90_obs_mean"] = pd.DataFrame(slot_vals, index=idx).mean(axis=1, skipna=True)

    # 3. gk_long_pass_share_s1
    out["gk_long_pass_share_s1"] = _safe_ratio(
        _num(df, "Long passes per 90_s1"),
        _num(df, "Passes per 90_s1"),
    )

    # 4. tm_paid_move_share_s1
    out["tm_paid_move_share_s1"] = _safe_ratio(
        _num(df, "tm_prior_paid_transfer_count_s1"),
        _num(df, "tm_prior_move_count_s1"),
    )

    # 5. log_prior_peak_fee_to_current_value_s1
    fee = _num(df, "tm_prior_max_fee_eur_s1")
    val = _num(df, "mv_start_eur_s1")
    valid = fee.notna() & val.notna() & (fee > 0) & (val > 0)
    v = pd.Series(np.nan, index=idx, dtype=float)
    v[valid] = np.log(fee[valid]) - np.log(val[valid])
    out["log_prior_peak_fee_to_current_value_s1"] = v

    # 6. minutes_trend_slope (least-squares slope, t = 6 - k)
    ks = list(range(1, 6))
    Y = np.column_stack([_num(df, f"minutes_s{k}").to_numpy() for k in ks])
    t = np.array([6.0 - k for k in ks], dtype=float)
    M = ~np.isnan(Y)
    Y0 = np.where(M, Y, 0.0)
    n = M.sum(axis=1).astype(float)
    nn = np.where(n > 0, n, 1.0)
    tbar = (M * t).sum(axis=1) / nn
    ybar = Y0.sum(axis=1) / nn
    dt = np.where(M, t - tbar[:, None], 0.0)
    dy = np.where(M, Y0 - ybar[:, None], 0.0)
    cov = (dt * dy).sum(axis=1)
    var = (dt * dt).sum(axis=1)
    slope = np.full(Y.shape[0], np.nan, dtype=float)
    ok = (n >= 2) & (var > 0)
    slope[ok] = cov[ok] / var[ok]
    out["minutes_trend_slope"] = pd.Series(slope, index=idx, dtype=float)

    # 7. availability_fraction_s1
    inj = _num(df, "inj_days_out_s1")
    out["availability_fraction_s1"] = (1.0 - inj / 365.0).clip(lower=0.0)

    # 8. elite_context_share_obs
    slot_vals = {}
    for k in range(1, 6):
        ct = _num(df, f"club_tier_s{k}")
        tr = _num(df, f"tier_s{k}")
        valid = ct.notna() & tr.notna()
        v = pd.Series(np.nan, index=idx, dtype=float)
        v[valid] = ((ct[valid] == 1) & (tr[valid] == 1)).astype(float)
        slot_vals[k] = v
    out["elite_context_share_obs"] = pd.DataFrame(slot_vals, index=idx).mean(axis=1, skipna=True)

    return out[[
        "gk_save_rate_above_expected_obs",
        "gk_saves_per_90_obs_mean",
        "gk_long_pass_share_s1",
        "tm_paid_move_share_s1",
        "log_prior_peak_fee_to_current_value_s1",
        "minutes_trend_slope",
        "availability_fraction_s1",
        "elite_context_share_obs",
    ]]