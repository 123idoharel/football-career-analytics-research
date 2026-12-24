def build_derived_features(df):
    out = pd.DataFrame(index=df.index)

    def cols_exist(*cols):
        return all(c in df.columns for c in cols)

    def num(col):
        return pd.to_numeric(df[col], errors="coerce")

    def nan_series():
        return pd.Series(np.nan, index=df.index, dtype=float)

    def safe_ratio(numer, denom):
        # Division only where denominator is strictly positive; otherwise NaN
        return numer / denom.where(denom > 0)

    def flag_above(col, threshold):
        x = num(col)
        return (x > threshold).astype(float).where(x.notna())

    def flag_equal(col, value):
        x = num(col)
        return (x == value).astype(float).where(x.notna())

    # 1. log_mv_season_change
    if cols_exist("mv_season_start_eur", "mv_season_end_eur"):
        start = num("mv_season_start_eur")
        end = num("mv_season_end_eur")
        valid = (start > 0) & (end > 0)
        ratio = end.where(valid) / start.where(valid)
        out["log_mv_season_change"] = np.log(ratio.where(ratio > 0))
    else:
        out["log_mv_season_change"] = nan_series()

    # 2. interception_share_of_defensive_actions
    if cols_exist("Interceptions per 90", "Successful defensive actions per 90"):
        out["interception_share_of_defensive_actions"] = safe_ratio(
            num("Interceptions per 90"),
            num("Successful defensive actions per 90"),
        )
    else:
        out["interception_share_of_defensive_actions"] = nan_series()

    # 3. progressive_pass_rate
    if cols_exist("Progressive passes per 90", "Passes per 90"):
        out["progressive_pass_rate"] = safe_ratio(
            num("Progressive passes per 90"),
            num("Passes per 90"),
        )
    else:
        out["progressive_pass_rate"] = nan_series()

    # 4. aerial_duel_upper_tail_flag
    if cols_exist("Aerial duels per 90"):
        out["aerial_duel_upper_tail_flag"] = flag_above("Aerial duels per 90", 7.07)
    else:
        out["aerial_duel_upper_tail_flag"] = nan_series()

    # 5. defensive_duels_won_count
    if cols_exist("Defensive duels per 90", "Defensive duels won, %"):
        out["defensive_duels_won_count"] = (
            num("Defensive duels per 90") * num("Defensive duels won, %") / 100
        )
    else:
        out["defensive_duels_won_count"] = nan_series()

    # 6. minutes_per_appearance
    if cols_exist("minutes", "matches"):
        out["minutes_per_appearance"] = safe_ratio(num("minutes"), num("matches"))
    else:
        out["minutes_per_appearance"] = nan_series()

    # 7. injury_spell_present_flag
    if cols_exist("inj_count"):
        out["injury_spell_present_flag"] = flag_above("inj_count", 0)
    else:
        out["injury_spell_present_flag"] = nan_series()

    # 8. long_pass_share
    if cols_exist("Long passes per 90", "Passes per 90"):
        out["long_pass_share"] = safe_ratio(
            num("Long passes per 90"),
            num("Passes per 90"),
        )
    else:
        out["long_pass_share"] = nan_series()

    # 9. offensive_duel_upper_tail_flag
    if cols_exist("Offensive duels per 90"):
        out["offensive_duel_upper_tail_flag"] = flag_above("Offensive duels per 90", 8.63)
    else:
        out["offensive_duel_upper_tail_flag"] = nan_series()

    # 10. no_sliding_tackle_flag
    if cols_exist("Sliding tackles per 90"):
        out["no_sliding_tackle_flag"] = flag_equal("Sliding tackles per 90", 0)
    else:
        out["no_sliding_tackle_flag"] = nan_series()

    return out