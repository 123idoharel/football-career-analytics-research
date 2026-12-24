def _has_all_columns(df, columns):
    return all(col in df.columns for col in columns)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _numeric(df, col):
    if col not in df.columns:
        return _nan_series(df)
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _slot_matrix(df, base, n_slots=5):
    return np.column_stack(
        [_numeric(df, f"{base}_s{k}").to_numpy() for k in range(1, n_slots + 1)]
    )


def _vertical_passes_successful(df):
    cols = ["Vertical passes per 90_s1", "Accurate vertical passes, %_s1"]
    if not _has_all_columns(df, cols):
        return _nan_series(df)
    volume = _numeric(df, cols[0])
    accuracy = _numeric(df, cols[1])
    return volume * accuracy / 100.0


def _vertical_accuracy_recent_vs_history(df):
    base = "Accurate vertical passes, %"
    if not _has_all_columns(df, [f"{base}_s{k}" for k in range(1, 6)]):
        return _nan_series(df)
    Y = _slot_matrix(df, base)
    obs = ~np.isnan(Y)
    hist_obs = obs[:, 1:]
    hist_n = hist_obs.sum(axis=1)
    hist_sum = np.where(hist_obs, Y[:, 1:], 0.0).sum(axis=1)
    safe_hist_n = np.where(hist_n > 0, hist_n, 1)
    hist_mean = np.where(hist_n > 0, hist_sum / safe_hist_n, np.nan)
    result = Y[:, 0] - hist_mean
    return pd.Series(result, index=df.index, dtype=float)


def _vertical_accuracy_trend_normalised(df):
    base = "Accurate vertical passes, %"
    if not _has_all_columns(df, [f"{base}_s{k}" for k in range(1, 6)]):
        return _nan_series(df)
    Y = _slot_matrix(df, base)
    obs = ~np.isnan(Y)
    t = -np.arange(1, 6, dtype=float)  # t = -k for slot k

    n = obs.sum(axis=1)
    safe_n = np.where(n > 0, n, 1)
    Yz = np.where(obs, Y, 0.0)
    ybar = Yz.sum(axis=1) / safe_n

    tb = np.where(obs, t[None, :], 0.0).sum(axis=1) / safe_n
    dt = np.where(obs, t[None, :] - tb[:, None], 0.0)
    dy = np.where(obs, Yz - ybar[:, None], 0.0)
    cov = (dt * dy).sum(axis=1)
    var = (dt * dt).sum(axis=1)

    valid_slope = (n >= 2) & (var > 0)
    safe_var = np.where(valid_slope, var, 1.0)
    slope = np.where(valid_slope, cov / safe_var, np.nan)

    valid_trend = valid_slope & (ybar != 0)
    safe_ybar = np.where(valid_trend, ybar, 1.0)
    trend = np.where(valid_trend, slope / safe_ybar, np.nan)
    return pd.Series(trend, index=df.index, dtype=float)


def _vertical_accuracy_mean_observed(df):
    base = "Accurate vertical passes, %"
    if not _has_all_columns(df, [f"{base}_s{k}" for k in range(1, 6)]):
        return _nan_series(df)
    Y = _slot_matrix(df, base)
    obs = ~np.isnan(Y)
    n = obs.sum(axis=1)
    safe_n = np.where(n > 0, n, 1)
    total = np.where(obs, Y, 0.0).sum(axis=1)
    mean_obs = np.where(n > 0, total / safe_n, np.nan)
    return pd.Series(mean_obs, index=df.index, dtype=float)


def _penalty_area_passes_successful(df):
    cols = ["Passes to penalty area per 90_s1", "Accurate passes to penalty area, %_s1"]
    if not _has_all_columns(df, cols):
        return _nan_series(df)
    return _numeric(df, cols[0]) * _numeric(df, cols[1]) / 100.0


def _crosses_successful(df):
    cols = ["Crosses per 90_s1", "Accurate crosses, %_s1"]
    if not _has_all_columns(df, cols):
        return _nan_series(df)
    return _numeric(df, cols[0]) * _numeric(df, cols[1]) / 100.0


def _pass_accuracy_step_adjusted(df):
    cols = ["Accurate passes, %_s1", "tier_s1", "tier_d"]
    if not _has_all_columns(df, cols):
        return _nan_series(df)
    accuracy = _numeric(df, cols[0]) / 100.0
    step = _numeric(df, cols[1]) - _numeric(df, cols[2])
    return accuracy * step


def _attacking_action_share_of_passing(df):
    cols = ["Successful attacking actions per 90_s1", "Passes per 90_s1"]
    if not _has_all_columns(df, cols):
        return _nan_series(df)
    actions = _numeric(df, cols[0])
    passes = _numeric(df, cols[1]).where(lambda s: s != 0)
    return actions / passes


def _deep_completions_mean_observed(df):
    base_a = "Deep completed crosses per 90"
    base_b = "Deep completions per 90"
    cols = [f"{b}_s{k}" for b in (base_a, base_b) for k in range(1, 6)]
    if not _has_all_columns(df, cols):
        return _nan_series(df)
    A = _slot_matrix(df, base_a)
    B = _slot_matrix(df, base_b)
    combined = A + B  # NaN wherever either input is NaN
    obs = ~np.isnan(combined)
    n = obs.sum(axis=1)
    safe_n = np.where(n > 0, n, 1)
    total = np.where(obs, combined, 0.0).sum(axis=1)
    mean_obs = np.where(n > 0, total / safe_n, np.nan)
    return pd.Series(mean_obs, index=df.index, dtype=float)


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["successful_vertical_passes_per_90_s1"] = _vertical_passes_successful(df)
    out["vertical_pass_accuracy_recent_vs_history"] = _vertical_accuracy_recent_vs_history(df)
    out["vertical_pass_accuracy_trend_normalised"] = _vertical_accuracy_trend_normalised(df)
    out["vertical_pass_accuracy_mean_observed"] = _vertical_accuracy_mean_observed(df)
    out["successful_penalty_area_passes_per_90_s1"] = _penalty_area_passes_successful(df)
    out["successful_crosses_per_90_s1"] = _crosses_successful(df)
    out["pass_accuracy_step_adjusted_s1"] = _pass_accuracy_step_adjusted(df)
    out["attacking_action_share_of_passing_s1"] = _attacking_action_share_of_passing(df)
    out["deep_completions_per_90_mean_observed"] = _deep_completions_mean_observed(df)
    return out