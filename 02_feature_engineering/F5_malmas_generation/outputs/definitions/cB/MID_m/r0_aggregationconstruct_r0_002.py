KS = [1, 2, 3, 4, 5]


def _mat(df, template):
    cols = [template.format(k) for k in KS]
    return df[cols].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)


def _has_cols(df, templates):
    return all(t.format(k) in df.columns for t in templates for k in KS)


def _slope_rows(M, valid_mask):
    n = M.shape[0]
    out = np.full(n, np.nan)
    x_all = -np.array(KS, dtype=float)
    for i in range(n):
        mask = ~np.isnan(M[i])
        if mask.sum() < 2:
            continue
        out[i] = np.polyfit(x_all[mask], M[i][mask], 1)[0]
    return out


def derive_features(df):
    n = len(df)
    result = {}

    # 1. mv_start_log_growth_observed
    t = ["mv_start_eur_s{k}"]
    name = "mv_start_log_growth_observed"
    arr = np.full(n, np.nan)
    if _has_cols(df, t):
        M = _mat(df, t[0])
        for i in range(n):
            obs = np.where(~np.isnan(M[i]))[0]
            if len(obs) < 2:
                continue
            v_end = M[i, obs[0]]   # most recent observed (lowest k)
            v_start = M[i, obs[-1]]  # oldest observed (highest k)
            if v_end > 0 and v_start > 0:
                arr[i] = np.log(v_end) - np.log(v_start)
    result[name] = arr

    # 2. progressive_passes_trend_slope
    t = ["Progressive passes per 90_s{k}"]
    name = "progressive_passes_trend_slope"
    arr = np.full(n, np.nan)
    if _has_cols(df, t):
        M = _mat(df, t[0])
        arr = _slope_rows(M, None)
    result[name] = arr

    # 3. goals_over_xg_observed
    t = ["Goals per 90_s{k}", "xG per 90_s{k}"]
    name = "goals_over_xg_observed"
    arr = np.full(n, np.nan)
    if _has_cols(df, t):
        G = _mat(df, t[0])
        X = _mat(df, t[1])
        for i in range(n):
            mask = ~np.isnan(G[i]) & ~np.isnan(X[i])
            if not mask.any():
                continue
            sx = X[i][mask].sum()
            if sx == 0:
                continue
            arr[i] = G[i][mask].sum() / sx
    result[name] = arr

    # 4. xa_per90_peak_observed
    t = ["xA per 90_s{k}"]
    name = "xa_per90_peak_observed"
    arr = np.full(n, np.nan)
    if _has_cols(df, t):
        M = _mat(df, t[0])
        for i in range(n):
            vals = M[i][~np.isnan(M[i])]
            if vals.size:
                arr[i] = vals.max()
    result[name] = arr

    # 5. pass_accuracy_cv_observed
    t = ["Accurate passes, %_s{k}"]
    name = "pass_accuracy_cv_observed"
    arr = np.full(n, np.nan)
    if _has_cols(df, t):
        M = _mat(df, t[0])
        for i in range(n):
            vals = M[i][~np.isnan(M[i])]
            if vals.size < 2:
                continue
            m = vals.mean()
            if m == 0:
                continue
            arr[i] = vals.std(ddof=1) / m
    result[name] = arr

    # 6. league_tier_step_up_observed
    t = ["tier_s{k}"]
    name = "league_tier_step_up_observed"
    arr = np.full(n, np.nan)
    if _has_cols(df, t):
        M = _mat(df, t[0])
        for i in range(n):
            obs = np.where(~np.isnan(M[i]))[0]
            if len(obs) < 2:
                continue
            arr[i] = M[i, obs[-1]] - M[i, obs[0]]
    result[name] = arr

    # 7. club_tier_improvement_observed
    t = ["club_tier_s{k}"]
    name = "club_tier_improvement_observed"
    arr = np.full(n, np.nan)
    if _has_cols(df, t):
        M = _mat(df, t[0])
        for i in range(n):
            obs = np.where(~np.isnan(M[i]))[0]
            if len(obs) < 2:
                continue
            arr[i] = M[i, obs[-1]] - M[i, obs[0]]
    result[name] = arr

    # 8. minutes_per_match_observed
    t = ["minutes_s{k}", "matches_s{k}"]
    name = "minutes_per_match_observed"
    arr = np.full(n, np.nan)
    if _has_cols(df, t):
        Mi = _mat(df, t[0])
        Ma = _mat(df, t[1])
        for i in range(n):
            mask = ~np.isnan(Mi[i]) & ~np.isnan(Ma[i])
            if not mask.any():
                continue
            sm = Ma[i][mask].sum()
            if sm == 0:
                continue
            arr[i] = Mi[i][mask].sum() / sm
    result[name] = arr

    # 9. injury_days_mean_observed
    t = ["inj_days_out_s{k}"]
    name = "injury_days_mean_observed"
    arr = np.full(n, np.nan)
    if _has_cols(df, t):
        M = _mat(df, t[0])
        for i in range(n):
            vals = M[i][~np.isnan(M[i])]
            if vals.size:
                arr[i] = vals.mean()
    result[name] = arr

    # 10. defensive_duel_win_trend_slope
    t = ["Defensive duels won, %_s{k}"]
    name = "defensive_duel_win_trend_slope"
    arr = np.full(n, np.nan)
    if _has_cols(df, t):
        M = _mat(df, t[0])
        arr = _slope_rows(M, None)
    result[name] = arr

    return pd.DataFrame(result, index=df.index)