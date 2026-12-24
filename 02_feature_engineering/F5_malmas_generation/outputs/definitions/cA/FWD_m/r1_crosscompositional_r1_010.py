def _numeric_series(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _safe_ratio(numerator, denominator):
    return numerator / (denominator + 1e-6)


def _progressive_pass_cv(df):
    cols = [f"Progressive passes per 90_s{k}" for k in range(1, 6)]
    present = [c for c in cols if c in df.columns]
    if not present:
        return pd.Series(np.nan, index=df.index, dtype="float64")

    X = np.column_stack(
        [pd.to_numeric(df[c], errors="coerce").to_numpy(dtype=float) for c in present]
    )
    mask = ~np.isnan(X)
    n = mask.sum(axis=1)
    safe_n = np.where(n > 0, n, 1)

    X_zero = np.where(mask, X, 0.0)
    mean = X_zero.sum(axis=1) / safe_n

    dev = np.where(mask, X - mean[:, None], 0.0)
    safe_nm1 = np.where(n > 1, n - 1, 1)
    var = (dev ** 2).sum(axis=1) / safe_nm1
    sd = np.sqrt(var)

    nonzero_mean = mean != 0
    safe_mean = np.where(nonzero_mean, mean, 1.0)
    valid = (n >= 2) & nonzero_mean
    cv = np.where(valid, sd / safe_mean, np.nan)

    return pd.Series(cv, index=df.index, dtype="float64")


def derive_features(df):
    out = {}

    # fee_retention_ratio_s1
    base = ["tm_prior_last_paid_fee_eur_s1", "tm_prior_max_fee_eur_s1"]
    if _has_columns(df, base):
        out["fee_retention_ratio_s1"] = _safe_ratio(
            _numeric_series(df, base[0]), _numeric_series(df, base[1])
        )
    else:
        out["fee_retention_ratio_s1"] = pd.Series(np.nan, index=df.index, dtype="float64")

    # goals_per_box_touch_s1
    base = ["Goals per 90_s1", "Touches in box per 90_s1"]
    if _has_columns(df, base):
        out["goals_per_box_touch_s1"] = _safe_ratio(
            _numeric_series(df, base[0]), _numeric_series(df, base[1])
        )
    else:
        out["goals_per_box_touch_s1"] = pd.Series(np.nan, index=df.index, dtype="float64")

    # expected_goal_per_shot_s1
    base = ["xG per 90_s1", "Shots per 90_s1"]
    if _has_columns(df, base):
        out["expected_goal_per_shot_s1"] = _safe_ratio(
            _numeric_series(df, base[0]), _numeric_series(df, base[1])
        )
    else:
        out["expected_goal_per_shot_s1"] = pd.Series(np.nan, index=df.index, dtype="float64")

    # progressive_pass_cv_observed
    out["progressive_pass_cv_observed"] = _progressive_pass_cv(df)

    # aerial_share_of_duels_s1
    base = ["Aerial duels per 90_s1", "Duels per 90_s1"]
    if _has_columns(df, base):
        out["aerial_share_of_duels_s1"] = _safe_ratio(
            _numeric_series(df, base[0]), _numeric_series(df, base[1])
        )
    else:
        out["aerial_share_of_duels_s1"] = pd.Series(np.nan, index=df.index, dtype="float64")

    # club_tier_move_s2_to_s1
    base = ["club_tier_s1", "club_tier_s2"]
    if _has_columns(df, base):
        out["club_tier_move_s2_to_s1"] = (
            _numeric_series(df, base[1]) - _numeric_series(df, base[0])
        )
    else:
        out["club_tier_move_s2_to_s1"] = pd.Series(np.nan, index=df.index, dtype="float64")

    # injury_days_per_match_s1
    base = ["inj_days_out_s1", "matches_s1"]
    if _has_columns(df, base):
        out["injury_days_per_match_s1"] = _safe_ratio(
            _numeric_series(df, base[0]), _numeric_series(df, base[1])
        )
    else:
        out["injury_days_per_match_s1"] = pd.Series(np.nan, index=df.index, dtype="float64")

    return pd.DataFrame(out, index=df.index)