def _numeric_series(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _slot_matrix(df, cols):
    return np.column_stack(
        [pd.to_numeric(df[c], errors="coerce").to_numpy(dtype=float) for c in cols]
    )


def _ols_slope_matrix(Y):
    k = np.arange(1, Y.shape[1] + 1, dtype=float)
    t = -k
    M = ~np.isnan(Y)
    cnt = M.sum(axis=1)
    cnt_safe = np.where(cnt > 0, cnt, 1)
    tbar = (M * t[None, :]).sum(axis=1) / cnt_safe
    Y0 = np.where(M, Y, 0.0)
    ybar = Y0.sum(axis=1) / cnt_safe
    td = np.where(M, t[None, :] - tbar[:, None], 0.0)
    yd = np.where(M, Y0 - ybar[:, None], 0.0)
    sxx = (td ** 2).sum(axis=1)
    sxy = (td * yd).sum(axis=1)
    valid = (cnt >= 2) & (sxx > 0)
    sxx_safe = np.where(sxx > 0, sxx, 1.0)
    slope = sxy / sxx_safe
    return np.where(valid, slope, np.nan)


def _cv_matrix(Y):
    M = ~np.isnan(Y)
    cnt = M.sum(axis=1)
    cnt_safe = np.where(cnt > 0, cnt, 1)
    Y0 = np.where(M, Y, 0.0)
    mean = Y0.sum(axis=1) / cnt_safe
    dev = np.where(M, Y0 - mean[:, None], 0.0)
    var = (dev ** 2).sum(axis=1) / np.where(cnt > 1, cnt - 1, 1)
    sd = np.sqrt(var)
    valid = (cnt >= 2) & (mean != 0)
    mean_safe = np.where(mean != 0, mean, 1.0)
    return np.where(valid, sd / mean_safe, np.nan)


def _recent_vs_history_gap_matrix(Y):
    s1 = Y[:, 0]
    older = Y[:, 1:]
    Mo = ~np.isnan(older)
    cnt_o = Mo.sum(axis=1)
    cnt_safe = np.where(cnt_o > 0, cnt_o, 1)
    mean_o = np.where(Mo, older, 0.0).sum(axis=1) / cnt_safe
    valid = (~np.isnan(s1)) & (cnt_o > 0)
    return np.where(valid, s1 - mean_o, np.nan)


def _defensive_mean_matrix(Y):
    M = ~np.isnan(Y)
    cnt = M.sum(axis=1)
    cnt_safe = np.where(cnt > 0, cnt, 1)
    mean = np.where(M, Y, 0.0).sum(axis=1) / cnt_safe
    return np.where(cnt > 0, mean, np.nan)


def _guarded_ratio(num, den):
    num = pd.to_numeric(num, errors="coerce")
    den = pd.to_numeric(den, errors="coerce")
    return num / den.where(den > 0)


def compute_derived_features(df):
    out = pd.DataFrame(index=df.index)
    feature_names = [
        "passes_per90_trend_slope",
        "passes_per90_recent_vs_history_gap",
        "passes_per90_coefficient_of_variation",
        "destination_club_standing_step",
        "distribution_metres_per90_s1",
        "box_arrival_to_box_delivery_ratio_s1",
        "xa_per_box_pass_s1",
        "aerial_share_of_duel_workload_s1",
        "defensive_action_workload_history_mean",
    ]
    for name in feature_names:
        out[name] = np.nan

    passes_cols = [f"Passes per 90_s{k}" for k in range(1, 6)]
    if all(c in df.columns for c in passes_cols):
        Y = _slot_matrix(df, passes_cols)
        out["passes_per90_trend_slope"] = _ols_slope_matrix(Y)
        out["passes_per90_recent_vs_history_gap"] = _recent_vs_history_gap_matrix(Y)
        out["passes_per90_coefficient_of_variation"] = _cv_matrix(Y)

    if "club_tier_d" in df.columns and "club_tier_s1" in df.columns:
        out["destination_club_standing_step"] = (
            _numeric_series(df, "club_tier_d") - _numeric_series(df, "club_tier_s1")
        )

    if "Passes per 90_s1" in df.columns and "Average pass length, m_s1" in df.columns:
        out["distribution_metres_per90_s1"] = (
            _numeric_series(df, "Passes per 90_s1")
            * _numeric_series(df, "Average pass length, m_s1")
        )

    if "Touches in box per 90_s1" in df.columns and "Passes to penalty area per 90_s1" in df.columns:
        out["box_arrival_to_box_delivery_ratio_s1"] = _guarded_ratio(
            df["Touches in box per 90_s1"], df["Passes to penalty area per 90_s1"]
        )

    if "xA per 90_s1" in df.columns and "Passes to penalty area per 90_s1" in df.columns:
        out["xa_per_box_pass_s1"] = _guarded_ratio(
            df["xA per 90_s1"], df["Passes to penalty area per 90_s1"]
        )

    if "Aerial duels per 90_s1" in df.columns and "Duels per 90_s1" in df.columns:
        out["aerial_share_of_duel_workload_s1"] = _guarded_ratio(
            df["Aerial duels per 90_s1"], df["Duels per 90_s1"]
        )

    def_cols = [f"Successful defensive actions per 90_s{k}" for k in range(1, 6)]
    if all(c in df.columns for c in def_cols):
        Yd = _slot_matrix(df, def_cols)
        out["defensive_action_workload_history_mean"] = _defensive_mean_matrix(Yd)

    return out[feature_names]