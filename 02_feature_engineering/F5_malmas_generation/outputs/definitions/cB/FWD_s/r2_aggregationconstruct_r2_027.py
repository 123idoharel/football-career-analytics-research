def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _numeric_col(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _safe_divide(numerator, denominator):
    denominator = denominator.where(denominator != 0)
    return numerator / denominator


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype=float)


def derive_features(df):
    idx = df.index
    result = pd.DataFrame(index=idx)

    runs = "Progressive runs per 90"
    passes_prog = "Progressive passes per 90"
    ast = "Assists per 90"
    xa = "xA per 90"
    shot_ast = "Shot assists per 90"
    shots = "Shots per 90"
    inj = "inj_days_out"
    mins = "minutes"
    box_touch = "Touches in box per 90"
    recv = "Received passes per 90"
    fouls_suf = "Fouls suffered per 90"
    fouls_com = "Fouls per 90"
    def_duels = "Defensive duels per 90"
    def_pct = "Defensive duels won, %"
    deep = "Deep completions per 90"
    passes = "Passes per 90"

    specs = [
        (
            "progressive_run_share_of_progression",
            [runs, passes_prog],
            lambda v: _safe_divide(v[runs], v[runs] + v[passes_prog]),
        ),
        (
            "assists_over_expectation_per90",
            [ast, xa],
            lambda v: v[ast] - v[xa],
        ),
        (
            "service_dependence_on_shots",
            [shot_ast, shots],
            lambda v: _safe_divide(v[shot_ast], v[shots]).where(v[shots] > 0),
        ),
        (
            "injury_days_per_1000_minutes",
            [inj, mins],
            lambda v: (_safe_divide(v[inj], v[mins]) * 1000).where(v[mins] > 0),
        ),
        (
            "box_arrivals_per_received_pass",
            [box_touch, recv],
            lambda v: _safe_divide(v[box_touch], v[recv]).where(v[recv] > 0),
        ),
        (
            "net_fouls_drawn_share",
            [fouls_suf, fouls_com],
            lambda v: _safe_divide(
                v[fouls_suf] - v[fouls_com], v[fouls_suf] + v[fouls_com]
            ).where((v[fouls_suf] + v[fouls_com]) > 0),
        ),
        (
            "defensive_duel_success_volume",
            [def_duels, def_pct],
            lambda v: v[def_duels] * v[def_pct] / 100,
        ),
        (
            "deep_completion_share_of_passes",
            [deep, passes],
            lambda v: _safe_divide(v[deep], v[passes]).where(v[passes] > 0),
        ),
    ]

    for name, cols, fn in specs:
        if not _has_columns(df, cols):
            result[name] = _nan_series(idx)
            continue
        values = {c: _numeric_col(df, c) for c in cols}
        feature = fn(values)
        result[name] = pd.Series(feature, index=idx, dtype=float)

    return result