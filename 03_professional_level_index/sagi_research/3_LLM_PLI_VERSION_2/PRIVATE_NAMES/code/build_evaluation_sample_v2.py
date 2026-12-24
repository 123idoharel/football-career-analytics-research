"""Second evaluation sample (approved 2026-12-24: Option D, about 8,000 player-seasons). DATASET CONSTRUCTION ONLY.

No scoring model is run and no API is called. No classical or LLM score is read. Market value is read only after the
draw, for the report. Outputs: PL_EVALUATION_SAMPLE_V2/. Deterministic: ordering comes from SHA-256(SALT|pid|season).
"""
import hashlib
import json
import re
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

import config as C
from build_population import SETS

PROJ = C.PLI.parent
OUT = PROJ / "PL_EVALUATION_SAMPLE_V2"
SALT = "PLI-EVAL2-2026-12-24"
POS, TIERS, SEASONS = ["GK", "DEF", "MID", "FWD"], list(range(1, 9)), list(range(2015, 2026))
CELL = [(p, t) for p in POS for t in TIERS]

QUOTA = {c: 150 for c in CELL}
QUOTA.update({("GK", 1): 80, ("GK", 2): 121, ("GK", 3): 150, ("GK", 4): 106, ("MID", 1): 126, ("FWD", 1): 115})
LONG = {c: 38 for c in CELL}                                   # four-season players; 3,402 history rows -> 8,000
LONG.update({("GK", 1): 33, ("GK", 4): 17, ("GK", 6): 27, ("GK", 7): 25, ("GK", 8): 21, ("MID", 1): 31,
             ("FWD", 1): 25})
for c in [("GK", 2), ("GK", 3), ("DEF", 1), ("DEF", 2), ("MID", 2)]:
    LONG[c] = 39
assert sum(QUOTA.values()) == 4598 and sum(LONG.values()) == 1134
AGE_CUTS = {"GK": (23, 27, 31), "OUT": (21, 25, 29)}
AGE_LABELS = {"GK": ["<=23", "24-27", "28-31", "32+"], "OUT": ["<=21", "22-25", "26-29", "30+"]}
AGE_GROUP = ["1 youngest", "2", "3", "4 oldest"]
LONG_AGE = np.array([.4, 1.2, 1.2, 1.2])                       # youngest band rarely has three earlier seasons
SEASON_FLOOR, LEAGUE_CAP, MIN_METRICS, AGE_RANGE = .07, .25, .5, (15, 45)
CALL_COST = {"GK": (.0001061, .000201), "DEF": (.0001510, .000247), "MID": (.0001524, .000248),
             "FWD": (.0001451, .000241)}                       # measured $ per call: cached / not cached
PROBE_COST = {"GK": .000091, "DEF": .000110, "MID": .000105, "FWD": .000110}
RANK_2026 = ["Harry Kane", "Kylian Mbappé", "Lamine Yamal", "Rodri", "Lionel Messi", "Khvicha Kvaratskhelia",
             "Ousmane Dembélé", "Erling Haaland", "Michael Olise", "Fabián Ruiz", "Jude Bellingham", "Pau Cubarsí",
             "Achraf Hakimi", "Vitinha", "Declan Rice", "Ferran Torres", "Vinícius Júnior", "Marc Cucurella",
             "João Neves", "Willian Pacho", "Gabriel", "Lautaro Martínez", "Nuno Mendes", "Luis Díaz", "Marquinhos",
             "Dayot Upamecano", "Bruno Fernandes", "Julián Quiñones", "Sadio Mané", "William Saliba"]
SRC_2026 = ("https://www.espn.com/soccer/story/_/id/50289067/ballon-dor-2026-results-full-rankings-all-award-winners ; "
            "https://www.topsportsref.com/en/stats/ballon-dor-2026-results/")


def h01(key):
    return int(hashlib.sha256(f"{SALT}|{key}".encode()).hexdigest()[:15], 16) / 16 ** 15


def norm(s):
    return re.sub(r"[^a-z ]", "", unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower())


def md(d, index=False):
    d = d.reset_index() if index else d
    L = ["| " + " | ".join(map(str, d.columns)) + " |", "|" + "---|" * d.shape[1]]
    return "\n".join(L + ["| " + " | ".join("" if pd.isna(v) else f"{v:,}" if isinstance(v, (int, np.integer))
                                            else str(v) for v in r) + " |" for r in d.itertuples(index=False)])


# ---- population ------------------------------------------------------------------------------------------------
def population():
    p = pd.read_parquet(C.DATA / "POPULATION.parquet")
    p = p[p.scoreable].merge(pd.read_parquet(C.DATA / "PARTITIONS.parquet")[["pid", "partition"]], on="pid",
                             validate="m:1").reset_index(drop=True)
    p["season"], p["tier"] = p.season.astype(int), p.tier.astype(int)
    p["metric_share"] = 0.0
    for q in POS:
        m = p.position_group == q
        p.loc[m, "metric_share"] = p.loc[m, [x for x, _ in SETS[q]]].notna().mean(axis=1)
    p["usable"] = (p.metric_share >= MIN_METRICS) & p.Age.between(*AGE_RANGE)
    lab, idx = [], []
    for a, q in zip(p.Age, p.position_group):
        k = "GK" if q == "GK" else "OUT"
        i = -1 if not (AGE_RANGE[0] <= a <= AGE_RANGE[1]) else sum(a > x for x in AGE_CUTS[k])
        idx.append(i)
        lab.append(None if i < 0 else AGE_LABELS[k][i])
    p["age_i"], p["age_band"] = idx, lab
    p["age_group"] = [None if i < 0 else AGE_GROUP[i] for i in idx]
    p["exposure_band"] = pd.cut(p["Minutes played"], [b[0] for b in C.EXPOSURE_BANDS] + [10 ** 7], right=False,
                                labels=[b[2] for b in C.EXPOSURE_BANDS]).astype(object)
    n_s = p.groupby("pid").usable.transform("sum")
    p["career_band"] = pd.cut(n_s, [-1, 1, 3, 6, 99], labels=["1", "2-3", "4-6", "7+"]).astype(object)
    k = p[["pid", "season", "position_group", "competition", "tier", "usable"]]
    ok = p.usable.copy()
    for i in (1, 2, 3):
        q = k.assign(season=k.season + i).rename(columns={"position_group": f"pos{i}", "competition": f"comp{i}",
                                                          "tier": f"tier{i}", "usable": f"use{i}"})
        p = p.merge(q, on=["pid", "season"], how="left", validate="1:1")
        ok &= (p[f"pos{i}"] == p.position_group) & p[f"use{i}"].eq(True)
    p["longitudinal_eligible"] = ok
    return p


# ---- draw ------------------------------------------------------------------------------------------------------
def draw(p):
    scored = set(pd.read_parquet(C.DATA / "SAMPLE.parquet", columns=["pid"]).pid)
    extra = set(pd.read_csv(PROJ / "PLAYER_SCORES/CLASSICAL_TOP10_2025_LLM.csv", usecols=["obs"]).obs.str.rsplit(
        "_", n=1).str[0])
    who = p.dropna(subset=["Birthday"]).drop_duplicates("pid")
    twin = set(who.loc[who.duplicated(["Full name", "Birthday"], keep=False), "pid"])
    ev = p.partition == "evaluation"
    cal = (p.partition == "calibration") & (p.position_group == "GK") & \
          ((p.tier <= 3) | ((p.tier == 5) & p.longitudinal_eligible))
    F = p[p.usable & (ev | cal) & ~p.pid.isin(scored | extra | twin)].reset_index(drop=True)
    info = dict(previously_scored_players=len(scored), top10_run_players=len(extra), duplicate_identities=len(twin),
                untouched_eval_players=int(F[F.partition == "evaluation"].pid.nunique()))
    ss = p[p.usable].season.value_counts(normalize=True).clip(lower=SEASON_FLOOR)
    ss = (ss / ss.sum()).reindex(SEASONS).to_numpy()
    r = np.array([h01(f"{a}|{b}") for a, b in zip(F.pid, F.season)])
    pid = pd.factorize(F.pid)[0]
    com, cn = pd.factorize(F.competition)
    sea, age, elig = F.season.to_numpy() - 2015, F.age_i.to_numpy(), F.longitudinal_eligible.to_numpy()
    pen = (F.partition == "calibration").to_numpy() * 10.0    # calibration only when no evaluation player is left
    ebl = [b[2] for b in C.EXPOSURE_BANDS]                     # playing time: population shares within position
    exb = F.exposure_band.map({b: i for i, b in enumerate(ebl)}).to_numpy()
    es = {q: g.exposure_band.value_counts(normalize=True).reindex(ebl).to_numpy()
          for q, g in p[p.usable].groupby("position_group")}
    pos_n, ec = {q: sum(QUOTA[q, t] for t in TIERS) for q in POS}, {q: np.zeros(4) for q in POS}
    taken, lg, sc = np.zeros(pid.max() + 1, bool), np.zeros(len(cn)), np.zeros(11)
    total, tier_n = sum(QUOTA.values()), {t: sum(QUOTA[q, t] for q in POS) for t in TIERS}
    picks, short = [], []

    def take(ix, q, bw, is_long, cap, ps):
        cnt, G, got = np.zeros(4), [ix[age[ix] == b] for b in range(4)], 0
        while got < q:
            for b in np.argsort(cnt / bw, kind="stable"):
                g = G[b] = G[b][~taken[pid[G[b]]] & (lg[com[G[b]]] < cap)]
                if len(g):
                    break
            else:
                return got
            i = g[np.argmin(sc[sea[g]] / ss[sea[g]] / total + .25 * r[g] + pen[g]
                            + ec[ps][exb[g]] / es[ps][exb[g]] / pos_n[ps])]
            taken[pid[i]] = True
            lg[com[i]] += 1
            sc[sea[i]] += 1
            ec[ps][exb[i]] += 1
            cnt[b] += 1
            picks.append((i, is_long))
            got += 1
        return got

    sup = F.groupby(["position_group", "tier"]).pid.nunique()
    for c in sorted(CELL, key=lambda c: (sup[c] / QUOTA[c], c)):   # scarcest cells first
        ix = np.flatnonzero((F.position_group == c[0]).to_numpy() & (F.tier == c[1]).to_numpy())
        cap = np.floor(LEAGUE_CAP * tier_n[c[1]])
        a = take(ix[elig[ix]], LONG[c], LONG_AGE, True, cap, c[0])
        rest = ix[pen[ix] == 0] if c == ("GK", 5) else ix          # tier 5: calibration only for four-season players
        b = take(rest, QUOTA[c] - a, np.ones(4), False, cap, c[0])
        if a < LONG[c] or a + b < QUOTA[c]:
            short.append(dict(cell=f"{c[0]} T{c[1]}", players=a + b, target=QUOTA[c], four_season=a,
                              four_season_target=LONG[c]))
    s = F.iloc[[i for i, _ in picks]].copy()
    s["longitudinal_player"] = [x for _, x in picks]
    return s.reset_index(drop=True), short, info, sup


def weights(s, p):
    U = p[p.usable]
    key = ["position_group", "tier", "age_i", "longitudinal_eligible"]
    N, n = U.groupby(key).size(), s.groupby(key).size()
    w = pd.Series([N[k] / n[k] for k in s[key].itertuples(index=False, name=None)], index=s.index)
    N1, N2 = U.groupby(["position_group", "tier"]).size(), U.season.value_counts()
    N3 = U.groupby(["position_group", "exposure_band"]).size()
    N4 = U.groupby(["position_group", "career_band"]).size()   # one season per player under-selects long careers
    N5 = U.groupby(["position_group", "age_i"]).size()
    for _ in range(300):
        w *= [N5[k] for k in zip(s.position_group, s.age_i)] / w.groupby([s.position_group, s.age_i]).transform("sum")
        w *= [N4[k] for k in zip(s.position_group, s.career_band)] / \
            w.groupby([s.position_group, s.career_band]).transform("sum")
        w *= [N3[k] for k in zip(s.position_group, s.exposure_band)] / \
            w.groupby([s.position_group, s.exposure_band]).transform("sum")
        w *= [N1[k] for k in zip(s.position_group, s.tier)] / w.groupby([s.position_group, s.tier]).transform("sum")
        w *= s.season.map(N2) / w.groupby(s.season).transform("sum")
    return w


# ---- Ballon d'Or -----------------------------------------------------------------------------------------------
def ballon(p):
    b = pd.read_csv(PROJ / "awards/06_ballon_dor.csv", encoding="utf-8-sig")
    b = b[b.Award.eq("Ballon d'Or") & b.Player.notna()].copy()
    rk = {norm(x): i + 1 for i, x in enumerate(RANK_2026)}
    rk[norm("William Saliba")] = 29                            # tied 29th with Sadio Mané
    m = b.Award_Year == 2026

    def r26(nm):
        q = norm(nm)
        hit = [v for k, v in rk.items() if k == q] or [v for k, v in rk.items() if q.startswith(k + " ")]
        assert len(hit) == 1, nm
        return hit[0]
    b.loc[m, "Rank"] = b.loc[m, "Player"].map(r26)
    assert b[m].Rank.nunique() == 29 and m.sum() == 30
    b["rank_source"] = np.where(m, SRC_2026, b.Source_URL)
    ident = p.drop_duplicates("Wyscout id").set_index("Wyscout id").pid
    b["pid"] = pd.to_numeric(b.Wyscout_id, errors="coerce").map(ident)
    b = b.rename(columns={"Award_Year": "award_year", "Rank": "final_rank", "Player": "nominee",
                          "Evaluation_Period": "award_period", "Club": "award_club"})
    b["winner"] = b.final_rank == 1
    keep = ["award_year", "award_period", "nominee", "award_club", "final_rank", "winner", "pid", "rank_source"]
    cols = ["pid", "season", "position_group", "tier", "competition", "partition", "usable"]
    a = b[keep].assign(season=b.award_year - 1).merge(p[cols], on=["pid", "season"], how="left")
    good = a.usable.eq(True)
    a["status"] = np.select([a.award_year == 2015, a.pid.isna(), ~good],
                            ["needs season 2014 (outside data)", "player not in our data",
                             "player in data, but no eligible season"], "matched")
    a["period_match"] = np.where(a.award_year >= 2022, "full season (Aug-Jul)", "season ending in the award year (first half)")
    calendar = a.competition.isin(["MLS"])
    a.loc[good & calendar, "period_match"] = "partial: calendar-year league"
    second = b[b.award_year <= 2021][keep]
    second = second.assign(season=second.award_year).merge(p[cols], on=["pid", "season"], how="left")
    return a, second[second.usable.eq(True)]


# =================================================================================================================
def main():
    p = population()
    s, short, info, sup = draw(p)
    s["weight"] = weights(s, p)

    H = pd.concat([s.loc[s.longitudinal_player, ["pid", "season"]].assign(offset=i) for i in (1, 2, 3)])
    H["main_season"] = H.season
    H["season"] -= H.offset
    aw, second = ballon(p)
    B = aw[aw.status == "matched"]

    # one row per unique player-season, memberships kept
    k = pd.concat([s[["pid", "season"]], H[["pid", "season"]], B[["pid", "season"]]]).drop_duplicates()
    raw_rows = len(s) + len(H) + B.drop_duplicates(["pid", "season"]).shape[0]
    A = k.merge(p, on=["pid", "season"], how="left", validate="1:1")
    ks = pd.MultiIndex.from_frame(A[["pid", "season"]])
    A["in_main_sample"] = ks.isin(pd.MultiIndex.from_frame(s[["pid", "season"]]))
    A["is_history_season"] = ks.isin(pd.MultiIndex.from_frame(H[["pid", "season"]]))
    A["in_ballon_dor"] = ks.isin(pd.MultiIndex.from_frame(B[["pid", "season"]]))
    lp = s[s.longitudinal_player].set_index("pid").season
    window = [(x in lp.index) and lp[x] - 3 <= y <= lp[x] for x, y in zip(A.pid, A.season)]
    A["in_longitudinal"] = window
    A["longitudinal_main_season"] = [lp[x] if w else np.nan for x, w in zip(A.pid, window)]
    A["seasons_before_main"] = A.longitudinal_main_season - A.season
    A["from_calibration"] = A.partition == "calibration"
    A = A.merge(s[["pid", "season", "weight"]], on=["pid", "season"], how="left")
    bb = B.sort_values("award_year").groupby(["pid", "season"]).agg(
        ballon_dor_year=("award_year", "first"), ballon_dor_rank=("final_rank", "first"),
        ballon_dor_winner=("winner", "first")).reset_index()
    A = A.merge(bb, on=["pid", "season"], how="left")
    prev = pd.read_parquet(C.DATA / "SAMPLE.parquet", columns=["pid", "season"])
    A["scored_in_first_study"] = ks.isin(pd.MultiIndex.from_frame(prev.astype({"season": int})))
    # market value: read only here, after the draw
    mv = pd.read_parquet(PROJ / "PL_EVALUATION_STEP/4.5/MV_END_EUR.parquet").astype({"season": int})
    A = A.merge(mv, on=["pid", "season"], how="left", validate="1:1")
    MVB = ["low (<=250K)", "middle (250K-1.5M)", "high (>1.5M)"]
    A["market_value_band"] = pd.cut(A.mv_end_eur, [-1, 250e3, 1.5e6, 1e12], labels=MVB).astype(object).where(
        A.mv_end_eur.notna(), "missing")
    A = A.sort_values(["season", "position_group", "tier", "competition", "pid"]).reset_index(drop=True)

    # ---- validation ------------------------------------------------------------------------------------------
    M, L = A[A.in_main_sample], A[A.in_longitudinal]
    mainp, prevp = set(M.pid), set(prev.pid)
    lw = L.groupby("pid").agg(n=("season", "size"), lo=("season", "min"), hi=("season", "max"),
                              g=("position_group", "nunique"))
    tier_n = M.tier.value_counts()
    lgshare = (M.groupby(["tier", "competition"]).size() / M.groupby("tier").size()).max()
    checks = {
        "No duplicate player-season in the scoring list": not A.duplicated(["pid", "season"]).any(),
        "Every main-sample player appears once in the main sample": M.pid.is_unique,
        "Every position x tier cell meets its target": M.groupby(["position_group", "tier"]).size().to_dict() == QUOTA,
        "Every four-season target is met": M[M.in_longitudinal].groupby(["position_group", "tier"]).size().to_dict() == LONG,
        "Every four-season player has 4 consecutive seasons in one position group":
            bool(((lw.n == 4) & (lw.hi - lw.lo == 3) & (lw.g == 1)).all()),
        "No main or history row comes from the development group":
            not A[A.in_main_sample | A.is_history_season].partition.eq("development").any(),
        "Calibration players are used only for goalkeepers":
            A[(A.in_main_sample | A.is_history_season) & A.from_calibration].position_group.eq("GK").all(),
        "No main-sample player was scored in the first study": not (mainp & prevp),
        "All rows are eligible (450+ minutes, valid age, usable metrics)":
            bool(A.usable.all() and (A["Minutes played"] >= 450).all()),
        "No league above 25% of its tier": bool(lgshare <= LEAGUE_CAP + 1e-9),
        "Tier-5 calibration goalkeepers are four-season players only":
            bool(A[A.in_main_sample & A.from_calibration & (A.tier == 5)].in_longitudinal.all()),
        "All 131 leagues are represented": M.competition.nunique() == 131,
        "Weights sum to the eligible population": abs(M.weight.sum() - p.usable.sum()) < 1,
        "All matched Ballon d'Or player-seasons are included":
            int(A.in_ballon_dor.sum()) == B.drop_duplicates(["pid", "season"]).shape[0],
    }

    # ---- files -----------------------------------------------------------------------------------------------
    (OUT / "BY_SEASON").mkdir(parents=True, exist_ok=True)
    A = A.rename(columns={"position_group": "position", "mv_end_eur": "market_value_eur", "club_top": "club",
                          "Minutes played": "minutes", "Age": "age"})
    info_cols = ["pid", "Player", "Full name", "season", "club", "competition", "country", "tier", "position", "age",
                 "age_band", "minutes", "exposure_band", "partition", "from_calibration", "in_main_sample", "in_longitudinal",
                 "is_history_season", "in_ballon_dor", "longitudinal_eligible", "longitudinal_main_season",
                 "seasons_before_main", "ballon_dor_year", "ballon_dor_rank", "ballon_dor_winner",
                 "scored_in_first_study", "market_value_eur", "market_value_band", "weight"]
    metrics = [m for m in dict.fromkeys(x for q in POS for x, _ in SETS[q])]
    save = lambda d, f: d.to_csv(OUT / f, index=False, encoding="utf-8-sig", lineterminator="\n")
    save(A[info_cols], "ALL_PLAYER_SEASONS.csv")
    save(A.loc[A.in_main_sample, info_cols], "MAIN_SAMPLE.csv")
    save(A.loc[A.in_longitudinal, info_cols].sort_values(["pid", "season"]), "LONGITUDINAL_SAMPLE.csv")
    save(aw.drop(columns="usable").sort_values(["award_year", "final_rank"]), "BALLON_DOR_SAMPLE.csv")
    save(second.drop(columns="usable").sort_values(["award_year", "final_rank"]), "BALLON_DOR_SECOND_SEASON_NOT_INCLUDED.csv")
    save(A[["pid", "season"]], "SCORING_KEYS_NO_NAMES.csv")
    for y in SEASONS:
        g = A[A.season == y]
        with pd.ExcelWriter(OUT / "BY_SEASON" / f"PLAYERS_{y}.xlsx") as x:
            g[info_cols].to_excel(x, sheet_name="players", index=False, freeze_panes=(1, 2))
            g[["pid", "Player", "position"] + metrics].to_excel(x, sheet_name="metrics", index=False, freeze_panes=(1, 3))

    # ---- report ----------------------------------------------------------------------------------------------
    M, L, HI, BD = A[A.in_main_sample], A[A.in_longitudinal], A[A.is_history_season], A[A.in_ballon_dor]
    U = p[p.usable]

    def dist(col, order=None):
        t = pd.DataFrame({"all to score": A[col].value_counts(), "main": M[col].value_counts(),
                          "main %": (M[col].value_counts(normalize=True) * 100).round(1),
                          "history": HI[col].value_counts(), "Ballon d'Or": BD[col].value_counts()})
        src = {"position": "position_group"}.get(col, col)
        if src in U:
            t["population %"] = (U[src].value_counts(normalize=True) * 100).round(1)
        t = t.reindex(order if order is not None else sorted(t.index)).fillna(0)
        for c in ("all to score", "main", "history", "Ballon d'Or"):
            t[c] = t[c].astype(int)
        t.index.name = col.replace("_", " ")
        t.index = t.index.astype(str)
        return md(t, True)

    def cross(d, a, b, ro=None, co=None):
        t = pd.crosstab(d[a], d[b]).reindex(index=ro, columns=co, fill_value=0)
        t["total"] = t.sum(axis=1)
        t.loc["total"] = t.sum()
        t.index = t.index.astype(str)
        t.index.name = f"{a} / {b}"
        return md(t, True)

    core = sorted(set(sum(C.CORE_INDICATORS.values(), []))) + ["Minutes played", "Age"]
    smd, S0 = [], s
    for q in POS:
        x, u = S0[S0.position_group == q], U[U.position_group == q]
        for m in C.CORE_INDICATORS[q] + ["Minutes played", "Age"]:
            ok = x[m].notna()
            smd.append((q, m, (np.average(x[m][ok], weights=x.weight[ok]) - u[m].mean()) / u[m].std()))
    smd = pd.DataFrame(smd, columns=["position", "measure", "difference (SD)"])
    worst = smd.iloc[smd["difference (SD)"].abs().sort_values(ascending=False).index[:5]].round(3)
    neff = M.weight.sum() ** 2 / (M.weight ** 2).sum()
    vc = A.position.value_counts()
    cst = [sum(5 * vc[q] * CALL_COST[q][i] for q in POS) for i in (0, 1)]
    probe = sum(vc[q] * PROBE_COST[q] for q in POS)
    calls = 5 * len(A)
    lgc = M.groupby(["tier", "competition"]).size().rename("main").reset_index()
    lgc = lgc.merge(A.groupby("competition").size().rename("all to score").reset_index()).sort_values(
        ["tier", "main"], ascending=[True, False])
    lgc["% of tier"] = (lgc.main / lgc.groupby("tier").main.transform("sum") * 100).round(1)
    save(lgc, "LEAGUE_DISTRIBUTION.csv")
    calib = M[M.from_calibration].groupby("tier").size()
    cells_age = M.groupby(["position", "tier", "age_group"]).size().unstack(fill_value=0)
    overlap = {"main and Ballon d'Or": int((A.in_main_sample & A.in_ballon_dor).sum()),
               "history and Ballon d'Or": int((A.is_history_season & A.in_ballon_dor).sum())}
    st = aw.groupby("award_year").status.value_counts().unstack(fill_value=0)
    st.index = st.index.astype(str)
    have = set(zip(A.pid, A.season))
    extra2 = {(x, y) for x, y in zip(second.pid, second.season)} - have
    R = ["# Evaluation sample, version 2: sampling report", "",
         "Built 2026-12-24 from the approved Option D. **No model was run and no API call was made.** No classical or LLM "
         "score was read. Market value was added only after the draw.", "",
         "## 1. Final size", "",
         md(pd.DataFrame([
             ("Main sample", len(M), M.pid.nunique()), ("of which four-season players", int(M.in_longitudinal.sum()), int(M.in_longitudinal.sum())),
             ("Extra history seasons", len(HI), HI.pid.nunique()),
             ("Longitudinal sample (main + history)", len(L), L.pid.nunique()),
             ("Main + history", int((A.in_main_sample | A.is_history_season).sum()), A[A.in_main_sample | A.is_history_season].pid.nunique()),
             ("Ballon d'Or", len(BD), BD.pid.nunique()),
             ("**Total to score, after removing duplicates**", len(A), A.pid.nunique())],
             columns=["dataset", "player-seasons", "players"])), "",
         f"Duplicates merged: {raw_rows - len(A)} (" + ", ".join(f"{k}: {v}" for k, v in overlap.items()) + "). "
         "Each merged row keeps all its membership flags.", "",
         "## 2. Validation checks", ""] + [f"- {'PASS' if v else '**FAIL**'}: {k}" for k, v in checks.items()] + ["",
         "## 3. Distributions", "", "`all to score` counts every unique player-season. `history` never enters cross-sectional results.", "",
         "### Season", "", dist("season"), "", "### Position", "", dist("position", POS), "",
         "### Competitive tier", "", dist("tier"), "",
         "### Position x tier (main sample)", "", cross(M, "position", "tier", POS, TIERS), "",
         "Four-season players:", "", cross(M[M.in_longitudinal], "position", "tier", POS, TIERS), "",
         "All player-seasons to score:", "", cross(A, "position", "tier", POS, TIERS), "",
         "### Age group", "", "Group 1 is <=21 (goalkeepers <=23); 2 is 22-25 (24-27); 3 is 26-29 (28-31); 4 is 30+ (32+).", "",
         dist("age_group", AGE_GROUP), "", cross(M, "position", "age_group", POS, AGE_GROUP), "",
         "Four-season players, age in the main season:", "", cross(M[M.in_longitudinal], "position", "age_group", POS, AGE_GROUP), "",
         "### Market value range", "", dist("market_value_band", MVB + ["missing"]), "",
         cross(M, "tier", "market_value_band", TIERS, MVB + ["missing"]), "",
         "### Longitudinal eligibility (main sample)", "",
         md(pd.DataFrame([("Eligible and selected as four-season player", int(M.in_longitudinal.sum())),
                          ("Eligible, not selected", int((M.longitudinal_eligible & ~M.in_longitudinal).sum())),
                          ("Not eligible", int((~M.longitudinal_eligible).sum()))], columns=["status", "players"])), "",
         f"{((L.sort_values(['pid', 'season']).groupby('pid').competition.nunique() > 1).mean()):.0%} of four-season players changed league in the window; "
         f"{((L.groupby('pid').tier.nunique() > 1).mean()):.0%} changed tier.", "",
         "### Playing time (minutes)", "", dist("exposure_band", [b[2] for b in C.EXPOSURE_BANDS]), "",
         "### Partition", "", dist("partition", ["development", "calibration", "evaluation"]), "",
         "### Ballon d'Or membership", "",
         md(st, True), "", cross(BD, "position", "partition", POS, ["development", "calibration", "evaluation"]), "",
         f"{int(BD.scored_in_first_study.sum())} of the Ballon d'Or player-seasons already have a first-study LLM score "
         "(two calls); they stay in the list so that all rows get the same five calls.", "",
         "### League (main sample)", "",
         f"{lgc.competition.nunique()} leagues; {(lgc.main >= 60).sum()} have at least 60 players, {(lgc.main >= 30).sum()} at least 30. "
         f"Largest share of a tier: {lgshare:.1%} (limit 25%).", "", md(lgc[["tier", "competition", "main", "% of tier", "all to score"]]), "",
         "## 4. Differences from the approved requirements", "",
         f"1. **Positions are not exactly 25% each** ({', '.join(f'{q} {n / len(M):.1%}' for q, n in M.position.value_counts().reindex(POS).items())}). "
         "Untouched goalkeepers in tiers 1-4, and forwards and midfielders in tier 1, are scarce. These were the approved Option D cell sizes.",
         f"2. **Tiers are not exactly equal** ({', '.join(f'T{t} {n}' for t, n in tier_n.sort_index().items())}), for the same reason.",
         f"3. **{int(M.from_calibration.sum())} main-sample goalkeepers come from the calibration group** "
         f"({', '.join(f'T{t} {n}' for t, n in calib.items())}); all are flagged `from_calibration`. Within each age group they were used only after untouched "
         "evaluation goalkeepers ran out. Including their history seasons this is "
         f"{int((A.from_calibration & (A.in_main_sample | A.is_history_season)).sum())} player-seasons.",
         f"4. **Age groups are not exactly equal.** Smallest position x tier x age group: {int(cells_age.min().min())} players. Few players in the youngest group "
         "have three earlier seasons, and older untouched players are scarce because the first study used many of them.",
         "5. **Four-season players per cell range from " f"{min(LONG.values())} to {max(LONG.values())}**, limited by goalkeepers, tier-1 midfielders and tier-1 forwards.",
         "6. **Seasons follow the population, not equal shares,** as approved; early seasons were raised. Four-season players can only have a main season from 2018 on.",
         f"7. **Extra eligibility rules:** {int((~p.usable).sum())} population rows have an invalid age or fewer than half of their metrics. "
         f"{info['duplicate_identities']} player IDs that share a full name and birthday with another ID were left out, so one person cannot enter twice.",
         "8. **Ballon d'Or:** the 2015 edition cannot be matched to season 2014, and 2020 was cancelled. "
         f"For 2016-2021 only the season ending in the award year is included; {len(second)} nominations also have a matching second season "
         f"({len(extra2)} player-seasons not already in the list). They are in `BALLON_DOR_SECOND_SEASON_NOT_INCLUDED.csv` for your decision.",
         "9. **2026 ranking:** taken from ESPN and TopSportsRef, which agree on all 30 places. The official site refused automated reading, so please check it by hand. "
         "The original award file was not changed."]
    R += ["10. **Playing time was added as a balancing rule** (minutes bands, population shares within position), as in the first study. "
          "A first trial draw without it had too many low-minute players. The change was made before any scoring and without looking at scores."]
    if short:
        R += ["11. **Targets not reached:**", "", md(pd.DataFrame(short))]
    R += ["", "## 5. Does the weighted sample look like the population?", "",
          "Weights adjust for position, tier, age, season, playing time, number of seasons per player and four-season eligibility. "
          f"Weighted results carry about as much information as {neff:,.0f} equally weighted players. Largest weight: {M.weight.max():,.0f}; median {M.weight.median():,.0f}. "
          "Largest differences between the weighted main sample and the population (in standard deviations; below 0.1 is usually considered small):", "", md(worst), "",
          "The same comparison for the first study's sample had a largest difference of 0.07.", "",
          "## 6. Updated cost and time (estimates; nothing has been run)", "",
          md(pd.DataFrame([("Scoring: 5 calls per player-season", f"{calls:,}", f"${cst[0]:.2f}", f"${cst[1]:.2f}"),
                           ("Optional: ask once whether the player is recognised", f"{len(A):,}", f"${probe:.2f}", f"${probe:.2f}"),
                           ("**Total**", f"{calls + len(A):,}", f"${cst[0] + probe:.2f}", f"${cst[1] + probe:.2f}")],
                          columns=["item", "calls", "with caching", "without caching"])), "",
          "Cost per call is measured from 11,268 earlier calls. Time: likely 15-45 minutes, about "
          f"{(calls + len(A)) / 4000 * 8.6 / 60:.1f} hours if batches ran one after another (earlier 4,000-call batches took 5-9 minutes). "
          "The Batch API allows up to 24 hours.", "",
          "## 7. Files", "",
          "- `BY_SEASON/PLAYERS_<year>.xlsx`: one file per season; sheet `players` (who, flags) and sheet `metrics` (the approved statistics)",
          "- `ALL_PLAYER_SEASONS.csv`: every unique player-season with all flags",
          "- `MAIN_SAMPLE.csv`, `LONGITUDINAL_SAMPLE.csv`, `BALLON_DOR_SAMPLE.csv` (all nominations, with match status)",
          "- `SCORING_KEYS_NO_NAMES.csv`: the list a scoring run would use", "- `LEAGUE_DISTRIBUTION.csv`, `MANIFEST.json` (seed, targets, file hashes)", "",
          "The files with names, awards and market value are for inspection only and must never be sent to the LLM.", "",
          "Reproduce with `python pli/build_evaluation_sample_v2.py`."]
    (OUT / "SAMPLING_REPORT.md").write_text("\n".join(R), encoding="utf-8")
    sha = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
    man = dict(created="2026-12-24", salt=SALT, quotas={f"{q}_T{t}": n for (q, t), n in QUOTA.items()},
               four_season={f"{q}_T{t}": n for (q, t), n in LONG.items()}, info=info, checks={k: bool(v) for k, v in checks.items()},
               inputs={f: sha(C.DATA / f) for f in ("POPULATION.parquet", "PARTITIONS.parquet", "SAMPLE.parquet")},
               files={f.name: sha(f) for f in sorted(OUT.glob("*.csv"))})
    (OUT / "MANIFEST.json").write_text(json.dumps(man, indent=1, ensure_ascii=False), encoding="utf-8")
    print("\n".join(R))
    print(info, "short:", short)


if __name__ == "__main__":
    main()
