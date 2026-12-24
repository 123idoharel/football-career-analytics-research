def _get_numeric(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype="float64")


def _guarded_ratio(num, den, den_positive=True):
    out = _nan_series(num.index)
    if den_positive:
        mask = num.notna() & den.notna() & (den > 0)
    else:
        mask = num.notna() & den.notna() & (den != 0)
    out[mask] = num[mask] / den[mask]
    return out


def _guarded_log_ratio(num, den):
    out = _nan_series(num.index)
    mask = num.notna() & den.notna() & (num > 0) & (den > 0)
    out[mask] = np.log(num[mask] / den[mask])
    return out


def _guarded_log(x):
    out = _nan_series(x.index)
    mask = x.notna() & (x > 0)
    out[mask] = np.log(x[mask])
    return out


def _guarded_log1p(x):
    out = _nan_series(x.index)
    mask = x.notna() & (x >= 0)
    out[mask] = np.log1p(x[mask])
    return out


def _product(a, b, scale=1.0):
    out = _nan_series(a.index)
    mask = a.notna() & b.notna()
    out[mask] = a[mask] * (b[mask] / scale)
    return out


def _difference(a, b):
    out = _nan_series(a.index)
    mask = a.notna() & b.notna()
    out[mask] = a[mask] - b[mask]
    return out


def _build_feature(df, cols, builder):
    index = df.index
    if any(c not in df.columns for c in cols):
        return _nan_series(index)
    values = [_get_numeric(df, c) for c in cols]
    return builder(*values)


def compute_derived_features(df):
    index = df.index
    result = pd.DataFrame(index=index)

    result["log_valuation_momentum_season"] = _build_feature(
        df,
        ["mv_season_start_eur", "mv_season_end_eur"],
        lambda start, end: _guarded_log_ratio(end, start),
    )

    result["goals_minus_xg_per90"] = _build_feature(
        df,
        ["Goals per 90", "xG per 90"],
        _difference,
    )

    result["progressive_pass_share"] = _build_feature(
        df,
        ["Progressive passes per 90", "Passes per 90"],
        lambda prog, passes: _guarded_ratio(prog, passes, den_positive=True),
    )

    result["successful_dribbles_per90"] = _build_feature(
        df,
        ["Dribbles per 90", "Successful dribbles, %"],
        lambda vol, pct: _product(vol, pct, scale=100.0),
    )

    result["avg_xg_per_shot"] = _build_feature(
        df,
        ["xG per 90", "Shots per 90"],
        lambda xg, shots: _guarded_ratio(xg, shots, den_positive=True),
    )

    result["avg_xa_per_key_pass"] = _build_feature(
        df,
        ["xA per 90", "Key passes per 90"],
        lambda xa, kp: _guarded_ratio(xa, kp, den_positive=True),
    )

    result["log_injury_days_out"] = _build_feature(
        df,
        ["inj_days_out"],
        _guarded_log1p,
    )

    result["minutes_per_appearance"] = _build_feature(
        df,
        ["minutes", "matches"],
        lambda mins, matches: _guarded_ratio(mins, matches, den_positive=True),
    )

    result["offensive_duels_won_per90"] = _build_feature(
        df,
        ["Offensive duels per 90", "Offensive duels won, %"],
        lambda vol, pct: _product(vol, pct, scale=100.0),
    )

    result["log_mv_season_end"] = _build_feature(
        df,
        ["mv_season_end_eur"],
        _guarded_log,
    )

    return result