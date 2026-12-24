def _get_numeric_column(df, column_name):
    if column_name in df.columns:
        return pd.to_numeric(df[column_name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _safe_ratio(numerator, denominator):
    valid_denominator = denominator.where(denominator > 0)
    return numerator / valid_denominator


def _minutes_trend_slope(df):
    slot_columns = [f"minutes_s{k}" for k in range(1, 6)]
    slot_values = np.column_stack(
        [_get_numeric_column(df, col).to_numpy() for col in slot_columns]
    )
    slot_ks = np.arange(1, 6, dtype=float)
    slopes = np.full(len(df), np.nan, dtype=float)

    for i in range(slot_values.shape[0]):
        row = slot_values[i]
        observed = ~np.isnan(row)
        if observed.sum() < 2:
            continue
        x = -slot_ks[observed]
        y = row[observed]
        slopes[i] = np.polyfit(x, y, 1)[0]

    return pd.Series(slopes, index=df.index, dtype=float)


def _xa_recent_vs_own_history(df):
    slot_columns = [f"xA per 90_s{k}" for k in range(1, 6)]
    slot_frame = pd.DataFrame(
        {col: _get_numeric_column(df, col) for col in slot_columns},
        index=df.index,
    )
    s1 = slot_frame["xA per 90_s1"]
    own_mean = slot_frame.mean(axis=1, skipna=True)
    valid_mean = own_mean.where(own_mean > 0)
    return s1 / valid_mean


def _required_columns_present(df, required):
    return all(col in df.columns for col in required)


def generate_derived_features(df):
    result = pd.DataFrame(index=df.index)

    # box_pass_share_s1
    passes_box = _get_numeric_column(df, "Passes to penalty area per 90_s1")
    passes_total = _get_numeric_column(df, "Passes per 90_s1")
    result["box_pass_share_s1"] = _safe_ratio(passes_box, passes_total)

    # injury_days_per_1000_minutes_s1
    inj_days = _get_numeric_column(df, "inj_days_out_s1")
    minutes_s1 = _get_numeric_column(df, "minutes_s1")
    result["injury_days_per_1000_minutes_s1"] = (
        _safe_ratio(inj_days, minutes_s1) * 1000
    )

    # defensive_action_share_s1
    def_actions = _get_numeric_column(df, "Successful defensive actions per 90_s1")
    att_actions = _get_numeric_column(df, "Successful attacking actions per 90_s1")
    result["defensive_action_share_s1"] = _safe_ratio(
        def_actions, def_actions + att_actions
    )

    # minutes_trend_slope
    result["minutes_trend_slope"] = _minutes_trend_slope(df)

    # yellow_cards_per_foul_s1
    yellow_cards = _get_numeric_column(df, "Yellow cards per 90_s1")
    fouls = _get_numeric_column(df, "Fouls per 90_s1")
    result["yellow_cards_per_foul_s1"] = _safe_ratio(yellow_cards, fouls)

    # box_touches_per_shot_s1
    box_touches = _get_numeric_column(df, "Touches in box per 90_s1")
    shots = _get_numeric_column(df, "Shots per 90_s1")
    result["box_touches_per_shot_s1"] = _safe_ratio(box_touches, shots)

    # xA_recent_vs_own_history
    result["xA_recent_vs_own_history"] = _xa_recent_vs_own_history(df)

    # net_fouls_won_s1
    fouls_suffered = _get_numeric_column(df, "Fouls suffered per 90_s1")
    fouls_committed = _get_numeric_column(df, "Fouls per 90_s1")
    result["net_fouls_won_s1"] = fouls_suffered - fouls_committed

    feature_order = [
        "box_pass_share_s1",
        "injury_days_per_1000_minutes_s1",
        "defensive_action_share_s1",
        "minutes_trend_slope",
        "yellow_cards_per_foul_s1",
        "box_touches_per_shot_s1",
        "xA_recent_vs_own_history",
        "net_fouls_won_s1",
    ]
    return result[feature_order]