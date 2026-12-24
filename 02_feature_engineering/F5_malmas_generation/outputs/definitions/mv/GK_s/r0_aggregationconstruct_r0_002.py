def _numeric_col(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    return pd.to_numeric(df[col], errors="coerce")


def _group_key(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype=object)
    return df[col]


def _group_zscore(values, keys):
    grouped = values.groupby(keys)
    mean = grouped.transform("mean")
    std = grouped.transform("std").replace(0, np.nan)
    return (values - mean) / std


def _group_percentile(values, keys):
    valid = values.notna()
    out = pd.Series(np.nan, index=values.index, dtype=float)
    if valid.any():
        out.loc[valid] = values[valid].groupby(keys[valid]).rank(pct=True)
    return out


def _group_median_deviation(values, keys):
    median = values.groupby(keys).transform("median")
    return values - median


def _group_median_ratio(values, keys):
    median = values.groupby(keys).transform("median").replace(0, np.nan)
    return values / median


def derive_goalkeeper_features(df):
    idx = df.index
    out = pd.DataFrame(index=idx)

    tier = _group_key(df, "tier")
    club_tier = _group_key(df, "club_tier")

    prevented = _numeric_col(df, "Prevented goals per 90")
    shots_against = _numeric_col(df, "Shots against per 90")
    accurate_pass = _numeric_col(df, "Accurate passes, %")
    save_rate = _numeric_col(df, "Save rate, %")
    minutes = _numeric_col(df, "minutes")
    clean_sheet = _numeric_col(df, "clean_sheet_rate")
    mv_start = _numeric_col(df, "mv_season_start_eur")
    mv_end = _numeric_col(df, "mv_season_end_eur")
    long_pass = _numeric_col(df, "Average long pass length, m")

    # prevented_goals_tier_zscore
    out["prevented_goals_tier_zscore"] = _group_zscore(prevented, tier)

    # pass_accuracy_club_tier_percentile
    out["pass_accuracy_club_tier_percentile"] = _group_percentile(accurate_pass, club_tier)

    # save_rate_tier_deviation
    out["save_rate_tier_deviation"] = _group_median_deviation(save_rate, tier)

    # minutes_share_of_tier_median
    out["minutes_share_of_tier_median"] = minutes / minutes.groupby(tier).transform("median").replace(0, np.nan)

    # clean_sheet_rate_tier_deviation
    out["clean_sheet_rate_tier_deviation"] = _group_median_deviation(clean_sheet, tier)

    # valuation_momentum_log_ratio
    valid_momentum = (mv_start > 0) & (mv_end > 0)
    safe_start = mv_start.where(valid_momentum)
    safe_end = mv_end.where(valid_momentum)
    ratio = safe_end / safe_start
    out["valuation_momentum_log_ratio"] = np.log(ratio.where(ratio > 0))

    # long_pass_length_club_tier_zscore
    out["long_pass_length_club_tier_zscore"] = _group_zscore(long_pass, club_tier)

    # log_market_value_tier_relative
    valid_value = mv_end > 0
    log_value = np.log(mv_end.where(valid_value))
    out["log_market_value_tier_relative"] = log_value - log_value.groupby(tier).transform("median")

    # prevented_goals_per_shot_faced
    out["prevented_goals_per_shot_faced"] = prevented / shots_against.replace(0, np.nan)

    return out