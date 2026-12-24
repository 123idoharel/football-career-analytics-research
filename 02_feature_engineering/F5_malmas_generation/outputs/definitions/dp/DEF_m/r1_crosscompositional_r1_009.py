def _safe_div(num, den):
    num = np.asarray(num, dtype=float)
    den = np.asarray(den, dtype=float)
    out = np.full(np.broadcast(num, den).shape, np.nan, dtype=float)
    valid = (~np.isnan(den)) & (den != 0)
    np.divide(num, den, out=out, where=valid)
    return out


def _col(df, name):
    n = len(df)
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").to_numpy(dtype=float)
    return np.full(n, np.nan, dtype=float)


def _matrix(df, names):
    n = len(df)
    if len(names) == 0:
        return np.full((n, 0), np.nan, dtype=float)
    return np.column_stack([_col(df, c) for c in names])


def derive_features(df):
    n = len(df)
    out = {}

    # 1. interception_to_duel_ratio_s1
    interceptions = _col(df, "PAdj Interceptions_s1")
    def_duels = _col(df, "Defensive duels per 90_s1")
    out["interception_to_duel_ratio_s1"] = _safe_div(interceptions, def_duels)

    # 2. injury_days_per_1000_minutes_observed
    inj_names = [f"inj_days_out_s{k}" for k in range(1, 6)]
    min_names = [f"minutes_s{k}" for k in range(1, 6)]
    INJ = _matrix(df, inj_names)
    MIN = _matrix(df, min_names)
    both = (~np.isnan(INJ)) & (~np.isnan(MIN))
    inj_sum = np.where(both, INJ, 0.0).sum(axis=1)
    min_sum = np.where(both, MIN, 0.0).sum(axis=1)
    n_slots = both.sum(axis=1)
    inj_sum = np.where(n_slots > 0, inj_sum, np.nan)
    min_sum = np.where(n_slots > 0, min_sum, np.nan)
    out["injury_days_per_1000_minutes_observed"] = _safe_div(1000.0 * inj_sum, min_sum)

    # 3. def_duel_win_step_change_recent_vs_prior
    duel_names = [f"Defensive duels won, %_s{k}" for k in range(1, 6)]
    DUEL = _matrix(df, duel_names)
    s1 = DUEL[:, 0]
    prior = DUEL[:, 1:]
    prior_obs = ~np.isnan(prior)
    prior_count = prior_obs.sum(axis=1)
    prior_sum = np.where(prior_obs, prior, 0.0).sum(axis=1)
    prior_mean = _safe_div(prior_sum, prior_count)
    step = s1 - prior_mean
    out["def_duel_win_step_change_recent_vs_prior"] = step

    # 4. height_aerial_win_interaction_s1
    height = _col(df, "height")
    aerial_win = _col(df, "Aerial duels won, %_s1")
    out["height_aerial_win_interaction_s1"] = height * aerial_win / 100.0

    # 5. minutes_trend_slope_normalised
    M_vals = MIN
    obs = ~np.isnan(M_vals)
    cnt = obs.sum(axis=1)
    t = -np.arange(1, 6, dtype=float)
    y0 = np.where(obs, M_vals, 0.0)
    mean_y = _safe_div(y0.sum(axis=1), cnt)
    mean_t = _safe_div((obs * t[None, :]).sum(axis=1), cnt)
    dev_t = np.where(obs, t[None, :] - mean_t[:, None], 0.0)
    dev_y = np.where(obs, M_vals - mean_y[:, None], 0.0)
    cov = (dev_t * dev_y).sum(axis=1)
    var = (dev_t ** 2).sum(axis=1)
    slope = _safe_div(cov, var)
    slope = np.where(cnt >= 2, slope, np.nan)
    out["minutes_trend_slope_normalised"] = _safe_div(slope, mean_y)

    # 6. completed_final_third_passes_per_90_s1
    ft_passes = _col(df, "Passes to final third per 90_s1")
    ft_acc = _col(df, "Accurate passes to final third, %_s1")
    out["completed_final_third_passes_per_90_s1"] = ft_passes * ft_acc / 100.0

    # 7. long_pass_share_s1
    long_passes = _col(df, "Long passes per 90_s1")
    passes = _col(df, "Passes per 90_s1")
    out["long_pass_share_s1"] = _safe_div(long_passes, passes)

    # 8. aerial_share_of_defensive_workload_s1
    aerial_duels = _col(df, "Aerial duels per 90_s1")
    out["aerial_share_of_defensive_workload_s1"] = _safe_div(
        aerial_duels, aerial_duels + def_duels
    )

    result = pd.DataFrame(
        {k: np.asarray(v, dtype=float).reshape(n) for k, v in out.items()},
        index=df.index,
    )
    return result