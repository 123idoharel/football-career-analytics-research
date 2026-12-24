def _get_numeric(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _safe_ratio(num, den):
    num = pd.to_numeric(num, errors="coerce").astype("float64")
    den = pd.to_numeric(den, errors="coerce").astype("float64")
    den = den.where(den != 0)
    out = num / den
    out = out.replace([np.inf, -np.inf], np.nan)
    return out


def _safe_product(a, b):
    out = a * b
    out = out.replace([np.inf, -np.inf], np.nan)
    return out


def _safe_sum(a, b):
    out = a + b
    out = out.replace([np.inf, -np.inf], np.nan)
    return out


def derive_defender_features(df):
    out = {}

    mv_start = _get_numeric(df, "mv_start_eur")
    mv_end = _get_numeric(df, "mv_end_eur")
    mv_start_valid = mv_start.where(mv_start != 0)
    growth = (mv_end - mv_start) / mv_start_valid
    growth = growth.replace([np.inf, -np.inf], np.nan)
    out["mv_season_growth_ratio"] = growth

    interceptions = _get_numeric(df, "Interceptions per 90")
    succ_def = _get_numeric(df, "Successful defensive actions per 90")
    out["interception_share_of_defensive_actions"] = _safe_ratio(interceptions, succ_def)

    prog_p90 = _get_numeric(df, "Progressive passes per 90")
    prog_acc = _get_numeric(df, "Accurate progressive passes, %")
    out["completed_progressive_passes_per_90"] = _safe_product(prog_p90, prog_acc / 100.0)

    minutes = _get_numeric(df, "minutes")
    matches = _get_numeric(df, "matches")
    out["minutes_per_appearance"] = _safe_ratio(minutes, matches)

    aerial_p90 = _get_numeric(df, "Aerial duels per 90")
    aerial_won = _get_numeric(df, "Aerial duels won, %")
    out["aerial_duels_won_per_90"] = _safe_product(aerial_p90, aerial_won / 100.0)

    fouls_p90 = _get_numeric(df, "Fouls per 90")
    def_duels = _get_numeric(df, "Defensive duels per 90")
    out["fouls_per_defensive_duel"] = _safe_ratio(fouls_p90, def_duels)

    xg = _get_numeric(df, "xG per 90")
    xa = _get_numeric(df, "xA per 90")
    out["expected_goal_contribution_per_90"] = _safe_sum(xg, xa)

    long_p90 = _get_numeric(df, "Long passes per 90")
    passes_p90 = _get_numeric(df, "Passes per 90")
    out["long_pass_share_of_passes"] = _safe_ratio(long_p90, passes_p90)

    if "tier" in df.columns:
        tier = df["tier"]
    else:
        tier = pd.Series(np.nan, index=df.index)
    tmp = pd.DataFrame({"tier": tier.values, "mv_start": mv_start.values}, index=df.index)
    pct = tmp.groupby("tier")["mv_start"].rank(pct=True)
    pct = pct.where(mv_start.notna())
    out["mv_start_percentile_within_tier"] = pct.astype("float64")

    feature_order = [
        "mv_season_growth_ratio",
        "interception_share_of_defensive_actions",
        "completed_progressive_passes_per_90",
        "minutes_per_appearance",
        "aerial_duels_won_per_90",
        "fouls_per_defensive_duel",
        "expected_goal_contribution_per_90",
        "long_pass_share_of_passes",
        "mv_start_percentile_within_tier",
    ]
    return pd.DataFrame({k: out[k] for k in feature_order}, index=df.index)