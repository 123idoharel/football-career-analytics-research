def _safe_col(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce")
    return None


def _check_columns(df, required):
    missing = [c for c in required if c not in df.columns]
    return missing


def _slot_mean(df, pairs, fn):
    """Apply fn per slot pair; return row-wise mean over observed (non-NaN) values."""
    frames = []
    for a, b in pairs:
        sa = _safe_col(df, a)
        sb = _safe_col(df, b)
        if sa is None or sb is None:
            continue
        frames.append(fn(sa, sb))
    if not frames:
        return pd.Series(np.nan, index=df.index, dtype=float)
    stacked = pd.concat(frames, axis=1)
    return stacked.mean(axis=1, skipna=True)


def _log1p_slot_mean(df, cols):
    frames = []
    for c in cols:
        s = _safe_col(df, c)
        if s is None:
            continue
        s = s.where(s >= 0)
        frames.append(np.log1p(s))
    if not frames:
        return pd.Series(np.nan, index=df.index, dtype=float)
    stacked = pd.concat(frames, axis=1)
    return stacked.mean(axis=1, skipna=True)


def compute_derived_features(df):
    out = pd.DataFrame(index=df.index)
    slots = ["s1", "s2", "s3", "s4", "s5"]

    # 1. interception_share_of_defensive_actions_mean
    req = []
    for s in slots:
        req += [f"PAdj Interceptions_{s}", f"Successful defensive actions per 90_{s}"]
    if not _check_columns(df, req):
        def ratio_int(a, b):
            denom = b.where(b != 0)
            return a / denom
        pairs = [(f"PAdj Interceptions_{s}", f"Successful defensive actions per 90_{s}") for s in slots]
        out["interception_share_of_defensive_actions_mean"] = _slot_mean(df, pairs, ratio_int)
    else:
        out["interception_share_of_defensive_actions_mean"] = np.nan

    # 2. effective_long_passes_per90_mean
    req = []
    for s in slots:
        req += [f"Long passes per 90_{s}", f"Accurate long passes, %_{s}"]
    if not _check_columns(df, req):
        pairs = [(f"Long passes per 90_{s}", f"Accurate long passes, %_{s}") for s in slots]
        out["effective_long_passes_per90_mean"] = _slot_mean(
            df, pairs, lambda a, b: a * b / 100.0)
    else:
        out["effective_long_passes_per90_mean"] = np.nan

    # 3. elite_defensive_duel_seasons_count
    req = [f"Defensive duels won, %_{s}" for s in slots]
    if not _check_columns(df, req):
        cols = [_safe_col(df, c) for c in req]
        flags = pd.concat([(c >= 70).astype(float).where(c.notna()) for c in cols], axis=1)
        out["elite_defensive_duel_seasons_count"] = flags.sum(axis=1, min_count=1)
    else:
        out["elite_defensive_duel_seasons_count"] = np.nan

    # 4. foul_rate_per_defensive_duel_mean
    req = []
    for s in slots:
        req += [f"Fouls per 90_{s}", f"Defensive duels per 90_{s}"]
    if not _check_columns(df, req):
        pairs = [(f"Fouls per 90_{s}", f"Defensive duels per 90_{s}") for s in slots]
        out["foul_rate_per_defensive_duel_mean"] = _slot_mean(
            df, pairs, lambda a, b: a / b.where(b != 0))
    else:
        out["foul_rate_per_defensive_duel_mean"] = np.nan

    # 5. shot_blocking_log1p_mean
    req = [f"Shots blocked per 90_{s}" for s in slots]
    if not _check_columns(df, req):
        out["shot_blocking_log1p_mean"] = _log1p_slot_mean(df, req)
    else:
        out["shot_blocking_log1p_mean"] = np.nan

    # 6. long_ball_share_mean
    req = []
    for s in slots:
        req += [f"Long passes per 90_{s}", f"Passes per 90_{s}"]
    if not _check_columns(df, req):
        pairs = [(f"Long passes per 90_{s}", f"Passes per 90_{s}") for s in slots]
        out["long_ball_share_mean"] = _slot_mean(
            df, pairs, lambda a, b: a / b.where(b != 0))
    else:
        out["long_ball_share_mean"] = np.nan

    # 7. effective_crosses_per90_mean
    req = []
    for s in slots:
        req += [f"Crosses per 90_{s}", f"Accurate crosses, %_{s}"]
    if not _check_columns(df, req):
        pairs = [(f"Crosses per 90_{s}", f"Accurate crosses, %_{s}") for s in slots]
        out["effective_crosses_per90_mean"] = _slot_mean(
            df, pairs, lambda a, b: a * b / 100.0)
    else:
        out["effective_crosses_per90_mean"] = np.nan

    # 8. progressive_runs_log1p_mean
    req = [f"Progressive runs per 90_{s}" for s in slots]
    if not _check_columns(df, req):
        out["progressive_runs_log1p_mean"] = _log1p_slot_mean(df, req)
    else:
        out["progressive_runs_log1p_mean"] = np.nan

    # 9. pass_length_standardised_s1
    col = "Average pass length, m_s1"
    if col in df.columns:
        s = pd.to_numeric(df[col], errors="coerce")
        out["pass_length_standardised_s1"] = (s - 20.99) / 2.30
    else:
        out["pass_length_standardised_s1"] = np.nan

    return out