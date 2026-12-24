def _get_series(df, col):
    if col not in df.columns:
        raise ValueError(f"Missing required base column: '{col}'")
    return pd.to_numeric(df[col], errors="coerce")


def compute_derived_features(df):
    required = [
        "Aerial duels won, %",
        "Head goals per 90",
        "Key passes per 90",
        "Shots blocked per 90",
        "Non-penalty goals per 90",
        "Accurate back passes, %",
    ]
    missing_cols = [c for c in required if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing required base columns: {missing_cols}")

    out = pd.DataFrame(index=df.index)

    aerial = _get_series(df, "Aerial duels won, %")
    out["aerial_dominance_flag"] = np.where(
        aerial.isna(), np.nan, (aerial >= 60).astype(float)
    )

    head = _get_series(df, "Head goals per 90")
    out["has_scored_header"] = np.where(
        head.isna(), np.nan, (head > 0).astype(float)
    )

    key_passes = _get_series(df, "Key passes per 90")
    out["log1p_key_passes_per_90"] = np.log1p(key_passes.where(key_passes >= 0))

    blocked = _get_series(df, "Shots blocked per 90")
    out["log1p_shots_blocked_per_90"] = np.log1p(blocked.where(blocked >= 0))

    non_pen = _get_series(df, "Non-penalty goals per 90")
    out["has_scored_non_penalty"] = np.where(
        non_pen.isna(), np.nan, (non_pen > 0).astype(float)
    )

    back_pass = _get_series(df, "Accurate back passes, %")
    out["back_pass_error_share"] = 100 - back_pass

    return out[[
        "aerial_dominance_flag",
        "has_scored_header",
        "log1p_key_passes_per_90",
        "log1p_shots_blocked_per_90",
        "has_scored_non_penalty",
        "back_pass_error_share",
    ]]