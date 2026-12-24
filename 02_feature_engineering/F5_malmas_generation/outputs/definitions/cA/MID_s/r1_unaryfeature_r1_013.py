def _check_columns(df, required):
    missing = [c for c in required if c not in df.columns]
    return len(missing) == 0, missing


def _to_numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _band_categorical(values, conditions, labels):
    arr = np.select(conditions, labels, default="")
    out = pd.Series(arr, index=values.index, dtype=object)
    out[values.isna()] = np.nan
    out[out == ""] = np.nan
    return out


def _nan_series(df, name):
    return pd.Series(np.nan, index=df.index, name=name, dtype=object)


def _dribble_success_band(df):
    col = "Successful dribbles, %"
    x = _to_numeric(df, col)
    conds = [x < 40, (x >= 40) & (x < 50), (x >= 50) & (x < 60), x >= 60]
    labels = ["<40", "40-50", "50-60", ">=60"]
    return _band_categorical(x, conds, labels).rename("dribble_success_band")


def _injury_days_band(df):
    col = "inj_days_out"
    x = _to_numeric(df, col)
    conds = [x == 0, (x > 0) & (x <= 30), (x > 30) & (x <= 90), x > 90]
    labels = ["0", "1-30", "31-90", ">90"]
    return _band_categorical(x, conds, labels).rename("injury_days_band")


def _aerial_dominance_band(df):
    col = "Aerial duels won, %"
    x = _to_numeric(df, col)
    conds = [x < 30, (x >= 30) & (x < 45), (x >= 45) & (x < 55), x >= 55]
    labels = ["<30", "30-45", "45-55", ">=55"]
    return _band_categorical(x, conds, labels).rename("aerial_dominance_band")


def _box_pass_accuracy_zone(df):
    col = "Accurate passes to penalty area, %"
    x = _to_numeric(df, col)
    conds = [x < 40, (x >= 40) & (x < 55), (x >= 55) & (x < 70), x >= 70]
    labels = ["<40", "40-55", "55-70", ">=70"]
    return _band_categorical(x, conds, labels).rename("box_pass_accuracy_zone")


def _defensive_duel_band(df):
    col = "Defensive duels won, %"
    x = _to_numeric(df, col)
    conds = [x < 50, (x >= 50) & (x < 60), x >= 60]
    labels = ["<50", "50-60", ">=60"]
    return _band_categorical(x, conds, labels).rename("defensive_duel_band")


def _pass_completion_band(df):
    col = "Accurate passes, %"
    x = _to_numeric(df, col)
    conds = [x < 75, (x >= 75) & (x < 85), x >= 85]
    labels = ["<75", "75-85", ">=85"]
    return _band_categorical(x, conds, labels).rename("pass_completion_band")


def _log1p_accelerations_per90(df):
    col = "Accelerations per 90"
    x = _to_numeric(df, col)
    valid = x > -1
    out = pd.Series(np.nan, index=df.index, dtype=float, name="log1p_accelerations_per90")
    out[valid] = np.log1p(x[valid])
    return out


def _physical_stature_band(df):
    col = "height"
    x = _to_numeric(df, col)
    conds = [x < 175, (x >= 175) & (x < 185), x >= 185]
    labels = ["<175", "175-184", ">=185"]
    return _band_categorical(x, conds, labels).rename("physical_stature_band")


def _pass_range_band(df):
    col = "Average pass length, m"
    x = _to_numeric(df, col)
    conds = [x < 16, (x >= 16) & (x < 20), x >= 20]
    labels = ["<16", "16-20", ">=20"]
    return _band_categorical(x, conds, labels).rename("pass_range_band")


def _shot_accuracy_band(df):
    col = "Shots on target, %"
    x = _to_numeric(df, col)
    conds = [x < 25, (x >= 25) & (x < 40), x >= 40]
    labels = ["<25", "25-40", ">=40"]
    return _band_categorical(x, conds, labels).rename("shot_accuracy_band")


def _build_feature(df, base_col, builder, name, categorical):
    ok, _ = _check_columns(df, [base_col])
    if not ok:
        if categorical:
            return _nan_series(df, name)
        return pd.Series(np.nan, index=df.index, dtype=float, name=name)
    return builder(df)


def create_derived_features(df):
    specs = [
        ("Successful dribbles, %", _dribble_success_band, "dribble_success_band", True),
        ("inj_days_out", _injury_days_band, "injury_days_band", True),
        ("Aerial duels won, %", _aerial_dominance_band, "aerial_dominance_band", True),
        ("Accurate passes to penalty area, %", _box_pass_accuracy_zone, "box_pass_accuracy_zone", True),
        ("Defensive duels won, %", _defensive_duel_band, "defensive_duel_band", True),
        ("Accurate passes, %", _pass_completion_band, "pass_completion_band", True),
        ("Accelerations per 90", _log1p_accelerations_per90, "log1p_accelerations_per90", False),
        ("height", _physical_stature_band, "physical_stature_band", True),
        ("Average pass length, m", _pass_range_band, "pass_range_band", True),
        ("Shots on target, %", _shot_accuracy_band, "shot_accuracy_band", True),
    ]

    results = []
    for base_col, builder, name, categorical in specs:
        results.append(_build_feature(df, base_col, builder, name, categorical))

    out = pd.concat(results, axis=1)
    out.index = df.index
    return out