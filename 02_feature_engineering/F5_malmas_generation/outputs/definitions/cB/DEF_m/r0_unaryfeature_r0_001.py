_T_SLOTS = np.array([-1.0, -2.0, -3.0, -4.0, -5.0])


def _stem(base):
    return base[:-3] if base.endswith("_s1") else base


def _slot_matrix(df, base):
    stem = _stem(base)
    cols = {}
    for k in range(1, 6):
        name = f"{stem}_s{k}"
        if name in df.columns:
            cols[k] = pd.to_numeric(df[name], errors="coerce").astype(float)
        else:
            cols[k] = pd.Series(np.nan, index=df.index, dtype=float)
    return pd.DataFrame(cols, index=df.index)


def _slope(Y):
    vals = Y.to_numpy(dtype=float)
    M = ~np.isnan(vals)
    Mf = M.astype(float)
    n = Mf.sum(axis=1)
    safe_n = np.where(n > 0, n, 1.0)
    t = _T_SLOTS[None, :]
    tbar = (Mf * t).sum(axis=1) / safe_n
    ybar = np.where(M, vals, 0.0).sum(axis=1) / safe_n
    dt = np.where(M, t - tbar[:, None], 0.0)
    dy = np.where(M, vals - ybar[:, None], 0.0)
    cov = (dt * dy).sum(axis=1) / safe_n
    var = (dt * dt).sum(axis=1) / safe_n
    ok = (n >= 2) & (var > 0)
    slope = np.where(ok, cov / np.where(var > 0, var, 1.0), np.nan)
    return pd.Series(slope, index=Y.index)


def _career_mean(Y):
    return Y.mean(axis=1, skipna=True)


def _recent_vs_prior(Y):
    prior_mean = Y[[2, 3, 4, 5]].mean(axis=1, skipna=True)
    return Y[1] - prior_mean


def _volatility(Y):
    count = Y.notna().sum(axis=1)
    std = Y.std(axis=1, ddof=0, skipna=True)
    return std.where(count >= 2)


def _tier_move(df):
    s1 = pd.to_numeric(df["tier_s1"], errors="coerce").astype(float) if "tier_s1" in df.columns \
        else pd.Series(np.nan, index=df.index, dtype=float)
    s2 = pd.to_numeric(df["tier_s2"], errors="coerce").astype(float) if "tier_s2" in df.columns \
        else pd.Series(np.nan, index=df.index, dtype=float)
    return s1 - s2


def derive_features(df):
    out = {}

    Y = _slot_matrix(df, "Defensive duels won, %")
    out["def_duel_win_career_mean"] = _career_mean(Y)
    out["def_duel_win_recent_vs_prior"] = _recent_vs_prior(Y)
    out["def_duel_win_volatility"] = _volatility(Y)

    Y = _slot_matrix(df, "Aerial duels won, %")
    out["aerial_win_career_mean"] = _career_mean(Y)

    Y = _slot_matrix(df, "PAdj Interceptions")
    out["padj_interceptions_career_mean"] = _career_mean(Y)
    out["padj_interceptions_trend_slope"] = _slope(Y)

    Y = _slot_matrix(df, "Progressive passes per 90")
    out["prog_passes_trend_slope"] = _slope(Y)

    Y = _slot_matrix(df, "Accurate progressive passes, %")
    out["prog_pass_accuracy_recent_vs_prior"] = _recent_vs_prior(Y)

    Y = _slot_matrix(df, "minutes_s1")
    out["minutes_career_mean"] = _career_mean(Y)

    Y = _slot_matrix(df, "inj_days_out_s1")
    out["inj_days_out_career_mean"] = _career_mean(Y)

    out["tier_move_change_s1_vs_s2"] = _tier_move(df)

    return pd.DataFrame(out, index=df.index)