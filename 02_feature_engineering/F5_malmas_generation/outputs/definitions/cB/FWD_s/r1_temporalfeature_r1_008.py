def _num(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _has_cols(df, cols):
    return all(c in df.columns for c in cols)


def _nan_series(df):
    return pd.Series(np.nan, index=df.index, dtype="float64")


def _pct_product(df, a, b):
    return _num(df, a) * _num(df, b) / 100.0


def _guarded_ratio(num, den):
    den = den.where(den > 0)
    out = num / den
    return out.where(np.isfinite(out))


def _log_mv_z_within_tier_club_tier(df):
    mv = _num(df, "mv_end_eur")
    lg = np.log(mv.where(mv > 0))
    keys = [df["tier"], df["club_tier"]]
    grp = lg.groupby(keys)
    grp_std = grp.transform("std")
    z = (lg - grp.transform("mean")) / grp_std
    z = z.where(grp_std > 0)
    return z.where(np.isfinite(z))


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    # log_mv_end_z_within_tier_club_tier
    if _has_cols(df, ["mv_end_eur", "tier", "club_tier"]):
        out["log_mv_end_z_within_tier_club_tier"] = _log_mv_z_within_tier_club_tier(df)
    else:
        out["log_mv_end_z_within_tier_club_tier"] = _nan_series(df)

    # aerial_duels_won_per90
    if _has_cols(df, ["Aerial duels per 90", "Aerial duels won, %"]):
        out["aerial_duels_won_per90"] = _pct_product(
            df, "Aerial duels per 90", "Aerial duels won, %"
        )
    else:
        out["aerial_duels_won_per90"] = _nan_series(df)

    # completed_passes_to_box_per90
    if _has_cols(df, ["Passes to penalty area per 90", "Accurate passes to penalty area, %"]):
        out["completed_passes_to_box_per90"] = _pct_product(
            df, "Passes to penalty area per 90", "Accurate passes to penalty area, %"
        )
    else:
        out["completed_passes_to_box_per90"] = _nan_series(df)

    # shot_rate_per_box_touch
    if _has_cols(df, ["Shots per 90", "Touches in box per 90"]):
        out["shot_rate_per_box_touch"] = _guarded_ratio(
            _num(df, "Shots per 90"), _num(df, "Touches in box per 90")
        )
    else:
        out["shot_rate_per_box_touch"] = _nan_series(df)

    # successful_dribbles_per90
    if _has_cols(df, ["Dribbles per 90", "Successful dribbles, %"]):
        out["successful_dribbles_per90"] = _pct_product(
            df, "Dribbles per 90", "Successful dribbles, %"
        )
    else:
        out["successful_dribbles_per90"] = _nan_series(df)

    # offensive_duel_wins_per90
    if _has_cols(df, ["Offensive duels per 90", "Offensive duels won, %"]):
        out["offensive_duel_wins_per90"] = _pct_product(
            df, "Offensive duels per 90", "Offensive duels won, %"
        )
    else:
        out["offensive_duel_wins_per90"] = _nan_series(df)

    # injury_avg_spell_days
    if _has_cols(df, ["inj_days_out", "inj_count"]):
        out["injury_avg_spell_days"] = _guarded_ratio(
            _num(df, "inj_days_out"), _num(df, "inj_count")
        )
    else:
        out["injury_avg_spell_days"] = _nan_series(df)

    # deep_cross_share
    if _has_cols(df, ["Deep completed crosses per 90", "Crosses per 90"]):
        out["deep_cross_share"] = _guarded_ratio(
            _num(df, "Deep completed crosses per 90"), _num(df, "Crosses per 90")
        )
    else:
        out["deep_cross_share"] = _nan_series(df)

    # through_pass_share
    if _has_cols(df, ["Through passes per 90", "Passes per 90"]):
        out["through_pass_share"] = _guarded_ratio(
            _num(df, "Through passes per 90"), _num(df, "Passes per 90")
        )
    else:
        out["through_pass_share"] = _nan_series(df)

    return out