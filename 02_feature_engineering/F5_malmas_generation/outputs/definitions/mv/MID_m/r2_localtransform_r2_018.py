def _numeric_matrix(df, cols):
    return np.column_stack(
        [pd.to_numeric(df[c], errors="coerce").to_numpy(dtype=float) for c in cols]
    )


def _numeric_series(df, col):
    return pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)


def _all_present(df, cols):
    return all(c in df.columns for c in cols)


def _least_squares_slope(Y, t):
    valid = ~np.isnan(Y)
    Yz = np.where(valid, Y, 0.0)
    tt = np.broadcast_to(t, Y.shape).astype(float)

    n = valid.sum(axis=1).astype(float)
    n_safe = np.where(n > 0, n, 1.0)

    tbar = np.where(valid, tt, 0.0).sum(axis=1) / n_safe
    ybar = Yz.sum(axis=1) / n_safe

    dt = np.where(valid, tt - tbar[:, None], 0.0)
    dy = np.where(valid, Yz - ybar[:, None], 0.0)

    cov = (dt * dy).sum(axis=1)
    var = (dt * dt).sum(axis=1)
    var_safe = np.where(var > 0, var, 1.0)

    slope = cov / var_safe
    slope = np.where((n >= 2) & (var > 0), slope, np.nan)
    return slope, n, ybar


def compute_derived_features(df):
    n_rows = len(df)
    out = pd.DataFrame(index=df.index)
    nan_col = np.full(n_rows, np.nan)

    slots = [1, 2, 3, 4, 5]
    t_vec = np.array([-k for k in slots], dtype=float)

    # 1. mv_log_drawdown_from_peak
    mv_cols = [f"mv_season_end_eur_s{k}" for k in slots]
    if _all_present(df, mv_cols):
        Y = _numeric_matrix(df, mv_cols)
        pos = Y > 0
        logY = np.where(pos, np.log(np.where(pos, Y, 1.0)), np.nan)
        any_pos = pos.any(axis=1)
        peak_raw = np.where(pos, logY, -np.inf).max(axis=1)
        peak = np.where(any_pos, peak_raw, np.nan)
        feat = np.where(pos[:, 0], logY[:, 0] - peak, np.nan)
    else:
        feat = nan_col.copy()
    out["mv_log_drawdown_from_peak"] = feat

    # 2. progressive_passes_trend_slope
    pp_cols = [f"Progressive passes per 90_s{k}" for k in slots]
    if _all_present(df, pp_cols):
        Y = _numeric_matrix(df, pp_cols)
        slope, _, _ = _least_squares_slope(Y, t_vec)
    else:
        slope = nan_col.copy()
    out["progressive_passes_trend_slope"] = slope

    # 3. box_arrival_trend_relative
    tb_cols = [f"Touches in box per 90_s{k}" for k in slots]
    if _all_present(df, tb_cols):
        Y = _numeric_matrix(df, tb_cols)
        slope, n, ybar = _least_squares_slope(Y, t_vec)
        ok = (~np.isnan(slope)) & (n >= 2) & (ybar != 0)
        ybar_safe = np.where(ok, ybar, 1.0)
        rel = np.where(ok, slope / ybar_safe, np.nan)
    else:
        rel = nan_col.copy()
    out["box_arrival_trend_relative"] = rel

    # 4. paid_transfer_share_career
    paid_col = "tm_prior_paid_transfer_count_s1"
    move_col = "tm_prior_move_count_s1"
    if _all_present(df, [paid_col, move_col]):
        paid = _numeric_series(df, paid_col)
        moves = _numeric_series(df, move_col)
        ok = (~np.isnan(paid)) & (~np.isnan(moves)) & (moves > 0)
        moves_safe = np.where(ok, moves, 1.0)
        share = np.where(ok, paid / moves_safe, np.nan)
    else:
        share = nan_col.copy()
    out["paid_transfer_share_career"] = share

    # 5. current_season_availability_share
    inj_col = "inj_days_out_s1"
    if _all_present(df, [inj_col]):
        inj = _numeric_series(df, inj_col)
        avail = np.clip(1.0 - inj / 365.0, 0.0, 1.0)
        avail = np.where(np.isnan(inj), np.nan, avail)
    else:
        avail = nan_col.copy()
    out["current_season_availability_share"] = avail

    # 6. crossing_accuracy_volume_weighted
    acc_cols = [f"Accurate crosses, %_s{k}" for k in slots]
    cr_cols = [f"Crosses per 90_s{k}" for k in slots]
    if _all_present(df, acc_cols + cr_cols):
        A = _numeric_matrix(df, acc_cols)
        C = _numeric_matrix(df, cr_cols)
        both = (~np.isnan(A)) & (~np.isnan(C))
        W = np.where(both, C, 0.0).sum(axis=1)
        num = np.where(both, A * C, 0.0).sum(axis=1)
        ok = both.any(axis=1) & (W > 0)
        W_safe = np.where(ok, W, 1.0)
        cross_acc = np.where(ok, num / W_safe, np.nan)
    else:
        cross_acc = nan_col.copy()
    out["crossing_accuracy_volume_weighted"] = cross_acc

    return out