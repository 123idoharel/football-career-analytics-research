_BALL_WINNING_COLS = [
    "Interceptions per 90",
    "Sliding tackles per 90",
    "Shots blocked per 90",
    "Defensive duels per 90",
]

# Development-frame 95th percentile thresholds. If development-frame values are
# available, assign them here as {column: threshold}. Otherwise they are
# estimated from the input frame at call time.
DEV_THRESHOLDS = {}


def _numeric_column(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _safe_divide(numerator, denominator, min_exclusive=0.0):
    valid = numerator.notna() & denominator.notna() & (denominator > min_exclusive)
    result = pd.Series(np.nan, index=numerator.index, dtype="float64")
    result.loc[valid] = numerator.loc[valid] / denominator.loc[valid]
    return result


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # ball_winning_tail_breadth_count
    bw = {c: _numeric_column(df, c) for c in _BALL_WINNING_COLS}
    bw_complete = pd.Series(True, index=df.index)
    for c in _BALL_WINNING_COLS:
        bw_complete &= bw[c].notna()
    count = pd.Series(0.0, index=df.index, dtype="float64")
    for c in _BALL_WINNING_COLS:
        if c in DEV_THRESHOLDS:
            thr = DEV_THRESHOLDS[c]
        else:
            thr = bw[c].dropna().quantile(0.95) if bw[c].notna().any() else np.nan
        if pd.notna(thr):
            count += (bw[c] > thr).astype("float64")
        else:
            bw_complete &= False
    out["ball_winning_tail_breadth_count"] = count.where(bw_complete, np.nan)

    # carry_share_of_progression
    runs = _numeric_column(df, "Progressive runs per 90")
    passes = _numeric_column(df, "Progressive passes per 90")
    out["carry_share_of_progression"] = _safe_divide(runs, runs + passes)

    # interception_share_of_defensive_output
    interceptions = _numeric_column(df, "Interceptions per 90")
    successful_def = _numeric_column(df, "Successful defensive actions per 90")
    out["interception_share_of_defensive_output"] = _safe_divide(interceptions, successful_def)

    # successful_dribbles_per_90_effective
    dribbles = _numeric_column(df, "Dribbles per 90")
    dribble_pct = _numeric_column(df, "Successful dribbles, %")
    out["successful_dribbles_per_90_effective"] = dribbles * (dribble_pct / 100.0)

    # average_shot_quality
    shots = _numeric_column(df, "Shots per 90")
    xg = _numeric_column(df, "xG per 90")
    out["average_shot_quality"] = _safe_divide(xg, shots)

    # accurate_penalty_area_passes_per_90_effective
    pen_passes = _numeric_column(df, "Passes to penalty area per 90")
    pen_acc_pct = _numeric_column(df, "Accurate passes to penalty area, %")
    out["accurate_penalty_area_passes_per_90_effective"] = pen_passes * (pen_acc_pct / 100.0)

    # aerial_wins_per_90_effective
    aerial = _numeric_column(df, "Aerial duels per 90")
    aerial_pct = _numeric_column(df, "Aerial duels won, %")
    out["aerial_wins_per_90_effective"] = aerial * (aerial_pct / 100.0)

    # long_pass_share_of_passing
    long_passes = _numeric_column(df, "Long passes per 90")
    passes_total = _numeric_column(df, "Passes per 90")
    out["long_pass_share_of_passing"] = _safe_divide(long_passes, passes_total)

    return out