def _has_any_columns(df, cols):
    return any(c in df.columns for c in cols)


def _slot_matrix(df, base):
    n = len(df)
    M = np.full((n, 5), np.nan, dtype=float)
    for k in range(1, 6):
        c = f"{base}_s{k}"
        if c in df.columns:
            M[:, k - 1] = pd.to_numeric(df[c], errors="coerce").to_numpy(dtype=float)
    return M


def _col_or_nan(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _row_slope_vs_recency(M):
    n = M.shape[0]
    out = np.full(n, np.nan, dtype=float)
    x_all = -np.arange(1, 6, dtype=float)  # 1 = most recent -> -1
    for i in range(n):
        mask = ~np.isnan(M[i])
        if mask.sum() >= 2:
            out[i] = np.polyfit(x_all[mask], M[i, mask], 1)[0]
    return out


def _entry_point_helpers_placeholder():
    return None


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. save_rate_trend_slope
    base = "Save rate, %"
    if _has_any_columns(df, [f"{base}_s{k}" for k in range(1, 6)]):
        M = _slot_matrix(df, base)
        out["save_rate_trend_slope"] = _row_slope_vs_recency(M)
    else:
        out["save_rate_trend_slope"] = np.nan

    # 2. prevented_goals_consistency_cv
    base = "Prevented goals per 90"
    if _has_any_columns(df, [f"{base}_s{k}" for k in range(1, 6)]):
        M = _slot_matrix(df, base)
        n = M.shape[0]
        cv = np.full(n, np.nan, dtype=float)
        for i in range(n):
            vals = M[i, ~np.isnan(M[i])]
            if vals.size >= 2:
                mu = vals.mean()
                if abs(mu) > 1e-6:
                    cv[i] = vals.std(ddof=0) / abs(mu)
        out["prevented_goals_consistency_cv"] = cv
    else:
        out["prevented_goals_consistency_cv"] = np.nan

    # 3. save_rate_s1_vs_tier_peer_mean
    sr1 = _col_or_nan(df, "Save rate, %_s1")
    tier1 = df["tier_s1"] if "tier_s1" in df.columns else pd.Series(np.nan, index=df.index)
    if "Save rate, %_s1" in df.columns and "tier_s1" in df.columns:
        tier_means = sr1.groupby(tier1).mean()
        peer_mean = tier1.map(tier_means).astype(float)
        out["save_rate_s1_vs_tier_peer_mean"] = sr1 - peer_mean
        out.loc[sr1.isna() | tier1.isna(), "save_rate_s1_vs_tier_peer_mean"] = np.nan
    else:
        out["save_rate_s1_vs_tier_peer_mean"] = np.nan

    # 4. mean_minutes_per_appearance_observed
    if _has_any_columns(df, [f"minutes_s{k}" for k in range(1, 6)] + [f"matches_s{k}" for k in range(1, 6)]):
        Min = _slot_matrix(df, "minutes")
        Mat = _slot_matrix(df, "matches")
        valid = (~np.isnan(Min)) & (~np.isnan(Mat)) & (Mat > 0)
        ratios = np.where(valid, Min / np.where(Mat > 0, Mat, np.nan), np.nan)
        with np.errstate(all="ignore"):
            cnt = valid.sum(axis=1)
            sums = np.nansum(ratios, axis=1)
            res = np.where(cnt > 0, sums / np.where(cnt > 0, cnt, 1), np.nan)
        out["mean_minutes_per_appearance_observed"] = res
    else:
        out["mean_minutes_per_appearance_observed"] = np.nan

    # 5. injury_days_per_1000_minutes_observed
    if _has_any_columns(df, [f"inj_days_out_s{k}" for k in range(1, 6)] + [f"minutes_s{k}" for k in range(1, 6)]):
        Inj = _slot_matrix(df, "inj_days_out")
        Min = _slot_matrix(df, "minutes")
        both = (~np.isnan(Inj)) & (~np.isnan(Min))
        total_inj = np.where(both, Inj, 0.0).sum(axis=1)
        total_min = np.where(both, Min, 0.0).sum(axis=1)
        res = np.full(len(df), np.nan, dtype=float)
        ok = total_min > 0
        res[ok] = 1000.0 * total_inj[ok] / total_min[ok]
        out["injury_days_per_1000_minutes_observed"] = res
    else:
        out["injury_days_per_1000_minutes_observed"] = np.nan

    # 6. league_tier_change_oldest_to_recent
    if _has_any_columns(df, [f"tier_s{k}" for k in range(1, 6)]):
        T = _slot_matrix(df, "tier")
        n = T.shape[0]
        res = np.full(n, np.nan, dtype=float)
        for i in range(n):
            obs = np.where(~np.isnan(T[i]))[0]
            if obs.size >= 2 and not np.isnan(T[i, 0]):
                k_max = obs.max()
                res[i] = T[i, 0] - T[i, k_max]
        out["league_tier_change_oldest_to_recent"] = res
    else:
        out["league_tier_change_oldest_to_recent"] = np.nan

    # 7. goals_conceded_vs_xg_against_mean
    if _has_any_columns(df, [f"Conceded goals per 90_s{k}" for k in range(1, 6)] +
                        [f"xG against per 90_s{k}" for k in range(1, 6)]):
        GC = _slot_matrix(df, "Conceded goals per 90")
        XG = _slot_matrix(df, "xG against per 90")
        valid = (~np.isnan(GC)) & (~np.isnan(XG))
        diff = np.where(valid, GC - XG, np.nan)
        cnt = valid.sum(axis=1)
        sums = np.nansum(diff, axis=1)
        out["goals_conceded_vs_xg_against_mean"] = np.where(
            cnt > 0, sums / np.where(cnt > 0, cnt, 1), np.nan
        )
    else:
        out["goals_conceded_vs_xg_against_mean"] = np.nan

    # 8. long_pass_share_of_passing_s1
    lp = _col_or_nan(df, "Long passes per 90_s1")
    ps = _col_or_nan(df, "Passes per 90_s1")
    share = lp / ps.where(ps != 0)
    out["long_pass_share_of_passing_s1"] = share

    # 9. exits_per_90_observed_trend
    base = "Exits per 90"
    if _has_any_columns(df, [f"{base}_s{k}" for k in range(1, 6)]):
        M = _slot_matrix(df, base)
        out["exits_per_90_observed_trend"] = _row_slope_vs_recency(M)
    else:
        out["exits_per_90_observed_trend"] = np.nan

    # 10. market_value_vs_career_peak_fee
    mv = _col_or_nan(df, "mv_end_eur_s1")
    fee = _col_or_nan(df, "tm_prior_max_fee_eur_s1")
    out["market_value_vs_career_peak_fee"] = mv / fee.where(fee != 0)

    return out