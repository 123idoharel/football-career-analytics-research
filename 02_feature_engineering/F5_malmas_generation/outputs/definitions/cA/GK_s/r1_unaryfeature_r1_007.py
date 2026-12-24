def _safe_numeric(df, col):
    if col not in df.columns:
        raise KeyError(f"Required base column '{col}' is missing from the input DataFrame.")
    return pd.to_numeric(df[col], errors="coerce")


def derive_features(df):
    required_cols = [
        "Save rate, %",
        "age",
        "Accurate passes, %",
        "Accurate long passes, %",
        "minutes",
        "inj_days_out",
        "Prevented goals per 90",
    ]
    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        raise KeyError(f"Missing required base columns: {missing}")

    out = pd.DataFrame(index=df.index)

    # save_rate_log_odds
    save_rate = _safe_numeric(df, "Save rate, %")
    p = save_rate / 100.0
    valid_p = p.where((p > 0) & (p < 1))
    out["save_rate_log_odds"] = np.log(valid_p / (1.0 - valid_p))

    # gk_age_peak_distance
    age = _safe_numeric(df, "age")
    out["gk_age_peak_distance"] = (age - 28).abs()

    # pass_error_rate
    acc_pass = _safe_numeric(df, "Accurate passes, %")
    out["pass_error_rate"] = 100.0 - acc_pass

    # long_pass_error_rate
    acc_long = _safe_numeric(df, "Accurate long passes, %")
    out["long_pass_error_rate"] = 100.0 - acc_long

    # log1p_minutes_played
    minutes = _safe_numeric(df, "minutes")
    minutes_valid = minutes.where(minutes >= 0)
    out["log1p_minutes_played"] = np.log1p(minutes_valid)

    # log1p_injury_days_out
    inj = _safe_numeric(df, "inj_days_out")
    inj_valid = inj.where(inj >= 0)
    out["log1p_injury_days_out"] = np.log1p(inj_valid)

    # prevented_goals_asinh
    prevented = _safe_numeric(df, "Prevented goals per 90")
    out["prevented_goals_asinh"] = np.arcsinh(prevented)

    return out