def _get_numeric_column(df, col_name):
    if col_name not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col_name], errors="coerce").astype("float64")


def _get_tier_column(df):
    if "tier" not in df.columns:
        return None
    return df["tier"]


def _centre_within_tier(values, tier):
    if tier is None:
        return pd.Series(np.nan, index=values.index, dtype="float64")
    tier_mean = values.groupby(tier).transform("mean")
    result = values - tier_mean
    result = result.where(values.notna() & tier.notna())
    return result.astype("float64")


def _product_over_100(a, b):
    result = a * b / 100.0
    return result.where(a.notna() & b.notna())


def _tier_step(df):
    if "league_tier_step" in df.columns:
        return pd.to_numeric(df["league_tier_step"], errors="coerce").astype("float64")
    if "tier_d" in df.columns and "tier" in df.columns:
        tier_d = pd.to_numeric(df["tier_d"], errors="coerce")
        tier = pd.to_numeric(df["tier"], errors="coerce")
        return (tier_d - tier).astype("float64")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def build_derived_features(df):
    index = df.index
    out = pd.DataFrame(index=index)

    tier = _get_tier_column(df)

    vert_acc = _get_numeric_column(df, "Accurate vertical passes, %")
    vert_per90 = _get_numeric_column(df, "Vertical passes per 90")
    crosses_per90 = _get_numeric_column(df, "Crosses per 90")
    cross_acc = _get_numeric_column(df, "Accurate crosses, %")
    att_actions = _get_numeric_column(df, "Successful attacking actions per 90")
    def_actions = _get_numeric_column(df, "Successful defensive actions per 90")
    pass_acc = _get_numeric_column(df, "Accurate passes, %")
    box_passes = _get_numeric_column(df, "Passes to penalty area per 90")
    box_acc = _get_numeric_column(df, "Accurate passes to penalty area, %")

    # 1. Vertical pass accuracy vs tier mean
    out["vertical_pass_accuracy_vs_tier_mean"] = _centre_within_tier(vert_acc, tier)

    # 2. Successful vertical passes per 90
    out["successful_vertical_passes_per_90"] = _product_over_100(vert_per90, vert_acc)

    # 3. Accurate crosses per 90
    out["accurate_crosses_per_90"] = _product_over_100(crosses_per90, cross_acc)

    # 4. Attacking share of successful actions
    total_actions = att_actions + def_actions
    valid_total = total_actions.where(total_actions > 0)
    share = att_actions / valid_total
    share = share.where(att_actions.notna() & def_actions.notna() & (total_actions > 0))
    out["attacking_share_of_successful_actions"] = share.astype("float64")

    # 5. Defensive workload vs tier mean
    out["defensive_workload_vs_tier_mean"] = _centre_within_tier(def_actions, tier)

    # 6. Pass accuracy vs tier mean
    out["pass_accuracy_vs_tier_mean"] = _centre_within_tier(pass_acc, tier)

    # 7. Successful box entry passes per 90
    out["successful_box_entry_passes_per_90"] = _product_over_100(box_passes, box_acc)

    # 8. Cross accuracy vs tier mean
    out["cross_accuracy_vs_tier_mean"] = _centre_within_tier(cross_acc, tier)

    # 9. Vertical accuracy under tier step
    step = _tier_step(df)
    out["vertical_accuracy_under_tier_step"] = (vert_acc * step).where(
        vert_acc.notna() & step.notna()
    ).astype("float64")

    return out