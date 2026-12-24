def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _numeric_series(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype=float)


def _primary_position_change_count(df):
    cols = [f"pos_primary_s{k}" for k in range(5, 0, -1)]  # oldest -> most recent
    out = _nan_series(df.index)
    if not _has_columns(df, cols):
        return out
    arr = df[cols].to_numpy(dtype=object)
    res = np.full(len(df), np.nan)
    for i in range(len(df)):
        vals = [v for v in arr[i] if not pd.isna(v)]
        if len(vals) < 2:
            continue
        res[i] = float(sum(1 for a, b in zip(vals[:-1], vals[1:]) if a != b))
    out[:] = res
    return out


def _defensive_action_share_s1(df):
    cols = ["Successful defensive actions per 90_s1", "Successful attacking actions per 90_s1"]
    out = _nan_series(df.index)
    if not _has_columns(df, cols):
        return out
    d = _numeric_series(df, cols[0]).to_numpy()
    a = _numeric_series(df, cols[1]).to_numpy()
    total = d + a
    with np.errstate(divide="ignore", invalid="ignore"):
        res = np.where(np.isnan(d) | np.isnan(a) | (total <= 0), np.nan, d / total)
    out[:] = res
    return out


def _progressive_run_to_pass_ratio_s1(df):
    cols = ["Progressive runs per 90_s1", "Progressive passes per 90_s1"]
    out = _nan_series(df.index)
    if not _has_columns(df, cols):
        return out
    r = _numeric_series(df, cols[0]).to_numpy()
    p = _numeric_series(df, cols[1]).to_numpy()
    with np.errstate(divide="ignore", invalid="ignore"):
        res = np.where(np.isnan(r) | np.isnan(p) | (p <= 0), np.nan, r / p)
    out[:] = res
    return out


def _box_touch_log_trend_slope(df):
    cols = [f"Touches in box per 90_s{k}" for k in range(1, 6)]
    out = _nan_series(df.index)
    if not _has_columns(df, cols):
        return out
    vals = np.column_stack([_numeric_series(df, c).to_numpy() for c in cols])
    res = np.full(len(df), np.nan)
    for i in range(len(df)):
        ts, ys = [], []
        for k in range(1, 6):
            v = vals[i, k - 1]
            if not np.isnan(v) and v > 0:
                ts.append(-float(k))
                ys.append(math.log(v))
        if len(ts) < 2:
            continue
        ts = np.array(ts)
        ys = np.array(ys)
        tc = ts - ts.mean()
        denom = float(np.sum(tc ** 2))
        if denom <= 0:
            continue
        res[i] = float(np.sum(tc * (ys - ys.mean())) / denom)
    out[:] = res
    return out


def _career_moves_per_year_s1(df):
    cols = ["tm_prior_move_count_s1", "age_s1"]
    out = _nan_series(df.index)
    if not _has_columns(df, cols):
        return out
    moves = _numeric_series(df, cols[0]).to_numpy()
    age = _numeric_series(df, cols[1]).to_numpy()
    denom = np.maximum(1.0, age - 16.0)
    with np.errstate(divide="ignore", invalid="ignore"):
        res = np.where(np.isnan(moves) | np.isnan(age), np.nan, moves / denom)
    out[:] = res
    return out


def _defensive_duel_volume_cv(df):
    cols = [f"Defensive duels per 90_s{k}" for k in range(1, 6)]
    out = _nan_series(df.index)
    if not _has_columns(df, cols):
        return out
    vals = np.column_stack([_numeric_series(df, c).to_numpy() for c in cols])
    res = np.full(len(df), np.nan)
    for i in range(len(df)):
        v = vals[i][~np.isnan(vals[i])]
        if len(v) < 2:
            continue
        m = float(np.mean(v))
        if m <= 0:
            continue
        sd = float(np.std(v, ddof=1))
        res[i] = sd / m
    out[:] = res
    return out


def _age_at_valuation_peak(df):
    mv_cols = [f"mv_season_end_eur_s{k}" for k in range(1, 6)]
    age_cols = [f"age_s{k}" for k in range(1, 6)]
    out = _nan_series(df.index)
    if not _has_columns(df, mv_cols + age_cols):
        return out
    mv = np.column_stack([_numeric_series(df, c).to_numpy() for c in mv_cols])
    ages = np.column_stack([_numeric_series(df, c).to_numpy() for c in age_cols])
    res = np.full(len(df), np.nan)
    for i in range(len(df)):
        best_k = None
        best_val = None
        for k in range(1, 6):
            v = mv[i, k - 1]
            if np.isnan(v) or v <= 0:
                continue
            if best_val is None or v > best_val:  # strict > keeps smallest k on ties
                best_val = v
                best_k = k
        if best_k is None:
            continue
        age_val = ages[i, best_k - 1]
        if np.isnan(age_val):
            continue
        res[i] = age_val
    out[:] = res
    return out


def derive_features(df):
    result = pd.DataFrame(index=df.index)
    result["primary_position_change_count"] = _primary_position_change_count(df)
    result["defensive_action_share_s1"] = _defensive_action_share_s1(df)
    result["progressive_run_to_pass_ratio_s1"] = _progressive_run_to_pass_ratio_s1(df)
    result["box_touch_log_trend_slope"] = _box_touch_log_trend_slope(df)
    result["career_moves_per_year_s1"] = _career_moves_per_year_s1(df)
    result["defensive_duel_volume_cv"] = _defensive_duel_volume_cv(df)
    result["age_at_valuation_peak"] = _age_at_valuation_peak(df)
    return result