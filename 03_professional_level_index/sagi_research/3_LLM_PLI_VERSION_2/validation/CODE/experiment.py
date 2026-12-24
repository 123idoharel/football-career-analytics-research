"""Validation of the revised prompt and the full V3 run.

  python experiment.py prepare                    draw the validation players (no API)
  python experiment.py check                      build every request and test it (no API)
  python experiment.py run STAGE --approved       PAID. STAGE = pairs | compare | heldout | confirm:ARM | full:ARM
  python experiment.py analyse                    results and choice by the fixed rules (no API)
  python experiment.py confirm ARM | final ARM    confirmation result | averaged V3 scores (no API)

Arms: P0 = current frozen prompt; B = revised prompt without reference players; C = B + reference players (final configuration).
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "llm"), str(HERE.parent)]
import anchors                                              # noqa: E402
import prompt as N                                          # noqa: E402
import prompts as OLD                                       # noqa: E402
from common import C, load_population                       # noqa: E402
from reference import Reference, shown                      # noqa: E402
from roles import GROUP_ROLES, LOWER_BETTER, PRIORITY, ROLE_NAME, ROLE_OF, main_role   # noqa: E402

PROJ, OUT, ARMS = HERE.parents[1], HERE.parents[1] / "PL_LLM_VALIDATION_V3", ["P0", "B", "C"]
SEED, CAP = 20261224, {"validation": 15.0, "full": 45.0}
CHUNK, REPS = 2000, {"pairs": 1, "compare": 2, "heldout": 2, "confirm": 5, "full": 5}
ROLES = [r for rs in GROUP_ROLES.values() for r in rs]
KINDS = ["base", "better", "context", "tier", "minutes", "missing", "role"]


class World:
    """Everything needed to build requests; loaded once."""

    def __init__(self):
        self.p = load_population()
        self.p["season"] = self.p.season.astype(int)
        self.ref, self.refs = Reference(self.p), anchors.load(self.p)
        self.ix = self.p.drop_duplicates(["pid", "season"]).set_index(["pid", "season"], drop=False)
        self.fold = {}
        for g, x in self.refs.groupby("position_group"):
            for i, c in enumerate(x.sort_values(["tier", "score", "ref_code"]).ref_code):
                self.fold[c] = i % 4
        self.comp = self.p.groupby("tier").competition.agg(lambda s: sorted(set(s)))
        self.sys = {}

    def params(self, r, arm, exclude=()):
        if arm == "P0":
            return OLD.build_params(r, "baseline")
        key = (arm, r["position_group"], tuple(exclude))      # the system prompt is the same for the whole group
        if key not in self.sys:
            self.sys[key] = N.build_params(r, self.ref, self.refs if arm == "C" else None, exclude)
        return dict(self.sys[key], messages=[{"role": "user", "content": N.profile_text(r, self.ref)}])


def role(r):
    return main_role(r, r["position_group"])


def prim(w, r, k=None):
    """Mean percentile of the primary metrics of role k."""
    k = k or role(r)
    v = [w.ref.pct(r, m, None if k == "GK" else k) for m in PRIORITY[k][0]]
    v = [x for x in v if x is not None]
    return float(np.mean(v)) if v else np.nan


def forbidden_players():
    bad = set(pd.read_parquet(C.DATA / "DEV_SAMPLES.parquet").pid) | set(pd.read_csv(anchors.IDS, encoding="utf-8-sig").pid)
    for f in ("SCORING_KEYS_NO_NAMES", "BALLON_DOR_SAMPLE"):
        bad |= set(pd.read_csv(PROJ / f"PL_EVALUATION_SAMPLE_V3/{f}.csv", low_memory=False).pid.dropna())
    old = pd.read_csv(PROJ / "PL_LLM_DEVELOPMENT_STEP/3.1/REFERENCE_KEY_completed.csv", encoding="utf-8-sig")
    return bad | set(old.pid)


def prepare(w):
    OUT.mkdir(exist_ok=True)
    f = OUT / "VALIDATION_PLAYERS.csv"
    assert not f.exists(), "players are already drawn"
    d = w.p[(w.p.partition == "development") & (w.p["Minutes played"] >= 450) & ~w.p.pid.isin(forbidden_players())].copy()
    nx = w.p[w.p["Minutes played"] >= 450][["pid", "season", "tier"]].drop_duplicates(["pid", "season"])
    nx = nx.assign(season=nx.season - 1).rename(columns={"tier": "next_tier"})
    d = d.merge(nx, on=["pid", "season"], how="left")
    cols = [c for a in ("Primary position", "Secondary position", "Third position") for c in (a, f"{a}, %")]
    d["role"] = [main_role(dict(zip(cols, v)), g) for v, g in zip(d[cols].itertuples(index=False, name=None), d.position_group)]
    d["u"] = [int(hashlib.sha256(f"{SEED}|{a}|{b}".encode()).hexdigest()[:13], 16) for a, b in zip(d.pid, d.season)]
    d = d.sort_values("u").drop_duplicates("pid")           # one random season per player
    rows, used = [], set()
    for stage, n in (("pairs", 2), ("compare", 8), ("confirm", 8)):
        for k in ROLES:
            for t in range(1, 9):
                x = d[(d.role == k) & (d.tier == t) & ~d.pid.isin(used)]
                if stage == "pairs":
                    x = x[x["Minutes played"] >= 1350].head(60)
                    x = x[[35 <= prim(w, r) <= 65 for r in x.to_dict("records")]]
                else:
                    x = x[x.next_tier.notna()]
                x = x.head(n)
                assert len(x) == n, (stage, k, t, len(x))
                used |= set(x.pid)
                rows += [dict(stage=stage, pid=a, season=b, role=k, tier=t, position_group=g, next_tier=nt)
                         for a, b, g, nt in zip(x.pid, x.season, x.position_group, x.next_tier)]
    pd.DataFrame(rows).to_csv(f, index=False)
    print(pd.DataFrame(rows).groupby("stage").size().to_dict())


# ---- controlled copies ------------------------------------------------------------------------------------------------
def at(w, g, t, m, q, k):
    """Value at percentile q (high = good) of the role and tier reference."""
    s = w.ref.sample(g, t, m, None if k == "GK" else k)
    return np.nan if s is None else float(np.quantile(s[0], np.clip((100 - q if m in LOWER_BETTER else q) / 100, .01, .99)))


def variant(w, r, kind):
    """(changed copy, expected effect on the score: +1, -1 or 0 = should barely move)."""
    r, g, k, t = dict(r), r["position_group"], role(r), int(r["tier"])
    ref, rk = w.ref, None if g == "GK" else k
    ctx = [m for m in shown(g) if m not in PRIORITY[k][0] + PRIORITY[k][1]]
    if kind == "base":
        return r, 0
    if kind == "better" or (kind == "role" and g == "GK"):   # goalkeepers have one role: a weaker copy instead
        s = 1 if kind == "better" else -1
        for m in PRIORITY[k][0]:
            q = ref.pct(r, m, rk)
            if q is not None:
                r[m] = at(w, g, t, m, np.clip(q + 35 * s, 3, 97), k)
        return r, s
    if kind == "context":
        for m in ctx:
            q = ref.pct(r, m, rk)
            if q is not None:
                r[m] = at(w, g, t, m, 100 - q, k)
        return r, 0
    if kind == "tier":
        n = t - 2 if t >= 3 else t + 2
        q = {m: ref.pct(r, m, rk) for m in shown(g)}
        for m, v in q.items():
            if v is not None:
                r[m] = at(w, g, n, m, v, k)
        names = w.comp[n]
        r["tier"], r["competition"] = n, names[int(r["season"]) % len(names)]
        return r, 1 if n < t else -1
    if kind == "minutes":
        r["Minutes played"], r["Matches played"] = round(r["Minutes played"] * .35), max(1, round(r["Matches played"] * .35))
        return r, 0
    if kind == "missing":
        for m in [m for m in shown(g) if m not in PRIORITY[k][0]][::3]:
            r[m] = np.nan
        return r, 0
    best = max((x for x in GROUP_ROLES[g] if x != k), key=lambda x: abs(prim(w, r, x) - prim(w, r, k)))
    diff = prim(w, r, best) - prim(w, r, k)
    r["Primary position"] = next(c for c, x in ROLE_OF.items() if x == best)
    r["Primary position, %"], r["Secondary position"], r["Third position"] = 95, None, None
    r["Secondary position, %"], r["Third position, %"] = np.nan, np.nan
    return r, 0 if abs(diff) < 10 else int(np.sign(diff))


def items(w, stage, arm=None):
    """[(custom_id, params, info)] in an order that keeps equal system prompts together."""
    L = []
    if stage == "heldout":
        for r in w.refs.to_dict("records"):
            hide = [c for c, f in w.fold.items() if f == w.fold[r["ref_code"]]]
            L += [(f"heldout-{a}-{r['ref_code']}-{i}", w.params(r, a, hide if a == "C" else ()), dict(arm=a, group=r["position_group"], fold=w.fold[r["ref_code"]], pid=r["pid"], season=int(r["season"]), kind=r["ref_code"], rep=i))
                  for a in ARMS for i in range(REPS[stage])]
    elif stage == "full":
        k = pd.read_csv(PROJ / "PL_EVALUATION_SAMPLE_V3/SCORING_KEYS_NO_NAMES.csv")
        for a, b in zip(k.pid, k.season.astype(int)):
            r = w.ix.loc[(a, b)].to_dict()
            q = w.params(r, arm)
            L += [(f"full-{arm}-{a}-{b}-{i}", q, dict(arm=arm, group=r["position_group"], fold=0, pid=a, season=int(b), kind="base", rep=i)) for i in range(REPS[stage])]
    else:
        v = pd.read_csv(OUT / "VALIDATION_PLAYERS.csv")
        for a, b in zip(v.pid[v.stage == stage], v.season[v.stage == stage]):
            r = w.ix.loc[(a, int(b))].to_dict()
            for x in (["P0", arm] if stage == "confirm" else ARMS):
                for kind in (KINDS if stage == "pairs" else ["base"]):
                    q = w.params(variant(w, r, kind)[0] if kind != "base" else r, x)
                    L += [(f"{stage}-{x}-{a}-{b}-{kind}-{i}", q, dict(arm=x, group=r["position_group"], fold=0, pid=a, season=int(b), kind=kind, rep=i)) for i in range(REPS[stage])]
    return sorted(L, key=lambda z: (z[2]["arm"], z[2]["group"], z[2]["fold"]))


def check(w, only=None):
    ids = pd.read_parquet(C.DATA / "POPULATION.parquet", columns=["pid", "season", "Player", "Full name", "club_top", "competition"])
    ids["season"] = ids.season.astype(int)
    who = ids.drop_duplicates(["pid", "season"]).set_index(["pid", "season"]).to_dict("index")
    tot = 0
    for stage in ([only] if only else ["pairs", "compare", "heldout", "confirm", "full"]):
        L = items(w, stage, "C")
        assert len({x[0] for x in L}) == len(L) and all(re.fullmatch(r"[A-Za-z0-9_-]{1,64}", x[0]) for x in L)
        seen = set()
        for cid, q, z in L:
            assert q["model"] == "claude-haiku-5-5" and q["output_config"]["effort"] == "medium"
            if id(q) in seen:
                continue
            seen.add(id(q))
            OLD.gate(q, who[z["pid"], z["season"]])
        if stage == "heldout":                             # a hidden player's own line must not be in his prompt
            for r in w.refs.to_dict("records"):
                line = [x for x in anchors.text(r["position_group"], w.refs[w.refs.ref_code == r["ref_code"]], w.ref)][0].split("** ")[-1]
                for cid, q, _ in L:
                    if cid.startswith(f"heldout-C-{r['ref_code']}-"):
                        assert line.split(". ", 1)[1] not in q["system"][0]["text"], r["ref_code"]
        big = CHUNK * max(len(json.dumps(x[1])) for x in L[::97]) / 1e6
        nsys = len({x[1]["system"][0]["text"] for x in L})
        print(f"{stage:8} {len(L):6,} requests, {nsys} system prompts, largest batch {big:.0f} MB: OK", flush=True)
        tot += len(L) if stage != "full" else 0
    print("validation total", tot)


# ---- paid run ---------------------------------------------------------------------------------------------------------
def usd(u):
    w1 = u.get("cache_creation_input_tokens", 0) or 0
    return (u.get("input_tokens", 0) * .10 + w1 * .20 + (u.get("cache_read_input_tokens", 0) or 0) * .01 + u.get("output_tokens", 0) * .50) / 2e6


def run(w, stage, arm, api=None):
    """Batches of 2,000. Before each one: money spent + twice the usual price of a batch must stay below the limit."""
    if api is None:
        import api
    kind = "full" if stage == "full" else "validation"
    log = OUT / f"SPEND_{kind}.json"
    spend = json.loads(log.read_text()) if log.exists() else {}
    L, res = items(w, stage, arm), {}
    for n, i in enumerate(range(0, len(L), CHUNK)):
        part = [(c, q) for c, q, _ in L[i:i + CHUNK]]
        name = f"v3_{stage}{'_' + arm if arm else ''}_{n:02d}"
        per = max([v["usd"] / v["calls"] for v in spend.values()] or [.0004])
        if name not in spend and sum(v["usd"] for v in spend.values()) + 2 * per * len(part) > CAP[kind]:
            raise SystemExit("spending limit reached: stopped before sending")
        got = api.run_batch(name, part)
        retry = [(c, q) for c, q in part if not valid(got.get(c, {}))]
        again = api.run_batch(name + "_retry", retry) if retry else {}
        spend[name] = dict(calls=len(part) + len(retry), usd=sum(usd(x.get("usage") or {}) for x in [*got.values(), *again.values()]))
        log.write_text(json.dumps(spend, indent=1))
        for c, _ in part:
            res[c] = dict(got.get(c, {}), first_valid=valid(got.get(c, {}))) if valid(got.get(c, {})) else dict(again.get(c, {}), first_valid=False)
        print(name, "spent so far $%.2f" % sum(v["usd"] for v in spend.values()), flush=True)
    with (OUT / f"RESULTS_{stage}{'_' + arm if arm else ''}.jsonl").open("w", encoding="utf-8") as f:
        for c, q, info in L:
            o = res[c].get("output") if valid(res[c]) else None
            bad = [] if o is None or info["arm"] == "P0" else N.check_answer(o, q["messages"][0]["content"])
            f.write(json.dumps(dict(id=c, **info, valid=o is not None, first_valid=res[c]["first_valid"], score=o and o["overall_score"], confidence=o and o.get("confidence"),
                                    wrong_metrics=sum(b != "score outside range" for b in bad), metrics=len(o.get("key_indicators", [])) if o else 0), ensure_ascii=False) + "\n")


def valid(x):
    o = x.get("output")
    if not x.get("schema_ok") or not isinstance(o, dict) or not isinstance(o.get("overall_score"), (int, float)) or not 0 <= o["overall_score"] <= 100:
        return False
    if "level_range" in o:
        lo, hi = map(int, o["level_range"].split("-"))
        return lo <= o["overall_score"] <= hi
    return True


# ---- analysis ---------------------------------------------------------------------------------------------------------
def centred(x, v, by):
    return x[v] - x.groupby(by)[v].transform("mean")


def rho(a, b):
    k = a.notna() & b.notna()
    return float(a[k].rank().corr(b[k].rank())) if k.sum() > 2 else np.nan


def analyse(w):
    rd = lambda s: pd.DataFrame(map(json.loads, (OUT / f"RESULTS_{s}.jsonl").open(encoding="utf-8")))
    A, B, H, T = rd("pairs"), rd("compare"), rd("heldout"), {a: {} for a in ARMS}
    v = pd.read_csv(OUT / "VALIDATION_PLAYERS.csv")
    piv = A.pivot_table(index=["arm", "pid", "season"], columns="kind", values="score")
    exp = {(a, int(b), k): variant(w, w.ix.loc[(a, int(b))].to_dict(), k)[1] for a, b in v[v.stage == "pairs"][["pid", "season"]].itertuples(index=False) for k in KINDS[1:]}
    conf = A.assign(c=A.confidence.map({"low": 0, "medium": 1, "high": 2})).pivot_table(index=["arm", "pid", "season"], columns="kind", values="c").reindex(piv.index)
    for (a, pid, se), x in piv.iterrows():
        for k in KINDS[1:]:
            e, dlt = exp[pid, se, k], x.get(k, np.nan) - x.get("base", np.nan)
            if dlt == dlt and not (k == "role" and e == 0):
                ok = abs(dlt) <= 3 if e == 0 else dlt * e > 0
                if k == "minutes":
                    cf = conf.loc[(a, pid, se)]
                    ok = ok and not cf.get("minutes", 0) > cf.get("base", 0)
                T[a].setdefault(k, []).append(ok)
    s = B.groupby(["arm", "pid", "season"]).score.agg(["mean", "first", "last"]).reset_index().merge(v[v.stage == "compare"], on=["pid", "season"])
    s["pm"] = [prim(w, w.ix.loc[(a, int(b))].to_dict()) for a, b in zip(s.pid, s.season)]
    s["move"] = s.tier - s.next_tier
    H["ref_code"] = H.kind
    h = H.groupby(["arm", "ref_code"]).score.mean().reset_index().merge(w.refs[["ref_code", "score", "tier", "position_group"]].rename(columns={"score": "human"}), on="ref_code")
    R = {}
    for a in ARMS:
        x, y, q = s[s.arm == a].copy(), h[h.arm == a].copy(), pd.concat([z[z.arm == a] for z in (A, B, H)])
        mid = x[x.pm.between(40, 60)].assign(c=lambda z: centred(z, "mean", "tier")).groupby("position_group").c.mean()
        R[a] = dict(directions=float(np.mean(sum(T[a].values(), []))), **{f"pairs_{k}": float(np.mean(z)) for k, z in T[a].items()},
                    repeat=rho(x["first"], x["last"]), valid=float(q.first_valid.mean()), correct_percentiles=1 - q.wrong_metrics.sum() / max(1, q.metrics.sum()),
                    middle_gap=float(mid.max() - mid.min()), next_move=rho(centred(x, "mean", ["role", "tier"]), centred(x, "move", ["role", "tier"])),
                    human=rho(centred(y, "score", ["position_group", "tier"]), centred(y, "human", ["position_group", "tier"])),
                    tier_share=rho(x["mean"], x.tier) ** 2, performance_link=rho(centred(x, "mean", ["role", "tier"]), centred(x, "pm", ["role", "tier"])),
                    mean=x["mean"].mean(), sd=x["mean"].std())
    R = pd.DataFrame(R).T
    R["passes"] = (R.directions >= .90) & (R.repeat >= R.repeat["P0"] - .02) & (R.valid >= .98) & (R.correct_percentiles >= .98) & (R.middle_gap <= 3)
    ok = [a for a in ARMS if a != "P0" and R.passes[a]]
    rank = R.loc[["P0", *ok], ["next_move", "human", "directions"]].rank(ascending=False).mean(axis=1)
    best = min(rank.index, key=lambda a: (round(rank[a], 6), ARMS.index(a)))      # ties go to the simpler version
    R.to_csv(OUT / "RESULTS_TABLE.csv")
    print(R.round(3).T.to_string(), "\nchosen by the fixed rules:", best)
    if best == "C" and R.tier_share["C"] > R.tier_share["B"] and R.performance_link["C"] < R.performance_link["B"]:
        print("ATTENTION: C follows tier more and performance less than B; ask the researchers before freezing")
    return R, best


def confirm(w, arm):
    """Confirmation on new players. The chosen version stays only if it is valid, repeatable and not worse than P0 at
    predicting next-season tier moves; otherwise P0 stays. Interval: 95%, resampling players."""
    x = pd.DataFrame(map(json.loads, (OUT / f"RESULTS_confirm_{arm}.jsonl").open(encoding="utf-8")))
    v = pd.read_csv(OUT / "VALIDATION_PLAYERS.csv")
    s = x.pivot_table(index=["pid", "season"], columns=["arm", "rep"], values="score")
    rep = {a: float(s[a].rank().corr().values[np.triu_indices(5, 1)].mean()) for a in ("P0", arm)}
    y = v[v.stage == "confirm"].set_index(["pid", "season"]).join(pd.DataFrame({a: s[a].mean(axis=1) for a in ("P0", arm)})).reset_index()
    c = pd.DataFrame({a: centred(y, a, ["role", "tier"]) for a in ("P0", arm)}).assign(move=centred(y.assign(m=y.tier - y.next_tier), "m", ["role", "tier"]))
    d = lambda z: rho(z[arm], z.move) - rho(z.P0, z.move)
    b = [d(c.sample(len(c), replace=True, random_state=i)) for i in range(1000)]
    ok = x[x.arm == arm].first_valid.mean() >= .98 and rep[arm] >= rep["P0"] - .02 and d(c) >= 0
    print(f"next-season moves: P0 {rho(c.P0, c.move):.3f}, {arm} {rho(c[arm], c.move):.3f}, difference {d(c):.3f} [{np.quantile(b, .025):.3f}, {np.quantile(b, .975):.3f}]; "
          f"repeat P0 {rep['P0']:.3f}, {arm} {rep[arm]:.3f}\nfinal version by the fixed rules:", arm if ok else "P0")
    return arm if ok else "P0"


def final(w, arm):
    """PLI per player-season: mean of the valid calls, not rounded; at least four of five are needed."""
    x = pd.DataFrame(map(json.loads, (OUT / f"RESULTS_full_{arm}.jsonl").open(encoding="utf-8")))
    s = x.assign(score=x.score.astype(float)).groupby(["pid", "season"]).score.agg(PLI_LLM="mean", spread="std", n_valid="count").reset_index()
    s.loc[s.n_valid < 4, "PLI_LLM"] = np.nan
    s.to_csv(OUT / f"PLI_LLM_V3_{arm}.csv", index=False)
    print(len(s), "player-seasons;", int(s.PLI_LLM.isna().sum()), "without a score")
    return s


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["prepare", "check", "run", "analyse", "confirm", "final"])
    ap.add_argument("stage", nargs="?")
    ap.add_argument("--approved", action="store_true")
    a = ap.parse_args()
    if a.cmd == "run":
        if not a.approved:
            raise SystemExit("paid run: needs the researchers' approval (--approved)")
        st, _, ar = a.stage.partition(":")
        assert st in REPS and (st in ("confirm", "full")) == bool(ar) and ar in ("", "P0", "B", "C")
        run(World(), st, ar or None)
    elif a.cmd in ("confirm", "final"):
        {"confirm": confirm, "final": final}[a.cmd](World(), a.stage)
    else:
        check(World(), a.stage) if a.cmd == "check" else {"prepare": prepare, "analyse": analyse}[a.cmd](World())
