REQUIRED_BASE_COLUMNS = [
    "Goals per 90",
    "xG per 90",
    "Progressive runs per 90",
    "Progressive passes per 90",
    "Head goals per 90",
]


def _check_required_columns(df, required_cols):
    missing = [col for col in required_cols if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required base columns: {missing}")


def _to_numeric_series(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _safe_divide(numerator, denominator):
    # Zero denominators become NaN so the division yields NaN without warnings.
    denominator = denominator.where(denominator != 0)
    return numerator / denominator


def build_defender_features(df):
    _check_required_columns(df, REQUIRED_BASE_COLUMNS)

    goals = _to_numeric_series(df, "Goals per 90")
    xg = _to_numeric_series(df, "xG per 90")
    prog_runs = _to_numeric_series(df, "Progressive runs per 90")
    prog_passes = _to_numeric_series(df, "Progressive passes per 90")
    head_goals = _to_numeric_series(df, "Head goals per 90")

    result = pd.DataFrame(index=df.index)

    # 1. Finishing residual: goals minus xG (NaN propagates automatically).
    result["def_goals_minus_xg_per90"] = goals - xg

    # 2. Carry share of progression: runs / (runs + passes); NaN where total is 0.
    total_progression = prog_runs + prog_passes
    result["def_carry_share_of_progression"] = _safe_divide(prog_runs, total_progression)

    # 3. Headed goal share: head goals / goals, only where goals > 0; else NaN.
    goals_positive = goals.where(goals > 0)
    result["def_headed_goal_share"] = _safe_divide(head_goals, goals_positive)

    # 4. Progressive run tail flag: 1 if runs > 2.314, 0 otherwise, NaN if input is NaN.
    # Note: the threshold 2.314 is used as specified in the transform.
    flag = (prog_runs > 2.314).astype(float)
    result["def_progressive_run_tail_flag"] = flag.where(prog_runs.notna())

    return result