def _get_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _safe_divide(numerator, denominator):
    safe_den = denominator.where(denominator != 0)
    return numerator / safe_den


def _product_pct(df, value_col, pct_col):
    v = _get_numeric(df, value_col)
    p = _get_numeric(df, pct_col)
    if v is None or p is None:
        return None
    return v * p / 100.0


def _injury_rate(df):
    inj = _get_numeric(df, "inj_days_out")
    mins = _get_numeric(df, "minutes")
    if inj is None or mins is None:
        return None
    valid_mins = mins.where(mins > 0)
    return inj / valid_mins * 1000.0


def _fouls_drawn_share(df):
    drawn = _get_numeric(df, "Fouls suffered per 90")
    committed = _get_numeric(df, "Fouls per 90")
    if drawn is None or committed is None:
        return None
    total = drawn + committed
    return _safe_divide(drawn, total.where(total > 0))


def _goals_per_shot_assist(df):
    goals = _get_numeric(df, "Goals per 90")
    sa = _get_numeric(df, "Shot assists per 90")
    if goals is None or sa is None:
        return None
    return _safe_divide(goals, sa.where(sa > 0))


def _received_to_distributed(df):
    rec = _get_numeric(df, "Received passes per 90")
    passes = _get_numeric(df, "Passes per 90")
    if rec is None or passes is None:
        return None
    return _safe_divide(rec, passes.where(passes > 0))


def _assist_overperformance(df):
    a = _get_numeric(df, "Assists per 90")
    xa = _get_numeric(df, "xA per 90")
    if a is None or xa is None:
        return None
    return a - xa


def create_derived_features(df):
    features = {
        "successful_passes_to_penalty_area_per90": _product_pct(
            df, "Passes to penalty area per 90", "Accurate passes to penalty area, %"
        ),
        "successful_progressive_passes_per90": _product_pct(
            df, "Progressive passes per 90", "Accurate progressive passes, %"
        ),
        "accurate_crosses_per90": _product_pct(
            df, "Crosses per 90", "Accurate crosses, %"
        ),
        "injury_days_per_1000_minutes": _injury_rate(df),
        "fouls_drawn_share": _fouls_drawn_share(df),
        "goals_per_shot_assist": _goals_per_shot_assist(df),
        "received_to_distributed_pass_ratio": _received_to_distributed(df),
        "assist_overperformance_per90": _assist_overperformance(df),
    }

    result = pd.DataFrame(index=df.index)
    for name, series in features.items():
        if series is None:
            result[name] = np.nan
        else:
            result[name] = pd.Series(series, index=df.index, dtype="float64")
    return result