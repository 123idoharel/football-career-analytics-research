REQUIRED_BASE_COLUMNS = [
    "xG per 90",
    "Touches in box per 90",
    "inj_count",
    "matches",
    "Aerial duels per 90",
    "Aerial duels won, %",
    "Dribbles per 90",
    "Successful dribbles, %",
    "Long passes per 90",
    "Passes per 90",
    "Crosses to goalie box per 90",
    "Crosses per 90",
    "Fouls suffered per 90",
    "Fouls per 90",
    "Received long passes per 90",
    "Received passes per 90",
    "Accurate passes, %",
    "Goals per 90",
    "Shots per 90",
    "Shots on target, %",
]


def _get_numeric(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _safe_divide(numerator, denominator):
    # Denominators <= 0 or missing become NaN before division, avoiding
    # divide-by-zero artefacts while leaving nulls as NaN.
    safe_den = denominator.where(denominator > 0)
    return numerator / safe_den


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    missing = [c for c in REQUIRED_BASE_COLUMNS if c not in df.columns]
    # Missing base columns yield NaN-valued features (not imputed).

    xg90 = _get_numeric(df, "xG per 90")
    touches_box90 = _get_numeric(df, "Touches in box per 90")
    inj_count = _get_numeric(df, "inj_count")
    matches = _get_numeric(df, "matches")
    aerial90 = _get_numeric(df, "Aerial duels per 90")
    aerial_won_pct = _get_numeric(df, "Aerial duels won, %")
    dribbles90 = _get_numeric(df, "Dribbles per 90")
    dribble_success_pct = _get_numeric(df, "Successful dribbles, %")
    long_passes90 = _get_numeric(df, "Long passes per 90")
    passes90 = _get_numeric(df, "Passes per 90")
    box_crosses90 = _get_numeric(df, "Crosses to goalie box per 90")
    crosses90 = _get_numeric(df, "Crosses per 90")
    fouls_suffered90 = _get_numeric(df, "Fouls suffered per 90")
    fouls90 = _get_numeric(df, "Fouls per 90")
    recv_long90 = _get_numeric(df, "Received long passes per 90")
    recv_passes90 = _get_numeric(df, "Received passes per 90")
    accurate_pass_pct = _get_numeric(df, "Accurate passes, %")
    goals90 = _get_numeric(df, "Goals per 90")
    shots90 = _get_numeric(df, "Shots per 90")
    sot_pct = _get_numeric(df, "Shots on target, %")

    out["xg_per_box_touch"] = _safe_divide(xg90, touches_box90)

    out["injury_spells_per_match"] = _safe_divide(inj_count, matches)

    out["aerial_duels_won_per_90"] = aerial90 * aerial_won_pct / 100

    out["successful_dribbles_per_90"] = dribbles90 * dribble_success_pct / 100

    out["long_pass_share_of_passing"] = _safe_divide(long_passes90, passes90)

    out["box_delivery_share_of_crosses"] = _safe_divide(box_crosses90, crosses90)

    out["net_fouls_drawn_per_90"] = fouls_suffered90 - fouls90

    out["long_ball_target_share"] = _safe_divide(recv_long90, recv_passes90)

    out["completed_passes_per_90"] = passes90 * accurate_pass_pct / 100

    on_target_shots90 = shots90 * sot_pct / 100
    out["goals_per_shot_on_target"] = _safe_divide(goals90, on_target_shots90)

    return out