"""Phase 1 of the PLI execution plan (methodology §11.1 steps 4-7), after POPULATION.parquet exists.

Produces, in pli/data/:
  ELIGIBLE_LEAGUES.csv   the 131 eligible competitions with their screen measurements
  PARTITIONS.parquet     player-level development / calibration / evaluation assignment (§8.4)
  PERCENTILES.parquet    within-(league, season, position) percentiles for all 81 metrics (§6.5)
  SAMPLE.parquet         evaluation sample: 4,500-player core + 300 trajectories, with weights (§8)
  DEV_SAMPLES.parquet    1,200 configuration-development obs + 400 pilot obs, development partition
  MANIFEST.json          parameters and SHA-256 hashes of every artifact
  PHASE1_REPORT.md       every check, with its outcome

Run:  python phase1.py
"""
import hashlib
import json
from datetime import date

import numpy as np
import pandas as pd

import config as C
from build_population import FAMILY

METRICS = list(FAMILY)                    # 81 approved metrics
REPORT = []


def log(msg=""):
    print(msg, flush=True)
    REPORT.append(msg)


def u01(key):
    """Deterministic uniform [0,1) from a string — reproducible without a random state."""
    h = hashlib.sha256((C.SALT + "|" + key).encode("utf-8")).hexdigest()
    return int(h[:15], 16) / 16 ** 15


def age_band(a):
    for lo, hi, lab in C.AGE_BANDS:          # inclusive integer bands: <=21, 22-25, 26-29, 30+
        if lo <= a <= hi:
            return lab
    return None


def exposure_band(m):
    for lo, hi, lab in C.EXPOSURE_BANDS:     # half-open minute bands [lo, hi)
        if lo <= m < hi:
            return lab
    return None


def largest_remainder(total, weights, priority=None):
    """Integer allocation proportional to weights summing exactly to total."""
    keys = list(weights)
    w = np.array([max(weights[k], 0) for k in keys], dtype=float)
    if total <= 0 or w.sum() == 0:
        return {k: 0 for k in keys}
    raw = total * w / w.sum()
    base = np.floor(raw).astype(int)
    rem = raw - base
    order = sorted(range(len(keys)),
                   key=lambda i: (-round(rem[i], 9), priority.index(keys[i]) if priority else i))
    for i in order[: total - base.sum()]:
        base[i] += 1
    return dict(zip(keys, base.tolist()))


TIER_PRIORITY = [1, 2, 3, 8, 4, 5, 6, 7]  # reproduces §8.1: tiers 1,2,3,8 receive 563


def cell_allocation(size):
    pos_tot = largest_remainder(size, C.CORE_PER_POSITION, priority=C.POSITIONS)
    return {(p, t): n for p in C.POSITIONS
            for t, n in largest_remainder(pos_tot[p], {t: 1 for t in C.TIERS}, TIER_PRIORITY).items()}


def sha_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


# =================================================================================================
def eligible_leagues(sc, pop):
    lg = pd.read_csv(C.REF / "leagues.csv")
    scr = pop.groupby("competition").agg(screened_ps=("pid", "size"), screened_pl=("pid", "nunique"),
                                         n_seasons=("season", "nunique"), first_season=("season", "min"),
                                         last_season=("season", "max"))
    sco = sc.groupby("competition").agg(scoreable_player_seasons=("pid", "size"),
                                        scoreable_players=("pid", "nunique"))
    out = lg.set_index("competition").join(scr).join(sco)
    for a, b in [("screened_player_seasons", "screened_ps"), ("screened_players", "screened_pl"),
                 ("seasons", "n_seasons")]:
        bad = (out[a] != out[b]).sum()
        log(f"- leagues.csv `{a}` vs rebuild: {bad} mismatches")
        assert bad == 0
    out["pass_metrics_ge60"] = out["metrics_at_95pct"] >= 60
    out["pass_obs_ge1500"] = out["screened_player_seasons"] >= 1500
    out["pass_seasons_ge5"] = out["seasons"] >= 5
    out["development_competition"] = False
    out["eligible"] = out[["pass_metrics_ge60", "pass_obs_ge1500", "pass_seasons_ge5"]].all(axis=1)
    out = out.drop(columns=["screened_ps", "screened_pl", "n_seasons"]).reset_index()
    out = out.sort_values(["tier", "competition"])
    out.to_csv(C.DATA / "ELIGIBLE_LEAGUES.csv", index=False)
    log(f"- {len(out)} competitions written, {int(out.eligible.sum())} pass all three screens; "
        f"{out.country.nunique()} countries")


# =================================================================================================
def partitions(sc):
    need = cell_allocation(sum(C.CORE_PER_POSITION.values()))
    avail = sc.groupby(["position_group", "tier"])["pid"].nunique()
    share = {}
    for cell, n in need.items():
        share[cell] = min(C.MAX_EVAL_SHARE, max(C.BASE_EVAL_SHARE, C.EVAL_HEADROOM * n / avail[cell]))
    boosted = {k: v for k, v in share.items() if v > C.BASE_EVAL_SHARE}
    log("- evaluation share raised above 20% for: " +
        ", ".join(f"T{t} {p} -> {v:.1%}" for (p, t), v in sorted(boosted.items(), key=lambda x: x[0][1])))

    cells = sc[["pid", "position_group", "tier"]].drop_duplicates()
    cells["s"] = [share[(p, t)] for p, t in zip(cells.position_group, cells.tier)]
    p_eval = cells.groupby("pid")["s"].max()
    part = p_eval.rename("p_eval").reset_index()
    part["u"] = part["pid"].map(u01)
    dev_cut = part["p_eval"] + C.DEV_SHARE_OF_REST * (1 - part["p_eval"])
    part["partition"] = np.where(part["u"] < part["p_eval"], "evaluation",
                                 np.where(part["u"] < dev_cut, "development", "calibration"))
    part["p_dev"] = C.DEV_SHARE_OF_REST * (1 - part["p_eval"])
    part = part.drop(columns="u").sort_values("pid").reset_index(drop=True)
    part.to_parquet(C.DATA / "PARTITIONS.parquet", index=False)
    vc = part["partition"].value_counts()
    log(f"- players: development {vc['development']:,} ({vc['development']/len(part):.1%}), "
        f"calibration {vc['calibration']:,} ({vc['calibration']/len(part):.1%}), "
        f"evaluation {vc['evaluation']:,} ({vc['evaluation']/len(part):.1%})")
    ev = sc[sc.pid.isin(part.loc[part.partition == "evaluation", "pid"])]
    ev_avail = ev.groupby(["position_group", "tier"])["pid"].nunique()
    tight = sorted(((ev_avail[c] / n, c) for c, n in need.items()))[:4]
    log("- tightest evaluation cells (available / required): " +
        ", ".join(f"T{t} {p} {ev_avail[(p, t)]}/{need[(p, t)]} = {r:.2f}x" for r, (p, t) in tight))
    log(f"- T1 GK in evaluation partition: {ev_avail[('GK', 1)]} players (required 113; "
        f"would be ~{0.2 * 425:.0f} without the fix)")
    return part


# =================================================================================================
def percentiles(sc):
    ref_mask = sc["Minutes played"] >= C.PCTL_REF_MINUTES
    X = sc[METRICS].to_numpy(dtype="float64")
    P = np.full(X.shape, np.nan, dtype="float32")
    level = np.empty(len(sc), dtype=object)
    ref_n = np.zeros(len(sc), dtype="int32")
    seasons = sc["season"].to_numpy()
    pos_idx = sc.reset_index(drop=True)
    grp = pos_idx.groupby(["competition", "position_group"], sort=False).indices
    ref_arr = ref_mask.to_numpy()
    for (comp, pos), rows in grp.items():
        s_rows = seasons[rows]
        r_rows = rows[ref_arr[rows]]
        r_seas = seasons[r_rows]
        for t in np.unique(s_rows):
            tgt = rows[s_rows == t]
            ref = r_rows[r_seas == t]
            lev = "cell"
            if len(ref) < C.PCTL_MIN_CELL:
                ref = r_rows[np.abs(r_seas - t) <= 1]
                lev = "adjacent_seasons"
            if len(ref) < C.PCTL_MIN_CELL:
                ref = r_rows
                lev = "full_history" if len(ref) >= C.PCTL_MIN_CELL else "full_history_lt20"
            level[tgt] = lev
            ref_n[tgt] = len(ref)
            R = X[ref]
            for j in range(len(METRICS)):
                rv = R[:, j]
                rv = np.sort(rv[~np.isnan(rv)])
                if len(rv) == 0:
                    continue
                x = X[tgt, j]
                pct = np.searchsorted(rv, x, side="right") / len(rv) * 100
                pct[np.isnan(x)] = np.nan
                P[tgt, j] = pct
    out = pd.DataFrame(P, columns=[f"{m} [pctl]" for m in METRICS])
    out.insert(0, "pid", sc["pid"].to_numpy())
    out.insert(1, "season", seasons)
    out.insert(2, "pooling_level", level)
    out.insert(3, "ref_n", ref_n)
    out["pooling_level"] = out["pooling_level"].astype("string")
    out.to_parquet(C.DATA / "PERCENTILES.parquet", index=False)
    vc = out["pooling_level"].value_counts()
    log("- pooling level of player-seasons: " + ", ".join(f"{k} {v:,} ({v/len(out):.2%})" for k, v in vc.items()))
    return out


# =================================================================================================
def stratified_sample(sc, eligible_pids, p_incl, size, label, used=None, weight_level="season"):
    """Position x tier allocation, season allocation with floor, implicit stratification on
    age band, exposure band and league inside each (cell, season); one season per player;
    no league above LEAGUE_CAP of its tier's allocation."""
    used = set() if used is None else used
    tier_alloc = {}
    for (p, t), n in cell_allocation(size).items():
        tier_alloc[t] = tier_alloc.get(t, 0) + n
    league_cap = {t: int(np.floor(C.LEAGUE_CAP * n)) for t, n in tier_alloc.items()}
    league_n = {}

    def take(r):
        k = (r.tier, r.competition)
        if r.pid in used or league_n.get(k, 0) >= league_cap[r.tier]:
            return False
        used.add(r.pid)
        league_n[k] = league_n.get(k, 0) + 1
        return True
    scale = size / sum(C.CORE_PER_POSITION.values())
    need = cell_allocation(size)
    pool = sc[sc.pid.isin(eligible_pids)]
    pop_cs = sc.groupby(["position_group", "tier", "season"]).size()
    seasons = sorted(sc.season.unique())
    floor = C.SEASON_FLOOR * scale

    mult = {s: 1.0 for s in seasons}
    for _ in range(50):
        exp = {s: 0.0 for s in seasons}
        for (p, t), n in need.items():
            w = {s: pop_cs.get((p, t, s), 0) * mult[s] for s in seasons}
            tot = sum(w.values())
            for s in seasons:
                exp[s] += n * w[s] / tot
        low = [s for s in seasons if exp[s] < floor + 0.5]
        if not low:
            break
        for s in low:
            mult[s] *= (floor + 0.5) / exp[s]

    # explicit strata inside each cell: season x age band (age proportional by construction;
    # without it, one-season-per-player depletion under-samples long-career veterans)
    # Small samples (10-40 per cell) use age-band strata only, with season handled implicitly by
    # sort order; season x age strata would be too fine to round sensibly.
    season_strata = weight_level == "season"
    if season_strata:
        pop_csa = sc.groupby(["position_group", "tier", "season", "age_band"]).size()
    else:
        pop_csa = sc.groupby(["position_group", "tier", "age_band"]).size()

    def in_stratum(df, k):
        m = df.age_band == k[1]
        return m & (df.season == k[0]) if k[0] is not None else m

    order = sorted(need, key=lambda c: pool[(pool.position_group == c[0]) & (pool.tier == c[1])].pid.nunique() / need[c])
    picks = []
    for cell in order:
        p, t = cell
        cpool = pool[(pool.position_group == p) & (pool.tier == t)]
        if season_strata:
            strata = [(s, a) for (pp, tt, s, a) in pop_csa.index if pp == p and tt == t]
            wts = {k: pop_csa[(p, t) + k] * mult[k[0]] for k in strata}
        else:
            strata = [(None, a) for (pp, tt, a) in pop_csa.index if pp == p and tt == t]
            wts = {k: pop_csa[(p, t, k[1])] for k in strata}
        alloc = largest_remainder(need[cell], wts)
        cap = {k: cpool[in_stratum(cpool, k) & ~cpool.pid.isin(used)].pid.nunique() for k in strata}
        for _ in range(20):                                  # push deficits to strata with room
            deficit = sum(max(0, alloc[k] - cap[k]) for k in strata)
            if deficit == 0:
                break
            for k in strata:
                alloc[k] = min(alloc[k], cap[k])
            room = {k: (cap[k] - alloc[k]) * wts[k] for k in strata if cap[k] > alloc[k]}
            for k, n in largest_remainder(deficit, room).items():
                alloc[k] += n
        chosen = []
        # scarcest strata first, so depletion by one-season-per-player falls on ample strata
        for (s, a) in sorted(strata, key=lambda k: (cap[k] / alloc[k]) if alloc[k] else np.inf):
            k = alloc[(s, a)]
            if k == 0:
                continue
            cand = cpool[in_stratum(cpool, (s, a)) & ~cpool.pid.isin(used)].copy()
            if len(cand) == 0:
                continue
            cand["_r"] = [u01(f"{label}|{pid}|{ss}") for pid, ss in zip(cand.pid, cand.season)]
            sort_keys = ["exposure_band", "competition", "_r"] if season_strata else \
                ["season", "exposure_band", "competition", "_r"]
            cand = cand.sort_values(sort_keys)
            step = len(cand) / k
            start = u01(f"{label}|start|{p}|{t}|{s}|{a}") * step
            pos = np.unique(np.minimum(np.floor(start + step * np.arange(k)).astype(int), len(cand) - 1))
            sel = cand.iloc[pos]
            for _, r in sel.iterrows():
                if take(r):
                    chosen.append(r)
            # replace any skipped pick within the same stratum, nearest in sort order
            missing = k - sum(1 for r in chosen if r.age_band == a and (s is None or r.season == s))
            if missing > 0:
                for _, r in cand.iloc[np.argsort(np.abs(np.arange(len(cand))[:, None] - pos).min(1),
                                                 kind="stable")].iterrows():
                    if missing == 0:
                        break
                    if take(r):
                        chosen.append(r)
                        missing -= 1
        short = need[cell] - len(chosen)
        if short > 0:                                        # season stratum exhausted
            rest = cpool[~cpool.pid.isin(used)].copy()
            rest["_r"] = [u01(f"{label}|fill|{pid}|{s}") for pid, s in zip(rest.pid, rest.season)]
            for _, r in rest.sort_values("_r").iterrows():
                if short == 0:
                    break
                if take(r):
                    chosen.append(r)
                    short -= 1
        assert len(chosen) == need[cell], (label, cell, len(chosen), need[cell])
        picks.extend(chosen)
    smp = pd.DataFrame(picks).drop(columns="_r")
    # inverse-selection weights: within each (cell, season) stratum w ~ 1/p_incl, summing to the
    # stratum's population size (Horvitz-Thompson with ratio calibration to known totals)
    smp["_w"] = 1.0 / smp["pid"].map(p_incl)
    key = ["position_group", "tier", "season"] if weight_level == "season" else ["position_group", "tier"]
    pop_n = sc.groupby(key).size()
    smp = smp.merge(pop_n.rename("_N").reset_index(), on=key, how="left")
    smp["weight"] = smp["_w"] / smp.groupby(key)["_w"].transform("sum") * smp["_N"]
    smp = smp.drop(columns=["_w", "_N"])
    return smp


def check_sample(smp, sc, size, label):
    scale = size / sum(C.CORE_PER_POSITION.values())
    log(f"- **{label}**: {len(smp):,} rows, {smp.pid.nunique():,} distinct players")
    assert smp.pid.is_unique
    log("  - by position: " + str(smp.position_group.value_counts().to_dict()))
    log("  - by tier: " + str(smp.tier.value_counts().sort_index().to_dict()))
    sv = smp.season.value_counts().sort_index()
    log(f"  - by season (floor {C.SEASON_FLOOR * scale:.0f}): " + str(sv.to_dict()))
    tier_n = smp.groupby("tier").size()
    lshare = (smp.groupby(["tier", "competition"]).size() / tier_n).max()
    log(f"  - largest single-league share of a tier: {lshare:.1%} (cap {C.LEAGUE_CAP:.0%})")
    # post-hoc: weighted sample vs population on the core indicators (standardised mean difference)
    worst = (0, None)
    for p in C.POSITIONS:
        s = smp[smp.position_group == p]
        q = sc[sc.position_group == p]
        for m in C.CORE_INDICATORS[p] + ["Minutes played", "Age"]:
            a = s[m].notna()
            mu_s = np.average(s.loc[a, m], weights=s.loc[a, "weight"])
            smd = (mu_s - q[m].mean()) / q[m].std()
            if abs(smd) > abs(worst[0]):
                worst = (smd, f"{p} {m}")
    log(f"  - weighted sample vs population, largest |SMD| over core indicators, minutes, age: "
        f"{worst[0]:+.3f} ({worst[1]})")
    w_tot = smp.weight.sum()
    log(f"  - weights sum to {w_tot:,.0f} (population {len(sc):,})")


# =================================================================================================
def trajectories(sc, core, pct):
    comp = pct.set_index(["pid", "season"])
    seasons_of = sc.groupby("pid")["season"].apply(set)
    sc = sc.set_index(["pid", "season"], drop=False)
    pos_of = core.set_index("pid")["position_group"]
    rows = []
    for pid, cs in zip(core.pid, core.season):
        ss = seasons_of[pid]
        lo, hi = cs, cs
        while lo - 1 in ss:
            lo -= 1
        while hi + 1 in ss:
            hi += 1
        run = list(range(lo, hi + 1))
        if len(run) < C.RUN_MIN:
            continue
        L = min(len(run), C.RUN_MAX)
        starts = [i for i in range(len(run) - L + 1) if run[i] <= cs <= run[i + L - 1]]
        st = starts[int(u01(f"traj|{pid}") * len(starts))]
        win = run[st: st + L]
        p = pos_of[pid]
        cores = [f"{m} [pctl]" for m in C.CORE_INDICATORS[p]]
        vals = [comp.loc[(pid, s), cores].to_numpy(dtype=float) for s in win]
        comp_pct = np.array([v[~np.isnan(v)].mean() if (~np.isnan(v)).any() else np.nan for v in vals])
        d = np.diff(comp_pct)
        delta = comp_pct[-1] - comp_pct[0]
        if np.isnan(delta) or np.isnan(d).all():
            pat = "variable"
        elif delta >= C.PATTERN_DELTA:
            pat = "improving"
        elif delta <= -C.PATTERN_DELTA:
            pat = "declining"
        elif np.nanmax(np.abs(d)) >= C.PATTERN_SWING:
            pat = "variable"
        else:
            pat = "stable"
        first = sc.loc[(pid, win[0])]
        comps = [sc.loc[(pid, s), "competition"] for s in win]
        rows.append(dict(pid=pid, position_group=p, first_tier=int(first.tier), window=win,
                         career_stage=first.age_band, pattern=pat,
                         league_change=len(set(comps)) > 1))
    cand = pd.DataFrame(rows)
    log(f"- core players with a run of >= {C.RUN_MIN} consecutive eligible seasons through their core season: "
        f"{len(cand):,}")
    log("  - candidates by position x first-season tier (min cell): "
        f"{cand.groupby(['position_group', 'first_tier']).size().min()}")

    # 75 per position over 8 tiers = 9 each + 3 extra; rotate the extras across positions so the
    # tier totals come out 37-38 (§8.2: "≈37-38 per tier")
    extra_slots = [t for t in C.TIERS] * 2
    chosen = []
    for i, p in enumerate(C.POSITIONS):
        base = C.TRAJ_PER_POSITION // len(C.TIERS)
        n_extra = C.TRAJ_PER_POSITION - base * len(C.TIERS)
        extras = extra_slots[i * n_extra: (i + 1) * n_extra]
        need = {t: base + extras.count(t) for t in C.TIERS}
        pc = cand[cand.position_group == p].copy()
        pc["_r"] = pc.pid.map(lambda x: u01(f"trajsel|{x}"))
        pc = pc.sort_values("_r")
        avail = pc.groupby("first_tier").size()
        for _ in range(10):
            deficit = sum(max(0, need[t] - avail.get(t, 0)) for t in C.TIERS)
            if not deficit:
                break
            for t in C.TIERS:
                need[t] = min(need[t], avail.get(t, 0))
            room = {t: avail.get(t, 0) - need[t] for t in C.TIERS if avail.get(t, 0) > need[t]}
            for t, k in largest_remainder(deficit, room).items():
                need[t] += k
        for t in C.TIERS:
            pool = pc[pc.first_tier == t].to_dict("records")
            cnt = {"pattern": {}, "league_change": {}, "career_stage": {}}
            for _ in range(need[t]):
                best = min(range(len(pool)), key=lambda i: (
                    cnt["pattern"].get(pool[i]["pattern"], 0),
                    cnt["league_change"].get(pool[i]["league_change"], 0),
                    cnt["career_stage"].get(pool[i]["career_stage"], 0), i))
                r = pool.pop(best)
                for k in cnt:
                    cnt[k][r[k]] = cnt[k].get(r[k], 0) + 1
                chosen.append(r)
    tr = pd.DataFrame(chosen).drop(columns="_r")
    log(f"- trajectories selected: {len(tr)}; by position {tr.position_group.value_counts().to_dict()}")
    log(f"  - by first-season tier: {tr.first_tier.value_counts().sort_index().to_dict()}")
    log(f"  - by pattern: {tr.pattern.value_counts().to_dict()}")
    log(f"  - with a league change: {int(tr.league_change.sum())} / without: {int((~tr.league_change).sum())}")
    log(f"  - by career stage: {tr.career_stage.value_counts().to_dict()}")
    lens = tr.window.map(len)
    log(f"  - window length: mean {lens.mean():.2f}, total player-seasons {lens.sum():,} "
        f"({lens.sum() - len(tr):,} beyond the core seasons)")
    return tr


# =================================================================================================
def main():
    log(f"# Phase 1 report — {date.today().isoformat()}")
    log("")
    pop = pd.read_parquet(C.DATA / "POPULATION.parquet")
    sc = pop[pop.scoreable].reset_index(drop=True)
    # Age: source value when plausible; else season - birth year; else unknown (own stratum)
    by = pd.to_datetime(sc["Birthday"], errors="coerce").dt.year
    alt = (sc["season"] - by).where(lambda a: a.between(15, 50))
    ok = sc["Age"].between(15, 50)
    n_fix, n_unk = int((~ok & alt.notna()).sum()), int((~ok & alt.isna()).sum())
    sc["Age"] = sc["Age"].where(ok, alt)
    log(f"Age: {n_fix} missing/implausible values replaced by season - birth year; {n_unk} left unknown")
    sc["age_band"] = sc["Age"].map(age_band).fillna("unknown")
    sc["exposure_band"] = sc["Minutes played"].map(exposure_band)
    assert sc.exposure_band.notna().all()
    log(f"Scoreable population: {len(sc):,} player-seasons, {sc.pid.nunique():,} players")
    log("")

    log("## 1. Eligible leagues")
    eligible_leagues(sc, pop)
    log("")

    log("## 2. Partitions (§8.4, tier-1 GK fix: option 1)")
    part = partitions(sc)
    log("")

    log("## 3. Percentiles (§6.5)")
    pct = percentiles(sc)
    log("")

    log("## 4. Cross-sectional core (§8.1)")
    ev_pids = set(part.loc[part.partition == "evaluation", "pid"])
    p_eval = part.set_index("pid")["p_eval"]
    core = stratified_sample(sc, ev_pids, p_eval, 4500, "core")
    check_sample(core, sc, 4500, "core")
    log("")

    log("## 5. Longitudinal supplement (§8.2)")
    tr = trajectories(sc, core, pct)
    log("")

    log("## 6. Development-partition samples (§6.7, §10.1)")
    dev_pids = set(part.loc[part.partition == "development", "pid"])
    p_dev = part.set_index("pid")["p_dev"]
    used = set()
    cfg = stratified_sample(sc, dev_pids, p_dev, C.CONFIG_DEV_SIZE, "configdev", used, weight_level="cell")
    check_sample(cfg, sc, C.CONFIG_DEV_SIZE, "configuration-development set")
    pil = stratified_sample(sc, dev_pids, p_dev, C.PILOT_SIZE, "pilot", used, weight_level="cell")
    check_sample(pil, sc, C.PILOT_SIZE, "pilot set")
    log("")

    # ---- assemble SAMPLE.parquet ----------------------------------------------------------------
    key_cols = ["pid", "season", "competition", "country", "tier", "position_group", "age_band",
                "exposure_band", "Minutes played", "Age"]
    core_out = core[key_cols + ["weight"]].copy()
    core_out["component"] = "core"
    tmap = tr.set_index("pid")
    core_out["trajectory"] = core_out.pid.isin(tmap.index)
    extra = []
    scx = sc.set_index(["pid", "season"])
    for pid, r in tmap.iterrows():
        for s in r.window:
            if s == int(core.loc[core.pid == pid, "season"].iloc[0]):
                continue
            row = scx.loc[(pid, s)]
            extra.append({**{c: row[c] for c in key_cols if c not in ("pid", "season")},
                          "pid": pid, "season": s, "weight": np.nan, "component": "trajectory",
                          "trajectory": True})
    sample = pd.concat([core_out, pd.DataFrame(extra)], ignore_index=True)
    for c in ["pattern", "league_change", "career_stage", "first_tier"]:
        sample["traj_" + c] = sample.pid.map(tmap[c])
    sample["traj_window"] = sample.pid.map(tmap["window"].map(lambda w: f"{w[0]}-{w[-1]}"))
    sample = sample.sort_values(["pid", "season"]).reset_index(drop=True)
    sample.to_parquet(C.DATA / "SAMPLE.parquet", index=False)

    dev = pd.concat([cfg[key_cols + ["weight"]].assign(set="configuration_development"),
                     pil[key_cols + ["weight"]].assign(set="pilot")], ignore_index=True)
    dev.to_parquet(C.DATA / "DEV_SAMPLES.parquet", index=False)

    # ---- separation checks (§8.4) ----------------------------------------------------------------
    log("## 7. Separation checks")
    pmap = part.set_index("pid")["partition"]
    checks = {
        "every evaluation-sample player is in the evaluation partition":
            (sample.pid.map(pmap) == "evaluation").all(),
        "every development sample player is in the development partition":
            (dev.pid.map(pmap) == "development").all(),
        "configuration-development and pilot sets share no player":
            not set(cfg.pid) & set(pil.pid),
        "core sample has one season per player": core.pid.is_unique,
        "evaluation sample rows are unique (pid, season)": not sample.duplicated(["pid", "season"]).any(),
        "every partition player is in the scoreable population": set(part.pid) == set(sc.pid),
    }
    for k, v in checks.items():
        log(f"- {'PASS' if v else 'FAIL'} — {k}")
        assert v, k
    log(f"- evaluation sample total: {len(sample):,} observations "
        f"({(sample.component == 'core').sum():,} core + {(sample.component == 'trajectory').sum():,} trajectory), "
        f"{sample.pid.nunique():,} players")
    log("")

    # ---- manifest ------------------------------------------------------------------------------
    assign = "\n".join(f"{a},{b}" for a, b in part[["pid", "partition"]].itertuples(index=False))
    files = ["POPULATION.parquet", "ELIGIBLE_LEAGUES.csv", "PARTITIONS.parquet", "PERCENTILES.parquet",
             "SAMPLE.parquet", "DEV_SAMPLES.parquet"]
    manifest = {
        "created": date.today().isoformat(),
        "parameters": {k: getattr(C, k) for k in dir(C) if k.isupper() and k not in ("PLI", "DATA", "REF")},
        "partition_assignment_sha256": hashlib.sha256(assign.encode()).hexdigest(),
        "files_sha256": {f: sha_file(C.DATA / f) for f in files},
    }
    (C.DATA / "MANIFEST.json").write_text(json.dumps(manifest, indent=2, default=str), encoding="utf-8")
    log("## 8. Hashes")
    log(f"- partition assignment SHA-256: `{manifest['partition_assignment_sha256']}`")
    for f, h in manifest["files_sha256"].items():
        log(f"- {f}: `{h[:16]}…`")
    (C.DATA / "PHASE1_REPORT.md").write_text("\n".join(REPORT), encoding="utf-8")


if __name__ == "__main__":
    main()
