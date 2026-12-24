def _numeric_column(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)


def _numeric_block(df, cols):
    if any(c not in df.columns for c in cols):
        return None
    return df[cols].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)


def _masked_slope(block):
    # Least-squares slope vs time index t = -k (s1 -> -1, s5 -> -5), numpy only.
    k = block.shape[1]
    mask = ~np.isnan(block)
    t = np.broadcast_to(-np.arange(1, k + 1, dtype=float), block.shape)
    y = np.where(mask, block, 0.0)
    x = np.where(mask, t, 0.0)
    n = mask.sum(axis=1).astype(float)
    sx = x.sum(axis=1)
    sy = y.sum(axis=1)
    sxy = (x * y).sum(axis=1)
    sxx = (x * x).sum(axis=1)
    num = n * sxy - sx * sy
    den = n * sxx - sx * sx
    out = np.full(block.shape[0], np.nan)
    ok = (n >= 2) & (den != 0)
    out[ok] = num[ok] / den[ok]
    return out


def _masked_sums(block):
    mask = ~np.isnan(block)
    y = np.where(mask, block, 0.0)
    n = mask.sum(axis=1).astype(float)
    s = y.sum(axis=1)
    ss = (y * y).sum(axis=1)
    return n, s, ss


def _tier_step_into_move(df):
    tier_d = _numeric_column(df, "tier_d")
    tier_s1 = _numeric_column(df, "tier_s1")
    if tier_d is None or tier_s1 is None:
        return np.full(len(df), np.nan)
    return tier_d - tier_s1


def _club_standing_change(df):
    s1 = _numeric_column(df, "club_tier_s1")
    d = _numeric_column(df, "club_tier_d")
    if s1 is None or d is None:
        return np.full(len(df), np.nan)
    return s1 - d


def _defensive_duel_win_trend(df):
    cols = [f"Defensive duels won, %_s{i}" for i in range(1, 6)]
    block = _numeric_block(df, cols)
    if block is None:
        return np.full(len(df), np.nan)
    return _masked_slope(block)


def _interception_consistency_cv(df):
    cols = [f"PAdj Interceptions_s{i}" for i in range(1, 6)]
    block = _numeric_block(df, cols)
    if block is None:
        return np.full(len(df), np.nan)
    n, s, ss = _masked_sums(block)
    out = np.full(len(df), np.nan)
    safe_n = np.where(n > 0, n, 1.0)
    mean = s / safe_n
    var = np.maximum(ss / safe_n - mean * mean, 0.0)
    std = np.sqrt(var)
    ok = (n >= 2) & (mean != 0)
    out[ok] = std[ok] / mean[ok]
    return out


def _progressive_pass_accuracy_trend(df):
    cols = [f"Accurate progressive passes, %_s{i}" for i in range(1, 6)]
    block = _numeric_block(df, cols)
    if block is None:
        return np.full(len(df), np.nan)
    return _masked_slope(block)


def _defensive_output_recent_vs_history(df):
    cols = [f"Successful defensive actions per 90_s{i}" for i in range(1, 6)]
    block = _numeric_block(df, cols)
    if block is None:
        return np.full(len(df), np.nan)
    s1 = block[:, 0]
    hist = block[:, 1:]
    n, s, _ = _masked_sums(hist)
    out = np.full(len(df), np.nan)
    safe_n = np.where(n > 0, n, 1.0)
    hist_mean = s / safe_n
    ok = (~np.isnan(s1)) & (n > 0) & (hist_mean != 0)
    out[ok] = s1[ok] / hist_mean[ok]
    return out


def _injury_days_per_available_minute(df):
    inj_cols = [f"inj_days_out_s{i}" for i in range(1, 6)]
    min_cols = [f"minutes_s{i}" for i in range(1, 6)]
    inj = _numeric_block(df, inj_cols)
    mins = _numeric_block(df, min_cols)
    if inj is None or mins is None:
        return np.full(len(df), np.nan)
    observed = (~np.isnan(inj)) & (~np.isnan(mins))
    sum_inj = np.where(observed, inj, 0.0).sum(axis=1)
    sum_min = np.where(observed, mins, 0.0).sum(axis=1)
    n_obs = observed.sum(axis=1)
    out = np.full(len(df), np.nan)
    ok = (n_obs > 0) & (sum_min != 0)
    out[ok] = sum_inj[ok] / sum_min[ok] * 1000.0
    return out


def _overall_duel_win_mean_observed(df):
    cols = [f"Duels won, %_s{i}" for i in range(1, 6)]
    block = _numeric_block(df, cols)
    if block is None:
        return np.full(len(df), np.nan)
    n, s, _ = _masked_sums(block)
    out = np.full(len(df), np.nan)
    ok = n > 0
    out[ok] = s[ok] / n[ok]
    return out


def _valuation_momentum_log_ratio(df):
    pre = _numeric_column(df, "mv_pre_transfer_eur")
    start = _numeric_column(df, "mv_season_start_eur_s1")
    if pre is None or start is None:
        return np.full(len(df), np.nan)
    out = np.full(len(df), np.nan)
    ok = (pre > 0) & (start > 0)
    out[ok] = np.log(pre[ok]) - np.log(start[ok])
    return out


def generate_derived_features(df):
    features = {
        "tier_step_into_move": _tier_step_into_move(df),
        "club_standing_change": _club_standing_change(df),
        "defensive_duel_win_trend": _defensive_duel_win_trend(df),
        "interception_consistency_cv": _interception_consistency_cv(df),
        "progressive_pass_accuracy_trend": _progressive_pass_accuracy_trend(df),
        "defensive_output_recent_vs_history": _defensive_output_recent_vs_history(df),
        "injury_days_per_available_minute": _injury_days_per_available_minute(df),
        "overall_duel_win_mean_observed": _overall_duel_win_mean_observed(df),
        "valuation_momentum_log_ratio": _valuation_momentum_log_ratio(df),
    }
    return pd.DataFrame(features, index=df.index)