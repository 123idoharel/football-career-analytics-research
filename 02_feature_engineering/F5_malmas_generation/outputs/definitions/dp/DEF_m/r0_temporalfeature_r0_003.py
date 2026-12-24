def _row_slope(values_by_k):
    pts = [(-k, v) for k, v in values_by_k if pd.notna(v)]
    if len(pts) < 2:
        return np.nan
    x = np.array([p[0] for p in pts], dtype=float)
    y = np.array([p[1] for p in pts], dtype=float)
    if np.allclose(x, x[0]):
        return np.nan
    return float(np.polyfit(x, y, 1)[0])


def _check_cols(df, cols):
    missing = [c for c in cols if c not in df.columns]
    return missing


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. def_duel_win_trend_slope
    col_names = ["Defensive duels won, %_s{}".format(k) for k in range(1, 6)]
    if not _check_cols(df, col_names):
        vals = df[col_names].apply(pd.to_numeric, errors="coerce")
        out["def_duel_win_trend_slope"] = [
            _row_slope([(k, row.iloc[k - 1]) for k in range(1, 6)])
            for _, row in vals.iterrows()
        ]
    else:
        out["def_duel_win_trend_slope"] = np.nan

    # 2. division_step_tier
    if not _check_cols(df, ["tier_d", "tier_s1"]):
        td = pd.to_numeric(df["tier_d"], errors="coerce")
        ts = pd.to_numeric(df["tier_s1"], errors="coerce")
        out["division_step_tier"] = td - ts
    else:
        out["division_step_tier"] = np.nan

    # 3. def_duel_volume_cv
    col_names = ["Defensive duels per 90_s{}".format(k) for k in range(1, 6)]
    if not _check_cols(df, col_names):
        vals = df[col_names].apply(pd.to_numeric, errors="coerce")
        cv = []
        for _, row in vals.iterrows():
            obs = row.dropna().values.astype(float)
            if len(obs) < 2:
                cv.append(np.nan)
                continue
            m = obs.mean()
            if m == 0:
                cv.append(np.nan)
                continue
            cv.append(float(obs.std(ddof=0) / m))
        out["def_duel_volume_cv"] = cv
    else:
        out["def_duel_volume_cv"] = np.nan

    # 4. prog_pass_trend_slope
    col_names = ["Progressive passes per 90_s{}".format(k) for k in range(1, 6)]
    if not _check_cols(df, col_names):
        vals = df[col_names].apply(pd.to_numeric, errors="coerce")
        out["prog_pass_trend_slope"] = [
            _row_slope([(k, row.iloc[k - 1]) for k in range(1, 6)])
            for _, row in vals.iterrows()
        ]
    else:
        out["prog_pass_trend_slope"] = np.nan

    # 5. mv_momentum_log_ratio
    if not _check_cols(df, ["mv_pre_transfer_eur", "mv_season_start_eur_s1"]):
        pre = pd.to_numeric(df["mv_pre_transfer_eur"], errors="coerce")
        start = pd.to_numeric(df["mv_season_start_eur_s1"], errors="coerce")
        valid = (pre > 0) & (start > 0)
        ratio = pd.Series(np.nan, index=df.index, dtype=float)
        ratio[valid] = pre[valid] / start[valid]
        ratio = ratio.where(np.isfinite(ratio))
        with np.errstate(divide="ignore", invalid="ignore"):
            out["mv_momentum_log_ratio"] = np.log(ratio)
    else:
        out["mv_momentum_log_ratio"] = np.nan

    # 6. mean_minutes_observed
    col_names = ["minutes_s{}".format(k) for k in range(1, 6)]
    if not _check_cols(df, col_names):
        vals = df[col_names].apply(pd.to_numeric, errors="coerce")
        out["mean_minutes_observed"] = vals.mean(axis=1, skipna=True)
    else:
        out["mean_minutes_observed"] = np.nan

    # 7. injury_days_share_observed
    col_names = ["inj_days_out_s{}".format(k) for k in range(1, 6)]
    if not _check_cols(df, col_names):
        vals = df[col_names].apply(pd.to_numeric, errors="coerce")
        n_obs = vals.notna().sum(axis=1)
        total = vals.sum(axis=1, skipna=True)
        share = total / (365.0 * n_obs)
        out["injury_days_share_observed"] = share.where(n_obs > 0)
    else:
        out["injury_days_share_observed"] = np.nan

    # 8. club_position_step
    if not _check_cols(df, ["club_tier_s1", "club_tier_d"]):
        cs = pd.to_numeric(df["club_tier_s1"], errors="coerce")
        cd = pd.to_numeric(df["club_tier_d"], errors="coerce")
        out["club_position_step"] = cs - cd
    else:
        out["club_position_step"] = np.nan

    # 9. aerial_win_rate_volume_weighted
    won_cols = ["Aerial duels won, %_s{}".format(k) for k in range(1, 6)]
    per90_cols = ["Aerial duels per 90_s{}".format(k) for k in range(1, 6)]
    if not _check_cols(df, won_cols + per90_cols):
        won = df[won_cols].apply(pd.to_numeric, errors="coerce").values
        p90 = df[per90_cols].apply(pd.to_numeric, errors="coerce").values
        both = ~np.isnan(won) & ~np.isnan(p90)
        num = np.where(both, won * p90, 0.0).sum(axis=1)
        den = np.where(both, p90, 0.0).sum(axis=1)
        with np.errstate(divide="ignore", invalid="ignore"):
            res = np.where(den != 0, num / den, np.nan)
        out["aerial_win_rate_volume_weighted"] = res
    else:
        out["aerial_win_rate_volume_weighted"] = np.nan

    return out[[
        "def_duel_win_trend_slope",
        "division_step_tier",
        "def_duel_volume_cv",
        "prog_pass_trend_slope",
        "mv_momentum_log_ratio",
        "mean_minutes_observed",
        "injury_days_share_observed",
        "club_position_step",
        "aerial_win_rate_volume_weighted",
    ]]