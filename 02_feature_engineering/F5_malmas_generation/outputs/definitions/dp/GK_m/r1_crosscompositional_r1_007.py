def _get_numeric_column(df, col_name):
    if col_name in df.columns:
        return pd.to_numeric(df[col_name], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _quality_adjusted_save_residual(df):
    save_rate = _get_numeric_column(df, "Save rate, %_s1")
    shots_against = _get_numeric_column(df, "Shots against per 90_s1")
    xg_against = _get_numeric_column(df, "xG against per 90_s1")

    valid = shots_against.notna() & (shots_against > 0) & xg_against.notna()
    safe_shots = shots_against.where(shots_against > 0)
    expected_save_pct = 100.0 * (1.0 - xg_against / safe_shots)
    residual = save_rate - expected_save_pct
    return residual.where(valid & save_rate.notna()).astype("float64")


def _competitive_step_up_score(df):
    tier_s1 = _get_numeric_column(df, "tier_s1")
    club_tier_s1 = _get_numeric_column(df, "club_tier_s1")
    tier_d = _get_numeric_column(df, "tier_d")
    club_tier_d = _get_numeric_column(df, "club_tier_d")

    all_present = (
        tier_s1.notna() & club_tier_s1.notna() & tier_d.notna() & club_tier_d.notna()
    )
    score = (tier_s1 - tier_d) + 0.5 * (club_tier_s1 - club_tier_d)
    return score.where(all_present).astype("float64")


def _save_rate_recency_weighted_mean(df):
    slot_cols = [f"Save rate, %_s{k}" for k in range(1, 6)]
    values = np.column_stack(
        [_get_numeric_column(df, c).to_numpy(dtype="float64") for c in slot_cols]
    )
    weights = np.array([0.6 ** (k - 1) for k in range(1, 6)], dtype="float64")

    observed = ~np.isnan(values)
    filled = np.where(observed, values, 0.0)
    weighted_sum = (filled * weights * observed).sum(axis=1)
    weight_total = (observed * weights).sum(axis=1)

    with np.errstate(divide="ignore", invalid="ignore"):
        result = np.where(weight_total > 0, weighted_sum / weight_total, np.nan)
    return pd.Series(result, index=df.index, dtype="float64")


def derive_goalkeeper_transfer_features(df):
    required_columns = [
        "Save rate, %_s1",
        "Shots against per 90_s1",
        "xG against per 90_s1",
        "tier_s1",
        "club_tier_s1",
        "tier_d",
        "club_tier_d",
        "Save rate, %_s2",
        "Save rate, %_s3",
        "Save rate, %_s4",
        "Save rate, %_s5",
    ]
    missing = [c for c in required_columns if c not in df.columns]

    out = pd.DataFrame(index=df.index)
    out["save_rate_quality_adjusted_s1"] = _quality_adjusted_save_residual(df)
    out["competitive_step_up_score"] = _competitive_step_up_score(df)
    out["save_rate_recency_weighted_mean"] = _save_rate_recency_weighted_mean(df)

    if missing:
        out.attrs["missing_base_columns"] = missing
    return out