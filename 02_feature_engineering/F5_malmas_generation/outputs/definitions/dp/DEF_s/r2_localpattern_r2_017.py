def _product_per_100(df, count_col, pct_col, out_name, out):
    if count_col not in df.columns or pct_col not in df.columns:
        out[out_name] = np.nan
        return
    count = pd.to_numeric(df[count_col], errors="coerce")
    pct = pd.to_numeric(df[pct_col], errors="coerce")
    out[out_name] = count * pct / 100


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # tier_excess_pass_accuracy_above_p75
    acc_col = "Accurate passes, %"
    if acc_col in df.columns and "tier" in df.columns:
        acc = pd.to_numeric(df[acc_col], errors="coerce")
        tier = df["tier"]
        valid = acc.notna() & tier.notna()
        group_p75 = acc.groupby(tier).transform(lambda s: s.quantile(0.75))
        excess = (acc - group_p75).clip(lower=0)
        out["tier_excess_pass_accuracy_above_p75"] = excess.where(valid)
    else:
        out["tier_excess_pass_accuracy_above_p75"] = np.nan

    # Volume x accuracy products
    _product_per_100(df, "Crosses per 90", "Accurate crosses, %",
                     "accurate_crosses_per_90", out)
    _product_per_100(df, "Vertical passes per 90", "Accurate vertical passes, %",
                     "completed_vertical_passes_per_90", out)
    _product_per_100(df, "Passes per 90", "Accurate passes, %",
                     "completed_passes_per_90", out)
    _product_per_100(df, "Progressive passes per 90", "Accurate progressive passes, %",
                     "completed_progressive_passes_per_90", out)
    _product_per_100(df, "Passes to penalty area per 90", "Accurate passes to penalty area, %",
                     "completed_penalty_area_passes_per_90", out)
    _product_per_100(df, "Aerial duels per 90", "Aerial duels won, %",
                     "aerial_duels_won_per_90", out)
    _product_per_100(df, "Dribbles per 90", "Successful dribbles, %",
                     "successful_dribbles_per_90", out)

    # long_ball_receive_to_distribute_ratio
    rec_col = "Received long passes per 90"
    long_col = "Long passes per 90"
    if rec_col in df.columns and long_col in df.columns:
        received = pd.to_numeric(df[rec_col], errors="coerce")
        sent = pd.to_numeric(df[long_col], errors="coerce")
        sent_safe = sent.where(sent > 0)
        out["long_ball_receive_to_distribute_ratio"] = received / sent_safe
    else:
        out["long_ball_receive_to_distribute_ratio"] = np.nan

    return out[[
        "tier_excess_pass_accuracy_above_p75",
        "accurate_crosses_per_90",
        "completed_vertical_passes_per_90",
        "completed_passes_per_90",
        "completed_progressive_passes_per_90",
        "completed_penalty_area_passes_per_90",
        "long_ball_receive_to_distribute_ratio",
        "aerial_duels_won_per_90",
        "successful_dribbles_per_90",
    ]]