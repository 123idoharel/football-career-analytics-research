def _slot_matrix(df, base):
    n = len(df)
    out = np.full((n, 5), np.nan)
    for k in range(1, 6):
        col = f"{base}_s{k}"
        if col in df.columns:
            out[:, k - 1] = pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
    return out


def _single_col(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _masked_ratio(num_mat, den_mat):
    mask = ~np.isnan(num_mat) & ~np.isnan(den_mat)
    n_obs = mask.sum(axis=1)
    num = np.where(mask, num_mat, 0.0).sum(axis=1)
    den = np.where(mask, den_mat, 0.0).sum(axis=1)
    ok = (n_obs > 0) & (den > 0)
    out = np.full(num.shape[0], np.nan)
    out[ok] = num[ok] / den[ok]
    return out


def _masked_slope(x_mat, y_mat):
    mask = ~np.isnan(x_mat) & ~np.isnan(y_mat)
    n = mask.sum(axis=1)
    ns = np.maximum(n, 1)
    xz = np.where(mask, x_mat, 0.0)
    yz = np.where(mask, y_mat, 0.0)
    mx = xz.sum(axis=1) / ns
    my = yz.sum(axis=1) / ns
    dx = np.where(mask, xz - mx[:, None], 0.0)
    dy = np.where(mask, yz - my[:, None], 0.0)
    cov = (dx * dy).sum(axis=1) / ns
    var = (dx * dx).sum(axis=1) / ns
    ok = (n >= 2) & (var > 0)
    out = np.full(n.shape[0], np.nan)
    out[ok] = cov[ok] / var[ok]
    return out


def _masked_mean(mat):
    mask = ~np.isnan(mat)
    n = mask.sum(axis=1)
    total = np.where(mask, mat, 0.0).sum(axis=1)
    ok = n > 0
    out = np.full(mat.shape[0], np.nan)
    out[ok] = total[ok] / n[ok]
    return out


def _masked_sample_std(mat):
    mask = ~np.isnan(mat)
    n = mask.sum(axis=1)
    ns = np.maximum(n, 1)
    vals = np.where(mask, mat, 0.0)
    mean = vals.sum(axis=1) / ns
    dev = np.where(mask, vals - mean[:, None], 0.0)
    ss = (dev * dev).sum(axis=1)
    ok = n >= 2
    denom = np.where(ok, n - 1, 1)
    out = np.full(mat.shape[0], np.nan)
    out[ok] = np.sqrt(ss[ok] / denom[ok])
    return out


def _safe_single_ratio(num, den):
    num_arr = num.to_numpy(dtype=float)
    den_arr = den.to_numpy(dtype=float)
    ok = ~np.isnan(num_arr) & ~np.isnan(den_arr) & (den_arr > 0)
    safe_den = np.where(ok, den_arr, 1.0)
    out = np.where(ok, num_arr / safe_den, np.nan)
    return pd.Series(out, index=num.index, dtype=float)


def derive_keeper_features(df):
    features = {}

    # save_rate_age_slope
    age_mat = _slot_matrix(df, "age")
    sr_mat = _slot_matrix(df, "Save rate, %")
    features["save_rate_age_slope"] = pd.Series(
        _masked_slope(age_mat, sr_mat), index=df.index, dtype=float
    )

    # prevented_to_xg_against_ratio
    prev_mat = _slot_matrix(df, "Prevented goals per 90")
    xga_mat = _slot_matrix(df, "xG against per 90")
    features["prevented_to_xg_against_ratio"] = pd.Series(
        _masked_ratio(prev_mat, xga_mat), index=df.index, dtype=float
    )

    # save_rate_vs_tier_peer_mean
    sr1 = _single_col(df, "Save rate, %_s1")
    tier1 = _single_col(df, "tier_s1")
    valid = sr1.notna() & tier1.notna()
    if valid.any():
        peer_mean = sr1[valid].groupby(tier1[valid]).mean()
        tier_peer = tier1.map(peer_mean)
    else:
        tier_peer = pd.Series(np.nan, index=df.index, dtype=float)
    features["save_rate_vs_tier_peer_mean"] = (sr1 - tier_peer).astype(float)

    # tier_change_s2_to_s1
    tier2 = _single_col(df, "tier_s2")
    features["tier_change_s2_to_s1"] = (tier2 - tier1).astype(float)

    # minutes_per_match_career
    min_mat = _slot_matrix(df, "minutes")
    mat_mat = _slot_matrix(df, "matches")
    features["minutes_per_match_career"] = pd.Series(
        _masked_ratio(min_mat, mat_mat), index=df.index, dtype=float
    )

    # mean_injury_days_out_observed
    inj_mat = _slot_matrix(df, "inj_days_out")
    features["mean_injury_days_out_observed"] = pd.Series(
        _masked_mean(inj_mat), index=df.index, dtype=float
    )

    # conceded_goals_volatility
    conc_mat = _slot_matrix(df, "Conceded goals per 90")
    features["conceded_goals_volatility"] = pd.Series(
        _masked_sample_std(conc_mat), index=df.index, dtype=float
    )

    # long_pass_share_s1
    long_s1 = _single_col(df, "Long passes per 90_s1")
    pass_s1 = _single_col(df, "Passes per 90_s1")
    features["long_pass_share_s1"] = _safe_single_ratio(long_s1, pass_s1)

    # market_value_to_career_peak_fee
    mv_s1 = _single_col(df, "mv_start_eur_s1")
    fee_s1 = _single_col(df, "tm_prior_max_fee_eur_s1")
    features["market_value_to_career_peak_fee"] = _safe_single_ratio(mv_s1, fee_s1)

    # defensive_action_share_of_shots_faced
    sda_mat = _slot_matrix(df, "Successful defensive actions per 90")
    sa_mat = _slot_matrix(df, "Shots against per 90")
    features["defensive_action_share_of_shots_faced"] = pd.Series(
        _masked_ratio(sda_mat, sa_mat), index=df.index, dtype=float
    )

    return pd.DataFrame(features, index=df.index)