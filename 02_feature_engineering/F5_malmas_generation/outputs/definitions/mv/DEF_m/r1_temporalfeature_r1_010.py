def _numeric_column(df, col):
    if col in df.columns:
        s = pd.to_numeric(df[col], errors="coerce").astype(float)
    else:
        s = pd.Series(np.nan, index=df.index, dtype=float)
    return s.replace([np.inf, -np.inf], np.nan)


def _slot_matrix(df, template, slots=range(1, 6)):
    return pd.DataFrame(
        {k: _numeric_column(df, template.format(k=k)) for k in slots},
        index=df.index,
    )


def _slope_over_slots(M):
    slots = np.array(list(M.columns), dtype=float)
    Y = M.values.astype(float)
    mask = ~np.isnan(Y)
    X = np.broadcast_to(-slots, Y.shape)
    n = mask.sum(axis=1).astype(float)
    Yz = np.where(mask, Y, 0.0)
    Xz = np.where(mask, X, 0.0)
    Sx = Xz.sum(axis=1)
    Sy = Yz.sum(axis=1)
    Sxy = (Xz * Yz).sum(axis=1)
    Sxx = (Xz * Xz).sum(axis=1)
    denom = n * Sxx - Sx ** 2
    denom_safe = np.where(denom != 0, denom, 1.0)
    slope = (n * Sxy - Sx * Sy) / denom_safe
    valid = (n >= 2) & (denom != 0) & np.isfinite(slope)
    return pd.Series(np.where(valid, slope, np.nan), index=M.index, dtype=float)


def _tier_weighted_mean(V, T):
    both = V.notna() & T.notna()
    Vv = V.where(both, 0.0).values.astype(float)
    Tv = T.where(both, 0.0).values.astype(float)
    bm = both.values
    w = np.where(bm, (9.0 - Tv) / 8.0, 0.0)
    num = (w * Vv).sum(axis=1)
    den = w.sum(axis=1)
    den_safe = np.where(den != 0, den, 1.0)
    out = np.where(den != 0, num / den_safe, np.nan)
    return pd.Series(out, index=V.index, dtype=float)


def _product_pair_mean(A, B):
    both = A.notna() & B.notna()
    prod = (A * B / 100.0).where(both)
    cnt = both.sum(axis=1)
    total = prod.sum(axis=1)
    return pd.Series(
        np.where(cnt > 0, total / cnt.where(cnt > 0, 1), np.nan),
        index=A.index,
        dtype=float,
    )


def _observed_mean(M):
    cnt = M.notna().sum(axis=1)
    total = M.sum(axis=1)
    return pd.Series(
        np.where(cnt > 0, total / cnt.where(cnt > 0, 1), np.nan),
        index=M.index,
        dtype=float,
    )


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. Aerial duel win trend slope
    aerial = _slot_matrix(df, "Aerial duels won, %_s{k}")
    out["aerial_duel_win_trend_slope"] = _slope_over_slots(aerial)

    # 2. Tier-weighted defensive actions mean
    def_actions = _slot_matrix(df, "Successful defensive actions per 90_s{k}")
    tiers = _slot_matrix(df, "tier_s{k}")
    out["tier_weighted_def_actions_mean"] = _tier_weighted_mean(def_actions, tiers)

    # 3. Club tier step (recent)
    ct1 = _numeric_column(df, "club_tier_s1")
    ct2 = _numeric_column(df, "club_tier_s2")
    out["club_tier_step_recent"] = ct2 - ct1

    # 4. Successful long passes per 90 mean
    long_p = _slot_matrix(df, "Long passes per 90_s{k}")
    long_acc = _slot_matrix(df, "Accurate long passes, %_s{k}")
    out["successful_long_passes_per90_mean"] = _product_pair_mean(long_p, long_acc)

    # 5. Years past prime (age 27 reference)
    age1 = _numeric_column(df, "age_s1")
    out["years_past_prime_s1"] = np.maximum(age1 - 27.0, 0.0).where(age1.notna())

    # 6. Shots blocked mean over observed seasons
    blocked = _slot_matrix(df, "Shots blocked per 90_s{k}")
    out["shots_blocked_mean_observed"] = _observed_mean(blocked)

    # 7. Progressive runs mean over observed seasons
    prog = _slot_matrix(df, "Progressive runs per 90_s{k}")
    out["progressive_runs_mean_observed"] = _observed_mean(prog)

    # 8. Defensive workload trend slope
    def_duels = _slot_matrix(df, "Defensive duels per 90_s{k}")
    out["defensive_workload_trend_slope"] = _slope_over_slots(def_duels)

    # 9. Successful passes per 90 mean
    passes = _slot_matrix(df, "Passes per 90_s{k}")
    acc_passes = _slot_matrix(df, "Accurate passes, %_s{k}")
    out["successful_passes_per90_mean"] = _product_pair_mean(passes, acc_passes)

    return out[
        [
            "aerial_duel_win_trend_slope",
            "tier_weighted_def_actions_mean",
            "club_tier_step_recent",
            "successful_long_passes_per90_mean",
            "years_past_prime_s1",
            "shots_blocked_mean_observed",
            "progressive_runs_mean_observed",
            "defensive_workload_trend_slope",
            "successful_passes_per90_mean",
        ]
    ]