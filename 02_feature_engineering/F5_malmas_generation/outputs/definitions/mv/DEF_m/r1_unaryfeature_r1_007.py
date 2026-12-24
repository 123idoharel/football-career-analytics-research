_SLOTS = (1, 2, 3, 4, 5)


def _slot_columns(df, base):
    cols = [f"{base}_s{k}" for k in _SLOTS]
    present = [c for c in cols if c in df.columns]
    return present


def _numeric_block(df, cols):
    return pd.DataFrame(
        {c: pd.to_numeric(df[c], errors="coerce") for c in cols},
        index=df.index,
    )


def _mean_observed(df, base):
    cols = _slot_columns(df, base)
    if not cols:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    block = _numeric_block(df, cols)
    return block.mean(axis=1, skipna=True)


def _age_distance_from_peak(df, base="age", peak=26):
    col = f"{base}_s1"
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    age = pd.to_numeric(df[col], errors="coerce")
    return (age - peak).abs()


def _pass_length_recent_minus_mean(df, base="Average pass length, m"):
    cols = _slot_columns(df, base)
    if len(cols) < 2:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    ordered = [f"{base}_s{k}" for k in _SLOTS if f"{base}_s{k}" in df.columns]
    block = _numeric_block(df, ordered)
    observed_count = block.notna().sum(axis=1)
    overall_mean = block.mean(axis=1, skipna=True)
    s1_col = f"{base}_s1"
    if s1_col in block.columns:
        s1 = block[s1_col]
    else:
        s1 = pd.Series(np.nan, index=df.index, dtype="float64")
    most_recent_observed = block.bfill(axis=1).iloc[:, 0]
    current = s1.where(s1.notna(), most_recent_observed)
    result = current - overall_mean
    result = result.where(observed_count >= 2)
    return result.astype("float64")


def create_defender_features(df):
    out = pd.DataFrame(index=df.index)

    out["aerial_duel_win_mean_observed"] = _mean_observed(df, "Aerial duels won, %")
    out["age_distance_from_peak_s1"] = _age_distance_from_peak(df, "age", 26)
    out["successful_def_actions_mean_observed"] = _mean_observed(
        df, "Successful defensive actions per 90"
    )
    out["progressive_pass_accuracy_mean_observed"] = _mean_observed(
        df, "Accurate progressive passes, %"
    )
    out["interceptions_per90_mean_observed"] = _mean_observed(df, "Interceptions per 90")
    out["pass_length_recent_minus_mean"] = _pass_length_recent_minus_mean(
        df, "Average pass length, m"
    )
    out["yellow_cards_per90_mean_observed"] = _mean_observed(df, "Yellow cards per 90")
    out["long_pass_accuracy_mean_observed"] = _mean_observed(df, "Accurate long passes, %")
    out["shots_blocked_per90_mean_observed"] = _mean_observed(df, "Shots blocked per 90")

    return out