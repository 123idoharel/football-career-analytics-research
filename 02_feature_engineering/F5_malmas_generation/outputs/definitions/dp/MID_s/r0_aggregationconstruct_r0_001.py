def _get_numeric(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _safe_divide(numerator, denominator, positive_only=False):
    if positive_only:
        denominator = denominator.where(denominator > 0)
    else:
        denominator = denominator.where(denominator != 0)
    return numerator / denominator


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    tier = _get_numeric(df, "tier")
    tier_d = _get_numeric(df, "tier_d")
    out["league_tier_step_change"] = tier_d - tier

    club_tier = _get_numeric(df, "club_tier")
    club_tier_d = _get_numeric(df, "club_tier_d")
    out["club_tier_step_change"] = club_tier_d - club_tier

    inj_days_out = _get_numeric(df, "inj_days_out")
    inj_count = _get_numeric(df, "inj_count")
    out["avg_injury_spell_days"] = _safe_divide(inj_days_out, inj_count, positive_only=True)

    ppp90 = _get_numeric(df, "Progressive passes per 90")
    acc_ppp = _get_numeric(df, "Accurate progressive passes, %")
    out["successful_progressive_passes_per_90"] = ppp90 * (acc_ppp / 100.0)

    xa90 = _get_numeric(df, "xA per 90")
    kp90 = _get_numeric(df, "Key passes per 90")
    out["xA_per_key_pass"] = _safe_divide(xa90, kp90, positive_only=True)

    minutes = _get_numeric(df, "minutes")
    matches = _get_numeric(df, "matches")
    out["minutes_per_appearance"] = _safe_divide(minutes, matches, positive_only=True)

    drib90 = _get_numeric(df, "Dribbles per 90")
    succ_drib = _get_numeric(df, "Successful dribbles, %")
    out["successful_dribbles_per_90"] = drib90 * (succ_drib / 100.0)

    goals90 = _get_numeric(df, "Goals per 90")
    xg90 = _get_numeric(df, "xG per 90")
    out["goals_minus_xG_per_90"] = goals90 - xg90

    def_duels90 = _get_numeric(df, "Defensive duels per 90")
    def_won_pct = _get_numeric(df, "Defensive duels won, %")
    out["defensive_duels_won_per_90"] = def_duels90 * (def_won_pct / 100.0)

    passes90 = _get_numeric(df, "Passes per 90")
    out["progressive_pass_share"] = _safe_divide(ppp90, passes90, positive_only=True)

    return out