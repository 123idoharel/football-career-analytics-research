REQUIRED_COLUMNS = {
    "xg_per_box_touch": ["xG per 90", "Touches in box per 90"],
    "attacking_to_defensive_action_ratio": [
        "Successful attacking actions per 90",
        "Successful defensive actions per 90",
    ],
    "vertical_pass_share": ["Vertical passes per 90", "Passes per 90"],
    "shot_to_creation_orientation": ["Shots per 90", "Key passes per 90"],
    "padj_interception_pctrank_within_tier": ["PAdj Interceptions", "tier"],
    "long_pass_reception_share": [
        "Received long passes per 90",
        "Received passes per 90",
    ],
    "offensive_duel_win_pctrank_within_tier": ["Offensive duels won, %", "tier"],
}


def _to_numeric_series(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _safe_ratio(numerator, denominator):
    denominator = denominator.where(denominator > 0)
    return numerator / denominator


def _group_pct_rank(df, value_col, group_col):
    values = _to_numeric_series(df, value_col)
    tmp = pd.DataFrame({"value": values, "group": df[group_col]}, index=df.index)
    return tmp.groupby("group")["value"].rank(pct=True, na_option="keep")


def compute_derived_features(df):
    out = pd.DataFrame(index=df.index)

    def has_cols(name):
        return all(c in df.columns for c in REQUIRED_COLUMNS[name])

    # xg_per_box_touch
    if has_cols("xg_per_box_touch"):
        out["xg_per_box_touch"] = _safe_ratio(
            _to_numeric_series(df, "xG per 90"),
            _to_numeric_series(df, "Touches in box per 90"),
        )
    else:
        out["xg_per_box_touch"] = np.nan

    # attacking_to_defensive_action_ratio
    if has_cols("attacking_to_defensive_action_ratio"):
        out["attacking_to_defensive_action_ratio"] = _safe_ratio(
            _to_numeric_series(df, "Successful attacking actions per 90"),
            _to_numeric_series(df, "Successful defensive actions per 90"),
        )
    else:
        out["attacking_to_defensive_action_ratio"] = np.nan

    # vertical_pass_share
    if has_cols("vertical_pass_share"):
        out["vertical_pass_share"] = _safe_ratio(
            _to_numeric_series(df, "Vertical passes per 90"),
            _to_numeric_series(df, "Passes per 90"),
        )
    else:
        out["vertical_pass_share"] = np.nan

    # shot_to_creation_orientation
    if has_cols("shot_to_creation_orientation"):
        shots = _to_numeric_series(df, "Shots per 90")
        key_passes = _to_numeric_series(df, "Key passes per 90")
        out["shot_to_creation_orientation"] = _safe_ratio(
            shots, shots + key_passes
        )
    else:
        out["shot_to_creation_orientation"] = np.nan

    # padj_interception_pctrank_within_tier
    if has_cols("padj_interception_pctrank_within_tier"):
        out["padj_interception_pctrank_within_tier"] = _group_pct_rank(
            df, "PAdj Interceptions", "tier"
        )
    else:
        out["padj_interception_pctrank_within_tier"] = np.nan

    # long_pass_reception_share
    if has_cols("long_pass_reception_share"):
        out["long_pass_reception_share"] = _safe_ratio(
            _to_numeric_series(df, "Received long passes per 90"),
            _to_numeric_series(df, "Received passes per 90"),
        )
    else:
        out["long_pass_reception_share"] = np.nan

    # offensive_duel_win_pctrank_within_tier
    if has_cols("offensive_duel_win_pctrank_within_tier"):
        out["offensive_duel_win_pctrank_within_tier"] = _group_pct_rank(
            df, "Offensive duels won, %", "tier"
        )
    else:
        out["offensive_duel_win_pctrank_within_tier"] = np.nan

    return out