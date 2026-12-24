def _get_numeric_column(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _threshold_flag(series, cond):
    flag = cond.astype("float64")
    return flag.where(series.notna())


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    prevented = _get_numeric_column(df, "Prevented goals per 90")
    out["prevention_underperformance_flag"] = _threshold_flag(prevented, prevented < 0)

    vert = _get_numeric_column(df, "Accurate vertical passes, %")
    out["vertical_pass_accuracy_shortfall"] = 100.0 - vert

    short = _get_numeric_column(df, "Accurate short / medium passes, %")
    failure = 100.0 - short
    valid = failure > 0
    log_vals = pd.Series(np.nan, index=df.index, dtype="float64")
    log_vals.loc[valid] = np.log(failure.loc[valid])
    out["short_pass_error_log"] = log_vals

    conceded = _get_numeric_column(df, "Conceded goals per 90")
    out["high_leak_regime_flag"] = _threshold_flag(conceded, conceded >= 2.0)

    inj = _get_numeric_column(df, "inj_max_days")
    out["long_layoff_injury_flag"] = _threshold_flag(inj, inj >= 60)

    return out