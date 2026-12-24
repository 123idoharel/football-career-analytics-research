def _has_columns(df, required):
    return all(c in df.columns for c in required)


def _numeric(df, name):
    return pd.to_numeric(df[name], errors='coerce')


def _center_by_group(values, group):
    group_mean = values.groupby(group).transform('mean')
    return values - group_mean


def _safe_product_pct(df, count_col, pct_col):
    count = _numeric(df, count_col)
    pct = _numeric(df, pct_col)
    return count * pct / 100.0


def engineer_features(df):
    out = pd.DataFrame(index=df.index)

    # vertical_pass_accuracy_vs_tier_mean
    req = ['Accurate vertical passes, %', 'tier']
    if _has_columns(df, req):
        acc = _numeric(df, 'Accurate vertical passes, %')
        tier = df['tier']
        centred = _center_by_group(acc, tier)
        centred = centred.where(acc.notna() & tier.notna())
        out['vertical_pass_accuracy_vs_tier_mean'] = centred
    else:
        out['vertical_pass_accuracy_vs_tier_mean'] = np.nan

    # completed_passes_per90
    req = ['Passes per 90', 'Accurate passes, %']
    if _has_columns(df, req):
        out['completed_passes_per90'] = _safe_product_pct(
            df, 'Passes per 90', 'Accurate passes, %')
    else:
        out['completed_passes_per90'] = np.nan

    # completed_passes_into_box_per90
    req = ['Passes to penalty area per 90', 'Accurate passes to penalty area, %']
    if _has_columns(df, req):
        out['completed_passes_into_box_per90'] = _safe_product_pct(
            df, 'Passes to penalty area per 90', 'Accurate passes to penalty area, %')
    else:
        out['completed_passes_into_box_per90'] = np.nan

    # crosses_per90_vs_tier_mean
    req = ['Crosses per 90', 'tier']
    if _has_columns(df, req):
        crosses = _numeric(df, 'Crosses per 90')
        tier = df['tier']
        centred = _center_by_group(crosses, tier)
        out['crosses_per90_vs_tier_mean'] = centred.where(crosses.notna() & tier.notna())
    else:
        out['crosses_per90_vs_tier_mean'] = np.nan

    # attacking_actions_vs_tier_mean
    req = ['Successful attacking actions per 90', 'tier']
    if _has_columns(df, req):
        actions = _numeric(df, 'Successful attacking actions per 90')
        tier = df['tier']
        centred = _center_by_group(actions, tier)
        out['attacking_actions_vs_tier_mean'] = centred.where(actions.notna() & tier.notna())
    else:
        out['attacking_actions_vs_tier_mean'] = np.nan

    # log_market_value_vs_tier_mean
    req = ['mv_pre_transfer_eur', 'tier']
    if _has_columns(df, req):
        mv = _numeric(df, 'mv_pre_transfer_eur')
        tier = df['tier']
        mv_clipped = mv.clip(lower=0)
        log_mv = pd.Series(np.log1p(mv_clipped.values), index=df.index)
        log_mv = log_mv.where(mv.notna())
        centred = _center_by_group(log_mv, tier)
        out['log_market_value_vs_tier_mean'] = centred.where(mv.notna() & tier.notna())
    else:
        out['log_market_value_vs_tier_mean'] = np.nan

    # injury_days_per_match_played
    req = ['inj_days_out', 'matches']
    if _has_columns(df, req):
        days = _numeric(df, 'inj_days_out')
        matches = _numeric(df, 'matches')
        valid = matches > 0
        denom = matches.where(valid)
        out['injury_days_per_match_played'] = (days / denom).where(valid & days.notna())
    else:
        out['injury_days_per_match_played'] = np.nan

    # duel_success_vs_club_tier_mean
    req = ['Duels won, %', 'club_tier']
    if _has_columns(df, req):
        duels = _numeric(df, 'Duels won, %')
        club_tier = df['club_tier']
        centred = _center_by_group(duels, club_tier)
        out['duel_success_vs_club_tier_mean'] = centred.where(duels.notna() & club_tier.notna())
    else:
        out['duel_success_vs_club_tier_mean'] = np.nan

    return out