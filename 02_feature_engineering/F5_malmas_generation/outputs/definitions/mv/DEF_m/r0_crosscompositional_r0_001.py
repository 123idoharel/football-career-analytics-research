def _numeric_column(df, name):
    if name not in df.columns:
        return None
    return pd.to_numeric(df[name], errors="coerce").astype(float)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_matrix(df, pattern, slots, transform=None):
    present = [(k, pattern.format(k=k)) for k in slots if pattern.format(k=k) in df.columns]
    if len(present) == 0:
        return None, None
    xs = np.array([-k for k, _ in present], dtype=float)
    mat = np.column_stack([
        pd.to_numeric(df[col], errors="coerce").astype(float).to_numpy() for _, col in present
    ])
    if transform is not None:
        mat = transform(mat)
    return mat, xs


def _row_slopes(mat, xs):
    n = mat.shape[0]
    out = np.full(n, np.nan)
    for i in range(n):
        row = mat[i]
        mask = ~np.isnan(row)
        if mask.sum() < 2:
            continue
        out[i] = np.polyfit(xs[mask], row[mask], 1)[0]
    return out


def derive_features(df):
    result = {}

    # 1. log_peak_fee_to_current_mv_ratio
    tm = _numeric_column(df, "tm_prior_max_fee_eur_s1")
    mv = _numeric_column(df, "mv_season_end_eur_s1")
    if tm is None or mv is None:
        result["log_peak_fee_to_current_mv_ratio"] = _nan_series(df)
    else:
        valid = tm.notna() & mv.notna() & (tm > 0) & (mv > 0)
        ratio = np.where(valid, tm / mv.where(mv != 0), np.nan)
        with np.errstate(divide="ignore", invalid="ignore"):
            result["log_peak_fee_to_current_mv_ratio"] = pd.Series(
                np.log(ratio), index=df.index, dtype=float
            )

    # 2. mv_momentum_within_observed_seasons
    mat, xs = _slot_matrix(
        df, "mv_season_end_eur_s{k}", range(1, 6),
        transform=lambda m: np.where((m > 0) & ~np.isnan(m), np.log(np.where(m > 0, m, 1.0)), np.nan),
    )
    if mat is None:
        result["mv_momentum_within_observed_seasons"] = _nan_series(df)
    else:
        result["mv_momentum_within_observed_seasons"] = pd.Series(
            _row_slopes(mat, xs), index=df.index, dtype=float
        )

    # 3. tier_step_change_s1_vs_s2
    t1 = _numeric_column(df, "tier_s1")
    t2 = _numeric_column(df, "tier_s2")
    if t1 is None or t2 is None:
        result["tier_step_change_s1_vs_s2"] = _nan_series(df)
    else:
        result["tier_step_change_s1_vs_s2"] = t2 - t1

    # 4. progressive_pass_share_s1
    prog = _numeric_column(df, "Progressive passes per 90_s1")
    passes = _numeric_column(df, "Passes per 90_s1")
    if prog is None or passes is None:
        result["progressive_pass_share_s1"] = _nan_series(df)
    else:
        denom = passes.where(passes != 0)
        result["progressive_pass_share_s1"] = prog / denom

    # 5. defensive_duel_win_trend
    mat, xs = _slot_matrix(df, "Defensive duels won, %_s{k}", range(1, 6))
    if mat is None:
        result["defensive_duel_win_trend"] = _nan_series(df)
    else:
        result["defensive_duel_win_trend"] = pd.Series(
            _row_slopes(mat, xs), index=df.index, dtype=float
        )

    # 6. injury_burden_ratio_s1
    inj = _numeric_column(df, "inj_days_out_s1")
    mins = _numeric_column(df, "minutes_s1")
    if inj is None or mins is None:
        result["injury_burden_ratio_s1"] = _nan_series(df)
    else:
        denom = (mins + inj).where((mins + inj) != 0)
        result["injury_burden_ratio_s1"] = inj / denom

    # 7. minutes_workload_cv_observed
    mat, _ = _slot_matrix(df, "minutes_s{k}", range(1, 6))
    if mat is None:
        result["minutes_workload_cv_observed"] = _nan_series(df)
    else:
        cnt = np.sum(~np.isnan(mat), axis=1)
        with np.errstate(divide="ignore", invalid="ignore"):
            mean = np.nanmean(mat, axis=1)
            std = np.nanstd(mat, axis=1, ddof=0)
            cv = np.where((cnt >= 2) & (mean != 0), std / mean, np.nan)
        result["minutes_workload_cv_observed"] = pd.Series(cv, index=df.index, dtype=float)

    # 8. defensive_action_success_density_s1
    succ = _numeric_column(df, "Successful defensive actions per 90_s1")
    duels = _numeric_column(df, "Defensive duels per 90_s1")
    if succ is None or duels is None:
        result["defensive_action_success_density_s1"] = _nan_series(df)
    else:
        denom = duels.where(duels != 0)
        result["defensive_action_success_density_s1"] = succ / denom

    # 9. age_adjusted_tier_position
    ct1 = _numeric_column(df, "club_tier_s1")
    age = _numeric_column(df, "age_s1")
    if ct1 is None or t1 is None or age is None:
        result["age_adjusted_tier_position"] = _nan_series(df)
    else:
        prod = ct1 * t1
        result["age_adjusted_tier_position"] = prod / age.where(age > 0)

    # 10. club_tier_change_s1_vs_s2
    ct2 = _numeric_column(df, "club_tier_s2")
    if ct1 is None or ct2 is None:
        result["club_tier_change_s1_vs_s2"] = _nan_series(df)
    else:
        result["club_tier_change_s1_vs_s2"] = ct2 - ct1

    return pd.DataFrame(result, index=df.index)