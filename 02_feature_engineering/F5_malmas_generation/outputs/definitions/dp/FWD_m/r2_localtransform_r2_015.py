def _get_numeric_column(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_matrix(df, prefix, slots):
    cols = [_get_numeric_column(df, f"{prefix}_s{k}") for k in slots]
    return np.column_stack([c.to_numpy() for c in cols]) if cols else np.empty((len(df), 0))


def _slotwise_product_mean(df, vol_prefix, rate_prefix, slots=range(1, 6)):
    vol = _slot_matrix(df, vol_prefix, slots)
    rate = _slot_matrix(df, rate_prefix, slots)
    if vol.shape[1] == 0:
        return pd.Series(np.nan, index=df.index, dtype=float)
    product = vol * rate / 100.0
    valid = ~np.isnan(vol) & ~np.isnan(rate)
    product = np.where(valid, product, np.nan)
    with np.errstate(invalid="ignore"):
        counts = valid.sum(axis=1)
        sums = np.nansum(product, axis=1)
        result = np.where(counts >= 1, sums / np.maximum(counts, 1), np.nan)
    return pd.Series(result, index=df.index, dtype=float)


def _minutes_trend_slope(df, slots=range(1, 6)):
    mat = _slot_matrix(df, "minutes", slots)
    n = len(df)
    out = np.full(n, np.nan, dtype=float)
    if mat.shape[1] == 0:
        return pd.Series(out, index=df.index, dtype=float)
    t_all = np.array([-float(k) for k in slots])
    for i in range(n):
        row = mat[i]
        mask = ~np.isnan(row)
        if mask.sum() >= 2:
            slope = np.polyfit(t_all[mask], row[mask], 1)[0]
            out[i] = slope
    return pd.Series(out, index=df.index, dtype=float)


def _high_scoring_share(df, slots=range(1, 6), threshold=0.61):
    mat = _slot_matrix(df, "Goals per 90", slots)
    if mat.shape[1] == 0:
        return pd.Series(np.nan, index=df.index, dtype=float)
    observed = ~np.isnan(mat)
    tagged = observed & (mat > threshold)
    n_obs = observed.sum(axis=1)
    n_tag = tagged.sum(axis=1)
    share = np.full(len(df), np.nan, dtype=float)
    ok = n_obs > 0
    share[ok] = n_tag[ok] / n_obs[ok]
    return pd.Series(share, index=df.index, dtype=float)


def _xg_quantile_position(df):
    x = _get_numeric_column(df, "xG per 90_s1").to_numpy()
    anchors_x = np.array([0.07, 0.17, 0.26, 0.37, 0.56])
    anchors_y = np.array([0.05, 0.25, 0.50, 0.75, 0.95])
    out = np.full(len(df), np.nan, dtype=float)
    mask = ~np.isnan(x)
    if mask.any():
        out[mask] = np.interp(x[mask], anchors_x, anchors_y)
    return pd.Series(out, index=df.index, dtype=float)


def _minutes_per_appearance_s1(df):
    minutes = _get_numeric_column(df, "minutes_s1").to_numpy()
    matches = _get_numeric_column(df, "matches_s1").to_numpy()
    out = np.full(len(df), np.nan, dtype=float)
    ok = (~np.isnan(minutes)) & (~np.isnan(matches)) & (matches > 0)
    out[ok] = minutes[ok] / matches[ok]
    return pd.Series(out, index=df.index, dtype=float)


def _log_value_per_output_s1(df):
    mv = _get_numeric_column(df, "mv_pre_transfer_eur").to_numpy()
    xg = _get_numeric_column(df, "xG per 90_s1").to_numpy()
    xa = _get_numeric_column(df, "xA per 90_s1").to_numpy()
    denom = xg + xa
    out = np.full(len(df), np.nan, dtype=float)
    with np.errstate(invalid="ignore", divide="ignore"):
        ok = (mv > 0) & (denom > 0)
        out[ok] = np.log1p(mv[ok]) / denom[ok]
    return pd.Series(out, index=df.index, dtype=float)


def derive_features(df):
    result = pd.DataFrame(index=df.index)

    result["shots_on_target_per90_mean"] = _slotwise_product_mean(
        df, "Shots per 90", "Shots on target, %"
    )
    result["completed_progressive_passes_per90_mean"] = _slotwise_product_mean(
        df, "Progressive passes per 90", "Accurate progressive passes, %"
    )
    result["minutes_trend_slope"] = _minutes_trend_slope(df)
    result["high_scoring_season_share"] = _high_scoring_share(df)
    result["xg90_s1_population_quantile_position"] = _xg_quantile_position(df)
    result["minutes_per_appearance_s1"] = _minutes_per_appearance_s1(df)
    result["pressing_duel_wins_per90_mean"] = _slotwise_product_mean(
        df, "Defensive duels per 90", "Defensive duels won, %"
    )
    result["log_value_per_output_s1"] = _log_value_per_output_s1(df)

    return result