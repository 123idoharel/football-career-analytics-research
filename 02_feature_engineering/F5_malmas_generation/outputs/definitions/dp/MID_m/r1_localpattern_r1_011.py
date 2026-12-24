_FEATURE_SPECS = [
    ("def_duel_turning_point_count", "Defensive duels won, %", "turning_points"),
    ("prog_passes_peak_recency", "Progressive passes per 90", "peak_recency"),
    ("prog_passes_regime_break_count", "Progressive passes per 90", "regime_breaks"),
    ("prog_runs_step_change_vs_history", "Progressive runs per 90", "step_change"),
    ("interception_high_response_share", "Interceptions per 90", "high_response_share"),
    ("key_passes_s1_history_percentile", "Key passes per 90", "history_percentile"),
    ("passes_volume_discontinuity_flag", "Passes per 90", "volume_discontinuity"),
    ("def_actions_local_range_ratio", "Successful defensive actions per 90", "local_range_ratio"),
    ("goal_scoring_regime_run_length", "Goals per 90", "goal_run_length"),
]


def _slot_matrix(df, prefix):
    # Columns k=1..5 map to index k-1; index 0 is s1 (most recent).
    # Missing columns are represented as NaN so no value is imputed.
    n = len(df)
    out = np.full((n, 5), np.nan)
    for k in range(1, 6):
        col = f"{prefix}_s{k}"
        if col in df.columns:
            out[:, k - 1] = pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
    return out


def _obs_oldest_to_newest(row):
    vals = row[::-1]
    return vals[~np.isnan(vals)]


def _turning_points(row):
    obs = _obs_oldest_to_newest(row)
    if obs.size < 3:
        return np.nan
    d = np.diff(obs)
    d = d[d != 0]
    if d.size < 2:
        return 0.0
    signs = np.sign(d)
    return float(np.sum(signs[1:] != signs[:-1]))


def _peak_recency(row):
    idx = np.where(~np.isnan(row))[0]
    if idx.size == 0:
        return np.nan
    vals = row[idx]
    mx = vals.max()
    candidates = idx[vals == mx]
    # Ties resolved to most recent (lowest slot index, since index 0 = s1)
    return float(candidates.min())


def _regime_breaks(row):
    obs = _obs_oldest_to_newest(row)
    if obs.size < 2:
        return np.nan
    count = 0
    for old, new in zip(obs[:-1], obs[1:]):
        if old > 0 and new > 0:
            ratio = new / old
            if ratio < 0.6 or ratio > 1.67:
                count += 1
    return float(count)


def _step_change(row):
    s1 = row[0]
    if np.isnan(s1):
        return np.nan
    older = row[1:]
    older = older[~np.isnan(older)]
    if older.size == 0:
        return np.nan
    return float(s1 - older.mean())


def _high_response_share(row):
    obs = row[~np.isnan(row)]
    if obs.size == 0:
        return np.nan
    return float(np.sum(obs > 4.48) / obs.size)


def _history_percentile(row):
    s1 = row[0]
    if np.isnan(s1):
        return np.nan
    obs = row[~np.isnan(row)]
    return float(np.sum(obs <= s1) / obs.size)


def _volume_discontinuity(row):
    obs = _obs_oldest_to_newest(row)
    if obs.size < 2:
        return np.nan
    rel_changes = []
    for old, new in zip(obs[:-1], obs[1:]):
        if old > 0:
            rel_changes.append(abs(new - old) / old)
    if not rel_changes:
        return np.nan
    return float(max(rel_changes))


def _local_range_ratio(row):
    obs = row[~np.isnan(row)]
    if obs.size < 2:
        return np.nan
    m = obs.mean()
    if m == 0:
        return np.nan
    return float((obs.max() - obs.min()) / m)


def _goal_run_length(row):
    if np.isnan(row[0]):
        return np.nan
    count = 0
    for v in row:  # ordered s1 (most recent) -> s5 (oldest)
        if np.isnan(v):
            break
        if v > 0:
            count += 1
        else:
            break
    return float(count)


_FUNCS = {
    "turning_points": _turning_points,
    "peak_recency": _peak_recency,
    "regime_breaks": _regime_breaks,
    "step_change": _step_change,
    "high_response_share": _high_response_share,
    "history_percentile": _history_percentile,
    "volume_discontinuity": _volume_discontinuity,
    "local_range_ratio": _local_range_ratio,
    "goal_run_length": _goal_run_length,
}


def build_derived_features(df):
    result = {}
    for feat_name, prefix, func_key in _FEATURE_SPECS:
        matrix = _slot_matrix(df, prefix)
        fn = _FUNCS[func_key]
        result[feat_name] = np.array([fn(row) for row in matrix], dtype=float)
    return pd.DataFrame(result, index=df.index)