def _numeric_column(df, name):
    if name not in df.columns:
        return None
    return pd.to_numeric(df[name], errors="coerce").astype("float64")


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype="float64")


def _product_pct(df, value_col, pct_col):
    value = _numeric_column(df, value_col)
    pct = _numeric_column(df, pct_col)
    if value is None or pct is None:
        return _nan_series(df.index)
    return value * pct / 100.0


def _sum_columns(df, col_a, col_b):
    a = _numeric_column(df, col_a)
    b = _numeric_column(df, col_b)
    if a is None or b is None:
        return _nan_series(df.index)
    return a + b


def _ratio_positive_denominator(df, num_col, den_col):
    num = _numeric_column(df, num_col)
    den = _numeric_column(df, den_col)
    if num is None or den is None:
        return _nan_series(df.index)
    return num / den.where(den > 0)


def _wing_balance(df, left_col, right_col):
    left = _numeric_column(df, left_col)
    right = _numeric_column(df, right_col)
    if left is None or right is None:
        return _nan_series(df.index)
    total = left + right
    return (left - right) / total.where(total > 0)


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    out["completed_crosses_per_90"] = _product_pct(
        df, "Crosses per 90", "Accurate crosses, %"
    )

    out["aerial_duels_won_per_90"] = _product_pct(
        df, "Aerial duels per 90", "Aerial duels won, %"
    )

    out["completed_progressive_passes_per_90"] = _product_pct(
        df, "Progressive passes per 90", "Accurate progressive passes, %"
    )

    out["minutes_per_appearance"] = _ratio_positive_denominator(
        df, "Minutes played", "matches"
    )

    out["successful_dribbles_per_90"] = _product_pct(
        df, "Dribbles per 90", "Successful dribbles, %"
    )

    out["expected_goal_contributions_per_90"] = _sum_columns(
        df, "xG per 90", "xA per 90"
    )

    out["wing_crossing_balance"] = _wing_balance(
        df, "Crosses from left flank per 90", "Crosses from right flank per 90"
    )

    out["offensive_duel_share_of_all_duels"] = _ratio_positive_denominator(
        df, "Offensive duels per 90", "Duels per 90"
    )

    out["cards_per_foul"] = _ratio_positive_denominator(
        df, "Yellow cards per 90", "Fouls per 90"
    )

    return out