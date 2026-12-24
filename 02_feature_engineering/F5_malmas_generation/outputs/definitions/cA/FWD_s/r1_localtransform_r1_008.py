def _pct_rank_within_group(df, group_col, value_col):
    values = pd.to_numeric(df[value_col], errors="coerce")
    groups = df[group_col]
    temp = pd.DataFrame({"value": values, "group": groups}, index=df.index)
    return temp.groupby("group")["value"].rank(pct=True, na_option="keep")


def _binary_flag_keep_nan(series):
    numeric = pd.to_numeric(series, errors="coerce")
    flag = (numeric > 0).astype(float)
    return flag.where(numeric.notna())


def _log1p_keep_nan(series):
    numeric = pd.to_numeric(series, errors="coerce")
    valid = numeric.where(numeric > -1)
    return np.log1p(valid)


def derive_features(df):
    result = pd.DataFrame(index=df.index)

    rank_specs = [
        ("progressive_passes_pct_rank_within_tier", "Progressive passes per 90"),
        ("deep_completions_pct_rank_within_tier", "Deep completions per 90"),
        ("touches_in_box_pct_rank_within_tier", "Touches in box per 90"),
        ("dribble_success_pct_rank_within_tier", "Successful dribbles, %"),
        ("shots_on_target_pct_rank_within_tier", "Shots on target, %"),
        ("defensive_duel_success_pct_rank_within_tier", "Defensive duels won, %"),
    ]

    if "tier" in df.columns:
        for out_name, base_col in rank_specs:
            if base_col in df.columns:
                result[out_name] = _pct_rank_within_group(df, "tier", base_col)
            else:
                result[out_name] = np.nan
    else:
        for out_name, _ in rank_specs:
            result[out_name] = np.nan

    if "Penalties taken" in df.columns:
        result["is_designated_penalty_taker"] = _binary_flag_keep_nan(df["Penalties taken"])
    else:
        result["is_designated_penalty_taker"] = np.nan

    if "inj_days_out" in df.columns:
        result["log1p_injury_days_out"] = _log1p_keep_nan(df["inj_days_out"])
    else:
        result["log1p_injury_days_out"] = np.nan

    return result