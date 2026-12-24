def _get_numeric(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype("float64")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _slot_frame(df, pattern, slots=(1, 2, 3, 4, 5)):
    data = {f"s{k}": _get_numeric(df, pattern.format(k)) for k in slots}
    return pd.DataFrame(data, index=df.index, dtype="float64")


def _safe_row_mean(frame):
    result = frame.mean(axis=1, skipna=True)
    return result.astype("float64")


def _defensive_duels_won_per90_mean(df):
    volume = _slot_frame(df, "Defensive duels per 90_s{}")
    pct = _slot_frame(df, "Defensive duels won, %_s{}")
    values = volume * pct / 100.0
    return _safe_row_mean(values)


def _tackle_to_interception_ratio_mean(df):
    tackles = _slot_frame(df, "Sliding tackles per 90_s{}")
    intercepts = _slot_frame(df, "Interceptions per 90_s{}")
    denom = intercepts.where(intercepts != 0)
    ratio = tackles / denom
    return _safe_row_mean(ratio)


def _aerial_share_of_all_duels_mean(df):
    aerial = _slot_frame(df, "Aerial duels per 90_s{}")
    duels = _slot_frame(df, "Duels per 90_s{}")
    denom = duels.where(duels != 0)
    share = aerial / denom
    return _safe_row_mean(share)


def _elite_aerial_seasons_count(df):
    pct = _slot_frame(df, "Aerial duels won, %_s{}")
    observed = pct.notna()
    qualifies = (pct >= 60).where(observed, False).astype("float64")
    counts = qualifies.sum(axis=1).astype("float64")
    counts = counts.where(observed.sum(axis=1) > 0, np.nan)
    return counts


def _tier_adjusted_def_actions_s1(df):
    actions = _get_numeric(df, "Successful defensive actions per 90_s1")
    tier = _get_numeric(df, "tier_s1")
    return (actions * (9.0 - tier) / 8.0).astype("float64")


def _final_third_passes_completed_per90_mean(df):
    passes = _slot_frame(df, "Passes to final third per 90_s{}")
    accuracy = _slot_frame(df, "Accurate passes to final third, %_s{}")
    values = passes * accuracy / 100.0
    return _safe_row_mean(values)


def _minutes_per_appearance_mean(df):
    minutes = _slot_frame(df, "minutes_s{}")
    matches = _slot_frame(df, "matches_s{}")
    denom = matches.where(matches != 0)
    per_app = minutes / denom
    return _safe_row_mean(per_app)


def _interceptions_recent_minus_mean(df):
    values = _slot_frame(df, "Interceptions per 90_s{}")
    observed_count = values.notna().sum(axis=1)
    most_recent = values.bfill(axis=1).iloc[:, 0]
    career_mean = values.mean(axis=1, skipna=True)
    result = most_recent - career_mean
    result = result.where(observed_count >= 2, np.nan)
    return result.astype("float64")


def _offensive_duels_won_per90_mean(df):
    volume = _slot_frame(df, "Offensive duels per 90_s{}")
    pct = _slot_frame(df, "Offensive duels won, %_s{}")
    values = volume * pct / 100.0
    return _safe_row_mean(values)


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)
    out["defensive_duels_won_per90_mean"] = _defensive_duels_won_per90_mean(df)
    out["tackle_to_interception_ratio_mean"] = _tackle_to_interception_ratio_mean(df)
    out["aerial_share_of_all_duels_mean"] = _aerial_share_of_all_duels_mean(df)
    out["elite_aerial_seasons_count"] = _elite_aerial_seasons_count(df)
    out["tier_adjusted_def_actions_s1"] = _tier_adjusted_def_actions_s1(df)
    out["final_third_passes_completed_per90_mean"] = _final_third_passes_completed_per90_mean(df)
    out["minutes_per_appearance_mean"] = _minutes_per_appearance_mean(df)
    out["interceptions_recent_minus_mean"] = _interceptions_recent_minus_mean(df)
    out["offensive_duels_won_per90_mean"] = _offensive_duels_won_per90_mean(df)
    return out