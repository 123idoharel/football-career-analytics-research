def _recency_weighted_mean(df, prefix, slots=5, decay=0.6):
    cols = [f"{prefix}_s{k}" for k in range(1, slots + 1)]
    present = [(k, c) for k, c in enumerate(cols, start=1) if c in df.columns]
    if not present:
        return pd.Series(np.nan, index=df.index, dtype=float)

    numerator = pd.Series(0.0, index=df.index)
    denominator = pd.Series(0.0, index=df.index)
    for k, c in present:
        values = pd.to_numeric(df[c], errors="coerce")
        w = decay ** (k - 1)
        observed = values.notna()
        numerator = numerator + values.fillna(0.0) * w
        denominator = denominator + observed.astype(float) * w

    result = numerator / denominator.where(denominator > 0)
    return result.astype(float)


def _safe_ratio(df, num_col, den_col, require_positive_denominator=True):
    out = pd.Series(np.nan, index=df.index, dtype=float)
    if num_col not in df.columns or den_col not in df.columns:
        return out

    num = pd.to_numeric(df[num_col], errors="coerce")
    den = pd.to_numeric(df[den_col], errors="coerce")
    valid = num.notna() & den.notna()
    if require_positive_denominator:
        valid = valid & (den > 0)
    else:
        valid = valid & (den != 0)

    out[valid] = num[valid] / den[valid]
    return out


def derive_goalkeeper_features(df):
    features = {}

    features["shots_against_recency_weighted_mean"] = _recency_weighted_mean(
        df, "Shots against per 90"
    )
    features["prevented_goals_recency_weighted_mean"] = _recency_weighted_mean(
        df, "Prevented goals per 90"
    )
    features["long_pass_accuracy_recency_weighted_mean"] = _recency_weighted_mean(
        df, "Accurate long passes, %"
    )
    features["vertical_pass_share_s1"] = _safe_ratio(
        df, "Vertical passes per 90_s1", "Passes per 90_s1", require_positive_denominator=True
    )
    features["conceded_goals_recency_weighted_mean"] = _recency_weighted_mean(
        df, "Conceded goals per 90"
    )
    features["clean_sheet_rate_recency_weighted_mean"] = _recency_weighted_mean(
        df, "clean_sheet_rate"
    )
    features["market_value_momentum_at_transfer"] = _safe_ratio(
        df, "mv_pre_transfer_eur", "mv_season_start_eur_s1", require_positive_denominator=True
    )
    features["injury_single_spell_concentration_s1"] = _safe_ratio(
        df, "inj_max_days_s1", "inj_days_out_s1", require_positive_denominator=True
    )

    return pd.DataFrame(features, index=df.index)