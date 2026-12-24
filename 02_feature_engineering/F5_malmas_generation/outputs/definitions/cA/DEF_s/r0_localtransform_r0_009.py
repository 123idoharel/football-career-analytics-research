def _numeric_series(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _safe_ratio(numerator, denominator):
    denom = denominator.where(denominator > 0)
    return numerator / denom


def _required_present(df, cols):
    return all(c in df.columns for c in cols)


def engineer_defender_features(df):
    out = pd.DataFrame(index=df.index)

    # log_market_value_momentum
    cols = ["mv_start_eur", "mv_end_eur"]
    if _required_present(df, cols):
        start = _numeric_series(df, "mv_start_eur")
        end = _numeric_series(df, "mv_end_eur")
        valid = (start > 0) & (end > 0)
        ratio = (end / start).where(valid)
        out["log_market_value_momentum"] = np.log(ratio)
    else:
        out["log_market_value_momentum"] = np.nan

    # anticipation_share_of_defensive_actions
    cols = ["Interceptions per 90", "Defensive duels per 90"]
    if _required_present(df, cols):
        inter = _numeric_series(df, "Interceptions per 90")
        duels = _numeric_series(df, "Defensive duels per 90")
        denom = inter + duels
        out["anticipation_share_of_defensive_actions"] = _safe_ratio(inter, denom)
    else:
        out["anticipation_share_of_defensive_actions"] = np.nan

    # tier_relative_defensive_duel_success
    cols = ["Defensive duels won, %", "tier"]
    if _required_present(df, cols):
        won = _numeric_series(df, "Defensive duels won, %")
        tier = df["tier"]
        out["tier_relative_defensive_duel_success"] = (
            won.groupby(tier).rank(pct=True)
        )
    else:
        out["tier_relative_defensive_duel_success"] = np.nan

    # progressive_pass_share
    cols = ["Progressive passes per 90", "Passes per 90"]
    if _required_present(df, cols):
        prog = _numeric_series(df, "Progressive passes per 90")
        passes = _numeric_series(df, "Passes per 90")
        out["progressive_pass_share"] = _safe_ratio(prog, passes)
    else:
        out["progressive_pass_share"] = np.nan

    # fouls_per_defensive_duel
    cols = ["Fouls per 90", "Defensive duels per 90"]
    if _required_present(df, cols):
        fouls = _numeric_series(df, "Fouls per 90")
        duels = _numeric_series(df, "Defensive duels per 90")
        out["fouls_per_defensive_duel"] = _safe_ratio(fouls, duels)
    else:
        out["fouls_per_defensive_duel"] = np.nan

    # log_progressive_carry_volume
    cols = ["Progressive runs per 90"]
    if _required_present(df, cols):
        runs = _numeric_series(df, "Progressive runs per 90")
        runs = runs.where(runs > -1)
        out["log_progressive_carry_volume"] = np.log1p(runs)
    else:
        out["log_progressive_carry_volume"] = np.nan

    # minutes_per_appearance
    cols = ["minutes", "matches"]
    if _required_present(df, cols):
        minutes = _numeric_series(df, "minutes")
        matches = _numeric_series(df, "matches")
        out["minutes_per_appearance"] = _safe_ratio(minutes, matches)
    else:
        out["minutes_per_appearance"] = np.nan

    # long_injury_spell_flag
    cols = ["inj_max_days"]
    if _required_present(df, cols):
        inj = _numeric_series(df, "inj_max_days")
        flag = (inj > 60).astype("float64")
        out["long_injury_spell_flag"] = flag.where(inj.notna())
    else:
        out["long_injury_spell_flag"] = np.nan

    return out