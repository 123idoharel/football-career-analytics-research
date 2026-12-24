def _numeric(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _safe_ratio(numerator, denominator):
    # Null where denominator is zero, negative, or missing
    denominator = denominator.where(denominator > 0)
    return numerator / denominator


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype="float64")


def _direct_play_share(df):
    cols = ["Long passes per 90", "Passes per 90"]
    if not _has_columns(df, cols):
        return _nan_series(df.index)
    return _safe_ratio(_numeric(df, "Long passes per 90"), _numeric(df, "Passes per 90"))


def _shot_assist_dependence(df):
    cols = ["Shot assists per 90", "Shots per 90"]
    if not _has_columns(df, cols):
        return _nan_series(df.index)
    return _safe_ratio(_numeric(df, "Shot assists per 90"), _numeric(df, "Shots per 90"))


def _attacking_duel_share(df):
    cols = ["Offensive duels per 90", "Duels per 90"]
    if not _has_columns(df, cols):
        return _nan_series(df.index)
    return _safe_ratio(_numeric(df, "Offensive duels per 90"), _numeric(df, "Duels per 90"))


def _deep_cross_route_share(df):
    cols = ["Deep completed crosses per 90", "Deep completions per 90"]
    if not _has_columns(df, cols):
        return _nan_series(df.index)
    crosses = _numeric(df, "Deep completed crosses per 90")
    completions = _numeric(df, "Deep completions per 90")
    total = crosses + completions  # NaN propagates: missing stays missing
    return _safe_ratio(crosses, total)


def _progressive_vs_general_accuracy_gap(df):
    cols = ["Accurate progressive passes, %", "Accurate passes, %"]
    if not _has_columns(df, cols):
        return _nan_series(df.index)
    return _numeric(df, "Accurate progressive passes, %") - _numeric(df, "Accurate passes, %")


def _accurate_crosses_per_90(df):
    cols = ["Crosses per 90", "Accurate crosses, %"]
    if not _has_columns(df, cols):
        return _nan_series(df.index)
    return _numeric(df, "Crosses per 90") * _numeric(df, "Accurate crosses, %") / 100


def _box_touch_to_shot_conversion(df):
    cols = ["Shots per 90", "Touches in box per 90"]
    if not _has_columns(df, cols):
        return _nan_series(df.index)
    return _safe_ratio(_numeric(df, "Shots per 90"), _numeric(df, "Touches in box per 90"))


def _goals_per_90_pct_rank_within_tier(df):
    if not _has_columns(df, ["Goals per 90"]):
        return _nan_series(df.index)
    goals = _numeric(df, "Goals per 90")
    if "tier" not in df.columns:
        # Tier grouping unavailable; fall back to whole-sample percentile rank
        return goals.rank(pct=True)
    ranked = goals.groupby(df["tier"]).rank(pct=True)
    return ranked.reindex(df.index)


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["direct_play_share"] = _direct_play_share(df)
    out["shot_assist_dependence"] = _shot_assist_dependence(df)
    out["attacking_duel_share"] = _attacking_duel_share(df)
    out["deep_cross_route_share"] = _deep_cross_route_share(df)
    out["progressive_vs_general_accuracy_gap"] = _progressive_vs_general_accuracy_gap(df)
    out["accurate_crosses_per_90"] = _accurate_crosses_per_90(df)
    out["box_touch_to_shot_conversion"] = _box_touch_to_shot_conversion(df)
    out["goals_per_90_pct_rank_within_tier"] = _goals_per_90_pct_rank_within_tier(df)
    return out