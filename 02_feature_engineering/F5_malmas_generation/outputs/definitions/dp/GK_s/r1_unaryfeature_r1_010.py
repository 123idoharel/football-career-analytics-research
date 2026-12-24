def _numeric_series(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype=float)


def _nan_object_series(index):
    return pd.Series(np.nan, index=index, dtype=object)


def _band(values, conditions, labels):
    out = _nan_object_series(values.index)
    for cond, label in zip(conditions, labels):
        out = out.mask(cond & values.notna(), label)
    return out


def _low_volume_flag(values, threshold):
    flag = _nan_series(values.index)
    valid = values.notna()
    flag[valid] = (values[valid] < threshold).astype(float)
    return flag


def _save_failure_rate_log(df):
    name = "save_failure_rate_log"
    col = "Save rate, %"
    if col not in df.columns:
        return name, _nan_series(df.index)
    save = _numeric_series(df, col)
    out = _nan_series(df.index)
    valid = save.notna() & (save <= 100)
    out[valid] = np.log1p(100.0 - save[valid])
    return name, out


def _shots_against_workload_band(df):
    name = "shots_against_workload_band"
    col = "Shots against per 90"
    if col not in df.columns:
        return name, _nan_object_series(df.index)
    v = _numeric_series(df, col)
    out = _band(
        v,
        [v < 3.0, (v >= 3.0) & (v < 6.0), v >= 6.0],
        ["light", "normal", "heavy"],
    )
    return name, out


def _long_pass_distribution_band(df):
    name = "long_pass_distribution_band"
    col = "Average long pass length, m"
    if col not in df.columns:
        return name, _nan_object_series(df.index)
    v = _numeric_series(df, col)
    out = _band(
        v,
        [v < 45, (v >= 45) & (v < 55), v >= 55],
        ["short_range", "mid_range", "long_range"],
    )
    return name, out


def _long_pass_low_volume_flag(df):
    name = "long_pass_low_volume_flag"
    col = "Long passes per 90"
    if col not in df.columns:
        return name, _nan_series(df.index)
    v = _numeric_series(df, col)
    return name, _low_volume_flag(v, 4.04)


def _aerial_low_volume_flag(df):
    name = "aerial_low_volume_flag"
    col = "Aerial duels per 90"
    if col not in df.columns:
        return name, _nan_series(df.index)
    v = _numeric_series(df, col)
    return name, _low_volume_flag(v, 0.16)


def _keeper_height_band(df):
    name = "keeper_height_band"
    col = "height"
    if col not in df.columns:
        return name, _nan_object_series(df.index)
    h = _numeric_series(df, col)
    valid = h > 0
    h = h.where(valid)
    out = _band(
        h,
        [h < 185, (h >= 185) & (h < 191), h >= 191],
        ["short", "standard", "tall"],
    )
    return name, out


def derive_features(df):
    builders = [
        _save_failure_rate_log,
        _shots_against_workload_band,
        _long_pass_distribution_band,
        _long_pass_low_volume_flag,
        _aerial_low_volume_flag,
        _keeper_height_band,
    ]
    data = {}
    for build in builders:
        name, series = build(df)
        data[name] = series
    return pd.DataFrame(data, index=df.index)