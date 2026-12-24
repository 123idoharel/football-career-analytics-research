def _numeric_series(df, col):
    return pd.to_numeric(df[col], errors="coerce").astype(float)


def _band(values, edges, labels):
    binned = pd.cut(values, bins=edges, labels=labels, right=True, include_lowest=True)
    return binned.astype(float)


def _indicator(values, condition):
    out = pd.Series(np.nan, index=values.index, dtype=float)
    valid = values.notna()
    out[valid] = condition[valid].astype(float)
    return out


def derive_features(df):
    result = pd.DataFrame(index=df.index)

    required = {
        "minutes": ["minutes_workload_band", "minutes_log1p"],
        "mv_end_eur": ["mv_end_log10"],
        "inj_days_out": ["injury_burden_band"],
        "age": ["age_development_stage"],
        "Penalties taken": ["is_designated_penalty_taker"],
        "inj_count": ["has_injury_history_season"],
        "tier": ["is_top_tier_league"],
    }

    for base_col, feature_names in required.items():
        if base_col not in df.columns:
            for name in feature_names:
                result[name] = np.nan
            continue

        values = _numeric_series(df, base_col)

        if base_col == "minutes":
            result["minutes_workload_band"] = _band(
                values, [0, 900, 1800, 2700, np.inf], [1, 2, 3, 4]
            )
            result["minutes_log1p"] = np.log1p(values.where(values >= 0))

        elif base_col == "mv_end_eur":
            positive = values.where(values > 0)
            result["mv_end_log10"] = np.log10(positive)

        elif base_col == "inj_days_out":
            result["injury_burden_band"] = _band(
                values, [-np.inf, 0, 28, 84, np.inf], [0, 1, 2, 3]
            )

        elif base_col == "age":
            result["age_development_stage"] = _band(
                values, [-np.inf, 21, 24, 28, np.inf], [1, 2, 3, 4]
            )

        elif base_col == "Penalties taken":
            result["is_designated_penalty_taker"] = _indicator(values, values >= 1)

        elif base_col == "inj_count":
            result["has_injury_history_season"] = _indicator(values, values > 0)

        elif base_col == "tier":
            result["is_top_tier_league"] = _indicator(values, values == 1)

    return result[[
        "minutes_workload_band",
        "minutes_log1p",
        "mv_end_log10",
        "injury_burden_band",
        "age_development_stage",
        "is_designated_penalty_taker",
        "has_injury_history_season",
        "is_top_tier_league",
    ]]