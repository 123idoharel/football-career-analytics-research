def _require_columns(df, columns):
    missing = [c for c in columns if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required base_columns: {missing}")


def _chronic_injury_flag(df):
    days = pd.to_numeric(df["inj_days_out"], errors="coerce")
    count = pd.to_numeric(df["inj_count"], errors="coerce")

    out = pd.Series(np.nan, index=df.index, dtype="float64")
    both_known = days.notna() & count.notna()
    out[both_known] = 0.0
    out[(days > 61) | (count >= 2)] = 1.0
    out.name = "chronic_injury_flag"
    return out


def _age_career_stage(df):
    age = pd.to_numeric(df["age"], errors="coerce")
    conditions = [
        age <= 21,
        (age > 21) & (age < 30),
        age >= 30,
    ]
    choices = ["prospect", "prime", "veteran"]
    values = np.select(conditions, choices, default=None)
    out = pd.Series(values, index=df.index, dtype="object")
    out[age.isna()] = None
    out.name = "age_career_stage"
    return out


def _goal_conversion_volume_gated(df):
    shots = pd.to_numeric(df["Shots per 90"], errors="coerce")
    conv = pd.to_numeric(df["Goal conversion, %"], errors="coerce")
    out = pd.Series(
        np.where(shots >= 1.0, conv, np.nan),
        index=df.index,
        dtype="float64",
        name="goal_conversion_volume_gated",
    )
    return out


def _box_arrival_pct_rank_within_tier(df):
    touches = pd.to_numeric(df["Touches in box per 90"], errors="coerce")
    tmp = pd.DataFrame({"value": touches, "tier": df["tier"]}, index=df.index)
    ranks = tmp.groupby("tier", dropna=True)["value"].rank(pct=True)
    ranks = ranks.reindex(df.index).astype("float64")
    ranks.name = "box_arrival_pct_rank_within_tier"
    return ranks


def _shot_volume_z_within_tier(df):
    shots = pd.to_numeric(df["Shots per 90"], errors="coerce")
    tmp = pd.DataFrame({"value": shots, "tier": df["tier"]}, index=df.index)
    grouped = tmp.groupby("tier", dropna=True)["value"]
    group_mean = grouped.transform("mean")
    group_std = grouped.transform("std")
    z = (tmp["value"] - group_mean) / group_std
    z = z.where(group_std != 0)
    z = z.replace([np.inf, -np.inf], np.nan).astype("float64")
    z.name = "shot_volume_z_within_tier"
    return z


def _build_up_involvement_log(df):
    second = pd.to_numeric(df["Second assists per 90"], errors="coerce")
    third = pd.to_numeric(df["Third assists per 90"], errors="coerce")
    total = second + third
    out = np.log1p(total.where(total > -1))
    out = pd.Series(out, index=df.index, dtype="float64",
                    name="build_up_involvement_log")
    return out


def derive_features(df):
    _require_columns(df, [
        "inj_days_out", "inj_count",
        "age",
        "Shots per 90", "Goal conversion, %",
        "Touches in box per 90", "tier",
        "Second assists per 90", "Third assists per 90",
    ])

    out = pd.DataFrame(index=df.index)
    out["chronic_injury_flag"] = _chronic_injury_flag(df)
    out["age_career_stage"] = _age_career_stage(df)
    out["goal_conversion_volume_gated"] = _goal_conversion_volume_gated(df)
    out["box_arrival_pct_rank_within_tier"] = _box_arrival_pct_rank_within_tier(df)
    out["shot_volume_z_within_tier"] = _shot_volume_z_within_tier(df)
    out["build_up_involvement_log"] = _build_up_involvement_log(df)
    return out