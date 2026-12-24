def _numeric(s):
    return pd.to_numeric(s, errors="coerce")


def _nan_series(index):
    return pd.Series(np.nan, index=index, dtype="float64")


def _has_columns(df, cols):
    return all(c in df.columns for c in cols)


def _z_within(df, value_col, keys):
    x = _numeric(df[value_col])
    grp_keys = [df[k] for k in keys]
    g = x.groupby(grp_keys)
    grp_mean = g.transform("mean")
    grp_std = g.transform("std")
    grp_std = grp_std.where(grp_std != 0)
    return (x - grp_mean) / grp_std


def _pct_rank_within(df, value_col, keys):
    x = _numeric(df[value_col])
    grp_keys = [df[k] for k in keys]
    return x.groupby(grp_keys).rank(pct=True, na_option="keep")


def _dev_from_group_mean(df, value_col, keys):
    x = _numeric(df[value_col])
    grp_keys = [df[k] for k in keys]
    grp_mean = x.groupby(grp_keys).transform("mean")
    return x - grp_mean


def _dev_from_group_median(df, value_col, keys):
    x = _numeric(df[value_col])
    grp_keys = [df[k] for k in keys]
    grp_median = x.groupby(grp_keys).transform("median")
    return x - grp_median


def _ratio_to_group_mean(df, value_col, keys):
    x = _numeric(df[value_col])
    grp_keys = [df[k] for k in keys]
    grp_mean = x.groupby(grp_keys).transform("mean")
    grp_mean = grp_mean.where(grp_mean != 0)
    return x / grp_mean


def _ratio_to_median(df, value_col, keys):
    x = _numeric(df[value_col])
    grp_keys = [df[k] for k in keys]
    grp_median = x.groupby(grp_keys).transform("median")
    grp_median = grp_median.where(grp_median != 0)
    return x / grp_median


def _feature_specs():
    return [
        {
            "name": "prog_passes_z_within_club_tier",
            "base": ["tier", "club_tier", "Progressive passes per 90"],
            "keys": ["tier", "club_tier"],
            "func": lambda df, keys: _z_within(df, "Progressive passes per 90", keys),
        },
        {
            "name": "xA_per90_pct_rank_within_club_tier",
            "base": ["tier", "club_tier", "xA per 90"],
            "keys": ["tier", "club_tier"],
            "func": lambda df, keys: _pct_rank_within(df, "xA per 90", keys),
        },
        {
            "name": "off_duels_won_z_within_tier",
            "base": ["tier", "Offensive duels won, %"],
            "keys": ["tier"],
            "func": lambda df, keys: _z_within(df, "Offensive duels won, %", keys),
        },
        {
            "name": "minutes_ratio_to_tier_median",
            "base": ["tier", "minutes"],
            "keys": ["tier"],
            "func": lambda df, keys: _ratio_to_median(df, "minutes", keys),
        },
        {
            "name": "def_duels_won_z_within_club_tier",
            "base": ["tier", "club_tier", "Defensive duels won, %"],
            "keys": ["tier", "club_tier"],
            "func": lambda df, keys: _z_within(df, "Defensive duels won, %", keys),
        },
        {
            "name": "dribbles_per90_dev_from_tier_mean",
            "base": ["tier", "Dribbles per 90"],
            "keys": ["tier"],
            "func": lambda df, keys: _dev_from_group_mean(df, "Dribbles per 90", keys),
        },
        {
            "name": "pass_to_box_volume_ratio_to_club_tier",
            "base": ["tier", "club_tier", "Passes to penalty area per 90"],
            "keys": ["tier", "club_tier"],
            "func": lambda df, keys: _ratio_to_group_mean(df, "Passes to penalty area per 90", keys),
        },
        {
            "name": "touches_in_box_z_within_tier",
            "base": ["tier", "Touches in box per 90"],
            "keys": ["tier"],
            "func": lambda df, keys: _z_within(df, "Touches in box per 90", keys),
        },
        {
            "name": "goal_conversion_dev_from_club_tier_median",
            "base": ["tier", "club_tier", "Goal conversion, %"],
            "keys": ["tier", "club_tier"],
            "func": lambda df, keys: _dev_from_group_median(df, "Goal conversion, %", keys),
        },
        {
            "name": "attacking_actions_pct_rank_within_tier",
            "base": ["tier", "Successful attacking actions per 90"],
            "keys": ["tier"],
            "func": lambda df, keys: _pct_rank_within(df, "Successful attacking actions per 90", keys),
        },
    ]


def derive_midfielder_features(df):
    out = pd.DataFrame(index=df.index)
    for spec in _feature_specs():
        name = spec["name"]
        if not _has_columns(df, spec["base"]):
            out[name] = _nan_series(df.index)
            continue
        try:
            values = spec["func"](df, spec["keys"])
            out[name] = pd.Series(values, index=df.index, dtype="float64")
        except Exception:
            out[name] = _nan_series(df.index)
    return out