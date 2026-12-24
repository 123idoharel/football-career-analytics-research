SLOTS = (1, 2, 3, 4, 5)


def _numeric_column(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_matrix(df, prefix):
    return pd.DataFrame(
        {k: _numeric_column(df, f"{prefix}_s{k}").to_numpy() for k in SLOTS},
        index=df.index,
    )


def _oldest_observed(arr):
    """Return (value, column_index) of the oldest non-null slot per row.
    Columns are ordered s1..s5, so the last non-null column is the oldest."""
    n = arr.shape[0]
    val = np.full(n, np.nan)
    idx = np.full(n, -1)
    for j in range(arr.shape[1]):
        m = ~np.isnan(arr[:, j])
        val[m] = arr[m, j]
        idx[m] = j
    return val, idx


def _row_slope(arr):
    xs = -np.array(SLOTS, dtype=float)
    out = np.full(arr.shape[0], np.nan)
    for i in range(arr.shape[0]):
        m = ~np.isnan(arr[i])
        if m.sum() >= 2:
            out[i] = np.polyfit(xs[m], arr[i, m], 1)[0]
    return out


def derive_features(df):
    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    # Base-column existence check: missing columns are treated as all-NaN,
    # so the derived features come out as NaN rather than raising.
    required = [
        "Progressive passes per 90", "Accurate passes, %", "minutes",
        "tier", "club_tier", "mv_start_eur", "xA per 90",
        "Duels won, %", "inj_days_out",
    ]
    _missing = [
        p for p in required
        if any(f"{p}_s{k}" not in df.columns for k in SLOTS)
    ]  # informational; computation proceeds with NaN for absent slots

    n = len(df)
    out = {}

    # 1. Progressive passes trend slope (min 2 observed slots)
    pp = _slot_matrix(df, "Progressive passes per 90").to_numpy()
    out["progressive_passes_trend_slope"] = _row_slope(pp)

    # 2. Passing accuracy stability (std, ddof=0, min 2 observed)
    acc = _slot_matrix(df, "Accurate passes, %")
    acc_count = acc.notna().sum(axis=1).to_numpy()
    acc_std = acc.std(axis=1, ddof=0).to_numpy()
    out["passing_accuracy_stability"] = np.where(acc_count >= 2, acc_std, np.nan)

    # 3. Recent workload vs career minutes (min 1 observed, includes s1)
    mins = _slot_matrix(df, "minutes")
    m1 = mins[1].to_numpy()
    m_mean = mins.mean(axis=1).to_numpy()
    valid = (~np.isnan(m1)) & (~np.isnan(m_mean)) & (m_mean != 0)
    denom = np.where(valid, m_mean, 1.0)
    out["recent_workload_vs_career_minutes"] = np.where(valid, m1 / denom, np.nan)

    # 4. League tier move vs oldest (min 2 observed, tier_s1 non-null)
    tier = _slot_matrix(df, "tier").to_numpy()
    tier_count = (~np.isnan(tier)).sum(axis=1)
    tier_old, _ = _oldest_observed(tier)
    t1 = tier[:, 0]
    valid = (tier_count >= 2) & (~np.isnan(t1)) & (~np.isnan(tier_old))
    out["league_tier_move_vs_oldest"] = np.where(valid, t1 - tier_old, np.nan)

    # 5. Club tier move vs oldest (min 2 observed, club_tier_s1 non-null)
    ctier = _slot_matrix(df, "club_tier").to_numpy()
    ctier_count = (~np.isnan(ctier)).sum(axis=1)
    ctier_old, _ = _oldest_observed(ctier)
    c1 = ctier[:, 0]
    valid = (ctier_count >= 2) & (~np.isnan(c1)) & (~np.isnan(ctier_old))
    out["club_tier_move_vs_oldest"] = np.where(valid, c1 - ctier_old, np.nan)

    # 6. Market value momentum (log ratio, both values strictly positive)
    mv = _slot_matrix(df, "mv_start_eur").to_numpy()
    mv_count = (~np.isnan(mv)).sum(axis=1)
    mv_old, _ = _oldest_observed(mv)
    mv1 = mv[:, 0]
    valid = (
        (mv_count >= 2)
        & (~np.isnan(mv1)) & (mv1 > 0)
        & (~np.isnan(mv_old)) & (mv_old > 0)
    )
    safe_old = np.where(valid, mv_old, 1.0)
    safe_ratio = np.where(valid, mv1 / safe_old, 1.0)
    out["market_value_momentum_log"] = np.where(valid, np.log(safe_ratio), np.nan)

    # 7. Career xA per 90 mean (min 1 observed)
    xa = _slot_matrix(df, "xA per 90")
    out["career_xa_per_90_mean"] = xa.mean(axis=1).to_numpy()

    # 8. Duels won recent vs career (s1 minus mean including s1)
    duels = _slot_matrix(df, "Duels won, %")
    d1 = duels[1].to_numpy()
    d_mean = duels.mean(axis=1).to_numpy()
    valid = (~np.isnan(d1)) & (~np.isnan(d_mean))
    out["duels_won_recent_vs_career"] = np.where(valid, d1 - d_mean, np.nan)

    # 9. Career injury burden mean (min 1 observed)
    inj = _slot_matrix(df, "inj_days_out")
    out["career_injury_burden_mean"] = inj.mean(axis=1).to_numpy()

    return pd.DataFrame(out, index=df.index)