def _stem(base):
    return base[:-3] if base.endswith("_s1") else base


def _slot_matrix(df, stem, n_slots=5):
    cols = []
    for k in range(1, n_slots + 1):
        c = f"{stem}_s{k}"
        if c in df.columns:
            cols.append(pd.to_numeric(df[c], errors="coerce").to_numpy(dtype=float))
        else:
            cols.append(np.full(len(df), np.nan))
    return np.column_stack(cols)


def _obs(M):
    mask = ~np.isnan(M)
    vals = np.where(mask, M, 0.0)
    cnt = mask.sum(axis=1)
    return mask, vals, cnt


def _mean(M):
    _, vals, cnt = _obs(M)
    s = vals.sum(axis=1)
    return np.where(cnt > 0, s / np.maximum(cnt, 1), np.nan)


def _std0(M):
    mask, _, cnt = _obs(M)
    mu = _mean(M)
    dev = np.where(mask, M - mu[:, None], 0.0)
    var = (dev ** 2).sum(axis=1) / np.maximum(cnt, 1)
    return np.where(cnt >= 2, np.sqrt(var), np.nan)


def _slope(M):
    mask, vals, cnt = _obs(M)
    x = -np.arange(1, M.shape[1] + 1, dtype=float)  # slot k -> x = -k
    sx = (mask * x).sum(axis=1)
    sy = vals.sum(axis=1)
    sxx = (mask * x * x).sum(axis=1)
    sxy = (mask * x * vals).sum(axis=1)
    n = cnt.astype(float)
    num = n * sxy - sx * sy
    den = n * sxx - sx ** 2
    ok = (cnt >= 2) & (den != 0)
    return np.where(ok, num / np.where(den != 0, den, 1.0), np.nan)


def _tier_step(M):
    # M[:, j] corresponds to slot j+1; tier_s1 is column 0
    mask, _, cnt = _obs(M)
    last = M.shape[1] - 1 - np.argmax(mask[:, ::-1], axis=1)
    tier_old = M[np.arange(len(M)), last]
    tier_s1 = M[:, 0]
    ok = (cnt >= 2) & mask[:, 0]
    return np.where(ok, tier_s1 - tier_old, np.nan)


def _log_mv_growth(M):
    mask = ~np.isnan(M)
    sub = mask[:, 1:]
    has_old = sub.any(axis=1)
    last_sub = sub.shape[1] - 1 - np.argmax(sub[:, ::-1], axis=1)
    col = last_sub + 1                      # column index in M; slot = col + 1
    gap = col.astype(float)                 # k_old - 1 = col
    rows = np.arange(len(M))
    v_old = M[rows, col]
    v_new = M[:, 0]
    ok = has_old & mask[:, 0] & (v_new > 0) & (v_old > 0)
    with np.errstate(divide="ignore", invalid="ignore"):
        res = np.log(np.where(ok, v_new, 1.0) / np.where(ok, v_old, 1.0)) / np.where(gap > 0, gap, 1.0)
    return np.where(ok & (gap > 0), res, np.nan)


def _pooled_ratio(Mmin, Mmatch):
    m = ~np.isnan(Mmin) & ~np.isnan(Mmatch)
    num = np.where(m, Mmin, 0.0).sum(axis=1)
    den = np.where(m, Mmatch, 0.0).sum(axis=1)
    ok = (den > 0) & m.any(axis=1)
    return np.where(ok, num / np.where(den > 0, den, 1.0), np.nan)


def derive_features(df):
    n = len(df)
    nan_col = np.full(n, np.nan)
    out = {}

    def present(base):
        return base in df.columns

    # 1. Progressive passes per 90 trend slope
    b = "Progressive passes per 90_s1"
    out["progressive_passes_per90_trend_slope"] = (
        _slope(_slot_matrix(df, _stem(b))) if present(b) else nan_col)

    # 2. xA per 90 observed mean
    b = "xA per 90_s1"
    out["xA_per90_observed_mean"] = (
        _mean(_slot_matrix(df, _stem(b))) if present(b) else nan_col)

    # 3. Tier step from oldest observed slot
    b = "tier_s1"
    out["tier_step_from_oldest_observed"] = (
        _tier_step(_slot_matrix(df, _stem(b))) if present(b) else nan_col)

    # 4. Log market value growth per season
    b = "mv_start_eur_s1"
    out["log_mv_start_growth_per_season"] = (
        _log_mv_growth(_slot_matrix(df, _stem(b))) if present(b) else nan_col)

    # 5. Paid transfer share of prior moves
    b = "tm_prior_paid_transfer_count_s1"
    mc = "tm_prior_move_count_s1"
    if present(b) and present(mc):
        paid = pd.to_numeric(df[b], errors="coerce").to_numpy(dtype=float)
        moves = pd.to_numeric(df[mc], errors="coerce").to_numpy(dtype=float)
        ok = ~np.isnan(paid) & ~np.isnan(moves) & (moves > 0)
        out["paid_transfer_share_of_prior_moves"] = np.where(
            ok, paid / np.where(moves > 0, moves, 1.0), np.nan)
    else:
        out["paid_transfer_share_of_prior_moves"] = nan_col

    # 6. Defensive duel win consistency (std)
    b = "Defensive duels won, %_s1"
    out["defensive_duel_win_consistency"] = (
        _std0(_slot_matrix(df, _stem(b))) if present(b) else nan_col)

    # 7. Pooled minutes per match
    b = "minutes_s1"
    if present(b):
        Mmin = _slot_matrix(df, _stem(b))
        Mmatch = _slot_matrix(df, "matches")
        out["minutes_per_match_observed_pooled"] = _pooled_ratio(Mmin, Mmatch)
    else:
        out["minutes_per_match_observed_pooled"] = nan_col

    # 8. Injury days out observed mean
    b = "inj_days_out_s1"
    out["injury_days_out_observed_mean"] = (
        _mean(_slot_matrix(df, _stem(b))) if present(b) else nan_col)

    # 9. Pass accuracy consistency (std)
    b = "Accurate passes, %_s1"
    out["pass_accuracy_consistency"] = (
        _std0(_slot_matrix(df, _stem(b))) if present(b) else nan_col)

    return pd.DataFrame(out, index=df.index)