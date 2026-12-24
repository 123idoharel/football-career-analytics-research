def _get_numeric(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _percent_valid(s):
    return s.where((s >= 0) & (s <= 100))


def _club_tier_step_on_transfer(df):
    tier = _get_numeric(df, "club_tier")
    tier_d = _get_numeric(df, "club_tier_d")
    return (tier_d - tier).rename("club_tier_step_on_transfer")


def _shot_stopping_prevented_share_of_xg(df):
    prevented = _get_numeric(df, "Prevented goals per 90")
    xg_against = _get_numeric(df, "xG against per 90")
    denom = xg_against.where(xg_against > 0)
    return (prevented / denom).rename("shot_stopping_prevented_share_of_xg")


def _market_value_vs_club_tier_peers(df):
    mv = _get_numeric(df, "mv_season_start_eur")
    tier = df["club_tier"] if "club_tier" in df.columns else pd.Series(np.nan, index=df.index)
    mv_pos = mv.where(mv > 0)
    log_mv = np.log(mv_pos)
    peer_mean = log_mv.groupby(tier).transform("mean")
    return (log_mv - peer_mean).rename("market_value_vs_club_tier_peers")


def _injury_concentration_ratio(df):
    max_days = _get_numeric(df, "inj_max_days")
    days_out = _get_numeric(df, "inj_days_out")
    denom = days_out.where(days_out > 0)
    return (max_days / denom).rename("injury_concentration_ratio")


def _failed_passes_per_90(df):
    passes = _get_numeric(df, "Passes per 90")
    acc = _percent_valid(_get_numeric(df, "Accurate passes, %"))
    return (passes * (100 - acc) / 100).rename("failed_passes_per_90")


def _long_ball_errors_per_90(df):
    long_passes = _get_numeric(df, "Long passes per 90")
    acc = _percent_valid(_get_numeric(df, "Accurate long passes, %"))
    return (long_passes * (100 - acc) / 100).rename("long_ball_errors_per_90")


def _pre_transfer_valuation_recorded_flag(df):
    mv = _get_numeric(df, "mv_pre_transfer_eur")
    flag = np.where(mv.notna(), (mv > 0).astype(float), np.nan)
    return pd.Series(flag, index=df.index, dtype=float, name="pre_transfer_valuation_recorded_flag")


def derive_goalkeeper_features(df):
    feature_builders = [
        _club_tier_step_on_transfer,
        _shot_stopping_prevented_share_of_xg,
        _market_value_vs_club_tier_peers,
        _injury_concentration_ratio,
        _failed_passes_per_90,
        _long_ball_errors_per_90,
        _pre_transfer_valuation_recorded_flag,
    ]
    out = {}
    for builder in feature_builders:
        series = builder(df)
        out[series.name] = series.reindex(df.index)
    return pd.DataFrame(out, index=df.index)