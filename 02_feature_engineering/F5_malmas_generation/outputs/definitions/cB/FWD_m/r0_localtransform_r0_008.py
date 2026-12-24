_SLOTS_OLD_TO_NEW = (5, 4, 3, 2, 1)


def _numeric_column(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").to_numpy(dtype=float)
    return np.full(len(df), np.nan)


def _slot_matrix(df, stem):
    # Columns ordered oldest (s5) to most recent (s1); shape (n_rows, 5)
    cols = [_numeric_column(df, f"{stem}_s{k}") for k in _SLOTS_OLD_TO_NEW]
    if len(df) == 0:
        return np.empty((0, len(_SLOTS_OLD_TO_NEW)), dtype=float)
    return np.column_stack(cols)


def _columns_present(df, names):
    return all(name in df.columns for name in names)


def _slot_names_present(df, stem):
    return all(f"{stem}_s{k}" in df.columns for k in _SLOTS_OLD_TO_NEW)


def _masked_mean(M):
    n = M.shape[0]
    valid = ~np.isnan(M)
    cnt = valid.sum(axis=1)
    total = np.where(valid, M, 0.0).sum(axis=1)
    out = np.full(n, np.nan)
    np.divide(total, cnt, out=out, where=cnt > 0)
    return out


def _masked_sample_std(M):
    n = M.shape[0]
    valid = ~np.isnan(M)
    cnt = valid.sum(axis=1)
    mean = _masked_mean(M)
    dev = np.where(valid, M - mean[:, None], 0.0)
    ss = (dev ** 2).sum(axis=1)
    out = np.full(n, np.nan)
    ok = cnt >= 2
    np.divide(ss, cnt - 1, out=out, where=ok)
    out_sqrt = np.full(n, np.nan)
    np.sqrt(out, out=out_sqrt, where=ok)
    return out_sqrt


def _oldest_observed(M):
    # M columns ordered oldest -> newest; returns value and count of observed slots
    n = M.shape[0]
    valid = ~np.isnan(M)
    cnt = valid.sum(axis=1)
    oldest_val = np.full(n, np.nan)
    found = np.zeros(n, dtype=bool)
    for j in range(M.shape[1]):
        take = (~found) & valid[:, j]
        oldest_val[take] = M[take, j]
        found |= take
    return oldest_val, cnt


def _trend_slope(M):
    n = M.shape[0]
    out = np.full(n, np.nan)
    for i in range(n):
        row = M[i]
        y = row[~np.isnan(row)]
        if y.shape[0] >= 2:
            x = np.arange(y.shape[0], dtype=float)
            out[i] = np.polyfit(x, y, 1)[0]
    return out


def _nan_series(df, name):
    return pd.Series(np.full(len(df), np.nan), index=df.index, name=name)


def compute_derived_features(df):
    out = pd.DataFrame(index=df.index)
    n = len(df)

    # 1. np_goals_per90_trend_slope
    if _slot_names_present(df, "Non-penalty goals per 90"):
        M = _slot_matrix(df, "Non-penalty goals per 90")
        out["np_goals_per90_trend_slope"] = _trend_slope(M)
    else:
        out["np_goals_per90_trend_slope"] = np.nan

    # 2. finishing_overperformance_mean
    if _slot_names_present(df, "Goals per 90") and _slot_names_present(df, "xG per 90"):
        G = _slot_matrix(df, "Goals per 90")
        X = _slot_matrix(df, "xG per 90")
        D = G - X  # NaN where either is missing
        out["finishing_overperformance_mean"] = _masked_mean(D)
    else:
        out["finishing_overperformance_mean"] = np.nan

    # 3. tier_relative_np_goals_s1
    if _columns_present(df, ["tier_s1", "Non-penalty goals per 90_s1"]):
        np_s1 = _numeric_column(df, "Non-penalty goals per 90_s1")
        tmp = pd.DataFrame({
            "tier": df["tier_s1"].to_numpy(),
            "np": np_s1,
        }, index=df.index)
        group_mean = tmp.groupby("tier")["np"].transform("mean")
        rel = tmp["np"] - group_mean
        rel = rel.where(tmp["tier"].notna() & tmp["np"].notna())
        out["tier_relative_np_goals_s1"] = rel.to_numpy(dtype=float)
    else:
        out["tier_relative_np_goals_s1"] = np.nan

    # 4. xg_per_shot_mean
    if _slot_names_present(df, "xG per 90") and _slot_names_present(df, "Shots per 90"):
        X = _slot_matrix(df, "xG per 90")
        S = _slot_matrix(df, "Shots per 90")
        valid_shots = (~np.isnan(S)) & (S > 0)
        ratio = np.full(S.shape, np.nan)
        np.divide(X, S, out=ratio, where=valid_shots)
        out["xg_per_shot_mean"] = _masked_mean(ratio)
    else:
        out["xg_per_shot_mean"] = np.nan

    # 5. xa_per_90_mean
    if _slot_names_present(df, "xA per 90"):
        out["xa_per_90_mean"] = _masked_mean(_slot_matrix(df, "xA per 90"))
    else:
        out["xa_per_90_mean"] = np.nan

    # 6. market_value_log_growth
    if _slot_names_present(df, "mv_start_eur"):
        MV = _slot_matrix(df, "mv_start_eur")
        oldest_val, cnt = _oldest_observed(MV)
        mv_s1 = MV[:, -1]
        ok = (cnt >= 2) & (~np.isnan(mv_s1)) & (mv_s1 > 0) & \
             (~np.isnan(oldest_val)) & (oldest_val > 0)
        safe_recent = np.where(ok, mv_s1, 1.0)
        safe_oldest = np.where(ok, oldest_val, 1.0)
        growth = np.log(safe_recent) - np.log(safe_oldest)
        out["market_value_log_growth"] = np.where(ok, growth, np.nan)
    else:
        out["market_value_log_growth"] = np.nan

    # 7. tier_movement_oldest_to_recent
    if _slot_names_present(df, "tier"):
        T = _slot_matrix(df, "tier")
        oldest_tier, cnt = _oldest_observed(T)
        tier_s1 = T[:, -1]
        ok = (cnt >= 2) & (~np.isnan(tier_s1)) & (~np.isnan(oldest_tier))
        out["tier_movement_oldest_to_recent"] = np.where(ok, oldest_tier - tier_s1, np.nan)
    else:
        out["tier_movement_oldest_to_recent"] = np.nan

    # 8. minutes_per_appearance_career
    if _slot_names_present(df, "minutes") and _slot_names_present(df, "matches"):
        MIN = _slot_matrix(df, "minutes")
        MAT = _slot_matrix(df, "matches")
        valid = (~np.isnan(MIN)) & (~np.isnan(MAT)) & (MAT > 0)
        sum_min = np.where(valid, MIN, 0.0).sum(axis=1)
        sum_mat = np.where(valid, MAT, 0.0).sum(axis=1)
        out_arr = np.full(n, np.nan)
        np.divide(sum_min, sum_mat, out=out_arr, where=sum_mat > 0)
        out["minutes_per_appearance_career"] = out_arr
    else:
        out["minutes_per_appearance_career"] = np.nan

    # 9. injury_days_out_mean
    if _slot_names_present(df, "inj_days_out"):
        out["injury_days_out_mean"] = _masked_mean(_slot_matrix(df, "inj_days_out"))
    else:
        out["injury_days_out_mean"] = np.nan

    # 10. successful_dribbles_pct_volatility
    if _slot_names_present(df, "Successful dribbles, %"):
        out["successful_dribbles_pct_volatility"] = _masked_sample_std(
            _slot_matrix(df, "Successful dribbles, %")
        )
    else:
        out["successful_dribbles_pct_volatility"] = np.nan

    out = out.reindex(columns=[
        "np_goals_per90_trend_slope",
        "finishing_overperformance_mean",
        "tier_relative_np_goals_s1",
        "xg_per_shot_mean",
        "xa_per_90_mean",
        "market_value_log_growth",
        "tier_movement_oldest_to_recent",
        "minutes_per_appearance_career",
        "injury_days_out_mean",
        "successful_dribbles_pct_volatility",
    ])
    return out