def _require_columns(df, required):
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required base columns: {missing}")


def _slot_matrix(df, stem, n_slots=5):
    cols = []
    for k in range(1, n_slots + 1):
        name = f"{stem}{k}"
        if name in df.columns:
            s = pd.to_numeric(df[name], errors="coerce")
        else:
            s = pd.Series(np.nan, index=df.index, dtype=float)
        cols.append(s.to_numpy(dtype=float))
    return np.column_stack(cols)


def _slot_stats(M):
    mask = ~np.isnan(M)
    cnt = mask.sum(axis=1).astype(float)
    vals = np.where(mask, M, 0.0)
    total = vals.sum(axis=1)
    safe_cnt = np.where(cnt > 0, cnt, 1.0)
    mean = np.where(cnt > 0, total / safe_cnt, np.nan)
    mean_safe = np.where(cnt > 0, mean, 0.0)
    dev = np.where(mask, M - mean_safe[:, None], 0.0)
    ss = (dev ** 2).sum(axis=1)
    dof = np.where(cnt >= 2, cnt - 1.0, 1.0)
    std = np.where(cnt >= 2, np.sqrt(ss / dof), np.nan)
    return mask, cnt, total, mean, std


def _slope(M, mask, cnt, total):
    k = np.arange(1, M.shape[1] + 1)
    t = np.broadcast_to((-k).astype(float), M.shape)
    tm = np.where(mask, t, 0.0)
    y = np.where(mask, M, 0.0)
    St = tm.sum(axis=1)
    Stt = (tm * tm).sum(axis=1)
    Sty = (tm * y).sum(axis=1)
    den = cnt * Stt - St ** 2
    safe_den = np.where(den != 0, den, 1.0)
    slope = (cnt * Sty - St * total) / safe_den
    return np.where((cnt >= 2) & (den != 0), slope, np.nan)


def compute_goalkeeper_features(df):
    _require_columns(df, [
        "Save rate, %_s1",
        "Prevented goals per 90_s1",
        "Shots against per 90_s1",
        "minutes_s1",
        "inj_days_out_s1",
        "age_s1",
        "clean_sheet_rate_s1",
        "tier_d",
        "tier_s1",
    ])

    out = pd.DataFrame(index=df.index)

    # Save rate features
    save_M = _slot_matrix(df, "Save rate, %_s")
    save_mask, save_cnt, save_total, save_mean, save_std = _slot_stats(save_M)
    out["save_rate_mean_observed"] = save_mean
    out["save_rate_trend_slope"] = _slope(save_M, save_mask, save_cnt, save_total)
    out["save_rate_consistency_std"] = save_std

    # Prevented goals per 90
    pg_M = _slot_matrix(df, "Prevented goals per 90_s")
    _, _, _, pg_mean, _ = _slot_stats(pg_M)
    out["prevented_goals_per90_mean_observed"] = pg_mean

    # Shots against workload CV
    sa_M = _slot_matrix(df, "Shots against per 90_s")
    _, sa_cnt, _, sa_mean, sa_std = _slot_stats(sa_M)
    sa_mean_nonzero = np.where((sa_mean != 0) & ~np.isnan(sa_mean), sa_mean, np.nan)
    out["shots_against_workload_cv"] = np.where(
        (sa_cnt >= 2) & ~np.isnan(sa_mean_nonzero), sa_std / sa_mean_nonzero, np.nan
    )

    # Minutes share of a 3420-minute season
    min_M = _slot_matrix(df, "minutes_s")
    _, _, _, min_mean, _ = _slot_stats(min_M)
    out["minutes_share_of_season_mean"] = min_mean / 3420.0

    # Injury days out
    inj_M = _slot_matrix(df, "inj_days_out_s")
    _, _, _, inj_mean, _ = _slot_stats(inj_M)
    out["injury_days_out_mean_observed"] = inj_mean

    # Age deviation from goalkeeper peak
    age = pd.to_numeric(df["age_s1"], errors="coerce")
    out["age_deviation_from_goalkeeper_peak"] = (age - 30.0) ** 2

    # Tier move change
    tier_d = pd.to_numeric(df["tier_d"], errors="coerce")
    tier_s1 = pd.to_numeric(df["tier_s1"], errors="coerce")
    out["tier_move_change_from_s1"] = tier_d - tier_s1

    # Clean sheet rate
    cs_M = _slot_matrix(df, "clean_sheet_rate_s")
    _, _, _, cs_mean, _ = _slot_stats(cs_M)
    out["clean_sheet_rate_mean_observed"] = cs_mean

    return out