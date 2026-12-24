def _columns_present(df, cols):
    return all(c in df.columns for c in cols)


def _numeric_matrix(df, cols):
    return np.column_stack(
        [pd.to_numeric(df[c], errors="coerce").to_numpy(dtype=float) for c in cols]
    )


def _numeric_vector(df, col):
    return pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)


def _recency_weighted_mean(mat):
    n, k = mat.shape
    w = 0.6 ** np.arange(k)
    obs = (~np.isnan(mat)).astype(float)
    num = np.nansum(mat * w, axis=1)
    den = (obs * w).sum(axis=1)
    out = np.full(n, np.nan)
    ok = den > 0
    out[ok] = num[ok] / den[ok]
    return out


def _recent_vs_history_contrast(mat):
    n = mat.shape[0]
    out = np.full(n, np.nan)
    latest = mat[:, 0]
    older = mat[:, 1:]
    older_sum = np.nansum(older, axis=1)
    older_cnt = (~np.isnan(older)).sum(axis=1)
    ok = (~np.isnan(latest)) & (older_cnt > 0)
    out[ok] = latest[ok] - older_sum[ok] / older_cnt[ok]
    return out


def _coefficient_of_variation(mat):
    n = mat.shape[0]
    out = np.full(n, np.nan)
    cnt = (~np.isnan(mat)).sum(axis=1)
    total = np.nansum(mat, axis=1)
    enough = cnt >= 2
    mean = np.full(n, np.nan)
    mean[enough] = total[enough] / cnt[enough]
    ok = enough & (mean > 0)
    if not ok.any():
        return out
    sub = mat[ok]
    m = mean[ok][:, None]
    var = np.nansum((sub - m) ** 2, axis=1) / cnt[ok]
    sd = np.sqrt(var)
    out[ok] = sd / mean[ok]
    return out


def _log_ratio(a, b):
    n = len(a)
    out = np.full(n, np.nan)
    ok = (a > 0) & (b > 0)
    if ok.any():
        out[ok] = [math.log(x / y) for x, y in zip(a[ok], b[ok])]
    return out


def compute_goalkeeper_derived_features(df):
    n = len(df)
    nan_col = np.full(n, np.nan)
    result = {}

    save_cols = [f"Save rate, %_s{k}" for k in range(1, 6)]
    if _columns_present(df, save_cols):
        result["save_rate_recency_weighted_mean"] = _recency_weighted_mean(
            _numeric_matrix(df, save_cols)
        )
    else:
        result["save_rate_recency_weighted_mean"] = nan_col

    cs_cols = [f"clean_sheet_rate_s{k}" for k in range(1, 6)]
    if _columns_present(df, cs_cols):
        result["clean_sheet_recency_weighted_mean"] = _recency_weighted_mean(
            _numeric_matrix(df, cs_cols)
        )
    else:
        result["clean_sheet_recency_weighted_mean"] = nan_col

    pg_cols = [f"Prevented goals per 90_s{k}" for k in range(1, 6)]
    if _columns_present(df, pg_cols):
        result["prevented_goals_recency_weighted_mean"] = _recency_weighted_mean(
            _numeric_matrix(df, pg_cols)
        )
    else:
        result["prevented_goals_recency_weighted_mean"] = nan_col

    ex_cols = [f"Exits per 90_s{k}" for k in range(1, 6)]
    if _columns_present(df, ex_cols):
        result["exits_recent_vs_history_contrast"] = _recent_vs_history_contrast(
            _numeric_matrix(df, ex_cols)
        )
    else:
        result["exits_recent_vs_history_contrast"] = nan_col

    cg_cols = [f"Conceded goals per 90_s{k}" for k in range(1, 6)]
    if _columns_present(df, cg_cols):
        result["conceded_goals_consistency_cv"] = _coefficient_of_variation(
            _numeric_matrix(df, cg_cols)
        )
    else:
        result["conceded_goals_consistency_cv"] = nan_col

    inj_cols = [f"inj_days_out_s{k}" for k in range(1, 6)]
    if _columns_present(df, inj_cols):
        result["injury_days_recency_weighted_mean"] = _recency_weighted_mean(
            _numeric_matrix(df, inj_cols)
        )
    else:
        result["injury_days_recency_weighted_mean"] = nan_col

    short_col = "Accurate short / medium passes, %_s1"
    long_col = "Accurate long passes, %_s1"
    if _columns_present(df, [short_col, long_col]):
        result["build_up_accuracy_gap_s1"] = (
            _numeric_vector(df, short_col) - _numeric_vector(df, long_col)
        )
    else:
        result["build_up_accuracy_gap_s1"] = nan_col

    mv_pre = "mv_pre_transfer_eur"
    mv_start = "mv_season_start_eur_s1"
    if _columns_present(df, [mv_pre, mv_start]):
        result["market_valuation_momentum_log_ratio"] = _log_ratio(
            _numeric_vector(df, mv_pre), _numeric_vector(df, mv_start)
        )
    else:
        result["market_valuation_momentum_log_ratio"] = nan_col

    return pd.DataFrame(result, index=df.index)