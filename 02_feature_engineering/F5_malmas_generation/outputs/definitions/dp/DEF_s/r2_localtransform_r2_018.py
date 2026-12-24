def _get_numeric(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _get_tier(df):
    if "tier" not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="object")
    return df["tier"]


def _safe_ratio(numerator, denominator):
    denom = denominator.where(denominator > 0)
    result = numerator / denom
    return result.replace([np.inf, -np.inf], np.nan)


def _tier_centered(df, col):
    values = _get_numeric(df, col)
    if "tier" not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    tier_keys = _get_tier(df).to_numpy()
    tier_means = values.groupby(tier_keys).transform("mean").to_numpy()
    return pd.Series(values.to_numpy() - tier_means, index=df.index, dtype="float64")


def compute_derived_features(df):
    out = {}

    vp = _get_numeric(df, "Vertical passes per 90")
    vp_acc = _get_numeric(df, "Accurate vertical passes, %")
    out["successful_vertical_passes_per_90"] = vp * vp_acc / 100

    pp = _get_numeric(df, "Progressive passes per 90")
    pp_acc = _get_numeric(df, "Accurate progressive passes, %")
    out["successful_progressive_passes_per_90"] = pp * pp_acc / 100

    cr = _get_numeric(df, "Crosses per 90")
    cr_acc = _get_numeric(df, "Accurate crosses, %")
    out["accurate_crosses_per_90"] = cr * cr_acc / 100

    out["interceptions_vs_tier_mean"] = _tier_centered(df, "Interceptions per 90")

    out["long_pass_accuracy_vs_tier_mean"] = _tier_centered(df, "Accurate long passes, %")

    fwd = _get_numeric(df, "Forward passes per 90")
    passes = _get_numeric(df, "Passes per 90")
    out["forward_pass_share"] = _safe_ratio(fwd, passes)

    fouls_suffered = _get_numeric(df, "Fouls suffered per 90")
    fouls = _get_numeric(df, "Fouls per 90")
    out["fouls_drawn_per_foul_committed"] = _safe_ratio(fouls_suffered, fouls)

    yellows = _get_numeric(df, "Yellow cards per 90")
    out["yellow_cards_per_foul"] = _safe_ratio(yellows, fouls)

    out["duel_workload_vs_tier_mean"] = _tier_centered(df, "Duels per 90")

    return pd.DataFrame(out, index=df.index)