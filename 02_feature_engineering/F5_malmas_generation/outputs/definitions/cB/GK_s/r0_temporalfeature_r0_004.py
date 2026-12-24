def _to_num(df, col):
    return pd.to_numeric(df[col], errors="coerce")


def _safe_ratio(num, den):
    den_clean = den.where(den > 0)
    return num / den_clean


def _group_zscore(values, groups):
    g = values.groupby(groups)
    mu = g.transform("mean")
    sd = g.transform("std")
    sd_clean = sd.where(sd > 0)
    return (values - mu) / sd_clean


def _group_log_deviation(values, groups):
    log_vals = np.log(values.where(values > 0))
    med = log_vals.groupby(groups).transform("median")
    return log_vals - med


def derive_keeper_features(df):
    out = pd.DataFrame(index=df.index)

    def has(cols):
        return all(c in df.columns for c in cols)

    # save_rate_tier_zscore
    if has(["Save rate, %", "tier"]):
        out["save_rate_tier_zscore"] = _group_zscore(
            _to_num(df, "Save rate, %"), df["tier"]
        )
    else:
        out["save_rate_tier_zscore"] = np.nan

    # prevented_goals_per_shot_faced
    if has(["Prevented goals per 90", "Shots against per 90"]):
        out["prevented_goals_per_shot_faced"] = _safe_ratio(
            _to_num(df, "Prevented goals per 90"),
            _to_num(df, "Shots against per 90"),
        )
    else:
        out["prevented_goals_per_shot_faced"] = np.nan

    # exits_per_shot_faced
    if has(["Exits per 90", "Shots against per 90"]):
        out["exits_per_shot_faced"] = _safe_ratio(
            _to_num(df, "Exits per 90"),
            _to_num(df, "Shots against per 90"),
        )
    else:
        out["exits_per_shot_faced"] = np.nan

    # avg_xg_per_shot_faced
    if has(["xG against per 90", "Shots against per 90"]):
        out["avg_xg_per_shot_faced"] = _safe_ratio(
            _to_num(df, "xG against per 90"),
            _to_num(df, "Shots against per 90"),
        )
    else:
        out["avg_xg_per_shot_faced"] = np.nan

    # mv_growth_over_season
    if has(["mv_start_eur", "mv_end_eur"]):
        start = _to_num(df, "mv_start_eur")
        end = _to_num(df, "mv_end_eur")
        out["mv_growth_over_season"] = (end - start) / start.where(start > 0)
    else:
        out["mv_growth_over_season"] = np.nan

    # mv_start_tier_log_deviation
    if has(["mv_start_eur", "tier"]):
        out["mv_start_tier_log_deviation"] = _group_log_deviation(
            _to_num(df, "mv_start_eur"), df["tier"]
        )
    else:
        out["mv_start_tier_log_deviation"] = np.nan

    # forward_pass_share
    if has(["Forward passes per 90", "Passes per 90"]):
        out["forward_pass_share"] = _safe_ratio(
            _to_num(df, "Forward passes per 90"),
            _to_num(df, "Passes per 90"),
        )
    else:
        out["forward_pass_share"] = np.nan

    # long_ball_share
    if has(["Long passes per 90", "Passes per 90"]):
        out["long_ball_share"] = _safe_ratio(
            _to_num(df, "Long passes per 90"),
            _to_num(df, "Passes per 90"),
        )
    else:
        out["long_ball_share"] = np.nan

    # minutes_per_appearance
    if has(["minutes", "matches"]):
        out["minutes_per_appearance"] = _safe_ratio(
            _to_num(df, "minutes"),
            _to_num(df, "matches"),
        )
    else:
        out["minutes_per_appearance"] = np.nan

    # avg_injury_spell_days
    if has(["inj_days_out", "inj_count"]):
        out["avg_injury_spell_days"] = _safe_ratio(
            _to_num(df, "inj_days_out"),
            _to_num(df, "inj_count"),
        )
    else:
        out["avg_injury_spell_days"] = np.nan

    return out