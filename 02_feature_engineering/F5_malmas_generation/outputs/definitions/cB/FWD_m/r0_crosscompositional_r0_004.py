def _get_numeric_column(df, col_name):
    if col_name in df.columns:
        return pd.to_numeric(df[col_name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _has_all_columns(df, col_names):
    return all(c in df.columns for c in col_names)


def _finishing_overperformance_mean(df):
    diffs = []
    for k in range(1, 6):
        g = _get_numeric_column(df, f"Goals per 90_s{k}")
        x = _get_numeric_column(df, f"xG per 90_s{k}")
        d = (g - x).where(g.notna() & x.notna())
        diffs.append(d)
    if not diffs:
        return pd.Series(np.nan, index=df.index, dtype=float)
    stacked = pd.concat(diffs, axis=1)
    return stacked.mean(axis=1, skipna=True)


def _valuation_per_expected_goal_s1(df):
    mv = _get_numeric_column(df, "mv_start_eur_s1")
    xg = _get_numeric_column(df, "xG per 90_s1")
    minutes = _get_numeric_column(df, "minutes_s1")
    denom = xg * minutes / 90.0
    denom = denom.where(denom > 0)
    return mv / denom


def _shot_quality_xg_per_shot_s1(df):
    xg = _get_numeric_column(df, "xG per 90_s1")
    shots = _get_numeric_column(df, "Shots per 90_s1")
    shots = shots.where(shots != 0)
    return xg / shots


def _log_valuation_growth_oldest_to_s1(df):
    mv1 = _get_numeric_column(df, "mv_start_eur_s1")
    old = pd.Series(np.nan, index=df.index, dtype=float)
    # Higher slot index = older season; pick the oldest observed one among s2..s5
    for k in [5, 4, 3, 2]:
        mvk = _get_numeric_column(df, f"mv_start_eur_s{k}")
        old = old.where(old.notna(), mvk)
    valid = mv1.where(mv1 > 0)
    old_valid = old.where(old > 0)
    ratio_log = np.log(valid) - np.log(old_valid)
    return ratio_log


def _creative_trajectory_xa_slope(df):
    n = pd.Series(0.0, index=df.index)
    st = pd.Series(0.0, index=df.index)
    sx = pd.Series(0.0, index=df.index)
    stt = pd.Series(0.0, index=df.index)
    stx = pd.Series(0.0, index=df.index)
    for k in range(1, 6):
        x = _get_numeric_column(df, f"xA per 90_s{k}")
        obs = x.notna()
        t = -float(k)
        xf = x.fillna(0.0)
        n = n + obs.astype(float)
        st = st + obs.astype(float) * t
        sx = sx + xf
        stt = stt + obs.astype(float) * t * t
        stx = stx + xf * t
    denom = n * stt - st * st
    numer = n * stx - st * sx
    slope = numer / denom.where(denom != 0)
    return slope.where(n >= 2)


def _step_up_productivity(df):
    tier1 = _get_numeric_column(df, "tier_s1")
    tier2 = _get_numeric_column(df, "tier_s2")
    xg1 = _get_numeric_column(df, "xG per 90_s1")
    xg2 = _get_numeric_column(df, "xG per 90_s2")
    step = tier2 - tier1
    delta_xg = xg1 - xg2
    feature = step * delta_xg
    return feature.where(tier2.notna() & xg2.notna())


def _starter_role_index_s1(df):
    minutes = _get_numeric_column(df, "minutes_s1")
    matches = _get_numeric_column(df, "matches_s1")
    denom = matches * 90.0
    denom = denom.where(matches.notna() & (matches != 0))
    return minutes / denom


def _non_penalty_scoring_consistency_cv(df):
    vals = []
    for k in range(1, 6):
        vals.append(_get_numeric_column(df, f"Non-penalty goals per 90_s{k}"))
    stacked = pd.concat(vals, axis=1)
    count = stacked.notna().sum(axis=1)
    mean = stacked.mean(axis=1, skipna=True)
    std = stacked.std(axis=1, skipna=True, ddof=1)
    cv = std / mean.where(mean != 0)
    return cv.where((count >= 2) & (mean != 0))


def derive_features(df):
    required_columns = [
        "Goals per 90_s1", "xG per 90_s1", "Goals per 90_s2", "xG per 90_s2",
        "Goals per 90_s3", "xG per 90_s3", "Goals per 90_s4", "xG per 90_s4",
        "Goals per 90_s5", "xG per 90_s5",
    ]
    # Missing required columns are treated as all-NaN inside the helpers,
    # so the output keeps one row per input row with NaN where undefined.
    _ = _has_all_columns(df, required_columns)

    out = {}
    out["finishing_overperformance_mean"] = _finishing_overperformance_mean(df)
    out["valuation_per_expected_goal_s1"] = _valuation_per_expected_goal_s1(df)
    out["shot_quality_xg_per_shot_s1"] = _shot_quality_xg_per_shot_s1(df)
    out["log_valuation_growth_oldest_to_s1"] = _log_valuation_growth_oldest_to_s1(df)
    out["creative_trajectory_xa_slope"] = _creative_trajectory_xa_slope(df)
    out["step_up_productivity"] = _step_up_productivity(df)
    out["starter_role_index_s1"] = _starter_role_index_s1(df)
    out["non_penalty_scoring_consistency_cv"] = _non_penalty_scoring_consistency_cv(df)

    return pd.DataFrame(out, index=df.index)