def _numeric_column(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _binary_flag(series, condition):
    flag = condition.astype(float)
    flag[series.isna()] = np.nan
    return flag


def build_derived_features(df):
    specs = [
        ("minutes", "low_minutes_sample_flag", lambda s: s < 900),
        ("inj_max_days", "long_layoff_flag", lambda s: s >= 60),
        ("inj_count", "recurrent_injury_flag", lambda s: s >= 3),
        ("tier", "top_division_flag", lambda s: s == 1),
        ("club_tier", "elite_club_flag", lambda s: s == 1),
        ("age", "prime_age_flag", lambda s: s.between(24, 28)),
        ("Goals per 90", "no_goal_output_flag", lambda s: s == 0),
        ("height", "tall_midfielder_flag", lambda s: s >= 185),
    ]

    out = pd.DataFrame(index=df.index)

    for base_col, feature_name, condition_fn in specs:
        if base_col not in df.columns:
            continue
        series = _numeric_column(df, base_col)
        condition = condition_fn(series).fillna(False).astype(bool)
        out[feature_name] = _binary_flag(series, condition)

    return out