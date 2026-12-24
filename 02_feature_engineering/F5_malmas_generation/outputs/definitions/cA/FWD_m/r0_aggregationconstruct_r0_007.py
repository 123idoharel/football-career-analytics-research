def _observed_slots(df, prefix, k_range=range(1, 6)):
    cols = [f"{prefix}_s{k}" for k in k_range]
    present = [c for c in cols if c in df.columns]
    return present


def _check_columns(df, required):
    missing = [c for c in required if c not in df.columns]
    return missing


def _slope_on_time(row_values, slot_indices):
    vals = np.asarray(row_values, dtype=float)
    t = np.asarray(slot_indices, dtype=float)
    mask = ~np.isnan(vals)
    if mask.sum() < 2:
        return np.nan
    slope = np.polyfit(t[mask], vals[mask], 1)[0]
    return float(slope)


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. career_finishing_overperformance
    goal_cols = [f"Goals per 90_s{k}" for k in range(1, 6)]
    xg_cols = [f"xG per 90_s{k}" for k in range(1, 6)]
    required = goal_cols + xg_cols
    if not _check_columns(df, required):
        goals = df[goal_cols].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)
        xg = df[xg_cols].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)
        both = ~np.isnan(goals) & ~np.isnan(xg)
        g_sum = np.where(both, goals, 0.0).sum(axis=1)
        x_sum = np.where(both, xg, 0.0).sum(axis=1)
        n_kept = both.sum(axis=1)
        with np.errstate(divide="ignore", invalid="ignore"):
            ratio = np.where((n_kept >= 1) & (x_sum != 0), g_sum / x_sum, np.nan)
        out["career_finishing_overperformance"] = ratio
    else:
        out["career_finishing_overperformance"] = np.nan

    # 2. progressive_passing_trend
    prog_cols = [f"Progressive passes per 90_s{k}" for k in range(1, 6)]
    if not _check_columns(df, prog_cols):
        vals = df[prog_cols].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)
        t_idx = np.array([-1, -2, -3, -4, -5], dtype=float)
        out["progressive_passing_trend"] = [
            _slope_on_time(vals[i], t_idx) for i in range(vals.shape[0])
        ]
    else:
        out["progressive_passing_trend"] = np.nan

    # 3. chance_creation_trend
    xa_cols = [f"xA per 90_s{k}" for k in range(1, 6)]
    if not _check_columns(df, xa_cols):
        vals = df[xa_cols].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)
        t_idx = np.array([-1, -2, -3, -4, -5], dtype=float)
        out["chance_creation_trend"] = [
            _slope_on_time(vals[i], t_idx) for i in range(vals.shape[0])
        ]
    else:
        out["chance_creation_trend"] = np.nan

    # 4. cumulative_observed_minutes
    min_cols = [f"minutes_s{k}" for k in range(1, 6)]
    if not _check_columns(df, min_cols):
        vals = df[min_cols].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)
        observed = ~np.isnan(vals)
        total = np.where(observed, vals, 0.0).sum(axis=1)
        out["cumulative_observed_minutes"] = np.where(observed.any(axis=1), total, np.nan)
    else:
        out["cumulative_observed_minutes"] = np.nan

    # 5. mean_injury_days_out
    inj_cols = [f"inj_days_out_s{k}" for k in range(1, 6)]
    if not _check_columns(df, inj_cols):
        vals = df[inj_cols].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)
        with np.errstate(invalid="ignore"):
            out["mean_injury_days_out"] = np.nanmean(vals, axis=1)
    else:
        out["mean_injury_days_out"] = np.nan

    # 6. duel_success_consistency
    duel_cols = [f"Duels won, %_s{k}" for k in range(1, 6)]
    if not _check_columns(df, duel_cols):
        vals = df[duel_cols].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)
        n_obs = (~np.isnan(vals)).sum(axis=1)
        with np.errstate(invalid="ignore", divide="ignore"):
            sd = np.nanstd(vals, axis=1, ddof=0)
        out["duel_success_consistency"] = np.where(n_obs >= 2, sd, np.nan)
    else:
        out["duel_success_consistency"] = np.nan

    # 7. league_tier_move_s1_vs_s2
    tier_cols = ["tier_s1", "tier_s2"]
    if not _check_columns(df, tier_cols):
        t1 = pd.to_numeric(df["tier_s1"], errors="coerce")
        t2 = pd.to_numeric(df["tier_s2"], errors="coerce")
        out["league_tier_move_s1_vs_s2"] = (t2 - t1).where(t1.notna() & t2.notna())
    else:
        out["league_tier_move_s1_vs_s2"] = np.nan

    # 8. market_value_momentum_log
    mv_cols = ["mv_start_eur_s1", "mv_start_eur_s2"]
    if not _check_columns(df, mv_cols):
        m1 = pd.to_numeric(df["mv_start_eur_s1"], errors="coerce").to_numpy(dtype=float)
        m2 = pd.to_numeric(df["mv_start_eur_s2"], errors="coerce").to_numpy(dtype=float)
        vals = np.full(len(df), np.nan, dtype=float)
        for i in range(len(df)):
            a, b = m1[i], m2[i]
            if np.isnan(a) or np.isnan(b) or a <= 0 or b <= 0:
                continue
            vals[i] = math.log(a / b)
        out["market_value_momentum_log"] = vals
    else:
        out["market_value_momentum_log"] = np.nan

    # 9. successful_dribbles_per90_mean
    dr_cols = [f"Dribbles per 90_s{k}" for k in range(1, 6)]
    sd_cols = [f"Successful dribbles, %_s{k}" for k in range(1, 6)]
    if not _check_columns(df, dr_cols + sd_cols):
        dr = df[dr_cols].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)
        sp = df[sd_cols].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)
        both = ~np.isnan(dr) & ~np.isnan(sp)
        prod = np.where(both, dr * sp / 100.0, np.nan)
        n_kept = both.sum(axis=1)
        with np.errstate(invalid="ignore", divide="ignore"):
            mean_val = np.nanmean(prod, axis=1)
        out["successful_dribbles_per90_mean"] = np.where(n_kept >= 1, mean_val, np.nan)
    else:
        out["successful_dribbles_per90_mean"] = np.nan

    # 10. mean_club_tier_observed
    ct_cols = [f"club_tier_s{k}" for k in range(1, 6)]
    if not _check_columns(df, ct_cols):
        vals = df[ct_cols].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)
        with np.errstate(invalid="ignore"):
            out["mean_club_tier_observed"] = np.nanmean(vals, axis=1)
    else:
        out["mean_club_tier_observed"] = np.nan

    return out