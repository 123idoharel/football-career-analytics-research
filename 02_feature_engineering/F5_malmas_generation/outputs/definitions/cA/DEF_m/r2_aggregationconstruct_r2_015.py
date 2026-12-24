MAX_SLOTS = 5


def _numeric_series(df, col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_matrix(df, prefix):
    data = {k: _numeric_series(df, f"{prefix}_s{k}") for k in range(1, MAX_SLOTS + 1)}
    return pd.DataFrame(data, index=df.index, dtype=float)


def _paid_transfer_share_of_prior_moves_s1(df):
    num = _numeric_series(df, "tm_prior_paid_transfer_count_s1")
    den = _numeric_series(df, "tm_prior_move_count_s1")
    safe_den = den.where(den > 0)
    return num / safe_den


def _final_third_entry_volume_mean_observed(df):
    passes = _slot_matrix(df, "Passes to final third per 90")
    accuracy = _slot_matrix(df, "Accurate passes to final third, %")
    f = passes * accuracy / 100.0
    return f.mean(axis=1, skipna=True)


def _in_season_valuation_drift_s1(df):
    end = _numeric_series(df, "mv_end_eur_s1").where(lambda s: s > 0)
    start = _numeric_series(df, "mv_start_eur_s1").where(lambda s: s > 0)
    return np.log(end) - np.log(start)


def _tackle_share_of_defensive_actions_s1(df):
    tackles = _numeric_series(df, "Sliding tackles per 90_s1")
    actions = _numeric_series(df, "Successful defensive actions per 90_s1")
    safe_den = actions.where(actions > 0)
    return tackles / safe_den


def _shot_blocking_volume_mean_observed(df):
    blocks = _slot_matrix(df, "Shots blocked per 90")
    return blocks.mean(axis=1, skipna=True)


def _progressive_carry_success_s1(df):
    runs = _numeric_series(df, "Progressive runs per 90_s1")
    dribble_pct = _numeric_series(df, "Successful dribbles, %_s1")
    return runs * dribble_pct / 100.0


def _pass_length_std_observed(df):
    lengths = _slot_matrix(df, "Average pass length, m")
    count = lengths.notna().sum(axis=1)
    std = lengths.std(axis=1, ddof=0, skipna=True)
    return std.where(count >= 2)


def _progressive_accuracy_change_oldest_to_newest(df):
    values = _slot_matrix(df, "Accurate progressive passes, %")
    minutes = _slot_matrix(df, "minutes")
    valid = values.notna() & minutes.notna()
    masked = values.where(valid)
    count = masked.notna().sum(axis=1)
    newest = masked.bfill(axis=1).iloc[:, 0]
    oldest = masked.ffill(axis=1).iloc[:, -1]
    return (newest - oldest).where(count >= 2)


def derive_features(df):
    out = pd.DataFrame(index=df.index)
    out["paid_transfer_share_of_prior_moves_s1"] = _paid_transfer_share_of_prior_moves_s1(df)
    out["final_third_entry_volume_mean_observed"] = _final_third_entry_volume_mean_observed(df)
    out["in_season_valuation_drift_s1"] = _in_season_valuation_drift_s1(df)
    out["tackle_share_of_defensive_actions_s1"] = _tackle_share_of_defensive_actions_s1(df)
    out["shot_blocking_volume_mean_observed"] = _shot_blocking_volume_mean_observed(df)
    out["progressive_carry_success_s1"] = _progressive_carry_success_s1(df)
    out["pass_length_std_observed"] = _pass_length_std_observed(df)
    out["progressive_accuracy_change_oldest_to_newest"] = _progressive_accuracy_change_oldest_to_newest(df)
    return out