def _numeric_column(df, col):
    if col not in df.columns:
        return None
    return pd.to_numeric(df[col], errors="coerce")


def _missing_feature(df, name):
    return pd.Series(np.nan, index=df.index, name=name, dtype="float64")


def _percent_product(df, rate_col, pct_col, name):
    rate = _numeric_column(df, rate_col)
    pct = _numeric_column(df, pct_col)
    if rate is None or pct is None:
        return _missing_feature(df, name)
    return (rate * (pct / 100.0)).rename(name)


def _safe_ratio(num, den, name):
    result = pd.Series(np.nan, index=num.index, name=name, dtype="float64")
    valid = den.notna() & num.notna() & (den > 0)
    result.loc[valid] = num.loc[valid] / den.loc[valid]
    return result


def _ratio_from_columns(df, num_col, den_col, name, den_is_sum_of=None):
    num = _numeric_column(df, num_col)
    if den_is_sum_of is not None:
        cols = [_numeric_column(df, c) for c in den_is_sum_of]
        if num is None or any(c is None for c in cols):
            return _missing_feature(df, name)
        den = cols[0] + cols[1]
    else:
        den = _numeric_column(df, den_col)
        if num is None or den is None:
            return _missing_feature(df, name)
    return _safe_ratio(num, den, name)


def derive_features(df):
    out = {}

    out["effective_progressive_passes_per_90"] = _percent_product(
        df,
        "Progressive passes per 90",
        "Accurate progressive passes, %",
        "effective_progressive_passes_per_90",
    )

    out["forward_pass_share"] = _ratio_from_columns(
        df,
        "Forward passes per 90",
        "Passes per 90",
        "forward_pass_share",
    )

    runs = _numeric_column(df, "Progressive runs per 90")
    passes = _numeric_column(df, "Progressive passes per 90")
    if runs is None or passes is None:
        out["progression_by_carry_share"] = _missing_feature(df, "progression_by_carry_share")
    else:
        out["progression_by_carry_share"] = _safe_ratio(
            runs, runs + passes, "progression_by_carry_share"
        )

    out["successful_dribbles_per_90"] = _percent_product(
        df,
        "Dribbles per 90",
        "Successful dribbles, %",
        "successful_dribbles_per_90",
    )

    out["aerial_duels_won_per_90"] = _percent_product(
        df,
        "Aerial duels per 90",
        "Aerial duels won, %",
        "aerial_duels_won_per_90",
    )

    out["key_pass_conversion_from_box_entries"] = _ratio_from_columns(
        df,
        "Key passes per 90",
        "Passes to penalty area per 90",
        "key_pass_conversion_from_box_entries",
    )

    out["shots_on_target_per_90"] = _percent_product(
        df,
        "Shots per 90",
        "Shots on target, %",
        "shots_on_target_per_90",
    )

    return pd.DataFrame(out, index=df.index)