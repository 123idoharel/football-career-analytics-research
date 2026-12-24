def _safe_col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _safe_block(df, names):
    return pd.DataFrame({n: _safe_col(df, n) for n in names}, index=df.index)


def _all_present(df, names):
    return all(n in df.columns for n in names)


def _oldest_observed(arr):
    # arr columns ordered s1..s5; oldest observed = last non-null from the right
    n = arr.shape[0]
    oldest = np.full(n, np.nan)
    for j in range(arr.shape[1] - 1, -1, -1):
        col = arr[:, j]
        mask = np.isnan(oldest) & ~np.isnan(col)
        oldest[mask] = col[mask]
    return oldest


def _slope_rows(arr, t):
    out = np.full(arr.shape[0], np.nan)
    for i in range(arr.shape[0]):
        row = arr[i]
        m = ~np.isnan(row)
        if m.sum() >= 2:
            out[i] = np.polyfit(t[m], row[m], 1)[0]
    return out


def derive_features(df):
    idx = df.index
    out = pd.DataFrame(index=idx)

    # 1. finishing_residual_mean_obs
    goal_cols = [f"Non-penalty goals per 90_s{k}" for k in range(1, 6)]
    xg_cols = [f"xG per 90_s{k}" for k in range(1, 6)]
    if _all_present(df, goal_cols + xg_cols):
        goals = _safe_block(df, goal_cols).to_numpy()
        xg = _safe_block(df, xg_cols).to_numpy()
        resid = goals - xg  # NaN where either missing
        resid_df = pd.DataFrame(resid, index=idx)
        out["finishing_residual_mean_obs"] = resid_df.mean(axis=1, skipna=True)
        # 2. xg_per90_trend_slope
        t = -np.arange(1, 6, dtype=float)
        out["xg_per90_trend_slope"] = _slope_rows(xg, t)
    else:
        out["finishing_residual_mean_obs"] = np.nan
        out["xg_per90_trend_slope"] = np.nan

    # 3. tier_step_from_oldest_obs
    tier_cols = [f"tier_s{k}" for k in range(1, 6)]
    if _all_present(df, tier_cols):
        tiers = _safe_block(df, tier_cols).to_numpy()
        oldest_tier = _oldest_observed(tiers)
        count = np.sum(~np.isnan(tiers), axis=1)
        valid = (count >= 2) & ~np.isnan(tiers[:, 0])
        out["tier_step_from_oldest_obs"] = np.where(valid, tiers[:, 0] - oldest_tier, np.nan)
    else:
        out["tier_step_from_oldest_obs"] = np.nan

    # 4. club_tier_step_from_oldest_obs
    club_cols = [f"club_tier_s{k}" for k in range(1, 6)]
    if _all_present(df, club_cols):
        ctiers = _safe_block(df, club_cols).to_numpy()
        oldest_club = _oldest_observed(ctiers)
        count = np.sum(~np.isnan(ctiers), axis=1)
        valid = (count >= 2) & ~np.isnan(ctiers[:, 0])
        out["club_tier_step_from_oldest_obs"] = np.where(valid, ctiers[:, 0] - oldest_club, np.nan)
    else:
        out["club_tier_step_from_oldest_obs"] = np.nan

    # 5. mv_log_growth_per_season_obs
    mv_cols = [f"mv_season_end_eur_s{k}" for k in range(1, 6)]
    if _all_present(df, mv_cols):
        mv = _safe_block(df, mv_cols).to_numpy()
        oldest_mv = _oldest_observed(mv)
        count = np.sum(~np.isnan(mv), axis=1)
        mv1 = mv[:, 0]
        valid = (
            (count >= 2)
            & ~np.isnan(mv1)
            & (mv1 > 0)
            & ~np.isnan(oldest_mv)
            & (oldest_mv > 0)
        )
        mv1_safe = np.where(valid, mv1, 1.0)
        old_safe = np.where(valid, oldest_mv, 1.0)
        intervals = np.where(valid, count - 1, 1).astype(float)
        growth = np.log(mv1_safe / old_safe) / intervals
        out["mv_log_growth_per_season_obs"] = np.where(valid, growth, np.nan)
    else:
        out["mv_log_growth_per_season_obs"] = np.nan

    # 6. minutes_workload_cv_obs
    min_cols = [f"minutes_s{k}" for k in range(1, 6)]
    if _all_present(df, min_cols):
        mins = _safe_block(df, min_cols)
        count = mins.notna().sum(axis=1)
        mean = mins.mean(axis=1, skipna=True)
        std = mins.std(axis=1, ddof=0, skipna=True)
        nonzero_mean = mean.where((mean != 0) & (count >= 2))
        out["minutes_workload_cv_obs"] = std.where(count >= 2) / nonzero_mean
    else:
        out["minutes_workload_cv_obs"] = np.nan

    # 7. inj_days_out_mean_obs
    inj_cols = [f"inj_days_out_s{k}" for k in range(1, 6)]
    if _all_present(df, inj_cols):
        inj = _safe_block(df, inj_cols)
        out["inj_days_out_mean_obs"] = inj.mean(axis=1, skipna=True)
    else:
        out["inj_days_out_mean_obs"] = np.nan

    # 8. dribble_success_stability_obs
    drib_cols = [f"Successful dribbles, %_s{k}" for k in range(1, 6)]
    if _all_present(df, drib_cols):
        drib = _safe_block(df, drib_cols)
        count = drib.notna().sum(axis=1)
        std = drib.std(axis=1, ddof=0, skipna=True)
        out["dribble_success_stability_obs"] = std.where(count >= 2)
    else:
        out["dribble_success_stability_obs"] = np.nan

    # 9. successful_progressive_passes_per90_s1
    ppp = "Progressive passes per 90_s1"
    acc = "Accurate progressive passes, %_s1"
    if _all_present(df, [ppp, acc]):
        out["successful_progressive_passes_per90_s1"] = (
            _safe_col(df, ppp) * _safe_col(df, acc) / 100.0
        )
    else:
        out["successful_progressive_passes_per90_s1"] = np.nan

    return out