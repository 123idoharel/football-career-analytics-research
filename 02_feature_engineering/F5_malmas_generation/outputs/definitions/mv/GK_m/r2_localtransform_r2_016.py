def _num(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _safe_ratio(num, den, extra_valid=None):
    valid = num.notna() & den.notna() & (den > 0)
    if extra_valid is not None:
        valid = valid & extra_valid
    den_safe = den.where(valid, 1.0)
    return (num / den_safe).where(valid)


def _xg_per_shot_faced_s1(df):
    xg = _num(df, "xG against per 90_s1")
    shots = _num(df, "Shots against per 90_s1")
    return _safe_ratio(xg, shots)


def _mv_within_season_log_change_s1(df):
    start = _num(df, "mv_season_start_eur_s1")
    end = _num(df, "mv_season_end_eur_s1")
    pos = start.notna() & end.notna() & (start > 0) & (end > 0)
    s_safe = start.where(pos, 1.0)
    e_safe = end.where(pos, 1.0)
    return (np.log(e_safe) - np.log(s_safe)).where(pos)


def _paid_move_share_s1(df):
    paid = _num(df, "tm_prior_paid_transfer_count_s1")
    moves = _num(df, "tm_prior_move_count_s1")
    return _safe_ratio(paid, moves)


def _shots_against_volatility_observed(df):
    cols = [f"Shots against per 90_s{k}" for k in range(1, 6)]
    M = np.column_stack([_num(df, c).values for c in cols])
    valid = ~np.isnan(M)
    n = valid.sum(axis=1)
    n_safe = np.where(n > 0, n, 1)
    Mz = np.where(valid, M, 0.0)
    mean = Mz.sum(axis=1) / n_safe
    sq = np.where(valid, (M - mean[:, None]) ** 2, 0.0)
    var = sq.sum(axis=1) / n_safe
    sd = np.sqrt(var)
    ok = (n >= 2) & (mean != 0)
    mean_safe = np.where(ok, mean, 1.0)
    cv = np.where(ok, sd / mean_safe, np.nan)
    return pd.Series(cv, index=df.index)


def _long_pass_accuracy_change_s1_vs_oldest(df):
    cols = [f"Accurate long passes, %_s{k}" for k in range(1, 6)]
    L = np.column_stack([_num(df, c).values for c in cols])
    valid = ~np.isnan(L)
    n = valid.sum(axis=1)
    s1 = L[:, 0]
    # oldest-first order among slots s5, s4, s3, s2
    oldest = np.full(L.shape[0], np.nan)
    for idx in [4, 3, 2, 1]:
        col = L[:, idx]
        oldest = np.where(np.isnan(oldest) & ~np.isnan(col), col, oldest)
    ok = (n >= 2) & ~np.isnan(s1) & ~np.isnan(oldest)
    res = np.where(ok, s1 - np.where(ok, oldest, 0.0), np.nan)
    return pd.Series(res, index=df.index)


def _save_rate_per_environment_rank_s1(df):
    save = _num(df, "Save rate, %_s1")
    tier = _num(df, "tier_s1")
    club_tier = _num(df, "club_tier_s1")
    denom = (tier - 1) * 4 + club_tier
    return _safe_ratio(save, denom)


def _exits_rate_trend_observed(df):
    cols = [f"Exits per 90_s{k}" for k in range(1, 6)]
    M = np.column_stack([_num(df, c).values for c in cols])
    valid = ~np.isnan(M)
    t = np.array([-1.0, -2.0, -3.0, -4.0, -5.0])
    Mz = np.where(valid, M, 0.0)
    vf = valid.astype(float)
    n = vf.sum(axis=1)
    St = (vf * t).sum(axis=1)
    Sy = Mz.sum(axis=1)
    Sty = (Mz * t).sum(axis=1)
    Stt = (vf * (t ** 2)).sum(axis=1)
    denom = n * Stt - St ** 2
    ok = (n >= 2) & (denom != 0)
    denom_safe = np.where(ok, denom, 1.0)
    slope = (n * Sty - St * Sy) / denom_safe
    return pd.Series(np.where(ok, slope, np.nan), index=df.index)


def _injury_recovery_load_ratio_s1(df):
    inj = _num(df, "inj_max_days_s1")
    minutes = _num(df, "minutes_s1")
    _ = _num(df, "matches_s1")  # required base column, not used in formula
    load = minutes / 90.0
    return _safe_ratio(inj, load)


def derive_keeper_features(df):
    out = pd.DataFrame(index=df.index)
    out["xg_per_shot_faced_s1"] = _xg_per_shot_faced_s1(df)
    out["mv_within_season_log_change_s1"] = _mv_within_season_log_change_s1(df)
    out["paid_move_share_s1"] = _paid_move_share_s1(df)
    out["shots_against_volatility_observed"] = _shots_against_volatility_observed(df)
    out["long_pass_accuracy_change_s1_vs_oldest"] = _long_pass_accuracy_change_s1_vs_oldest(df)
    out["save_rate_per_environment_rank_s1"] = _save_rate_per_environment_rank_s1(df)
    out["exits_rate_trend_observed"] = _exits_rate_trend_observed(df)
    out["injury_recovery_load_ratio_s1"] = _injury_recovery_load_ratio_s1(df)
    return out