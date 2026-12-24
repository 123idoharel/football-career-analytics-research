def _get_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def _count_sign_changes(vals):
    diffs = [vals[i + 1] - vals[i] for i in range(len(vals) - 1)]
    signs = [np.sign(d) for d in diffs if d != 0]
    return sum(1 for i in range(len(signs) - 1) if signs[i] != signs[i + 1])


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. def_actions_peak_excess_over_history
    # max over observed slots s1..s5 minus mean over observed slots; min_slots_required = 1
    def_cols = [f"Successful defensive actions per 90_s{k}" for k in range(1, 6)]
    present = [c for c in def_cols if c in df.columns]
    if present:
        mat = pd.concat(
            [pd.to_numeric(df[c], errors="coerce").astype(float) for c in present],
            axis=1,
        )
        mat.columns = present
        out["def_actions_peak_excess_over_history"] = mat.max(axis=1, skipna=True) - mat.mean(axis=1, skipna=True)
    else:
        out["def_actions_peak_excess_over_history"] = _nan_series(df)

    # 2. interception_to_duel_ratio_s1
    inter = _get_numeric(df, "Interceptions per 90_s1")
    duels = _get_numeric(df, "Defensive duels per 90_s1")
    if inter is not None and duels is not None:
        out["interception_to_duel_ratio_s1"] = inter / duels.where(duels != 0)
    else:
        out["interception_to_duel_ratio_s1"] = _nan_series(df)

    # 3. duel_win_turning_points
    # Ordered oldest (s5) to newest (s1); counts sign changes in first differences
    # of observed values (zero differences ignored); requires >= 3 observed slots
    duel_pct_cols = [f"Defensive duels won, %_s{k}" for k in range(5, 0, -1)]
    present_pct = [c for c in duel_pct_cols if c in df.columns]
    if present_pct:
        arr = pd.concat(
            [pd.to_numeric(df[c], errors="coerce").astype(float) for c in present_pct],
            axis=1,
        ).to_numpy(dtype=float)
        turning = []
        for row in arr:
            vals = [v for v in row if not np.isnan(v)]
            if len(vals) < 3:
                turning.append(np.nan)
            else:
                turning.append(float(_count_sign_changes(vals)))
        out["duel_win_turning_points"] = pd.Series(turning, index=df.index, dtype=float)
    else:
        out["duel_win_turning_points"] = _nan_series(df)

    # 4. log_workload_step_s2_to_s1
    m1 = _get_numeric(df, "minutes_s1")
    m2 = _get_numeric(df, "minutes_s2")
    if m1 is not None and m2 is not None:
        out["log_workload_step_s2_to_s1"] = np.log(m1.where(m1 > 0)) - np.log(m2.where(m2 > 0))
    else:
        out["log_workload_step_s2_to_s1"] = _nan_series(df)

    # 5. log_valuation_gap_to_career_peak
    mv = _get_numeric(df, "mv_start_eur_s1")
    fee = _get_numeric(df, "tm_prior_max_fee_eur_s1")
    if mv is not None and fee is not None:
        out["log_valuation_gap_to_career_peak"] = np.log(mv.where(mv > 0)) - np.log(fee.where(fee > 0))
    else:
        out["log_valuation_gap_to_career_peak"] = _nan_series(df)

    # 6. injury_concentration_share_s1
    inj_max = _get_numeric(df, "inj_max_days_s1")
    inj_out = _get_numeric(df, "inj_days_out_s1")
    if inj_max is not None and inj_out is not None:
        out["injury_concentration_share_s1"] = inj_max / inj_out.where(inj_out != 0)
    else:
        out["injury_concentration_share_s1"] = _nan_series(df)

    # 7. age_development_window_s1
    age = _get_numeric(df, "age_s1")
    if age is not None:
        conds = [
            age < 22,
            (age >= 22) & (age < 25),
            (age >= 25) & (age < 29),
            (age >= 29) & (age < 32),
            age >= 32,
        ]
        labels = ["youth", "emerging", "prime", "veteran", "late"]
        res = np.select(conds, labels, default=None)
        cat = pd.Series(res, index=df.index, dtype=object)
        cat[age.isna()] = np.nan
        out["age_development_window_s1"] = cat
    else:
        out["age_development_window_s1"] = pd.Series(np.nan, index=df.index, dtype=object)

    return out