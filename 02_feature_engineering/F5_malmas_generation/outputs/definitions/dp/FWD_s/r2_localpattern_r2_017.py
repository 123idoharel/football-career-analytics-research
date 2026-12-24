def _numeric_col(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors='coerce')
    return pd.Series(np.nan, index=df.index, dtype=float)


def _tier_col(df):
    if 'tier' in df.columns:
        return df['tier']
    return pd.Series(np.nan, index=df.index, dtype=object)


def _tier_pct_rank(values, tier):
    out = pd.Series(np.nan, index=values.index, dtype=float)
    valid = values.notna() & tier.notna()
    if valid.any():
        ranked = values[valid].groupby(tier[valid]).rank(pct=True)
        out.loc[valid] = ranked.astype(float)
    return out


def _tier_zscore(values, tier):
    out = pd.Series(np.nan, index=values.index, dtype=float)
    valid = values.notna() & tier.notna()
    if valid.any():
        sub = values[valid]
        grp = sub.groupby(tier[valid])
        mean = grp.transform('mean')
        std = grp.transform('std').replace(0, np.nan)
        z = (sub - mean) / std
        out.loc[valid] = z.astype(float)
    return out


def derive_features(df):
    tier = _tier_col(df)

    xg90 = _numeric_col(df, 'xG per 90')
    shots90 = _numeric_col(df, 'Shots per 90')
    sot_pct = _numeric_col(df, 'Shots on target, %')
    goals90 = _numeric_col(df, 'Goals per 90')
    prog90 = _numeric_col(df, 'Progressive passes per 90')
    acc_prog_pct = _numeric_col(df, 'Accurate progressive passes, %')
    pen_pass90 = _numeric_col(df, 'Passes to penalty area per 90')
    acc_pen_pct = _numeric_col(df, 'Accurate passes to penalty area, %')
    aerial90 = _numeric_col(df, 'Aerial duels per 90')
    aerial_won_pct = _numeric_col(df, 'Aerial duels won, %')
    dribbles90 = _numeric_col(df, 'Dribbles per 90')

    result = pd.DataFrame(index=df.index)

    result['xg_per90_tier_pct_rank_s1'] = _tier_pct_rank(xg90, tier)

    result['shots_on_target_per90_s1'] = shots90 * (sot_pct / 100)

    result['goals_minus_xg_per90_s1'] = goals90 - xg90

    result['progressive_passes_successful_per90_s1'] = prog90 * (acc_prog_pct / 100)

    result['box_passes_completed_per90_s1'] = pen_pass90 * (acc_pen_pct / 100)

    result['aerial_duels_won_per90_s1'] = aerial90 * (aerial_won_pct / 100)

    thin = (aerial90 < 1.0).astype(float)
    result['aerial_sample_thin_flag_s1'] = thin.where(
        aerial_won_pct.notna() & aerial90.notna(), np.nan
    )

    result['dribbles_per90_tier_zscore_s1'] = _tier_zscore(dribbles90, tier)

    return result