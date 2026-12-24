SLOTS = 5
SLOT_IDX = np.arange(1, SLOTS + 1)


def _series(df, name):
    if name in df.columns:
        return pd.to_numeric(df[name], errors="coerce").astype(float)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _slot_matrix(df, prefix):
    arr = np.full((len(df), SLOTS), np.nan, dtype=float)
    for i, k in enumerate(SLOT_IDX):
        col = f"{prefix}_s{k}"
        if col in df.columns:
            arr[:, i] = pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
    return arr


def _masked_mean(arr, obs):
    cnt = obs.sum(axis=1)
    total = np.where(obs, arr, 0.0).sum(axis=1)
    safe = np.where(cnt > 0, cnt, 1)
    return np.where(cnt > 0, total / safe, np.nan)


def derive_forward_features(df):
    n = len(df)
    out = {}

    # 1. Division tier move
    out["tier_move_delta_s1"] = (_series(df, "tier_d") - _series(df, "tier_s1")).to_numpy()

    # 2. Finishing overperformance (goals - xG, where both observed)
    goals = _slot_matrix(df, "Goals per 90")
    xg = _slot_matrix(df, "xG per 90")
    obs_gx = ~np.isnan(goals) & ~np.isnan(xg)
    diff = np.where(obs_gx, goals - np.where(obs_gx, xg, 0.0), 0.0)
    out["finishing_overperformance_mean"] = _masked_mean(diff, obs_gx)

    # 3. xG per 90 trend slope (t = -k)
    obs_xg = ~np.isnan(xg)
    y = np.where(obs_xg, xg, 0.0)
    w = obs_xg.astype(float)
    t = -SLOT_IDX.astype(float)
    n_obs = w.sum(axis=1)
    n_safe = np.where(n_obs > 0, n_obs, 1.0)
    tbar = (w * t).sum(axis=1) / n_safe
    ybar = (w * y).sum(axis=1) / n_safe
    dt = t[None, :] - tbar[:, None]
    dy = y - ybar[:, None]
    num = (w * dt * dy).sum(axis=1)
    den = (w * dt ** 2).sum(axis=1)
    valid = (n_obs >= 2) & (den > 0)
    den_safe = np.where(valid, den, 1.0)
    out["xG_per90_trend_slope"] = np.where(valid, num / den_safe, np.nan)

    # 4. Volume-weighted aerial win rate
    won = _slot_matrix(df, "Aerial duels won, %")
    vol = _slot_matrix(df, "Aerial duels per 90")
    obs_av = ~np.isnan(won) & ~np.isnan(vol)
    num_av = np.where(obs_av, won * np.where(obs_av, vol, 0.0), 0.0).sum(axis=1)
    den_av = np.where(obs_av, vol, 0.0).sum(axis=1)
    valid_av = den_av > 0
    den_av_safe = np.where(valid_av, den_av, 1.0)
    out["aerial_win_rate_volume_weighted"] = np.where(valid_av, num_av / den_av_safe, np.nan)

    # 5. Duel success instability (population std)
    duels = _slot_matrix(df, "Duels won, %")
    obs_d = ~np.isnan(duels)
    cnt_d = obs_d.sum(axis=1)
    mean_d = _masked_mean(duels, obs_d)
    dev2 = np.where(obs_d, (duels - np.where(obs_d, mean_d[:, None], 0.0)) ** 2, 0.0)
    var_d = dev2.sum(axis=1) / np.where(cnt_d > 0, cnt_d, 1)
    out["duel_success_instability"] = np.where(cnt_d >= 2, np.sqrt(var_d), np.nan)

    # 6. Regular starter season share (minutes >= 900)
    mins = _slot_matrix(df, "minutes")
    obs_m = ~np.isnan(mins)
    cnt_m = obs_m.sum(axis=1)
    starters = (obs_m & (mins >= 900)).sum(axis=1)
    out["regular_starter_season_share"] = np.where(
        cnt_m > 0, starters / np.where(cnt_m > 0, cnt_m, 1), np.nan
    )

    # 7. Mean injury days out
    inj = _slot_matrix(df, "inj_days_out")
    out["mean_injury_days_out"] = _masked_mean(inj, ~np.isnan(inj))

    # 8. Box arrival mean
    box = _slot_matrix(df, "Touches in box per 90")
    out["box_arrival_mean"] = _masked_mean(box, ~np.isnan(box))

    # 9. xA per 90 career mean
    xa = _slot_matrix(df, "xA per 90")
    out["xA_per90_career_mean"] = _masked_mean(xa, ~np.isnan(xa))

    # 10. Club tier move
    out["club_tier_move_delta_s1"] = (
        _series(df, "club_tier_d") - _series(df, "club_tier_s1")
    ).to_numpy()

    return pd.DataFrame(out, index=df.index)