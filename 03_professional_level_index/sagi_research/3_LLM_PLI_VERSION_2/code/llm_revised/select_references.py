"""Select the 96 new reference players (researcher's request, 2026-12-24). No model, no API, no score is used.

Performance = position of the player among regular players (900+ min) of the same role and tier, on a composite of the
approved PRIMARY metrics of the role. Overlapping metrics are averaged into one topic first; topics count equally.
Reads no classical or LLM score, market value, award or earlier rating.
"""
import hashlib
import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[0] / "llm"), str(HERE.parents[0])]
from common import C, load_population                                               # noqa: E402
from reference import ATTEMPTS, attempts                                            # noqa: E402
from roles import GROUP_ROLES, LOWER_BETTER, PRIORITY, ROLE_NAME, main_role, role_shares   # noqa: E402

PROJ, SALT = HERE.parents[1], "PLI-REFERENCES-V2-2026-12-24"
CATS = ["strong", "average", "weak"]
WINDOW = {"strong": (90, 100), "average": (45, 55), "weak": (10, 20)}
WIDER = {"strong": (85, 100), "average": (40, 60), "weak": (5, 25)}
MIN_MINUTES, MIN_ATT, MIN_SHARE = 1800, 30, 60
_W = [["Successful dribbles, %", "Dribbles per 90"], ["Progressive runs per 90"],
      ["xA per 90", "Key passes per 90", "Shot assists per 90"], ["Accurate crosses, %"], ["Non-penalty goals per 90", "xG per 90"]]
TOPICS = {
    "GK": [["Prevented goals per 90"], ["Save rate, %"]],
    "CB": [["Defensive duels won, %"], ["Aerial duels won, %"], ["PAdj Interceptions"], ["Accurate passes, %"], ["Progressive passes per 90"]],
    "FB": [["Defensive duels won, %", "PAdj Interceptions"], ["Accurate passes, %", "Progressive passes per 90"], ["Progressive runs per 90"], ["xA per 90"]],
    "WB": [["Progressive runs per 90"], ["xA per 90", "Key passes per 90"], ["Accurate crosses, %"], ["Defensive duels won, %", "PAdj Interceptions"], ["Progressive passes per 90"]],
    "DM": [["Defensive duels won, %"], ["PAdj Interceptions"], ["Accurate passes, %"], ["Progressive passes per 90", "Passes to final third per 90"]],
    "CM": [["Progressive passes per 90", "Passes to final third per 90"], ["Accurate passes, %"], ["Progressive runs per 90"], ["Key passes per 90", "xA per 90"], ["Defensive duels won, %", "PAdj Interceptions"]],
    "AM": [["xA per 90", "Key passes per 90", "Shot assists per 90"], ["Passes to penalty area per 90"], ["Progressive passes per 90"], ["Non-penalty goals per 90", "xG per 90"]],
    "WM": _W, "WI": _W,
    "CF": [["Non-penalty goals per 90", "Goals per 90"], ["xG per 90"], ["Shots per 90"], ["Goal conversion, %"], ["Touches in box per 90"]],
}
for _k, _t in TOPICS.items():
    assert sorted(sum(_t, [])) == sorted(PRIORITY[_k][0]), _k
# roles per tier: every role in every group, more places for more common roles
ROLES = {"GK": [["GK"] * 3] * 8,
         "DEF": [["CB", "FB", "WB"], ["CB", "FB", "CB"], ["CB", "FB", "WB"], ["CB", "FB", "CB"], ["CB", "FB", "WB"], ["CB", "FB", "WB"], ["CB", "FB", "CB"], ["CB", "FB", "WB"]],
         "MID": [["CM", "DM", "AM"], ["CM", "DM", "WM"], ["CM", "AM", "WM"], ["CM", "DM", "AM"], ["CM", "DM", "WM"], ["CM", "AM", "WM"], ["CM", "DM", "AM"], ["CM", "DM", "WM"]],
         "FWD": [["CF", "CF", "WI"], ["CF", "WI", "WI"], ["CF", "CF", "WI"], ["CF", "CF", "WI"], ["CF", "CF", "WI"], ["CF", "WI", "WI"], ["CF", "CF", "WI"], ["CF", "CF", "WI"]]}


def h(k):
    return int(hashlib.sha256(f"{SALT}|{k}".encode()).hexdigest()[:15], 16) / 16 ** 15


def pool():
    d = load_population()
    d = d[(d.partition == "development") & (d["Minutes played"] >= 900)].reset_index(drop=True)
    d["season"] = d.season.astype(int)
    rec = d[[c for a in ("Primary position", "Secondary position", "Third position") for c in (a, f"{a}, %")]].to_dict("records")
    d["role"] = [main_role(r, g) for r, g in zip(rec, d.position_group)]
    d["role_share"] = [dict(role_shares(r)).get(k, 0) for r, k in zip(rec, d.role)]
    out = []
    for role, x in d.groupby("role"):
        x, T, ok = x.copy(), [], pd.Series(True, index=x.index)

        def rk(m):
            v, a = x[m], attempts(x, m)
            if a is not None:
                v = v.where(a >= MIN_ATT)
            q = v.groupby(x.tier).rank(pct=True) * 100
            return 100 - q if m in LOWER_BETTER else q
        for i, ms in enumerate(TOPICS[role]):
            q = pd.concat([rk(m) for m in ms], axis=1)
            ok &= q.notna().all(axis=1)
            x[f"t{i}"] = q.mean(axis=1, skipna=False)
            T.append(f"t{i}")
        x["reliable"] = ok
        x["composite"] = x[T].mean(axis=1, skipna=False)
        x["performance"] = x.groupby("tier").composite.rank(pct=True) * 100
        x["support"] = pd.concat([rk(m) for m in PRIORITY[role][1]], axis=1).mean(axis=1)
        x["t_min"], x["t_max"] = x[T].min(axis=1), x[T].max(axis=1)
        x["t_high"], x["t_low"] = (x[T] >= 60).mean(axis=1), (x[T] <= 40).mean(axis=1)
        x["topics"] = x[T].round(0).apply(lambda r: "/".join(str(int(v)) if v == v else "-" for v in r), axis=1)
        out.append(x)
    d = pd.concat(out)
    d["group_performance"] = d.groupby(["position_group", "tier"]).composite.rank(pct=True) * 100
    return d


def exclusions():
    ids = pd.read_parquet(C.DATA / "POPULATION.parquet", columns=["pid", "Full name", "Birthday"]).drop_duplicates("pid").dropna()
    E = {"V3 evaluation dataset": set(pd.read_csv(PROJ / "PL_EVALUATION_SAMPLE_V3/SCORING_KEYS_NO_NAMES.csv").pid),
         "first evaluation sample": set(pd.read_parquet(C.DATA / "SAMPLE.parquet").pid),
         "previous 96 reference players": set(pd.read_csv(PROJ / "PL_LLM_DEVELOPMENT_STEP/3.1/REFERENCE_KEY_completed.csv", encoding="utf-8-sig").pid),
         "earlier LLM development tests": set(pd.read_parquet(C.DATA / "DEV_SAMPLES.parquet").pid),
         "eight candidates proposed earlier today": set(pd.read_csv(PROJ / "LLM_PROMPT_REVISION/PRIVATE_RATING/ADDITIONS_KEY.csv").pid),
         "two IDs with the same name and birthday": set(ids[ids.duplicated(["Full name", "Birthday"], keep=False)].pid)}
    return E


def fits(d, cat, win):
    a, b = win[cat]
    k = d.performance.between(a, b)
    if cat == "strong":
        return k & (d.t_high >= .6) & (d.t_min >= 25) & (d.support >= 50)
    if cat == "weak":
        return k & (d.t_low >= .6) & (d.t_max <= 75) & (d.support <= 50)
    return k & (d.t_min >= 20) & (d.t_max <= 80) & d.support.between(35, 65)


def assign_categories():
    """Which role gets which category in each tier, as even as possible per role (deterministic search)."""
    plan = {}
    for g, tiers in ROLES.items():
        best = None
        for s in range(3000):
            rng = np.random.default_rng(s)
            p = [list(rng.permutation(CATS)) for _ in tiers]
            n = {}
            for rs, cs in zip(tiers, p):
                for r, c in zip(rs, cs):
                    n[r, c] = n.get((r, c), 0) + 1
            v = sum((n.get((r, c), 0) - sum(rs.count(r) for rs in tiers) / 3) ** 2 for r in sorted(set(sum(tiers, []))) for c in CATS)
            if best is None or v < best[0] - 1e-9:
                best = (v, p)
        for t, (rs, cs) in enumerate(zip(tiers, best[1]), 1):
            for r, c in zip(rs, cs):
                plan[g, t, c] = r
    return plan


def select(best_strong=False):
    d, E = pool(), exclusions()
    n_all = len(d)
    ok = d[(d["Minutes played"] >= MIN_MINUTES) & d.reliable & (d.role_share >= MIN_SHARE) & d.Age.between(16, 45)
           & ~d.pid.isin(set().union(*E.values()))].copy()
    ok["u"] = [h(f"{a}|{b}") for a, b in zip(ok.pid, ok.season)]
    plan, cells = assign_categories(), []
    for (g, t, c), r in plan.items():
        x = ok[(ok.role == r) & (ok.tier == t)]
        cells.append(dict(g=g, t=t, c=c, r=r, n=int(fits(x, c, WINDOW).sum()), x=x))
    used, comp, sea, per_tier, picks = set(), {}, {}, {}, []
    for z in sorted(cells, key=lambda z: (z["n"], z["g"], z["t"], z["c"])):
        for win, note in ((WINDOW, ""), (WIDER, "wider range")):
            x = z["x"][fits(z["x"], z["c"], win) & ~z["x"].pid.isin(used)]
            x = x[~x.competition.isin(per_tier.get((z["g"], z["t"]), set()))]
            if len(x):
                break
        assert len(x), (z["g"], z["t"], z["c"], z["r"])
        cost = x.competition.map(lambda k: comp.get(k, 0)) * 1.0 + x.season.map(lambda k: sea.get(k, 0)) * .15 + x.u
        i = cost.idxmin()
        a = x.loc[i]
        used.add(a.pid)
        comp[a.competition] = comp.get(a.competition, 0) + 1
        sea[a.season] = sea.get(a.season, 0) + 1
        per_tier.setdefault((z["g"], z["t"]), set()).add(a.competition)
        picks.append(dict(a.drop(["u"]), category=z["c"], candidates=z["n"], note=note))
    s = pd.DataFrame(picks)
    if best_strong:
        s = replace_strong(s, ok)
    return s, dict(regular_rows=n_all, eligible_rows=len(ok), eligible_players=int(ok.pid.nunique()), excluded={k: len(v) for k, v in E.items()}), E


def replace_strong(s, ok):
    """Second request of the researcher: every strong player becomes the best eligible performer of his cell (highest
    composite in the same role and tier). Average and weak players and the role plan stay the same."""
    keep = s[s.category != "strong"]
    used, new = set(keep.pid), []
    for z in s[s.category == "strong"].sort_values(["position_group", "tier"]).to_dict("records"):
        cell = keep[(keep.position_group == z["position_group"]) & (keep.tier == z["tier"])]
        x = ok[(ok.role == z["role"]) & (ok.tier == z["tier"]) & ~ok.pid.isin(used) & ~ok.competition.isin(set(cell.competition))]
        x = x[(x.t_min >= 25) & (x.support >= 50)].sort_values(["composite", "u"], ascending=[False, True])
        used.add(x.iloc[0].pid)
        new.append(dict(x.iloc[0].drop(["u"]), category="strong", candidates=len(x), note="best performer"))
    return pd.concat([keep, pd.DataFrame(new)], ignore_index=True)
