def _get_numeric(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce")


def _get_raw(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="object")
    return df[col]


def _binary_flag(series, predicate):
    out = pd.Series(np.nan, index=series.index, dtype="float64")
    valid = series.notna()
    out.loc[valid] = predicate(series[valid]).astype("float64")
    return out


def derive_forward_features(df):
    result = pd.DataFrame(index=df.index)

    # forward_role_group
    pos = _get_raw(df, "pos_primary")
    role_map = {
        "CF": "central",
        "LW": "wide",
        "RW": "wide",
        "LWF": "wide",
        "RWF": "wide",
    }
    pos_clean = pos.where(pos.isna(), pos.astype(str).str.strip().str.upper())
    role = pos_clean.map(role_map)
    result["forward_role_group"] = role.astype("object")

    # is_clinical_finisher
    conv = _get_numeric(df, "Goal conversion, %")
    result["is_clinical_finisher"] = _binary_flag(conv, lambda s: s >= 15)

    # duel_dominance_signed
    duels = _get_numeric(df, "Duels won, %")
    result["duel_dominance_signed"] = duels - 50

    # has_scored_headers
    head = _get_numeric(df, "Head goals per 90")
    result["has_scored_headers"] = _binary_flag(head, lambda s: s > 0)

    # long_pass_distance_band
    lp = _get_numeric(df, "Average long pass length, m")
    bands = pd.cut(
        lp,
        bins=[-np.inf, 15, 25, np.inf],
        labels=["short", "medium", "long"],
        right=False,
    )
    result["long_pass_distance_band"] = bands.astype("object")

    # log1p_shots_per_90
    shots = _get_numeric(df, "Shots per 90")
    shots = shots.where(shots >= 0)
    result["log1p_shots_per_90"] = np.log1p(shots)

    # is_aerial_volume_forward
    aerial = _get_numeric(df, "Aerial duels per 90")
    result["is_aerial_volume_forward"] = _binary_flag(aerial, lambda s: s >= 5)

    return result