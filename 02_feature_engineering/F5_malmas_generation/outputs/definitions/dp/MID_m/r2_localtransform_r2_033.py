def _slots(df, base):
    arr = np.full((len(df), 5), np.nan)
    for i in range(5):
        col = f"{base}_s{i + 1}"
        if col in df.columns:
            arr[:, i] = pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
    return arr


def _safe_mean(values, mask):
    cnt = mask.sum(axis=1)
    total = np.where(mask, values, 0.0).sum(axis=1)
    out = np.full(values.shape[0], np.nan)
    np.divide(total, cnt, out=out, where=cnt > 0)
    return out


def _ratio_mean(num, den):
    valid = ~np.isnan(num) & ~np.isnan(den) & (den > 0)
    ratio = np.where(valid, num / np.where(valid, den, 1.0), np.nan)
    return _safe_mean(ratio, valid)


def build_derived_features(df):
    n = len(df)
    out = {}

    # 1. Within-player z-score of most recent smart passes per 90
    x = _slots(df, "Smart passes per 90")
    m = ~np.isnan(x)
    cnt = m.sum(axis=1)
    mean = _safe_mean(x, m)
    dev = np.where(m, x - mean[:, None], 0.0)
    var = np.full(n, np.nan)
    np.divide((dev ** 2).sum(axis=1), cnt - 1, out=var, where=cnt >= 2)
    sd = np.sqrt(var)
    valid = ~np.isnan(x[:, 0]) & (cnt >= 2) & (sd > 0)
    safe_sd = np.where(valid, sd, 1.0)
    out["smart_passes_per90_self_zscore_s1"] = np.where(
        valid, (x[:, 0] - mean) / safe_sd, np.nan
    )

    # 2. Sliding tackles share of defensive duels (history mean)
    tackles = _slots(df, "Sliding tackles per 90")
    duels = _slots(df, "Defensive duels per 90")
    out["committed_tackle_share_of_defensive_duels_history_mean"] = _ratio_mean(tackles, duels)

    # 3. xA per shot assist, most recent season
    sa = _slots(df, "Shot assists per 90")[:, 0]
    xa = _slots(df, "xA per 90")[:, 0]
    valid = ~np.isnan(sa) & ~np.isnan(xa) & (sa > 0)
    out["chance_quality_per_shot_assist_s1"] = np.where(
        valid, xa / np.where(valid, sa, 1.0), np.nan
    )

    # 4. Fouls per defensive duel (history mean)
    fouls = _slots(df, "Fouls per 90")
    duels = _slots(df, "Defensive duels per 90")
    out["fouls_per_defensive_duel_history_mean"] = _ratio_mean(fouls, duels)

    # 5. log1p interceptions, averaged over observed seasons
    ic = _slots(df, "Interceptions per 90")
    valid = ~np.isnan(ic) & (ic > -1)
    logs = np.log1p(np.where(valid, ic, 0.0))
    out["interceptions_per90_log_history_mean"] = _safe_mean(logs, valid)

    # 6. Recent accelerations minus mean of older observed seasons
    acc = _slots(df, "Accelerations per 90")
    older = acc[:, 1:]
    om = ~np.isnan(older)
    older_mean = _safe_mean(older, om)
    valid = ~np.isnan(acc[:, 0]) & om.any(axis=1)
    out["accelerations_per90_recent_vs_history_gap"] = np.where(
        valid, acc[:, 0] - older_mean, np.nan
    )

    # 7. Within-player percentile rank of most recent successful defensive actions
    sda = _slots(df, "Successful defensive actions per 90")
    m = ~np.isnan(sda)
    cnt = m.sum(axis=1)
    s1 = sda[:, 0]
    s1_filled = np.where(np.isnan(s1), 0.0, s1)
    vals_filled = np.where(m, sda, 0.0)
    le = m & (vals_filled <= s1_filled[:, None])
    le_cnt = le.sum(axis=1).astype(float)
    rank = np.full(n, np.nan)
    np.divide(le_cnt, cnt, out=rank, where=(cnt > 0) & ~np.isnan(s1))
    out["defensive_actions_history_rank_s1"] = rank

    return pd.DataFrame(out, index=df.index)