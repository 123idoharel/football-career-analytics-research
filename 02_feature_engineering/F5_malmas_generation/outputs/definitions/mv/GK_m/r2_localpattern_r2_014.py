def _numeric_series(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _columns_present(df, cols):
    return all(c in df.columns for c in cols)


def _intra_season_mv_log_change_s1(df):
    start_c = "mv_season_start_eur_s1"
    end_c = "mv_season_end_eur_s1"
    out = pd.Series(np.nan, index=df.index, dtype=float)
    if not _columns_present(df, [start_c, end_c]):
        return out
    start = _numeric_series(df, start_c).where(lambda s: s > 0)
    end = _numeric_series(df, end_c).where(lambda s: s > 0)
    return np.log(end) - np.log(start)


def _prevented_goals_per_shot_faced_s1(df):
    num_c = "Prevented goals per 90_s1"
    den_c = "Shots against per 90_s1"
    out = pd.Series(np.nan, index=df.index, dtype=float)
    if not _columns_present(df, [num_c, den_c]):
        return out
    num = _numeric_series(df, num_c)
    den = _numeric_series(df, den_c).where(lambda s: s > 0)
    return num / den


def _aerial_duels_won_per_90_s1(df):
    per90_c = "Aerial duels per 90_s1"
    pct_c = "Aerial duels won, %_s1"
    out = pd.Series(np.nan, index=df.index, dtype=float)
    if not _columns_present(df, [per90_c, pct_c]):
        return out
    per90 = _numeric_series(df, per90_c)
    pct = _numeric_series(df, pct_c)
    return (per90 * pct) / 100.0


def _gk_height_excess_cm(df):
    col = "height"
    out = pd.Series(np.nan, index=df.index, dtype=float)
    if not _columns_present(df, [col]):
        return out
    h = _numeric_series(df, col)
    return (h - 188.0).where(h >= 150)


def _age_years_beyond_goalkeeper_peak_s1(df):
    col = "age_s1"
    out = pd.Series(np.nan, index=df.index, dtype=float)
    if not _columns_present(df, [col]):
        return out
    age = _numeric_series(df, col)
    return (age - 31.0).clip(lower=0)


def _injury_availability_share_s1(df):
    col = "inj_days_out_s1"
    out = pd.Series(np.nan, index=df.index, dtype=float)
    if not _columns_present(df, [col]):
        return out
    days = _numeric_series(df, col)
    return 1.0 - days.clip(upper=365.0) / 365.0


def _short_pass_build_share_s1(df):
    num_c = "Short / medium passes per 90_s1"
    den_c = "Passes per 90_s1"
    out = pd.Series(np.nan, index=df.index, dtype=float)
    if not _columns_present(df, [num_c, den_c]):
        return out
    num = _numeric_series(df, num_c)
    den = _numeric_series(df, den_c).where(lambda s: s > 0)
    return num / den


def _vertical_directness_share_s1(df):
    num_c = "Vertical passes per 90_s1"
    den_c = "Forward passes per 90_s1"
    out = pd.Series(np.nan, index=df.index, dtype=float)
    if not _columns_present(df, [num_c, den_c]):
        return out
    num = _numeric_series(df, num_c)
    den = _numeric_series(df, den_c).where(lambda s: s > 0)
    return num / den


def _long_pass_accuracy_change_s1_vs_oldest(df):
    prefix = "Accurate long passes, %_s"
    s1_col = prefix + "1"
    out = pd.Series(np.nan, index=df.index, dtype=float)
    if s1_col not in df.columns:
        return out

    slot_cols = {}
    for c in df.columns:
        if isinstance(c, str) and c.startswith(prefix):
            suffix = c[len(prefix):]
            if suffix.isdigit() and int(suffix) >= 2:
                slot_cols[int(suffix)] = c
    if not slot_cols:
        return out

    s1 = _numeric_series(df, s1_col)
    oldest_val = pd.Series(np.nan, index=df.index, dtype=float)
    # Ascending slot order: later (older) non-null observations overwrite earlier ones,
    # so the final value is taken from the oldest observed slot other than s1.
    for k in sorted(slot_cols):
        vals = _numeric_series(df, slot_cols[k])
        oldest_val = oldest_val.where(vals.isna(), vals)

    return s1 - oldest_val


def _paid_transfer_share_of_career_moves_s1(df):
    num_c = "tm_prior_paid_transfer_count_s1"
    den_c = "tm_prior_move_count_s1"
    out = pd.Series(np.nan, index=df.index, dtype=float)
    if not _columns_present(df, [num_c, den_c]):
        return out
    num = _numeric_series(df, num_c)
    den = _numeric_series(df, den_c).where(lambda s: s > 0)
    return num / den


def derive_gk_features(df):
    result = pd.DataFrame(index=df.index)
    result["intra_season_mv_log_change_s1"] = _intra_season_mv_log_change_s1(df)
    result["prevented_goals_per_shot_faced_s1"] = _prevented_goals_per_shot_faced_s1(df)
    result["aerial_duels_won_per_90_s1"] = _aerial_duels_won_per_90_s1(df)
    result["gk_height_excess_cm"] = _gk_height_excess_cm(df)
    result["age_years_beyond_goalkeeper_peak_s1"] = _age_years_beyond_goalkeeper_peak_s1(df)
    result["injury_availability_share_s1"] = _injury_availability_share_s1(df)
    result["short_pass_build_share_s1"] = _short_pass_build_share_s1(df)
    result["vertical_directness_share_s1"] = _vertical_directness_share_s1(df)
    result["long_pass_accuracy_change_s1_vs_oldest"] = _long_pass_accuracy_change_s1_vs_oldest(df)
    result["paid_transfer_share_of_career_moves_s1"] = _paid_transfer_share_of_career_moves_s1(df)
    return result