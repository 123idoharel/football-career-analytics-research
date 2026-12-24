_N_SLOTS = 5


def _find_col(df, candidates):
    for c in candidates:
        if c in df.columns:
            return c
    return None


def _to_num(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _slot_matrix(df, base):
    """Return an (n, 5) float array for slots s1..s5, NaN where a slot is absent.
    Returns None if no slot column for the base exists."""
    cols = []
    found = False
    for k in range(1, _N_SLOTS + 1):
        name = _find_col(
            df,
            [f"{base}_s{k}", f"{base} s{k}", f"{base}_S{k}", f"{base} S{k}"],
        )
        if name is None:
            cols.append(np.full(len(df), np.nan))
        else:
            found = True
            cols.append(_to_num(df, name).to_numpy())
    if not found:
        return None
    return np.column_stack(cols)


def _single_col(df, candidates):
    name = _find_col(df, candidates)
    if name is None:
        return None
    return _to_num(df, name).to_numpy()


def _nan_vec(n):
    return np.full(n, np.nan)


def _slot_mean(M):
    return pd.DataFrame(M).mean(axis=1, skipna=True).to_numpy()


def _slope_neg(M):
    """Least-squares slope of value vs. slot index (s1=1 ... s5=5), negated
    so that positive means improving over time. NaN when fewer than 2 slots."""
    n_rows = M.shape[0]
    x = np.arange(1, _N_SLOTS + 1, dtype=float)
    mask = ~np.isnan(M)
    n = mask.sum(axis=1).astype(float)
    Mz = np.where(mask, M, 0.0)
    Xm = np.where(mask, x[None, :], 0.0)
    Sx = Xm.sum(axis=1)
    Sy = Mz.sum(axis=1)
    Sxy = (Xm * Mz).sum(axis=1)
    Sxx = (Xm * Xm).sum(axis=1)
    den = n * Sxx - Sx ** 2
    num = n * Sxy - Sx * Sy
    valid = (n >= 2) & (den > 0)
    slope = _nan_vec(n_rows)
    slope[valid] = num[valid] / den[valid]
    return -slope


def derive_goalkeeper_features(df):
    n = len(df)
    out = {}

    # Save rate, %
    M = _slot_matrix(df, "Save rate, %")
    if M is not None:
        out["save_rate_observed_mean"] = _slot_mean(M)
        out["save_rate_trend_slope"] = _slope_neg(M)
    else:
        out["save_rate_observed_mean"] = _nan_vec(n)
        out["save_rate_trend_slope"] = _nan_vec(n)

    # Prevented goals per 90
    M = _slot_matrix(df, "Prevented goals per 90")
    out["prevented_goals_observed_mean"] = (
        _slot_mean(M) if M is not None else _nan_vec(n)
    )

    # Conceded goals per 90 -> coefficient of variation
    M = _slot_matrix(df, "Conceded goals per 90")
    if M is not None:
        std = pd.Series(pd.DataFrame(M).std(axis=1, ddof=1).to_numpy())
        mean = pd.Series(_slot_mean(M))
        mean_nz = mean.where(mean != 0)
        cv = std / mean_nz
        out["conceded_goals_volatility"] = cv.to_numpy(dtype=float)
    else:
        out["conceded_goals_volatility"] = _nan_vec(n)

    # Shots against per 90 -> s1 relative to mean of s2..s5
    M = _slot_matrix(df, "Shots against per 90")
    if M is not None:
        s1 = M[:, 0]
        prior_mean = _slot_mean(M[:, 1:])
        ratio = _nan_vec(n)
        valid = (~np.isnan(s1)) & (~np.isnan(prior_mean)) & (prior_mean != 0)
        ratio[valid] = s1[valid] / prior_mean[valid]
        out["shots_against_workload_ratio"] = ratio
    else:
        out["shots_against_workload_ratio"] = _nan_vec(n)

    # Exits per 90
    M = _slot_matrix(df, "Exits per 90")
    out["exits_observed_mean"] = _slot_mean(M) if M is not None else _nan_vec(n)

    # age_s1 -> squared distance from peak age 28
    age = _single_col(df, ["age_s1", "age_S1", "age"])
    out["age_s1_peak_distance_sq"] = (
        (age - 28.0) ** 2 if age is not None else _nan_vec(n)
    )

    # height -> bands (NaN stays NaN)
    h = _single_col(df, ["height", "Height"])
    if h is not None:
        out["height_band"] = np.select(
            [h < 185, h < 190, h < 195, h >= 195],
            [0.0, 1.0, 2.0, 3.0],
            default=np.nan,
        ).astype(float)
    else:
        out["height_band"] = _nan_vec(n)

    # minutes_s1 -> log(1 + minutes)
    mins = _single_col(df, ["minutes_s1", "minutes_S1", "minutes"])
    if mins is not None:
        safe = np.where(mins > -1, mins, np.nan)
        out["minutes_s1_log"] = np.log1p(safe)
    else:
        out["minutes_s1_log"] = _nan_vec(n)

    # tier -> s1 minus mean over observed slots
    M = _slot_matrix(df, "tier")
    if M is not None:
        out["tier_s1_vs_observed_mean"] = M[:, 0] - _slot_mean(M)
    else:
        out["tier_s1_vs_observed_mean"] = _nan_vec(n)

    return pd.DataFrame(out, index=df.index)