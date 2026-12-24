def _numeric_column(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _nan_series(df, name):
    return pd.Series(np.nan, index=df.index, name=name, dtype="float64")


def _ordinal_band(s, edges):
    # edges are the lower bounds of bands 1..n; band 0 starts at -inf
    bins = [-np.inf] + list(edges) + [np.inf]
    out = pd.cut(s, bins=bins, labels=False, right=False)
    return out.astype("float64")


def _binary_flag(s, threshold):
    out = (s >= threshold).astype("float64")
    return out.where(s.notna())


def build_derived_features(df):
    features = {}

    # log10_mv_start_eur
    name = "log10_mv_start_eur"
    s = _numeric_column(df, "mv_start_eur")
    if s is None:
        features[name] = _nan_series(df, name)
    else:
        features[name] = np.log10(s.where(s > 0))

    # regular_starter_flag
    name = "regular_starter_flag"
    s = _numeric_column(df, "minutes")
    if s is None:
        features[name] = _nan_series(df, name)
    else:
        features[name] = _binary_flag(s, 1800)

    # log1p_inj_days_out
    name = "log1p_inj_days_out"
    s = _numeric_column(df, "inj_days_out")
    if s is None:
        features[name] = _nan_series(df, name)
    else:
        features[name] = np.log1p(s.where(s >= 0))

    # early_career_flag
    name = "early_career_flag"
    s = _numeric_column(df, "age")
    if s is None:
        features[name] = _nan_series(df, name)
    else:
        features[name] = (s <= 21).astype("float64").where(s.notna())

    # box_pass_accuracy_band
    name = "box_pass_accuracy_band"
    s = _numeric_column(df, "Accurate passes to penalty area, %")
    if s is None:
        features[name] = _nan_series(df, name)
    else:
        features[name] = _ordinal_band(s, [40, 60, 75])

    # progressive_pass_accuracy_band
    name = "progressive_pass_accuracy_band"
    s = _numeric_column(df, "Accurate progressive passes, %")
    if s is None:
        features[name] = _nan_series(df, name)
    else:
        features[name] = _ordinal_band(s, [70, 80, 88])

    # dribble_success_band
    name = "dribble_success_band"
    s = _numeric_column(df, "Successful dribbles, %")
    if s is None:
        features[name] = _nan_series(df, name)
    else:
        features[name] = _ordinal_band(s, [45, 55, 65])

    # shot_on_target_band
    name = "shot_on_target_band"
    s = _numeric_column(df, "Shots on target, %")
    if s is None:
        features[name] = _nan_series(df, name)
    else:
        features[name] = _ordinal_band(s, [25, 40])

    # high_card_rate_flag
    name = "high_card_rate_flag"
    s = _numeric_column(df, "Yellow cards per 90")
    if s is None:
        features[name] = _nan_series(df, name)
    else:
        features[name] = _binary_flag(s, 0.3)

    # log1p_passes_to_penalty_area_per_90
    name = "log1p_passes_to_penalty_area_per_90"
    s = _numeric_column(df, "Passes to penalty area per 90")
    if s is None:
        features[name] = _nan_series(df, name)
    else:
        features[name] = np.log1p(s.where(s >= 0))

    return pd.DataFrame(features, index=df.index)