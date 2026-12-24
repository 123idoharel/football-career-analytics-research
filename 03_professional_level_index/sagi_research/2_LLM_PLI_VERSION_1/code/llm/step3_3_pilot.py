"""Step 3.3 — pilot (methodology §10.1, decision L14). 400 pilot observations, development partition.

Runs (one logged batch run, pli/llm_calls/pilot/):
  B   baseline, all 400, passes 1-2                     (checks 2, 3, 5, 7, 9)
  B   baseline, 60 stratified observations, passes 3-5  (check 4: 5 repeats)
  S   claude-sonnet-5-5 baseline on 300                  (check 6)
  R24 E1 with 24 references on 200, passes 1-2           (check 8)
  R8  E1 with 8 references on the same 200, passes 1-2   (check 8)
Outputs (PL_LLM_DEVELOPMENT_STEP/3.3/): PILOT_SCORES.csv, PILOT_CHECKS.csv, REASONING_REVIEW_SAMPLE.csv,
PLI_PILOT_REPORT.md.
"""
import json

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

import api
import prompts as P
from common import C, ROOT, md
from metrics import repeat_stats, icc21
from obs import load_obs, load_refs
from scoring import items, collect, wide

OUT = ROOT / "3.3"
SEED = C.SEED + 33


def strat(df, n, seed):
    """n observations stratified by position x tier band (round-robin over cells, seeded)."""
    rng = np.random.default_rng(seed)
    band = df.tier.map(lambda t: (t + 1) // 2)
    cells = [g.index.to_numpy()[rng.permutation(len(g))] for _, g in df.groupby([df.position_group, band])]
    picked, i = [], 0
    while len(picked) < n:
        for c in cells:
            if i < len(c) and len(picked) < n:
                picked.append(c[i])
        i += 1
    return df.loc[picked]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    dev = pd.read_parquet(C.DATA / "DEV_SAMPLES.parquet")
    d = load_obs(dev[dev.set == "pilot"])
    refs = load_refs()
    rep60 = strat(d, 60, SEED)
    s300 = strat(d, 300, SEED + 1)
    e200 = strat(d, 200, SEED + 2)
    it = []
    for rep in (1, 2):
        it += items(d, "baseline", "B", rep)
    for rep in (3, 4, 5):
        it += items(rep60, "baseline", "B", rep)
    it += items(s300, "baseline", "S", 1, model="claude-sonnet-5-5")
    for rep in (1, 2):
        it += items(e200, "E1", "Ra", rep, refs=refs, n_refs=24)
        it += items(e200, "E1", "Rb", rep, refs=refs, n_refs=8)
    # queue ordered by tag then position so each cacheable prefix is written once and read many times
    pos_of = dict(zip(d.apply(lambda r: f"{r.pid}_{int(r.season)}", axis=1), d.position_group))
    it.sort(key=lambda x: (x[0].split("-")[0], pos_of["-".join(x[0].split("-")[1:-1])]))
    print(f"pilot: {len(it)} requests")
    res = api.run_batch(f"pilot_{P.PROMPT_VERSION.split('-')[0]}", it)
    s = collect(res)
    s.to_csv(OUT / "PILOT_SCORES.csv", index=False, encoding="utf-8-sig")
    analyse(s, d)


def analyse(s, d):
    meta = d.assign(obs=d.pid + "_" + d.season.astype(int).astype(str))[["obs", "position_group", "tier"]]
    s = s.merge(meta, on="obs", how="left")
    chk = []
    b = s[s.tag == "B"]
    b1 = b[b.rep == 1]
    # 2 schema validity (first attempt)
    valid = s.schema_ok.mean()
    chk.append(("2 schema-valid JSON, first attempt", f"{valid:.1%} of {len(s)} calls "
                f"(refusals {int((s.stop_reason == 'refusal').sum())}, max_tokens {int((s.stop_reason == 'max_tokens').sum())})",
                ">= 95%", valid >= 0.95))
    # 3 scale use
    q = b1.score.quantile([.05, .25, .5, .75, .95])
    iqr = q[.75] - q[.25]
    chk.append(("3 scale use (baseline pass 1)", f"P5 {q[.05]:.0f}, P25 {q[.25]:.0f}, median {q[.5]:.0f}, P75 {q[.75]:.0f}, "
                f"P95 {q[.95]:.0f}; IQR {iqr:.0f}", "descriptive; IQR < 10 is a diagnostic trigger", iqr >= 10))
    # 4 repeatability
    W = wide(s, "B")
    W5 = W.dropna()
    r4 = repeat_stats(W5.to_numpy())
    chk.append(("4 repeatability (60 x 5)", f"MAD {r4['mad']:.2f}, mean pairwise Spearman {r4['mean_pairwise_spearman']:.3f}, "
                f"ICC {r4['icc21']:.3f}, share span > 10 pts {r4['share_span_gt10']:.0%}",
                "MAD <= 4.0 and Spearman >= 0.90", r4["mad"] <= 4.0 and r4["mean_pairwise_spearman"] >= 0.90))
    # 5 economic leakage
    leaks = int(s.econ_leak.sum())
    chk.append(("5 economic reasoning in output (keyword scan)", f"{leaks} of {len(s)}", "0 (plus manual review of 50)",
                leaks == 0))
    # 6 Haiku vs Sonnet
    hs = b1.set_index("obs").score.to_frame("haiku").join(s[s.tag == "S"].set_index("obs").score.rename("sonnet"),
                                                          how="inner").dropna()
    rho6 = spearmanr(hs.haiku, hs.sonnet).statistic
    chk.append(("6 Haiku 5.5 vs Sonnet 5.5 (300)", f"Spearman {rho6:.3f}; mean Haiku {hs.haiku.mean():.1f} vs Sonnet "
                f"{hs.sonnet.mean():.1f}; ICC {icc21(hs.to_numpy()):.3f}", "Spearman >= 0.90", rho6 >= 0.90))
    # 7 tokens and cost
    tok = s.groupby("tag")[["input_tokens", "cache_write", "cache_read", "output_tokens", "cost_usd"]].mean()
    chk.append(("7 tokens and cost", f"total ${s.cost_usd.sum():.3f} for {len(s)} calls; per Haiku baseline call "
                f"${tok.loc['B', 'cost_usd']:.5f}, output {tok.loc['B', 'output_tokens']:.0f} tokens", "measured", True))
    # 8 reference-block load
    r8 = {}
    for t in ("Ra", "Rb"):
        Wt = wide(s, t).dropna()
        r8[t] = dict(valid=s[s.tag == t].schema_ok.mean(), sd=s[(s.tag == t) & (s.rep == 1)].score.std(),
                     iqr=s[(s.tag == t) & (s.rep == 1)].score.quantile(.75) - s[(s.tag == t) & (s.rep == 1)].score.quantile(.25),
                     **repeat_stats(Wt.to_numpy()))
    worse = (r8["Ra"]["valid"] < r8["Rb"]["valid"] - 0.02 or r8["Ra"]["icc21"] < r8["Rb"]["icc21"] - 0.05
             or r8["Ra"]["iqr"] < 0.7 * r8["Rb"]["iqr"])
    chk.append(("8 reference block: 24 vs 8 profiles (200 x 2)",
                "; ".join(f"{'24' if t == 'Ra' else '8'} refs: valid {v['valid']:.1%}, SD {v['sd']:.1f}, IQR {v['iqr']:.0f}, "
                          f"2-pass ICC {v['icc21']:.3f}, MAD {v['mad']:.2f}" for t, v in r8.items()),
                "keep 24 unless measurably worse", not worse))
    # 9 two-pass averaging
    W2 = W[[1, 2]].dropna()
    icc9 = icc21(W2.to_numpy())
    chk.append(("9 two-pass ICC (400 baseline)", f"ICC(2,1) {icc9:.3f}; Spearman-Brown for 2 passes "
                f"{2 * icc9 / (1 + icc9):.3f}", ">= 0.95 -> single pass", icc9 >= 0.95))
    C9 = pd.DataFrame(chk, columns=["check", "result", "criterion", "pass"])
    C9.to_csv(OUT / "PILOT_CHECKS.csv", index=False, encoding="utf-8-sig")

    rv = b1.sample(50, random_state=SEED)[["obs", "position_group", "tier", "score", "confidence", "reasoning",
                                           "limiting_factor"]]
    rv.to_csv(OUT / "REASONING_REVIEW_SAMPLE.csv", index=False, encoding="utf-8-sig")

    by = b1.groupby("tier").score.describe()[["count", "mean", "25%", "50%", "75%"]].round(1)
    bypos = b1.groupby("position_group").score.describe()[["count", "mean", "25%", "50%", "75%"]].round(1)
    conf = b.groupby("obs").agg(sd=("score", "std"), conf=("confidence", "first")).dropna()
    rep = ["# PLI pilot report (step 3.3, §10.1)", "",
           "A preliminary quality and feasibility check — not a research result. 400 pilot observations from the "
           f"development partition; model `{P.MODEL}`, effort `{P.EFFORT}`, prompt `{P.PROMPT_VERSION}`; Message Batches API.",
           "", "## Checks", "", md(C9, index=False), "",
           "Checks 1 (task interpretation) and 5 (manual part) are the reviewer's reading of "
           "`REASONING_REVIEW_SAMPLE.csv` — see the section below once completed.", "",
           "## Baseline score by tier (pass 1)", "", md(by), "", "## By positional group", "", md(bypos), "",
           "## Confidence vs between-pass SD (baseline)", "",
           md(conf.groupby("conf").sd.agg(["count", "mean"]).round(2)), ""]
    (OUT / "PLI_PILOT_REPORT.md").write_text("\n".join(rep), encoding="utf-8")
    print("\n".join(rep[:12 + len(C9)]))


if __name__ == "__main__":
    main()
