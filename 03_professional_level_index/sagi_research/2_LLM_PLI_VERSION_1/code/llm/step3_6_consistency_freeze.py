"""Step 3.6 — consistency subset (§9.1a), recognition probe (§6.2), freeze and hash (§11.1 step 19, L16).

Outputs (PL_LLM_DEVELOPMENT_STEP/3.6/): CONSISTENCY_SCORES.csv, CONSISTENCY.csv, RECOGNITION.csv,
STEP_3_6_REPORT.md; then PL_LLM_DEVELOPMENT_STEP/PLI_LLM.parquet (+ pli/data copy) and LLM_FREEZE.json.
"""
import hashlib
import json
import unicodedata
from datetime import date

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

import api
import prompts as P
from common import C, ROOT, PLI, md
from metrics import repeat_stats, TIER_BAND
from obs import load_obs, load_refs
from scoring import items, probe_items, collect
from step3_3_pilot import strat

OUT = ROOT / "3.6"


def norm_tokens(s):
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower()
    return [t for t in "".join(ch if ch.isalpha() else " " for ch in s).split() if len(t) >= 3]


def name_match(guess, short, full):
    g = set(norm_tokens(guess))
    if not g:
        return False
    sur = norm_tokens(short)
    return bool(sur and sur[-1] in g) or len(g & set(norm_tokens(full))) >= 2


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    sel = json.loads((ROOT / "3.4" / "SELECTED.json").read_text())
    cfg, model = sel["final_configuration"], sel["model"]
    samp = pd.read_parquet(C.DATA / "SAMPLE.parquet")
    d = load_obs(samp)
    d["obs"] = d.pid + "_" + d.season.astype(int).astype(str)
    refs = load_refs()
    sub = strat(d, 250, C.SEED + 36)
    it = []
    for rep in range(1, 6):
        it += items(sub, cfg, "K", rep, refs=refs, model=model)
    it += probe_items(d, "Q")
    pos = dict(zip(d.obs, d.position_group))
    it.sort(key=lambda x: (x[0].split("-")[0], pos["-".join(x[0].split("-")[1:-1])]))
    print(f"consistency + probe: {len(it)} requests")
    res = api.run_batch("consistency_probe", it)
    s = collect(res)
    s.to_csv(OUT / "CONSISTENCY_SCORES.csv", index=False, encoding="utf-8-sig")

    # §9.1a consistency, overall and by position / tier band
    k = s[s.tag == "K"].merge(d[["obs", "position_group", "tier"]], on="obs")
    k["band"] = k.tier.map(TIER_BAND)
    rows = []
    for name, g in [("all", k)] + [(f"pos {p}", g) for p, g in k.groupby("position_group")] + \
                   [(f"tier {b}", g) for b, g in k.groupby("band")]:
        W = g.pivot_table(index="obs", columns="rep", values="score").dropna()
        if len(W) > 5:
            rows.append(dict(subset=name, **repeat_stats(W.to_numpy())))
    CS = pd.DataFrame(rows)
    sdc = k.groupby("obs").agg(sd=("score", "std"), conf=("confidence", lambda x: x.mode().iat[0]))
    conf_rho = spearmanr(sdc.conf.map({"low": 0, "medium": 1, "high": 2}), sdc.sd).statistic
    CS.to_csv(OUT / "CONSISTENCY.csv", index=False)

    # §6.2 recognition probe
    q = s[s.tag == "Q"].merge(d[["obs", "Player", "Full name", "position_group", "tier"]], on="obs")
    q["correct"] = [bool(b) and name_match(g, a, f) for b, g, a, f in
                    zip(q.believes_recognises, q.guessed_name, q.Player, q["Full name"])]
    q[["obs", "believes_recognises", "guessed_name", "certainty", "correct", "position_group", "tier"]].to_csv(
        OUT / "RECOGNITION.csv", index=False, encoding="utf-8-sig")

    # final index table
    ev = pd.read_csv(ROOT / "3.5" / "EVAL_SCORES.csv", encoding="utf-8-sig")
    W = ev.pivot_table(index="obs", columns="rep", values="score")
    W.columns = [f"score_pass{c}" for c in W.columns]
    first = ev[ev.rep == 1].set_index("obs")[["confidence", "reasoning", "limiting_factor"]]
    out = (samp.merge(d[["obs", "pid", "season"]], on=["pid", "season"], how="left")
           .set_index("obs").join(W).join(first)
           .join(q.set_index("obs")[["believes_recognises", "correct"]].rename(
               columns={"believes_recognises": "llm_believes_recognises", "correct": "llm_recognition_correct"})))
    out["score"] = out[[c for c in out.columns if c.startswith("score_pass")]].mean(axis=1)
    out["configuration"], out["model"], out["prompt_version"] = cfg, model, P.PROMPT_VERSION
    out = out.reset_index()

    # inflation check: score residual (vs position x tier mean) for correctly recognised vs others
    out["resid"] = out.score - out.groupby(["position_group", "tier"]).score.transform("mean")
    infl = out.groupby(out.llm_recognition_correct.fillna(False)).resid.agg(["count", "mean"]).round(2)
    out = out.drop(columns="resid")
    out.to_parquet(ROOT / "PLI_LLM.parquet", index=False)
    out.to_parquet(C.DATA / "PLI_LLM.parquet", index=False)

    code = sorted((PLI / "llm").glob("*.py"))
    h = hashlib.sha256()
    for p in code:
        h.update(p.name.encode()); h.update(p.read_bytes())
    files = {"REFERENCE_PROFILES.json": sha(C.DATA / "REFERENCE_PROFILES.json"),
             "3.4/SELECTED.json": sha(ROOT / "3.4" / "SELECTED.json"),
             "3.3/GATE.json": sha(ROOT / "3.3" / "GATE.json"),
             "PLI_LLM.parquet": sha(ROOT / "PLI_LLM.parquet")}
    freeze = dict(frozen_on=str(date.today()), configuration=cfg, model=model, prompt_version=P.PROMPT_VERSION,
                  effort=P.EFFORT, references="none: the selected configuration shows no reference profiles" if "E1" not in cfg else refs["standing"],
                  code_sha256=h.hexdigest(), code_files=[p.name for p in code], files=files)
    freeze["llm_sha256"] = hashlib.sha256((freeze["code_sha256"] + "".join(files.values())).encode()).hexdigest()
    (ROOT / "LLM_FREEZE.json").write_text(json.dumps(freeze, indent=1))

    rec_rate = q.believes_recognises.mean()
    rep = ["# Step 3.6 — consistency, recognition, freeze", "",
           f"Configuration **{cfg}**, model `{model}`. Frozen: `llm_sha256 {freeze['llm_sha256'][:16]}…`", "",
           "## §9.1a repeated assessment (250 evaluation observations × 5)", "", md(CS.round(3), index=False), "",
           f"- Spearman between self-reported confidence and between-repeat SD: {conf_rho:.3f} "
           "(negative = higher confidence goes with smaller spread)", "",
           "## §6.2 identity recognition (all evaluation observations, one probe each)", "",
           f"- model believes it recognises the player: {rec_rate:.1%} ({int(q.believes_recognises.sum())} of {len(q)})",
           f"- guess correct (surname match): {q.correct.mean():.2%} ({int(q.correct.sum())})",
           f"- by tier (believes / correct): " + "; ".join(
               f"T{t} {g.believes_recognises.mean():.0%}/{g.correct.mean():.1%}" for t, g in q.groupby("tier")), "",
           "Score residual vs the position × tier mean, by correct recognition (inflation check):", "", md(infl), "",
           "## Cost", "", f"- this step: ${s.cost_usd.sum():.2f}"]
    (OUT / "STEP_3_6_REPORT.md").write_text("\n".join(rep), encoding="utf-8")
    print("\n".join(rep))


if __name__ == "__main__":
    main()
