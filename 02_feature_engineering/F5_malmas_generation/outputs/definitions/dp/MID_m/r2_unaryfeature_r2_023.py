def _find_column(df, name):
    if name in df.columns:
        return name
    return None


def _numeric_series(df, name):
    col = _find_column(df, name)
    if col is None:
        return None
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _slot_columns(df, base):
    prefix = base + "_s"
    cols = []
    for c in df.columns:
        if isinstance(c, str) and c.startswith(prefix):
            suffix = c[len(prefix):]
            if suffix.isdigit():
                cols.append(c)
    return cols


def _safe_ratio(num, den, allow_negative=False):
    den = den.where(den.notna() & (den != 0)) if allow_negative else den.where(den.notna() & (den > 0))
    return num / den


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype=float)


def create_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # long_pass_share_s1
    long_passes = _numeric_series(df, "Long passes per 90_s1")
    passes = _numeric_series(df, "Passes per 90_s1")
    if long_passes is None or passes is None:
        out["long_pass_share_s1"] = _nan_series(df)
    else:
        out["long_pass_share_s1"] = _safe_ratio(long_passes, passes)

    # forward_pass_share_s1
    fwd_passes = _numeric_series(df, "Forward passes per 90_s1")
    if fwd_passes is None or passes is None:
        out["forward_pass_share_s1"] = _nan_series(df)
    else:
        out["forward_pass_share_s1"] = _safe_ratio(fwd_passes, passes)

    # carry_share_of_progression_s1
    prog_runs = _numeric_series(df, "Progressive runs per 90_s1")
    prog_passes = _numeric_series(df, "Progressive passes per 90_s1")
    if prog_runs is None or prog_passes is None:
        out["carry_share_of_progression_s1"] = _nan_series(df)
    else:
        total = prog_runs + prog_passes
        out["carry_share_of_progression_s1"] = _safe_ratio(prog_runs, total)

    # shot_assist_per_box_pass_s1
    shot_assists = _numeric_series(df, "Shot assists per 90_s1")
    box_passes = _numeric_series(df, "Passes to penalty area per 90_s1")
    if shot_assists is None or box_passes is None:
        out["shot_assist_per_box_pass_s1"] = _nan_series(df)
    else:
        out["shot_assist_per_box_pass_s1"] = _safe_ratio(shot_assists, box_passes, allow_negative=True)

    # on_target_shots_per90_s1
    shots = _numeric_series(df, "Shots per 90_s1")
    sot_pct = _numeric_series(df, "Shots on target, %_s1")
    if shots is None or sot_pct is None:
        out["on_target_shots_per90_s1"] = _nan_series(df)
    else:
        out["on_target_shots_per90_s1"] = shots * (sot_pct / 100.0)

    # interception_share_of_defensive_actions_s1
    interceptions = _numeric_series(df, "Interceptions per 90_s1")
    succ_def = _numeric_series(df, "Successful defensive actions per 90_s1")
    if interceptions is None or succ_def is None:
        out["interception_share_of_defensive_actions_s1"] = _nan_series(df)
    else:
        out["interception_share_of_defensive_actions_s1"] = _safe_ratio(interceptions, succ_def)

    # accurate_crosses_per90_s1
    crosses = _numeric_series(df, "Crosses per 90_s1")
    acc_pct = _numeric_series(df, "Accurate crosses, %_s1")
    if crosses is None or acc_pct is None:
        out["accurate_crosses_per90_s1"] = _nan_series(df)
    else:
        out["accurate_crosses_per90_s1"] = crosses * (acc_pct / 100.0)

    # attacking_actions_per_pass_s1
    att_actions = _numeric_series(df, "Successful attacking actions per 90_s1")
    if att_actions is None or passes is None:
        out["attacking_actions_per_pass_s1"] = _nan_series(df)
    else:
        out["attacking_actions_per_pass_s1"] = _safe_ratio(att_actions, passes)

    # aerial_duels_per90_mean (mean over observed slots)
    aerial_cols = _slot_columns(df, "Aerial duels per 90")
    if len(aerial_cols) == 0:
        out["aerial_duels_per90_mean"] = _nan_series(df)
    else:
        aerial = df[aerial_cols].apply(pd.to_numeric, errors="coerce").astype(float)
        out["aerial_duels_per90_mean"] = aerial.mean(axis=1, skipna=True)

    # long_pass_length_dispersion (sample std over observed slots, requires >= 2)
    length_cols = _slot_columns(df, "Average long pass length, m")
    if len(length_cols) == 0:
        out["long_pass_length_dispersion"] = _nan_series(df)
    else:
        lengths = df[length_cols].apply(pd.to_numeric, errors="coerce").astype(float)
        counts = lengths.notna().sum(axis=1)
        disp = lengths.std(axis=1, skipna=True, ddof=1)
        out["long_pass_length_dispersion"] = disp.where(counts >= 2)

    return out