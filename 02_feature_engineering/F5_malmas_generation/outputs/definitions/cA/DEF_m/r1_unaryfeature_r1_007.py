def _get_numeric_column(df, col_name):
    if col_name not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col_name], errors="coerce").astype("float64")


def _safe_ratio(numerator, denominator):
    num = numerator.astype("float64")
    den = denominator.astype("float64")
    valid = den.notna() & (den > 0) & num.notna()
    result = pd.Series(np.nan, index=num.index, dtype="float64")
    result.loc[valid] = num.loc[valid] / den.loc[valid]
    return result


def _required_columns_present(df, required_cols):
    missing = [c for c in required_cols if c not in df.columns]
    return len(missing) == 0, missing


def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. defensive_duel_share_of_total_duels_s1
    req = ["Defensive duels per 90_s1", "Duels per 90_s1"]
    _, _missing = _required_columns_present(df, req)
    out["defensive_duel_share_of_total_duels_s1"] = _safe_ratio(
        _get_numeric_column(df, "Defensive duels per 90_s1"),
        _get_numeric_column(df, "Duels per 90_s1"),
    )

    # 2. sliding_tackle_share_of_defensive_duels_s1
    out["sliding_tackle_share_of_defensive_duels_s1"] = _safe_ratio(
        _get_numeric_column(df, "Sliding tackles per 90_s1"),
        _get_numeric_column(df, "Defensive duels per 90_s1"),
    )

    # 3. interception_share_of_defensive_actions_s1
    out["interception_share_of_defensive_actions_s1"] = _safe_ratio(
        _get_numeric_column(df, "PAdj Interceptions_s1"),
        _get_numeric_column(df, "Successful defensive actions per 90_s1"),
    )

    # 4. padj_interceptions_observed_mean
    slot_cols = [f"PAdj Interceptions_s{i}" for i in range(1, 6)]
    slot_frame = pd.DataFrame(index=df.index)
    for c in slot_cols:
        slot_frame[c] = _get_numeric_column(df, c)
    out["padj_interceptions_observed_mean"] = slot_frame.mean(axis=1, skipna=True)

    # 5. forward_pass_share_s1
    out["forward_pass_share_s1"] = _safe_ratio(
        _get_numeric_column(df, "Forward passes per 90_s1"),
        _get_numeric_column(df, "Passes per 90_s1"),
    )

    # 6. shot_block_share_of_defensive_actions_s1
    out["shot_block_share_of_defensive_actions_s1"] = _safe_ratio(
        _get_numeric_column(df, "Shots blocked per 90_s1"),
        _get_numeric_column(df, "Successful defensive actions per 90_s1"),
    )

    # 7. two_way_duel_ratio_s1
    out["two_way_duel_ratio_s1"] = _safe_ratio(
        _get_numeric_column(df, "Offensive duels per 90_s1"),
        _get_numeric_column(df, "Defensive duels per 90_s1"),
    )

    # 8. injury_concentration_ratio_s1
    out["injury_concentration_ratio_s1"] = _safe_ratio(
        _get_numeric_column(df, "inj_max_days_s1"),
        _get_numeric_column(df, "inj_days_out_s1"),
    )

    return out