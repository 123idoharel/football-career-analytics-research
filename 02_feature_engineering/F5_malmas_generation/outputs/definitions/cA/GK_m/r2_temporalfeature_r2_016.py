def _numeric_column(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _tier_weighted_prevented_mean(df):
    parts = []
    for k in range(1, 6):
        p = _numeric_column(df, f"Prevented goals per 90_s{k}")
        t = _numeric_column(df, f"tier_s{k}")
        valid = p.notna() & t.notna()
        parts.append((p * (9.0 - t) / 8.0).where(valid))
    mat = pd.concat(parts, axis=1)
    return mat.mean(axis=1, skipna=True)


def _shots_against_log_slope(df):
    n = np.zeros(len(df), dtype=float)
    sx = np.zeros(len(df), dtype=float)
    sy = np.zeros(len(df), dtype=float)
    sxy = np.zeros(len(df), dtype=float)
    sxx = np.zeros(len(df), dtype=float)
    for k in range(1, 6):
        s = _numeric_column(df, f"Shots against per 90_s{k}")
        valid = (s.notna() & (s > -1)).to_numpy()
        y = np.log1p(s.where(valid)).to_numpy(dtype=float)
        x = float(-k)
        n += valid
        sx += valid * x
        sy += np.where(valid, y, 0.0)
        sxy += np.where(valid, x * y, 0.0)
        sxx += valid * (x * x)
    denom = n * sxx - sx ** 2
    safe_denom = np.where(denom != 0, denom, 1.0)
    slope = (n * sxy - sx * sy) / safe_denom
    result = np.where((n >= 2) & (denom != 0), slope, np.nan)
    return pd.Series(result, index=df.index, dtype=float)


def _career_appearances_total(df):
    parts = [_numeric_column(df, f"matches_s{k}") for k in range(1, 6)]
    mat = pd.concat(parts, axis=1)
    return mat.sum(axis=1, min_count=1)


def _injury_spells_mean(df):
    parts = [_numeric_column(df, f"inj_count_s{k}") for k in range(1, 6)]
    mat = pd.concat(parts, axis=1)
    return mat.mean(axis=1, skipna=True)


def _career_moves_per_adult_year(df):
    moves = _numeric_column(df, "tm_prior_move_count_s1")
    age = _numeric_column(df, "age_s1")
    denom = age - 16.0
    valid = moves.notna() & age.notna() & (denom > 0)
    return (moves / denom).where(valid)


def _pass_accuracy_cv(df):
    parts = [_numeric_column(df, f"Accurate passes, %_s{k}") for k in range(1, 6)]
    mat = pd.concat(parts, axis=1)
    n_obs = mat.notna().sum(axis=1)
    mean_a = mat.mean(axis=1, skipna=True)
    std_a = mat.std(axis=1, ddof=0, skipna=True)
    valid = (n_obs >= 2) & (mean_a > 0)
    return (std_a / mean_a).where(valid)


def _vertical_pass_completed_volume(df):
    vp = _numeric_column(df, "Vertical passes per 90_s1")
    acc = _numeric_column(df, "Accurate vertical passes, %_s1")
    return (vp * (acc / 100.0)).where(vp.notna() & acc.notna())


def _aerial_duels_won_count(df):
    ad = _numeric_column(df, "Aerial duels per 90_s1")
    won = _numeric_column(df, "Aerial duels won, %_s1")
    return (ad * (won / 100.0)).where(ad.notna() & won.notna())


def _minutes_per_age_year(df):
    minutes = _numeric_column(df, "minutes_s1")
    age = _numeric_column(df, "age_s1")
    denom = age - 16.0
    valid = minutes.notna() & age.notna() & (denom > 0)
    return (minutes / denom).where(valid)


def _elite_environment_index(df):
    club_tier = _numeric_column(df, "club_tier_s1")
    tier = _numeric_column(df, "tier_s1")
    valid = club_tier.notna() & tier.notna()
    return ((5.0 - club_tier) * (9.0 - tier) / 32.0).where(valid)


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["prevented_goals_tier_weighted_career_mean"] = _tier_weighted_prevented_mean(df)
    out["elite_environment_index_s1"] = _elite_environment_index(df)
    out["shots_against_log_trend_slope"] = _shots_against_log_slope(df)
    out["career_league_appearances_observed_total"] = _career_appearances_total(df)
    out["injury_spells_per_observed_season_mean"] = _injury_spells_mean(df)
    out["career_moves_per_adult_year_s1"] = _career_moves_per_adult_year(df)
    out["pass_accuracy_consistency_cv_observed"] = _pass_accuracy_cv(df)
    out["vertical_pass_completed_volume_s1"] = _vertical_pass_completed_volume(df)
    out["aerial_duels_won_count_s1"] = _aerial_duels_won_count(df)
    out["minutes_per_age_year_s1"] = _minutes_per_age_year(df)
    return out