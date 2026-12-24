def _zscore_within(df, group_col, value_col):
    values = pd.to_numeric(df[value_col], errors='coerce')
    grp = values.groupby(df[group_col])
    mean = grp.transform('mean')
    std = grp.transform('std')
    std = std.where(std > 0)
    z = (values - mean) / std
    return z.replace([np.inf, -np.inf], np.nan)


def _percentile_within(df, group_col, value_col):
    values = pd.to_numeric(df[value_col], errors='coerce')
    pct = values.groupby(df[group_col]).rank(pct=True)
    return pct.where(values.notna())


def _ratio_to_group_median(df, group_col, value_col):
    values = pd.to_numeric(df[value_col], errors='coerce')
    grp = values.groupby(df[group_col])
    med = grp.transform('median')
    med = med.where(med != 0)
    ratio = values / med
    return ratio.replace([np.inf, -np.inf], np.nan)


def _deviation_from_group_mean(df, group_col, value_col):
    values = pd.to_numeric(df[value_col], errors='coerce')
    mean = values.groupby(df[group_col]).transform('mean')
    return values - mean


def derive_features(df):
    out = pd.DataFrame(index=df.index)

    specs = [
        ('xG_per90_zscore_within_tier', 'tier', 'xG per 90', _zscore_within),
        ('xA_per90_percentile_within_club_tier', 'club_tier', 'xA per 90', _percentile_within),
        ('minutes_ratio_to_tier_median', 'tier', 'minutes', _ratio_to_group_median),
        ('progressive_runs_deviation_from_club_tier_mean', 'club_tier', 'Progressive runs per 90', _deviation_from_group_mean),
        ('box_touches_zscore_within_tier', 'tier', 'Touches in box per 90', _zscore_within),
        ('offensive_duel_success_zscore_within_club_tier', 'club_tier', 'Offensive duels won, %', _zscore_within),
        ('dribble_success_zscore_within_tier', 'tier', 'Successful dribbles, %', _zscore_within),
        ('key_pass_rate_percentile_within_club_tier', 'club_tier', 'Key passes per 90', _percentile_within),
    ]

    for name, group_col, value_col, func in specs:
        if group_col in df.columns and value_col in df.columns:
            out[name] = func(df, group_col, value_col)
        else:
            out[name] = np.nan

    return out