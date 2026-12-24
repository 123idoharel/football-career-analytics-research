def _vec(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").to_numpy(dtype=float)
    return np.full(len(df), np.nan)


def _mat(df, template, ks=(1, 2, 3, 4, 5)):
    cols = [_vec(df, template.format(k)) for k in ks]
    if len(cols) == 0:
        return np.empty((len(df), 0))
    return np.column_stack(cols)


def _recent_minus_mean(df, template):
    mat = _mat(df, template)
    s1 = mat[:, 0]
    base = pd.DataFrame(mat).mean(axis=1).to_numpy(dtype=float)
    ok = np.isfinite(s1) & np.isfinite(base)
    out = np.full(len(df), np.nan)
    out[ok] = s1[ok] - base[ok]
    return out


def build_derived_features(df):
    n = len(df)
    feats = {}

    # 1. Log ratio of season-end valuation to career peak fee
    mv1 = _vec(df, "mv_season_end_eur_s1")
    fee = _vec(df, "tm_prior_max_fee_eur_s1")
    out = np.full(n, np.nan)
    ok = (mv1 > 0) & (fee > 0)
    out[ok] = np.log(mv1[ok] / fee[ok])
    feats["mv_log_ratio_to_career_peak_fee_s1"] = out

    # 2. Drawdown from observed peak valuation (log)
    mv_mat = _mat(df, "mv_season_end_eur_s{}")
    pos = np.where(mv_mat > 0, mv_mat, np.nan)
    peak = pd.DataFrame(pos).max(axis=1).to_numpy(dtype=float)
    s1 = mv_mat[:, 0]
    out = np.full(n, np.nan)
    ok = (s1 > 0) & (peak > 0)
    out[ok] = np.log(s1[ok] / peak[ok])
    feats["mv_drawdown_from_observed_peak_log"] = out

    # 3. Coefficient of variation of successful defensive actions
    S = _mat(df, "Successful defensive actions per 90_s{}")
    S_df = pd.DataFrame(S)
    cnt = S_df.count(axis=1).to_numpy()
    mean_s = S_df.mean(axis=1).to_numpy(dtype=float)
    std_s = S_df.std(axis=1, ddof=0).to_numpy(dtype=float)
    out = np.full(n, np.nan)
    ok = (cnt >= 2) & np.isfinite(mean_s) & (mean_s != 0)
    out[ok] = std_s[ok] / mean_s[ok]
    feats["defensive_volume_cv_observed"] = out

    # 4. Relative slope of defensive duels over time (x = -k)
    D = _mat(df, "Defensive duels per 90_s{}")
    M = ~np.isnan(D)
    cnt_d = M.sum(axis=1)
    cnt_safe = np.where(cnt_d > 0, cnt_d, 1)
    X = np.broadcast_to(-np.arange(1, 6, dtype=float), D.shape)
    Y0 = np.where(M, D, 0.0)
    Xm = np.where(M, X, 0.0)
    xbar = Xm.sum(axis=1) / cnt_safe
    ybar = Y0.sum(axis=1) / cnt_safe
    dx = np.where(M, X - xbar[:, None], 0.0)
    dy = np.where(M, Y0 - ybar[:, None], 0.0)
    sxx = (dx * dx).sum(axis=1)
    sxy = (dx * dy).sum(axis=1)
    sxx_safe = np.where(sxx > 0, sxx, 1.0)
    slope = sxy / sxx_safe
    out = np.full(n, np.nan)
    ok = (cnt_d >= 2) & (ybar > 0)
    out[ok] = slope[ok] / ybar[ok]
    feats["defensive_activity_trend_slope"] = out

    # 5. Aerial win rate: recent minus observed mean
    feats["aerial_win_recent_minus_mean"] = _recent_minus_mean(
        df, "Aerial duels won, %_s{}"
    )

    # 6. Fouls per defensive duel (season 1)
    fouls = _vec(df, "Fouls per 90_s1")
    duels = _vec(df, "Defensive duels per 90_s1")
    out = np.full(n, np.nan)
    ok = np.isfinite(fouls) & np.isfinite(duels) & (duels != 0)
    out[ok] = fouls[ok] / duels[ok]
    feats["fouls_per_defensive_duel_s1"] = out

    # 7. Pass accuracy: recent minus observed mean
    feats["pass_accuracy_recent_minus_mean"] = _recent_minus_mean(
        df, "Accurate passes, %_s{}"
    )

    # 8. Pass length style shift: recent minus observed mean
    feats["pass_length_style_shift_recent"] = _recent_minus_mean(
        df, "Average pass length, m_s{}"
    )

    # 9. Club moves per year of age (season 1)
    moves = _vec(df, "tm_prior_move_count_s1")
    age = _vec(df, "age_s1")
    out = np.full(n, np.nan)
    ok = np.isfinite(moves) & np.isfinite(age) & (age > 0)
    out[ok] = moves[ok] / age[ok]
    feats["career_moves_per_year_s1"] = out

    # 10. Competitive standing index (season 1)
    club_tier = _vec(df, "club_tier_s1")
    tier = _vec(df, "tier_s1")
    out = np.full(n, np.nan)
    ok = np.isfinite(club_tier) & np.isfinite(tier)
    out[ok] = ((club_tier[ok] - 1) / 3.0 + (tier[ok] - 1) / 7.0) / 2.0
    feats["competitive_standing_index_s1"] = out

    return pd.DataFrame(feats, index=df.index)