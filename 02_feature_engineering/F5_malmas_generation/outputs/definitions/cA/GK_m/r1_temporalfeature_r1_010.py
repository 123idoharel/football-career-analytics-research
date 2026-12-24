def _numeric_block(df, template, n_slots=5):
    cols = [template.format(k) for k in range(1, n_slots + 1)]
    block = pd.DataFrame(index=df.index)
    for k, c in enumerate(cols, start=1):
        block[f"s{k}"] = pd.to_numeric(df[c], errors="coerce")
    return block


def _all_present(df, columns):
    return all(c in df.columns for c in columns)


def _nan_series(df, name):
    return pd.Series(np.nan, index=df.index, name=name, dtype="float64")


def _cv_observed(values, min_slots=2):
    n = values.count(axis=1)
    mean = values.mean(axis=1)
    std = values.std(axis=1, ddof=0)
    denom = mean.abs().where(mean != 0)
    out = std / denom
    out = out.where(n >= min_slots)
    return out.astype("float64")


def _mean_of_products(lhs, rhs, scale=1.0):
    prod = lhs * rhs / scale
    return prod.mean(axis=1, skipna=True).astype("float64")


def _mean_of_diffs(lhs, rhs):
    diff = lhs - rhs
    return diff.mean(axis=1, skipna=True).astype("float64")


def _safe_mean(values):
    return values.mean(axis=1, skipna=True).astype("float64")


def compute_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. save_rate_cv_observed
    base = [f"Save rate, %_s{k}" for k in range(1, 6)]
    if _all_present(df, base):
        v = _numeric_block(df, "Save rate, %_s{}")
        out["save_rate_cv_observed"] = _cv_observed(v, min_slots=2)
    else:
        out["save_rate_cv_observed"] = _nan_series(df, "save_rate_cv_observed")

    # 2. effective_long_pass_reach_career_mean
    base = [f"Average long pass length, m_s{k}" for k in range(1, 6)] + \
           [f"Accurate long passes, %_s{k}" for k in range(1, 6)]
    if _all_present(df, base):
        length = _numeric_block(df, "Average long pass length, m_s{}")
        acc = _numeric_block(df, "Accurate long passes, %_s{}")
        out["effective_long_pass_reach_career_mean"] = _mean_of_products(length, acc, scale=100.0)
    else:
        out["effective_long_pass_reach_career_mean"] = _nan_series(df, "effective_long_pass_reach_career_mean")

    # 3. aerial_duels_won_per90_career_mean
    base = [f"Aerial duels per 90_s{k}" for k in range(1, 6)] + \
           [f"Aerial duels won, %_s{k}" for k in range(1, 6)]
    if _all_present(df, base):
        per90 = _numeric_block(df, "Aerial duels per 90_s{}")
        won = _numeric_block(df, "Aerial duels won, %_s{}")
        out["aerial_duels_won_per90_career_mean"] = _mean_of_products(per90, won, scale=100.0)
    else:
        out["aerial_duels_won_per90_career_mean"] = _nan_series(df, "aerial_duels_won_per90_career_mean")

    # 4. clean_sheet_rate_career_mean
    base = [f"clean_sheet_rate_s{k}" for k in range(1, 6)]
    if _all_present(df, base):
        cs = _numeric_block(df, "clean_sheet_rate_s{}")
        out["clean_sheet_rate_career_mean"] = _safe_mean(cs)
    else:
        out["clean_sheet_rate_career_mean"] = _nan_series(df, "clean_sheet_rate_career_mean")

    # 5. club_tier_step_change
    base = ["club_tier_s1", "club_tier_s2"]
    if _all_present(df, base):
        t1 = pd.to_numeric(df["club_tier_s1"], errors="coerce")
        t2 = pd.to_numeric(df["club_tier_s2"], errors="coerce")
        out["club_tier_step_change"] = (t2 - t1).astype("float64")
    else:
        out["club_tier_step_change"] = _nan_series(df, "club_tier_step_change")

    # 6. short_vs_long_pass_accuracy_gap_career_mean
    base = [f"Accurate short / medium passes, %_s{k}" for k in range(1, 6)] + \
           [f"Accurate long passes, %_s{k}" for k in range(1, 6)]
    if _all_present(df, base):
        short = _numeric_block(df, "Accurate short / medium passes, %_s{}")
        long_ = _numeric_block(df, "Accurate long passes, %_s{}")
        out["short_vs_long_pass_accuracy_gap_career_mean"] = _mean_of_diffs(short, long_)
    else:
        out["short_vs_long_pass_accuracy_gap_career_mean"] = _nan_series(
            df, "short_vs_long_pass_accuracy_gap_career_mean")

    # 7. passing_volume_cv_observed
    base = [f"Passes per 90_s{k}" for k in range(1, 6)]
    if _all_present(df, base):
        p = _numeric_block(df, "Passes per 90_s{}")
        out["passing_volume_cv_observed"] = _cv_observed(p, min_slots=2)
    else:
        out["passing_volume_cv_observed"] = _nan_series(df, "passing_volume_cv_observed")

    return out[[
        "save_rate_cv_observed",
        "effective_long_pass_reach_career_mean",
        "aerial_duels_won_per90_career_mean",
        "clean_sheet_rate_career_mean",
        "club_tier_step_change",
        "short_vs_long_pass_accuracy_gap_career_mean",
        "passing_volume_cv_observed",
    ]]