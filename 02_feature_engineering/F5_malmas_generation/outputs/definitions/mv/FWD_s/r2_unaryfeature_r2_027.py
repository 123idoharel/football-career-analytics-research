_FEATURE_SOURCES = {
    "assists_minus_xa_per_90": ["Assists per 90", "xA per 90"],
    "head_goal_share": ["Head goals per 90", "Goals per 90"],
    "target_involvement_ratio": ["Received long passes per 90", "Received passes per 90"],
    "deep_cross_share": ["Deep completed crosses per 90", "Crosses per 90"],
    "penetrative_pass_volume": ["Passes to penalty area per 90", "Accurate passes to penalty area, %"],
    "successful_dribbles_per90": ["Dribbles per 90", "Successful dribbles, %"],
    "attacking_actions_per_box_touch": ["Successful attacking actions per 90", "Touches in box per 90"],
    "pressing_defensive_actions_per90": ["PAdj Interceptions", "PAdj Sliding tackles"],
}


def _get_numeric(df, col, index):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce").reindex(index)


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype="float64")


def _safe_ratio(num, den):
    den_pos = den.where(den > 0)
    return num / den_pos


def compute_derived_features(df):
    index = df.index
    out = pd.DataFrame(index=index)

    all_base = sorted({c for cols in _FEATURE_SOURCES.values() for c in cols})
    missing = [c for c in all_base if c not in df.columns]

    def col(name):
        return _get_numeric(df, name, index)

    if "Assists per 90" in df.columns and "xA per 90" in df.columns:
        out["assists_minus_xa_per_90"] = col("Assists per 90") - col("xA per 90")
    else:
        out["assists_minus_xa_per_90"] = _nan_series(index)

    if "Head goals per 90" in df.columns and "Goals per 90" in df.columns:
        out["head_goal_share"] = _safe_ratio(col("Head goals per 90"), col("Goals per 90"))
    else:
        out["head_goal_share"] = _nan_series(index)

    if "Received long passes per 90" in df.columns and "Received passes per 90" in df.columns:
        out["target_involvement_ratio"] = _safe_ratio(
            col("Received long passes per 90"), col("Received passes per 90")
        )
    else:
        out["target_involvement_ratio"] = _nan_series(index)

    if "Deep completed crosses per 90" in df.columns and "Crosses per 90" in df.columns:
        out["deep_cross_share"] = _safe_ratio(
            col("Deep completed crosses per 90"), col("Crosses per 90")
        )
    else:
        out["deep_cross_share"] = _nan_series(index)

    if "Passes to penalty area per 90" in df.columns and "Accurate passes to penalty area, %" in df.columns:
        out["penetrative_pass_volume"] = (
            col("Passes to penalty area per 90") * col("Accurate passes to penalty area, %") / 100.0
        )
    else:
        out["penetrative_pass_volume"] = _nan_series(index)

    if "Dribbles per 90" in df.columns and "Successful dribbles, %" in df.columns:
        out["successful_dribbles_per90"] = (
            col("Dribbles per 90") * col("Successful dribbles, %") / 100.0
        )
    else:
        out["successful_dribbles_per90"] = _nan_series(index)

    if "Successful attacking actions per 90" in df.columns and "Touches in box per 90" in df.columns:
        out["attacking_actions_per_box_touch"] = _safe_ratio(
            col("Successful attacking actions per 90"), col("Touches in box per 90")
        )
    else:
        out["attacking_actions_per_box_touch"] = _nan_series(index)

    if "PAdj Interceptions" in df.columns and "PAdj Sliding tackles" in df.columns:
        out["pressing_defensive_actions_per90"] = (
            col("PAdj Interceptions") + col("PAdj Sliding tackles")
        )
    else:
        out["pressing_defensive_actions_per90"] = _nan_series(index)

    out = out.astype("float64")
    return out


def derive_features(df):
    return compute_derived_features(df)