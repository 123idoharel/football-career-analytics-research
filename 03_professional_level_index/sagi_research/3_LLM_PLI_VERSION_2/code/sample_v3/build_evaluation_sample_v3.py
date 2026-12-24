"""Revised evaluation sample (PROPOSAL, 2026-12-24): Option C with more high-market-value players. DATASETS ONLY.

No scoring model is run, no API is called and no classical or LLM score is read. Version 2 is read, never changed.
Market value DOES steer this selection, so sampling weights are needed. It is never an input to either model.
Steps: (1) keep the version 2 main sample; (2) add players above EUR 2.5M; (3) make room in tiers 1-4 by replacing some
EUR 500K-2.5M players; (4) replace most players without a market value by comparable players with one;
(5) add three earlier seasons for some new players; (6) weights. Usage: python build_evaluation_sample_v3.py [--draft]
"""
import hashlib
import json
import sys

import numpy as np
import pandas as pd

import build_evaluation_sample_v2 as v2
import config as C
from build_population import SETS

PROJ, OUT, V2 = C.PLI.parent, C.PLI.parent / "PL_EVALUATION_SAMPLE_V3", C.PLI.parent / "PL_EVALUATION_SAMPLE_V2"
SALT = "PLI-EVAL3-2026-12-24"
POS, TIERS, SEASONS = v2.POS, v2.TIERS, v2.SEASONS
EDGES = [-1, 1e5, 2.5e5, 5e5, 1e6, 2.5e6, 5e6, 1e7, 2.5e7, 5e7, 1e8, 1e12]
BANDS = ["<=100K", "100-250K", "250-500K", "500K-1M", "1-2.5M", "2.5-5M", "5-10M", "10-25M", "25-50M", "50-100M", ">100M"]
ALLB = BANDS + ["missing"]
TOP = ["50-100M", ">100M"]                                      # every suitable player is taken
TARGET = {"25-50M": 200, "10-25M": 300, "5-10M": 300, "2.5-5M": 300}   # whole main sample
GK_TARGET = {"25-50M": 15, "10-25M": 35, "5-10M": 40}
MISSING_KEEP = {1: 2, 2: 4, 3: 6, 4: 12, 5: 27, 6: 40, 7: 55, 8: 85}   # follows where missing values occur
MAKE_ROOM = 200                                                  # EUR 500K-2.5M players replaced in tiers 1-4
LONG_SHARE = 1134 / 4597


def h01(key):
    return int(hashlib.sha256(f"{SALT}|{key}".encode()).hexdigest()[:15], 16) / 16 ** 15


def load():
    p = v2.population()
    mv = pd.read_parquet(PROJ / "PL_EVALUATION_STEP/4.5/MV_END_EUR.parquet").astype({"season": int})
    p = p.merge(mv, on=["pid", "season"], how="left", validate="1:1")
    p["band"] = pd.cut(p.mv_end_eur, EDGES, labels=BANDS).astype(object).where(p.mv_end_eur.notna(), "missing")
    return p


def build(p):
    first = set(pd.read_parquet(C.DATA / "SAMPLE.parquet", columns=["pid"]).pid) | set(pd.read_csv(
        PROJ / "PLAYER_SCORES/CLASSICAL_TOP10_2025_LLM.csv", usecols=["obs"]).obs.str.rsplit("_", n=1).str[0])
    w = p.dropna(subset=["Birthday"]).drop_duplicates("pid")
    twin = set(w.loc[w.duplicated(["Full name", "Birthday"], keep=False), "pid"])
    F = p[p.usable & p.partition.isin(["evaluation", "calibration"]) & ~p.pid.isin(twin)].reset_index(drop=True)
    F["first"] = F.pid.isin(first)
    F["pref"] = np.select([F["first"], F.partition == "calibration"], [2, 1], 0)    # untouched evaluation first
    F["u"] = [h01(f"{a}|{b}") for a, b in zip(F.pid, F.season)]
    old = pd.read_csv(V2 / "MAIN_SAMPLE.csv", low_memory=False, usecols=["pid", "season", "in_longitudinal"])
    ix = F.reset_index().merge(old, on=["pid", "season"]).set_index("index")
    assert len(ix) == len(old)
    ss = p[p.usable].season.value_counts(normalize=True).clip(lower=v2.SEASON_FLOOR)
    ss = (ss / ss.sum()).to_dict()
    chosen = dict.fromkeys(ix.index, "kept from version 2")
    is_long = {i for i in ix.index if ix.in_longitudinal[i]}
    log = {}

    # 2a. everyone with a season above EUR 50M: highest band first, one season per player
    seen = set()
    by_pid = {F.pid[i]: i for i in chosen}
    moved = 0
    for b in TOP[::-1]:
        G = F[(F.band == b) & ~F.pid.isin(seen)]
        for pid, g in G.groupby("pid"):
            j = by_pid.get(pid)
            if j is not None and j in g.index:
                seen.add(pid)
                continue
            i = g.u.idxmin()
            if j is not None:                                   # version 2 player moved to a season above EUR 50M
                chosen.pop(j)
                is_long.discard(j)
                moved += 1
            chosen[i] = "added: high value"
            seen.add(pid)
    log["season_moved"] = moved

    def state():
        c = F.loc[list(chosen)]
        return c, set(c.pid)

    # 2b. the EUR 2.5M-50M bands
    for b in TARGET:
        c, have = state()
        cur = c[c.band == b]
        n = {q: int((cur.position_group == q).sum()) for q in POS}
        sc, ac = cur.season.value_counts().to_dict(), cur.age_i.value_counts().to_dict()
        lc, tc = c.groupby("competition").size().to_dict(), c.tier.value_counts().to_dict()
        G = F[(F.band == b) & ~F.pid.isin(have)]
        G = {q: g[~g["first"] | (q == "GK")] for q, g in G.groupby("position_group")}
        while sum(n.values()) < TARGET[b]:
            opts = sorted((q for q in POS if q in G and len(G[q]) and (q != "GK" or n[q] < GK_TARGET.get(b, 25))),
                          key=lambda q: n[q])
            if not opts:
                break
            q = opts[0]
            g = G[q]
            over = g.competition.map(lambda x: lc.get(x, 0)) >= .25 * g.tier.map(lambda t: tc.get(t, 0) + 1)
            if over.all():
                G.pop(q)
                continue
            g = g[~over]
            cost = (10 * g.pref + g.season.map(lambda y: sc.get(y, 0) / ss[y]) / TARGET[b]
                    + g.age_i.map(lambda a: ac.get(a, 0)) * 2 / TARGET[b] + .5 * g.u)
            i = cost.idxmin()
            r = F.loc[i]
            chosen[i] = "added: high value"
            n[q] += 1
            for d, k in ((sc, r.season), (ac, r.age_i), (lc, r.competition), (tc, r.tier)):
                d[k] = d.get(k, 0) + 1
            G = {k: x[x.pid != r.pid] for k, x in G.items()}     # a player can change position between seasons
    added = [i for i in chosen if chosen[i].startswith("added")]

    # 3. make room in tiers 1-4: drop EUR 500K-2.5M players in cells that grew; no four-season player is dropped
    c, _ = state()
    grew = F.loc[added].groupby(["position_group", "tier"]).size()
    can = c[c.band.isin(["500K-1M", "1-2.5M"]) & ~c.index.isin(is_long) & (c.tier <= 4) & ~c.index.isin(added)]
    avail = {k: list(g.sort_values("u").index) for k, g in can.groupby(["position_group", "tier"])}
    lgn = c.competition.value_counts().to_dict()
    left, dropped, quota = grew.to_dict(), [], {k: len(x) // 2 for k, x in avail.items()}      # never above half a cell
    while len(dropped) < MAKE_ROOM:
        k = max((k for k in left if avail.get(k) and quota.get(k, 0) > 0), key=lambda k: left[k], default=None)
        if k is None:
            break
        i = avail[k].pop()
        if lgn[F.competition[i]] <= 5:
            continue
        lgn[F.competition[i]] -= 1
        chosen.pop(i)
        dropped.append(i)
        left[k] -= 1
        quota[k] -= 1
    log["dropped_500K_2.5M"] = len(dropped)

    # 4. swap players without a market value
    c, have = state()
    miss = c[c.band == "missing"]
    keep = set(miss.index[miss.index.isin(is_long)])
    for t in TIERS:
        k = miss[(miss.tier == t) & ~miss.index.isin(keep)].sort_values("u").index
        keep |= set(k[:max(0, MISSING_KEEP[t] - sum(F.tier[j] == t for j in keep))])
    lgt, tn = c.competition.value_counts().to_dict(), c.tier.value_counts().to_dict()
    lost_players = set(F.loc[dropped].pid)
    R = F[(F.band != "missing") & ~F.pid.isin(have | lost_players) & ~F["first"]]
    R = {k: g for k, g in R.groupby(["position_group", "tier"])}
    qual = []
    for i in miss.index[~miss.index.isin(keep)]:
        a = F.loc[i]
        g = R.get((a.position_group, a.tier))
        if g is not None:
            g = g[~g.pid.isin(have) & ((g.competition == a.competition) | (g.competition.map(lambda x: lgt.get(x, 0)) < .25 * tn[a.tier] - 1))]
        if g is None or not len(g):
            keep.add(i)
            continue
        cost = (4 * (g.age_i != a.age_i) + (g.season - a.season).abs() + 1.5 * (g.exposure_band != a.exposure_band)
                + 2 * g.band.isin(["500K-1M", "1-2.5M"]) + 2 * g.pref + .5 * g.u)
        if lgt[a.competition] <= 5:
            cost = cost + 20 * (g.competition != a.competition)
        j = cost.idxmin()
        b = F.loc[j]
        chosen.pop(i)
        chosen[j] = "swapped in for a player without a value"
        have.add(b.pid)
        lgt[a.competition] -= 1
        lgt[b.competition] = lgt.get(b.competition, 0) + 1
        qual.append((b.age_i == a.age_i, abs(b.season - a.season), b.exposure_band == a.exposure_band))
    q = pd.DataFrame(qual, columns=["same_age_group", "season_gap", "same_minutes_band"])
    log.update(swapped=len(q), same_age=float(q.same_age_group.mean()), within1=float((q.season_gap <= 1).mean()),
               same_minutes=float(q.same_minutes_band.mean()))

    # 5. three earlier seasons for part of the new players, so the four-season share stays the same
    need = round(LONG_SHARE * len(chosen)) - len(is_long)
    G = F.loc[added]
    G = G[G.longitudinal_eligible & ~G.index.isin(is_long)]
    cnt = {}
    for _ in range(max(0, need)):
        if not len(G):
            break
        i = (G.band.map(lambda b: cnt.get(b, 0)) + G.position_group.map(lambda b: cnt.get(b, 0)) / 2 + G.u).idxmin()
        is_long.add(i)
        for k in (F.band[i], F.position_group[i]):
            cnt[k] = cnt.get(k, 0) + 1
        G = G.drop(i)
    s = F.loc[list(chosen)].copy()
    s["how_selected"] = [chosen[i] for i in s.index]
    s["longitudinal_player"] = s.index.isin(is_long)
    log["kept_v2_players"] = len(set(s.pid) & set(old.pid))
    log["new_players"] = len(s) - log["kept_v2_players"]
    return s.reset_index(drop=True), log, old


def rake(s, U):
    """Post-stratification weights by iterative raking; every margin is a population count of eligible player-seasons."""
    s, U = s.copy(), U.copy()
    for d in (s, U):
        d["b2"] = d.band.replace({"50-100M": ">50M", ">100M": ">50M"})
        d["b3"] = d.band.map({b: ("low" if i < 3 else "mid" if i < 5 else "high") for i, b in enumerate(BANDS)}).fillna("missing")
        d["one"] = 1
    mar = [["b2"], ["position_group", "b3"], ["tier", "b3"], ["season"], ["position_group", "tier"], ["position_group", "age_i"],
           ["position_group", "exposure_band"], ["position_group", "career_band"], ["position_group", "longitudinal_eligible"]]
    K = []
    for m in mar:
        a = s[m].astype(str).agg("|".join, axis=1)
        N = U[m].astype(str).agg("|".join, axis=1).value_counts()
        K.append((pd.factorize(a), N))
    w = np.full(len(s), len(U) / len(s))
    for _ in range(400):
        for (code, lab), N in K:
            f = N.reindex(lab).to_numpy(float) / np.bincount(code, w)
            w = w * f[code]
        w = np.minimum(w, 15 * np.median(w))                    # limit extreme weights
        w *= len(U) / w.sum()
    return w


neff = lambda w: w.sum() ** 2 / (w ** 2).sum()


def main(draft):
    p = load()
    U = p[p.usable]
    s, log, old = build(p)
    s["weight_all"] = rake(s, U)
    v = s.band != "missing"
    s["weight_valued"] = np.nan
    s.loc[v, "weight_valued"] = rake(s[v], U[U.band != "missing"])
    H = pd.concat([s.loc[s.longitudinal_player, ["pid", "season"]].assign(offset=i) for i in (1, 2, 3)])
    H["season"] -= H.offset
    aw, second = v2.ballon(p)
    B = aw[aw.status == "matched"].drop_duplicates(["pid", "season"])
    K = lambda d: pd.MultiIndex.from_frame(d[["pid", "season"]])
    A = pd.concat([s[["pid", "season"]], H[["pid", "season"]], B[["pid", "season"]]]).drop_duplicates().merge(
        p, on=["pid", "season"], how="left", validate="1:1")
    raw = len(s) + len(H) + len(B)
    k = K(A)
    A["in_main_sample"], A["is_history_season"], A["in_ballon_dor"] = k.isin(K(s)), k.isin(K(H)), k.isin(K(B))
    lp = s[s.longitudinal_player].set_index("pid").season
    A["longitudinal_main_season"] = [lp[x] if x in lp.index and lp[x] - 3 <= y <= lp[x] else np.nan for x, y in zip(A.pid, A.season)]
    A["in_longitudinal"] = A.longitudinal_main_season.notna()
    first = pd.read_parquet(C.DATA / "SAMPLE.parquet", columns=["pid", "season"]).astype({"season": int})
    t10 = pd.read_csv(PROJ / "PLAYER_SCORES/CLASSICAL_TOP10_2025_LLM.csv", usecols=["obs"]).obs.str.rsplit("_", n=1).str[0]
    A["player_in_first_study"] = A.pid.isin(set(first.pid) | set(t10))
    A["from_calibration"] = A.partition == "calibration"
    A["was_in_version_2_main"] = A.in_main_sample & A.pid.isin(old.pid)
    A = A.merge(s[["pid", "season", "how_selected", "weight_all", "weight_valued"]], on=["pid", "season"], how="left")
    bb = B[["pid", "season", "award_year", "final_rank", "winner"]].rename(columns={"award_year": "ballon_dor_year",
         "final_rank": "ballon_dor_rank", "winner": "ballon_dor_winner"})
    A = A.merge(bb, on=["pid", "season"], how="left")
    A = A.rename(columns={"position_group": "position", "mv_end_eur": "market_value_eur", "club_top": "club",
                          "Minutes played": "minutes", "Age": "age", "band": "market_value_range"})
    A = A.sort_values(["season", "position", "tier", "competition", "pid"]).reset_index(drop=True)
    M, HI, BD, L = A[A.in_main_sample], A[A.is_history_season], A[A.in_ballon_dor], A[A.in_longitudinal]

    lw = L.groupby("pid").agg(n=("season", "size"), d=("season", lambda x: x.max() - x.min()), g=("position", "nunique"))
    share = (M.groupby(["tier", "competition"]).size() / M.groupby("tier").size()).max()
    checks = {
        "No duplicate player-season": not A.duplicated(["pid", "season"]).any(),
        "Each player appears once in the main sample": M.pid.is_unique,
        "Market value coverage is 95-97%": .95 <= (M.market_value_range != "missing").mean() <= .97,
        "Four consecutive seasons, one position group, for every four-season player": bool(((lw.n == 4) & (lw.d == 3) & (lw.g == 1)).all()),
        "No development player in the main or history data": not A[A.in_main_sample | A.is_history_season].partition.eq("development").any(),
        "First-study players only above EUR 50M, or goalkeepers above EUR 5M":
            bool(M[M.player_in_first_study].apply(lambda r: r.market_value_eur > (5e6 if r.position == "GK" else 5e7), axis=1).all()),
        "All rows eligible": bool(A.usable.all() and (A.minutes >= 450).all()),
        "All 131 leagues represented": M.competition.nunique() == 131,
        "No league above 25% of its tier": bool(share <= .25),
        "Both weights sum to their populations": abs(M.weight_all.sum() - len(U)) < 1 and abs(M.weight_valued.sum() - (U.band != "missing").sum()) < 1,
        "All matched Ballon d'Or player-seasons included": int(A.in_ballon_dor.sum()) == len(B),
    }
    stats = dict(rows=len(A), players=int(A.pid.nunique()), main=len(M), history=len(HI), long_players=int(lp.size), ballon=len(BD),
                 merged=raw - len(A), league_max=float(share), neff_all=float(neff(M.weight_all)), neff_valued=float(neff(M.weight_valued.dropna())),
                 calibration_main=int(M.from_calibration.sum()), first_main=int(M.player_in_first_study.sum()), **log)

    vc = A.position.value_counts()
    stats["calls"] = 5 * len(A)
    stats["cost"] = [round(sum(5 * vc[q] * v2.CALL_COST[q][i] for q in POS), 2) for i in (0, 1)]
    stats["probe"] = round(sum(vc[q] * v2.PROBE_COST[q] for q in POS), 2)

    core = {}
    for q in POS:
        x, u = s[s.position_group == q], U[U.position_group == q]
        for m in C.CORE_INDICATORS[q] + ["Minutes played", "Age"]:
            ok = x[m].notna()
            core[q, m] = [(x[m][ok].mean() - u[m].mean()) / u[m].std(),
                          (np.average(x[m][ok], weights=x.weight_all[ok]) - u[m].mean()) / u[m].std()]
            uu, xx = u[u.band != "missing"], x[ok & (x.band != "missing")]
            core[q, m].append((np.average(xx[m], weights=xx.weight_valued) - uu[m].mean()) / uu[m].std())
    core = pd.DataFrame(core, index=["unweighted", "weight_all", "weight_valued"]).T
    pd.set_option("display.width", 220, "display.max_columns", 30)
    V = pd.read_csv(V2 / "MAIN_SAMPLE.csv", low_memory=False, usecols=["pid", "season"]).merge(p, on=["pid", "season"])
    dist = {}
    for col, src in (("market_value_range", "band"), ("position", "position_group"), ("tier", "tier"), ("season", "season"), ("age_group", "age_group"), ("exposure_band", "exposure_band")):
        t = pd.DataFrame({"population %": (U[src].value_counts(normalize=True) * 100).round(2), "version 2 main": V[src].value_counts(),
                          "version 3 main": M[col].value_counts(), "version 3 %": (M[col].value_counts(normalize=True) * 100).round(1),
                          "weighted %": (M.groupby(col).weight_all.sum() / M.weight_all.sum() * 100).round(2),
                          "history": HI[col].value_counts(), "Ballon d'Or": BD[col].value_counts(), "all to score": A[col].value_counts()})
        t = t.reindex(ALLB if src == "band" else POS if src == "position_group" else sorted(t.index)).fillna(0)
        for c in ("version 2 main", "version 3 main", "history", "Ballon d'Or", "all to score"):
            t[c] = t[c].astype(int)
        dist[col] = t
    big = M[M.market_value_eur > 5e6]
    tabs = {"range x position": pd.crosstab(M.market_value_range, M.position).reindex(ALLB)[POS],
            "range x tier": pd.crosstab(M.market_value_range, M.tier).reindex(ALLB),
            "position x tier": pd.crosstab(M.position, M.tier).reindex(POS),
            "position x age": pd.crosstab(M.position, M.age_group).reindex(POS),
            "four-season players: position x tier": pd.crosstab(M[M.in_longitudinal].position, M[M.in_longitudinal].tier).reindex(POS),
            "four-season players: range (main season)": M[M.in_longitudinal].market_value_range.value_counts().reindex(ALLB).fillna(0).astype(int).to_frame("players").T,
            "coverage by tier": pd.DataFrame({"with value %": (M.assign(a=M.market_value_range != "missing").groupby("tier").a.mean() * 100).round(1)}).T,
            "source by range": pd.crosstab(M.market_value_range, np.select([M.player_in_first_study, M.from_calibration], ["first study", "calibration"], "untouched evaluation")).reindex(ALLB),
            "how selected": M.how_selected.value_counts().to_frame("players")}
    if draft:
        print(json.dumps(stats, indent=0), "\n", {k: v for k, v in checks.items() if not v} or "ALL CHECKS PASS")
        for a, t in {**dist, **tabs}.items():
            print("==", a)
            print(t.to_string())
        print(core.round(3).to_string())
        print(core.abs().agg(["mean", "max"]).round(3).to_string())
        return
    from v3_report import write
    write(A, aw, second, s, stats, checks, dist, tabs, core, OUT, SETS)


if __name__ == "__main__":
    main("--draft" in sys.argv)
