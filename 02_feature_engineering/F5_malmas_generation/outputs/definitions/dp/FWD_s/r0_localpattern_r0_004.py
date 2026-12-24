def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _nan_series(df, name):
    return pd.Series(np.nan, index=df.index, name=name, dtype=float)


def _goal_drought_flag_s1(df):
    name = "goal_drought_flag_s1"
    required = ["Goal conversion, %", "Shots per 90"]
    if not _has_columns(df, required):
        return _nan_series(df, name)
    conv = pd.to_numeric(df["Goal conversion, %"], errors="coerce")
    shots = pd.to_numeric(df["Shots per 90"], errors="coerce")
    has_shots = shots > 0
    out = ((conv == 0) & has_shots).astype(float)
    valid = conv.notna() & shots.notna() & has_shots
    out = out.where(valid, np.nan)
    out.name = name
    return out


def _penalty_taker_role_flag_s1(df):
    name = "penalty_taker_role_flag_s1"
    required = ["Penalties taken"]
    if not _has_columns(df, required):
        return _nan_series(df, name)
    pen = pd.to_numeric(df["Penalties taken"], errors="coerce")
    out = (pen > 0).astype(float)
    out = out.where(pen.notna(), np.nan)
    out.name = name
    return out


def _aerial_scoring_threat_flag_s1(df):
    name = "aerial_scoring_threat_flag_s1"
    required = ["Head goals per 90"]
    if not _has_columns(df, required):
        return _nan_series(df, name)
    head = pd.to_numeric(df["Head goals per 90"], errors="coerce")
    out = (head > 0).astype(float)
    out = out.where(head.notna(), np.nan)
    out.name = name
    return out


def _carry_threat_tail_band_s1(df):
    name = "carry_threat_tail_band_s1"
    required = ["Progressive runs per 90"]
    if not _has_columns(df, required):
        return _nan_series(df, name)
    x = pd.to_numeric(df["Progressive runs per 90"], errors="coerce")
    if x.notna().sum() == 0:
        return _nan_series(df, name)
    q50, q75, q95 = x.quantile([0.5, 0.75, 0.95]).values
    # Right-closed bands equivalent to pd.cut with edges [-inf, q50, q75, q95, inf],
    # computed by threshold comparison so tied quantiles do not raise errors.
    band = (x > q50).astype(float) + (x > q75).astype(float) + (x > q95).astype(float)
    out = band.where(x.notna(), np.nan)
    out.name = name
    return out


def _dribble_sample_thin_flag_s1(df):
    name = "dribble_sample_thin_flag_s1"
    required = ["Successful dribbles, %", "Dribbles per 90"]
    if not _has_columns(df, required):
        return _nan_series(df, name)
    pct = pd.to_numeric(df["Successful dribbles, %"], errors="coerce")
    dpn = pd.to_numeric(df["Dribbles per 90"], errors="coerce")
    out = (dpn < 1.0).astype(float)
    out = out.where(pct.notna() & dpn.notna(), np.nan)
    out.name = name
    return out


def derive_features(df):
    feature_funcs = [
        _goal_drought_flag_s1,
        _penalty_taker_role_flag_s1,
        _aerial_scoring_threat_flag_s1,
        _carry_threat_tail_band_s1,
        _dribble_sample_thin_flag_s1,
    ]
    results = [f(df) for f in feature_funcs]
    out = pd.concat(results, axis=1)
    out.index = df.index
    return out