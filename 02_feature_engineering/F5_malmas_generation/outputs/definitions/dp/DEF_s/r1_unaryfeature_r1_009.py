def _numeric_column(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _missing_column(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _binary_threshold(values, threshold):
    flag = (values >= threshold).astype("float64")
    return flag.where(values.notna())


def _categorical_from_bins(values, labels, conditions):
    out = pd.Series(np.nan, index=values.index, dtype="object")
    for label, cond in zip(labels, conditions):
        out = out.mask(cond & values.notna(), label)
    return out


def derive_features(df):
    result = pd.DataFrame(index=df.index)

    # long_term_injury_flag
    if "inj_max_days" in df.columns:
        inj = _numeric_column(df, "inj_max_days")
        result["long_term_injury_flag"] = _binary_threshold(inj, 28)
    else:
        result["long_term_injury_flag"] = _missing_column(df)

    # height_band
    if "height" in df.columns:
        height = _numeric_column(df, "height")
        height = height.mask(height <= 0)
        result["height_band"] = _categorical_from_bins(
            height,
            labels=["short", "mid", "tall"],
            conditions=[
                height < 178,
                (height >= 178) & (height <= 186),
                height > 186,
            ],
        )
    else:
        result["height_band"] = pd.Series(np.nan, index=df.index, dtype="object")

    # aerial_workload_band
    if "Aerial duels per 90" in df.columns:
        aerial = _numeric_column(df, "Aerial duels per 90")
        result["aerial_workload_band"] = _categorical_from_bins(
            aerial,
            labels=["low", "medium", "high"],
            conditions=[
                aerial < 2.66,
                (aerial >= 2.66) & (aerial < 5.20),
                aerial >= 5.20,
            ],
        )
    else:
        result["aerial_workload_band"] = pd.Series(np.nan, index=df.index, dtype="object")

    # crossing_specialist_flag
    if "Crosses per 90" in df.columns:
        crosses = _numeric_column(df, "Crosses per 90")
        result["crossing_specialist_flag"] = _binary_threshold(crosses, 2.53)
    else:
        result["crossing_specialist_flag"] = _missing_column(df)

    # headed_goal_threat_flag
    if "Head goals per 90" in df.columns:
        head = _numeric_column(df, "Head goals per 90")
        result["headed_goal_threat_flag"] = (head > 0).astype("float64").where(head.notna())
    else:
        result["headed_goal_threat_flag"] = _missing_column(df)

    # log1p_xA_per_90
    if "xA per 90" in df.columns:
        xa = _numeric_column(df, "xA per 90")
        xa_valid = xa.where(xa > -1)
        result["log1p_xA_per_90"] = np.log1p(xa_valid)
    else:
        result["log1p_xA_per_90"] = _missing_column(df)

    return result