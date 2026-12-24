def _get_numeric(df, col):
    if col not in df.columns:
        return None
    s = pd.to_numeric(df[col], errors="coerce")
    return s.replace([np.inf, -np.inf], np.nan)


def _get_raw(df, col):
    if col not in df.columns:
        return None
    return df[col]


def _safe_divide(num, den, require_positive_den=False):
    den_valid = den.notna() & ((den > 0) if require_positive_den else (den != 0))
    num_v = num.where(den_valid)
    den_v = den.where(den_valid)
    res = num_v / den_v
    return res.replace([np.inf, -np.inf], np.nan)


def _z_within_group(values, groups):
    def _standardise(s):
        std = s.std()
        if pd.isna(std) or std == 0:
            return pd.Series(np.nan, index=s.index)
        return (s - s.mean()) / std

    valid = values.notna() & groups.notna()
    result = pd.Series(np.nan, index=values.index, dtype=float)
    if valid.any():
        z = values[valid].groupby(groups[valid]).transform(_standardise)
        result.loc[valid] = z.astype(float)
    return result.replace([np.inf, -np.inf], np.nan)


def _age_stage_from_age(age):
    bins = [-np.inf, 21, 25, 29, np.inf]
    labels = ["early", "development", "prime", "late"]
    stage = pd.cut(age, bins=bins, labels=labels, right=True)
    return pd.Series(stage, index=age.index).astype(object).where(age.notna(), np.nan)


def compute_derived_features(df):
    out = pd.DataFrame(index=df.index)

    # 1. lost_defensive_duels_per_90
    dd90 = _get_numeric(df, "Defensive duels per 90")
    ddw = _get_numeric(df, "Defensive duels won, %")
    if dd90 is None or ddw is None:
        out["lost_defensive_duels_per_90"] = np.nan
    else:
        val = dd90 * (1 - ddw / 100)
        out["lost_defensive_duels_per_90"] = val.where(dd90.notna() & ddw.notna())
        out["lost_defensive_duels_per_90"] = out["lost_defensive_duels_per_90"].replace(
            [np.inf, -np.inf], np.nan
        )

    # 2. block_to_interception_ratio
    blk = _get_numeric(df, "Shots blocked per 90")
    intc = _get_numeric(df, "Interceptions per 90")
    if blk is None or intc is None:
        out["block_to_interception_ratio"] = np.nan
    else:
        out["block_to_interception_ratio"] = _safe_divide(
            blk, intc, require_positive_den=True
        )

    # 3. progressive_passes_z_within_club_tier
    pp90 = _get_numeric(df, "Progressive passes per 90")
    club_tier = _get_raw(df, "club_tier")
    if pp90 is None or club_tier is None:
        out["progressive_passes_z_within_club_tier"] = np.nan
    else:
        out["progressive_passes_z_within_club_tier"] = _z_within_group(
            pp90, club_tier
        )

    # 4. aerial_duel_win_z_within_tier
    adw = _get_numeric(df, "Aerial duels won, %")
    tier = _get_raw(df, "tier")
    if adw is None or tier is None:
        out["aerial_duel_win_z_within_tier"] = np.nan
    else:
        out["aerial_duel_win_z_within_tier"] = _z_within_group(adw, tier)

    # 5. progressive_vs_general_pass_accuracy_gap
    acc_prog = _get_numeric(df, "Accurate progressive passes, %")
    acc_all = _get_numeric(df, "Accurate passes, %")
    if acc_prog is None or acc_all is None:
        out["progressive_vs_general_pass_accuracy_gap"] = np.nan
    else:
        out["progressive_vs_general_pass_accuracy_gap"] = (acc_prog - acc_all).where(
            acc_prog.notna() & acc_all.notna()
        )

    # 6. progressive_runs_per_dribble_attempt
    prog_runs = _get_numeric(df, "Progressive runs per 90")
    dribbles = _get_numeric(df, "Dribbles per 90")
    if prog_runs is None or dribbles is None:
        out["progressive_runs_per_dribble_attempt"] = np.nan
    else:
        out["progressive_runs_per_dribble_attempt"] = _safe_divide(
            prog_runs, dribbles, require_positive_den=True
        )

    # 7. long_pass_share_of_distribution
    long_p = _get_numeric(df, "Long passes per 90")
    passes = _get_numeric(df, "Passes per 90")
    if long_p is None or passes is None:
        out["long_pass_share_of_distribution"] = np.nan
    else:
        out["long_pass_share_of_distribution"] = _safe_divide(
            long_p, passes, require_positive_den=True
        )

    # 8. sliding_tackle_share_of_defensive_duels
    slide = _get_numeric(df, "Sliding tackles per 90")
    dd90_again = _get_numeric(df, "Defensive duels per 90")
    if slide is None or dd90_again is None:
        out["sliding_tackle_share_of_defensive_duels"] = np.nan
    else:
        out["sliding_tackle_share_of_defensive_duels"] = _safe_divide(
            slide, dd90_again, require_positive_den=True
        )

    # 9. development_stage_by_tier
    # The career-stage band is derived from the raw "Age" column, which is
    # the permitted input; no separate pre-derived stage column is read.
    age = _get_numeric(df, "Age")
    tier_raw = _get_raw(df, "tier")
    if age is None or tier_raw is None:
        out["development_stage_by_tier"] = pd.Series(
            np.nan, index=df.index, dtype=object
        )
    else:
        stage = _age_stage_from_age(age)
        both_present = stage.notna() & tier_raw.notna()
        combined = stage.astype(str) + "_" + tier_raw.astype(str)
        out["development_stage_by_tier"] = combined.where(both_present, np.nan).astype(object)

    return out