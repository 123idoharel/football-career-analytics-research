_SLOTS = [1, 2, 3, 4, 5]


def _num(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_matrix(df, prefix):
    return pd.DataFrame(
        {k: _num(df, f"{prefix}_s{k}") for k in _SLOTS},
        index=df.index,
        dtype=float,
    )


def _log_revaluation(start, end):
    s = start.to_numpy(dtype=float)
    e = end.to_numpy(dtype=float)
    out = np.full(len(s), np.nan)
    for i in range(len(s)):
        if np.isfinite(s[i]) and np.isfinite(e[i]) and s[i] > 0 and e[i] > 0:
            out[i] = math.log(e[i]) - math.log(s[i])
    return pd.Series(out, index=start.index, dtype=float)


def _passes_slope(mat):
    t = np.array([6 - k for k in _SLOTS], dtype=float)
    out = np.full(mat.shape[0], np.nan)
    for i in range(mat.shape[0]):
        row = mat[i]
        mask = np.isfinite(row)
        if mask.sum() < 2:
            continue
        tt = t[mask]
        if np.ptp(tt) == 0:
            continue
        coef = np.polyfit(tt, row[mask], 1)
        out[i] = coef[0]
    return out


def _tier_ascent(tiers, ages):
    out = np.full(tiers.shape[0], np.nan)
    for i in range(tiers.shape[0]):
        valid = np.isfinite(tiers[i]) & np.isfinite(ages[i])
        if not valid[0] or valid.sum() < 2:
            continue
        kstar = int(np.max(np.where(valid)[0]))
        denom = ages[i, 0] - ages[i, kstar]
        if denom <= 0:
            continue
        out[i] = (tiers[i, kstar] - tiers[i, 0]) / denom
    return out


def _xg_per_shot(xg_mat, sh_mat):
    xg = xg_mat.to_numpy(dtype=float)
    sh = sh_mat.to_numpy(dtype=float)
    joint = np.isfinite(xg) & np.isfinite(sh) & (sh > 0)
    sum_xg = np.where(joint, xg, 0.0).sum(axis=1)
    sum_sh = np.where(joint, sh, 0.0).sum(axis=1)
    count = joint.sum(axis=1)
    out = np.full(xg.shape[0], np.nan)
    ok = (count > 0) & (sum_sh > 0)
    out[ok] = sum_xg[ok] / sum_sh[ok]
    return pd.Series(out, index=xg_mat.index, dtype=float)


def derive_features(df):
    result = pd.DataFrame(index=df.index)

    # 1. Save rate relative to tier mean (s1)
    sr1 = _num(df, "Save rate, %_s1")
    tier1 = _num(df, "tier_s1")
    tier_mean = sr1.groupby(tier1).transform("mean")
    gap = sr1 - tier_mean
    gap = gap.where(sr1.notna() & tier1.notna())
    result["save_rate_tier_gap_s1"] = gap.astype(float)

    # 2. Within-season log revaluation
    result["mv_within_season_log_revaluation_s1"] = _log_revaluation(
        _num(df, "mv_start_eur_s1"), _num(df, "mv_end_eur_s1")
    )

    # 3. xG against per shot faced (observed slots)
    xg_mat = _slot_matrix(df, "xG against per 90")
    sh_mat = _slot_matrix(df, "Shots against per 90")
    result["xg_against_per_shot_faced_obs"] = _xg_per_shot(xg_mat, sh_mat)

    # 4. Recent save rate vs career average
    sr_mat = _slot_matrix(df, "Save rate, %")
    career_mean = sr_mat.mean(axis=1, skipna=True)
    recent_gap = sr_mat[1] - career_mean
    result["save_rate_recent_vs_career_gap"] = recent_gap.where(
        sr_mat[1].notna()
    ).astype(float)

    # 5. Passes per 90 OLS trend slope
    passes_mat = _slot_matrix(df, "Passes per 90").to_numpy(dtype=float)
    result["passes_per_90_trend_slope_obs"] = pd.Series(
        _passes_slope(passes_mat), index=df.index, dtype=float
    )

    # 6. Competition tier ascent per career year
    tier_mat = _slot_matrix(df, "tier").to_numpy(dtype=float)
    age_mat = _slot_matrix(df, "age").to_numpy(dtype=float)
    result["competition_tier_ascent_per_career_year_obs"] = pd.Series(
        _tier_ascent(tier_mat, age_mat), index=df.index, dtype=float
    )

    return result[
        [
            "save_rate_tier_gap_s1",
            "mv_within_season_log_revaluation_s1",
            "xg_against_per_shot_faced_obs",
            "save_rate_recent_vs_career_gap",
            "passes_per_90_trend_slope_obs",
            "competition_tier_ascent_per_career_year_obs",
        ]
    ]