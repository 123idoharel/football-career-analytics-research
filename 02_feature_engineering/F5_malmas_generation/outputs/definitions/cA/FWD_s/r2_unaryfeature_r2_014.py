def _get_numeric_series(df, column):
    if column not in df.columns:
        return None
    return pd.to_numeric(df[column], errors="coerce")


def _logit_percentage(df, column):
    values = _get_numeric_series(df, column)
    if values is None:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    p = values / 100.0
    result = pd.Series(np.nan, index=df.index, dtype="float64")
    mask = p.notna() & (p > 0) & (p < 1)
    p_valid = p[mask]
    result[mask] = np.log(p_valid / (1.0 - p_valid))
    return result


def _log1p_nonnegative(df, column):
    values = _get_numeric_series(df, column)
    if values is None:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    result = pd.Series(np.nan, index=df.index, dtype="float64")
    mask = values.notna() & (values > -1)
    result[mask] = np.log1p(values[mask])
    return result


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    out["logit_goal_conversion"] = _logit_percentage(df, "Goal conversion, %")
    out["logit_shots_on_target"] = _logit_percentage(df, "Shots on target, %")
    out["logit_aerial_duels_won"] = _logit_percentage(df, "Aerial duels won, %")

    out["log1p_through_passes_per_90"] = _log1p_nonnegative(df, "Through passes per 90")
    out["log1p_progressive_runs_per_90"] = _log1p_nonnegative(df, "Progressive runs per 90")
    out["log1p_deep_completions_per_90"] = _log1p_nonnegative(df, "Deep completions per 90")
    out["log1p_inj_max_days"] = _log1p_nonnegative(df, "inj_max_days")

    return out