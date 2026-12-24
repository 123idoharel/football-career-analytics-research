def _numeric_series(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _numeric_block(df, cols):
    return pd.DataFrame({c: _numeric_series(df, c) for c in cols}, index=df.index)


def _save_rate_cv_observed(df):
    cols = [f"Save rate, %_s{k}" for k in range(1, 6)]
    vals = _numeric_block(df, cols)
    count = vals.notna().sum(axis=1)
    mean = vals.mean(axis=1, skipna=True)
    std = vals.std(axis=1, ddof=0, skipna=True)
    cv = std / mean.abs()
    mask = (count >= 2) & (mean != 0)
    return cv.where(mask)


def _shot_weighted_save_rate_observed(df):
    save_cols = [f"Save rate, %_s{k}" for k in range(1, 6)]
    shot_cols = [f"Shots against per 90_s{k}" for k in range(1, 6)]
    save = _numeric_block(df, save_cols)
    shots = _numeric_block(df, shot_cols)
    valid = save.notna() & shots.notna() & (shots > 0)
    num = (save.where(valid) * shots.where(valid)).sum(axis=1, min_count=1)
    den = shots.where(valid).sum(axis=1, min_count=1)
    return (num / den).where(den > 0)


def _observed_mean(df, cols):
    vals = _numeric_block(df, cols)
    return vals.mean(axis=1, skipna=True)


def _log1p_nonnegative(df, col):
    s = _numeric_series(df, col)
    return np.log1p(s.where(s >= 0))


def derive_goalkeeper_features(df):
    out = pd.DataFrame(index=df.index)

    out["save_rate_cv_observed"] = _save_rate_cv_observed(df)
    out["shot_weighted_save_rate_observed"] = _shot_weighted_save_rate_observed(df)

    out["clean_sheet_rate_observed_mean"] = _observed_mean(
        df, [f"clean_sheet_rate_s{k}" for k in range(1, 6)]
    )
    out["xg_against_per90_observed_mean"] = _observed_mean(
        df, [f"xG against per 90_s{k}" for k in range(1, 6)]
    )
    out["exits_per_90_observed_mean"] = _observed_mean(
        df, [f"Exits per 90_s{k}" for k in range(1, 6)]
    )
    out["accurate_long_passes_observed_mean"] = _observed_mean(
        df, [f"Accurate long passes, %_s{k}" for k in range(1, 6)]
    )
    out["average_long_pass_length_observed_mean"] = _observed_mean(
        df, [f"Average long pass length, m_s{k}" for k in range(1, 6)]
    )
    out["log1p_mv_start_eur_s1"] = _log1p_nonnegative(df, "mv_start_eur_s1")

    return out