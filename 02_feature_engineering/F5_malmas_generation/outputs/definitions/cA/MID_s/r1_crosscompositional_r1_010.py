def _numeric_column(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce").astype("float64")


def _safe_divide(numerator, denominator):
    denominator = denominator.where(denominator > 0)
    return numerator / denominator


def _volume_times_pct(volume, pct):
    return volume * pct / 100.0


def compute_derived_features(df):
    long_pass_vol = _numeric_column(df, "Long passes per 90")
    long_pass_acc = _numeric_column(df, "Accurate long passes, %")

    box_pass_vol = _numeric_column(df, "Passes to penalty area per 90")
    box_pass_acc = _numeric_column(df, "Accurate passes to penalty area, %")

    aerial_vol = _numeric_column(df, "Aerial duels per 90")
    aerial_pct = _numeric_column(df, "Aerial duels won, %")

    cross_vol = _numeric_column(df, "Crosses per 90")
    cross_acc = _numeric_column(df, "Accurate crosses, %")

    smart_vol = _numeric_column(df, "Smart passes per 90")
    smart_acc = _numeric_column(df, "Accurate smart passes, %")

    shot_vol = _numeric_column(df, "Shots per 90")
    shot_on_target_pct = _numeric_column(df, "Shots on target, %")

    shot_assists = _numeric_column(df, "Shot assists per 90")
    key_passes = _numeric_column(df, "Key passes per 90")

    fouls_suffered = _numeric_column(df, "Fouls suffered per 90")
    fouls_committed = _numeric_column(df, "Fouls per 90")

    inj_days = _numeric_column(df, "inj_days_out")
    inj_count = _numeric_column(df, "inj_count")

    prog_runs = _numeric_column(df, "Progressive runs per 90")
    dribble_pct = _numeric_column(df, "Successful dribbles, %")

    features = {
        "successful_long_passes_per90": _volume_times_pct(long_pass_vol, long_pass_acc),
        "successful_box_passes_per90": _volume_times_pct(box_pass_vol, box_pass_acc),
        "aerial_duels_won_per90": _volume_times_pct(aerial_vol, aerial_pct),
        "successful_crosses_per90": _volume_times_pct(cross_vol, cross_acc),
        "successful_smart_passes_per90": _volume_times_pct(smart_vol, smart_acc),
        "shots_on_target_per90": _volume_times_pct(shot_vol, shot_on_target_pct),
        "shot_assist_to_key_pass_ratio": _safe_divide(shot_assists, key_passes),
        "fouls_suffered_share": _safe_divide(
            fouls_suffered, fouls_suffered + fouls_committed
        ),
        "injury_days_per_spell": _safe_divide(inj_days, inj_count),
        "successful_progressive_runs_per90": _volume_times_pct(prog_runs, dribble_pct),
    }

    return pd.DataFrame(features, index=df.index)