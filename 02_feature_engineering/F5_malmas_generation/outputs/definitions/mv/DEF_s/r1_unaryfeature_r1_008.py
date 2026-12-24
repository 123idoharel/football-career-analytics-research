def _require_columns(df, cols):
    missing = [c for c in cols if c not in df.columns]
    if missing:
        raise KeyError(f"Missing required base columns: {missing}")


def _safe_numeric(series):
    return pd.to_numeric(series, errors="coerce")


def derive_features(df):
    base_cols = [
        "inj_days_out",
        "age",
        "minutes",
        "mv_season_start_eur",
        "Progressive runs per 90",
        "Accurate passes, %",
    ]
    _require_columns(df, base_cols)

    out = pd.DataFrame(index=df.index)

    inj = _safe_numeric(df["inj_days_out"])
    out["log1p_inj_days_out"] = np.log1p(inj.where(inj >= 0))

    age = _safe_numeric(df["age"])
    out["age_squared_distance_from_peak"] = (age - 27) ** 2

    minutes = _safe_numeric(df["minutes"])
    out["log1p_minutes_played"] = np.log1p(minutes.where(minutes >= 0))

    mv = df["mv_season_start_eur"]
    out["season_start_valuation_observed_flag"] = mv.notna().astype(int)

    prog = _safe_numeric(df["Progressive runs per 90"])
    out["log1p_progressive_runs_per_90"] = np.log1p(prog.where(prog >= 0))

    acc = _safe_numeric(df["Accurate passes, %"])
    p = acc / 100.0
    valid = (p > 0) & (p < 1)
    out["logit_pass_completion_rate"] = np.where(
        valid, np.log(p / (1 - p)), np.nan
    )

    return out