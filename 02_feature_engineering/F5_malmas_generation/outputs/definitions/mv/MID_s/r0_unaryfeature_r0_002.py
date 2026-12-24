def _safe_numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _flag_from_condition(source, condition):
    flag = condition.astype(float)
    return flag.where(source.notna())


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype=float)


def derive_features(df):
    index = df.index
    out = pd.DataFrame(index=index)

    spec = {
        "log1p_inj_days_out": "inj_days_out",
        "age_distance_from_peak": "age",
        "log1p_minutes_played": "minutes",
        "is_top_two_tier_league": "tier",
        "is_top_quartile_club": "club_tier",
        "is_no_progressive_runs": "Progressive runs per 90",
        "season_start_valuation_missing": "mv_season_start_eur",
        "height_cm_valid": "height",
        "is_injury_prone_season": "inj_count",
    }

    for feature_name, base_col in spec.items():
        if base_col not in df.columns:
            out[feature_name] = _nan_series(index)

    if "inj_days_out" in df.columns:
        x = _safe_numeric(df, "inj_days_out")
        x = x.where(x > -1)
        out["log1p_inj_days_out"] = np.log1p(x)

    if "age" in df.columns:
        x = _safe_numeric(df, "age")
        out["age_distance_from_peak"] = (x - 26).abs()

    if "minutes" in df.columns:
        x = _safe_numeric(df, "minutes")
        x = x.where(x > -1)
        out["log1p_minutes_played"] = np.log1p(x)

    if "tier" in df.columns:
        x = _safe_numeric(df, "tier")
        out["is_top_two_tier_league"] = _flag_from_condition(x, x <= 2)

    if "club_tier" in df.columns:
        x = _safe_numeric(df, "club_tier")
        out["is_top_quartile_club"] = _flag_from_condition(x, x == 1)

    if "Progressive runs per 90" in df.columns:
        x = _safe_numeric(df, "Progressive runs per 90")
        out["is_no_progressive_runs"] = _flag_from_condition(x, x == 0)

    if "mv_season_start_eur" in df.columns:
        src = df["mv_season_start_eur"]
        out["season_start_valuation_missing"] = src.isnull().astype(float)

    if "height" in df.columns:
        x = _safe_numeric(df, "height")
        out["height_cm_valid"] = x.where(x > 0)

    if "inj_count" in df.columns:
        x = _safe_numeric(df, "inj_count")
        out["is_injury_prone_season"] = _flag_from_condition(x, x >= 2)

    out = out[list(spec.keys())]
    return out