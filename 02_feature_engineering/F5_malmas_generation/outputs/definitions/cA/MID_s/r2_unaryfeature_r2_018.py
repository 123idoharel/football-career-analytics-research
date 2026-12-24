def _numeric_column(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _nan_series(df, name):
    return pd.Series(np.nan, index=df.index, name=name, dtype="float64")


def _nan_object_series(df, name):
    return pd.Series(np.nan, index=df.index, name=name, dtype="object")


def _band_series(values, name, rules):
    out = pd.Series(np.nan, index=values.index, name=name, dtype="object")
    valid = values.notna()
    for label, lower, upper, lower_inclusive, upper_inclusive in rules:
        mask = valid.copy()
        if lower is not None:
            mask &= (values >= lower) if lower_inclusive else (values > lower)
        if upper is not None:
            mask &= (values <= upper) if upper_inclusive else (values < upper)
        out.loc[mask] = label
    return out


def build_derived_features(df):
    result = pd.DataFrame(index=df.index)

    # minutes_per_appearance
    minutes = _numeric_column(df, "minutes")
    matches = _numeric_column(df, "matches")
    if minutes is None or matches is None:
        result["minutes_per_appearance"] = _nan_series(df, "minutes_per_appearance")
    else:
        valid = minutes.notna() & matches.notna() & (matches > 0)
        values = pd.Series(np.nan, index=df.index, dtype="float64")
        values.loc[valid] = minutes.loc[valid] / matches.loc[valid]
        result["minutes_per_appearance"] = values.rename("minutes_per_appearance")

    # key_pass_creation_band
    kp = _numeric_column(df, "Key passes per 90")
    if kp is None:
        result["key_pass_creation_band"] = _nan_object_series(df, "key_pass_creation_band")
    else:
        result["key_pass_creation_band"] = _band_series(
            kp,
            "key_pass_creation_band",
            [
                ("<0.15", None, 0.15, False, False),
                ("0.15-0.30", 0.15, 0.30, True, False),
                ("0.30-0.50", 0.30, 0.50, True, False),
                (">=0.50", 0.50, None, True, False),
            ],
        )

    # valuation_momentum_log_ratio
    mv_start = _numeric_column(df, "mv_start_eur")
    mv_end = _numeric_column(df, "mv_end_eur")
    if mv_start is None or mv_end is None:
        result["valuation_momentum_log_ratio"] = _nan_series(df, "valuation_momentum_log_ratio")
    else:
        valid = mv_start.notna() & mv_end.notna() & (mv_start > 0) & (mv_end > 0)
        values = pd.Series(np.nan, index=df.index, dtype="float64")
        values.loc[valid] = np.log(mv_end.loc[valid] / mv_start.loc[valid])
        result["valuation_momentum_log_ratio"] = values.rename("valuation_momentum_log_ratio")

    # possession_hub_band
    rp = _numeric_column(df, "Received passes per 90")
    if rp is None:
        result["possession_hub_band"] = _nan_object_series(df, "possession_hub_band")
    else:
        result["possession_hub_band"] = _band_series(
            rp,
            "possession_hub_band",
            [
                ("<15", None, 15, False, False),
                ("15-25", 15, 25, True, False),
                ("25-35", 25, 35, True, False),
                (">=35", 35, None, True, False),
            ],
        )

    # card_discipline_band
    yc = _numeric_column(df, "Yellow cards per 90")
    if yc is None:
        result["card_discipline_band"] = _nan_object_series(df, "card_discipline_band")
    else:
        result["card_discipline_band"] = _band_series(
            yc,
            "card_discipline_band",
            [
                ("0", 0, 0, True, True),
                (">0 and <0.15", 0, 0.15, False, False),
                ("0.15-0.30", 0.15, 0.30, True, False),
                (">=0.30", 0.30, None, True, False),
            ],
        )

    # dribble_volume_band
    dr = _numeric_column(df, "Dribbles per 90")
    if dr is None:
        result["dribble_volume_band"] = _nan_object_series(df, "dribble_volume_band")
    else:
        result["dribble_volume_band"] = _band_series(
            dr,
            "dribble_volume_band",
            [
                ("<1.5", None, 1.5, False, False),
                ("1.5-3.0", 1.5, 3.0, True, False),
                ("3.0-5.0", 3.0, 5.0, True, False),
                (">=5.0", 5.0, None, True, False),
            ],
        )

    return result