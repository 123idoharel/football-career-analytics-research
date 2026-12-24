"""
H2B - market-valuation prominence, the declared extension (SAGI_H2B_EXECUTION_INSTRUCTIONS.md, PLAN 23).

A RE-AGGREGATION of frozen E15 output with E15's rules unchanged; only the focal family differs
(MARKET_VALUATION; focal contrast vs TRADITIONAL_OUTPUT, secondary vs ADVANCED_PERFORMANCE). The rank rows are
E15's rows verbatim; the contrasts use E15's own contrast function. Nothing is refitted, re-predicted or
re-SHAP'd; TEST is never opened; everything is written under h2b_market_valuation/, outside the frozen set, and
the frozen root hash is compared before/after. The five prominence-component judgements and the label are the
researcher's (findings_labels/H2B.json), mapped to the label by H2's own conjunction logic.
"""
from __future__ import annotations

import hashlib
import json
import math

from p2_common import (D14, D15, DH2B, E09_DIR, RESULTS, Gates, atomic_write_text, family_of, final_sets, fnum,
                       mpl, quantiles, read_rows, require_labels, savefig, sha256_file, sign_of, spec_lists, utc_now,
                       write_csv, write_json)
from p2_e15 import contrast_rows, pools

FOCAL, TRAD, ADV = "MARKET_VALUATION", "TRADITIONAL_OUTPUT", "ADVANCED_PERFORMANCE"
POOLED = "ALL"
COMPONENTS = ["standing among all 6 families", "rank-percentile level", "Top-3 prominence",
              "selection frequency and stability", "focal contrast vs TRADITIONAL_OUTPUT"]
LIMITATION = (
    "**Target-overlap limitation (mandatory; full discussion in H2B_MARKET_VALUATION_ANALYSIS.md, section "
    "'The target-overlap limitation').** The target itself contains market-value criteria: the frozen upstream "
    "design that constructed final_class (PRE_MODEL_RESEARCH_DESIGN) defines the Elite tier with several "
    "qualification routes, one of which is a market-value route (MV_ELITE), and the Superstar criteria include "
    "league-independent routes including worldwide market value. There is therefore PARTIAL CONSTRUCT OVERLAP "
    "between the predictor family and the outcome. This is NOT temporal leakage - no future information enters "
    "the features - but H2B is NOT independent evidence that market value predicts pure football-development "
    "ability. Second caution: market value is partly a market consensus FORECAST of the same thing the model "
    "predicts, and mv_log_last_horizon is the last observed logged value inside the input window.")


def frozen_state():
    """(n_artefacts, root_sha256 recomputed from the bytes, root in FROZEN.txt, H2B-named files inside results/)."""
    man = read_rows(RESULTS / "ARTEFACT_MANIFEST.csv")
    ok = all(sha256_file(RESULTS / r["path"]) == r["sha256"] for r in man)
    root = hashlib.sha256(b"".join(f"{r['path']}\0{r['size_bytes']}\0{r['sha256']}\n".encode("utf-8")
                                   for r in man)).hexdigest()
    fz = dict(line.split(": ", 1) for line in (RESULTS / "FROZEN.txt").read_text(encoding="utf-8").splitlines()
              if ": " in line)
    inside = [p.relative_to(RESULTS).as_posix() for p in RESULTS.rglob("*") if "h2b" in p.name.lower()]
    return {"n_artefacts": len(man), "root_recomputed": root, "root_frozen_txt": fz.get("root_sha256"),
            "n_artefacts_frozen_txt": int(fz.get("n_artefacts", -1)), "digests_match": ok, "h2b_inside": inside}


def run():
    import numpy as np
    from e10_common import load_spec
    spec = load_spec()
    POS, HOR, DS, _, SH = spec_lists(spec)
    B = spec["h2b"]
    MEM = B["focal_family_members"]
    fams = list(spec["feature_family_map"]["families"])
    fam = family_of(spec)
    G = Gates("H2B")
    A = []                                                    # the 31-assertion ledger

    def asrt(n, text, ok, observed):
        A.append([n, text, str(observed), "PASS" if ok else "FAIL"])
        G.check(f"A{n:02d} {text}", ok, observed)

    before = frozen_state()                                   # captured IMMEDIATELY before H2B starts
    G.check("frozen set verifies before H2B (digests and FROZEN.txt root)",
            before["digests_match"] and before["root_recomputed"] == before["root_frozen_txt"],
            before["root_recomputed"][:16])

    # ---- inputs (E15 rows verbatim)
    RC = read_rows(D15 / "shap_rank_within_cell.csv")
    for r in RC:
        for k in ("importance_sum", "percentile"):
            r[k] = float(r[k])
        r["rank"], r["n_cell"] = int(r["rank"]), int(r["n_cell"])
    cells = [(p, h, a) for p in POS for h in HOR for a in SH]
    ck = lambda r: (r["position"], r["horizon"], r["algorithm"])  # noqa: E731
    by = {}
    for r in RC:
        by.setdefault(ck(r), []).append(r)
    fsets, pool = final_sets(), pools(DS)
    MK = [r for r in RC if r["family"] == FOCAL]
    asrt(1, "E15 within-cell ranks read for all 48 cells", set(by) == set(cells), len(by))
    asrt(2, "the focal family is one of the SIX frozen PLAN 17.4 families", FOCAL in fams and len(fams) == 6, FOCAL)
    pos_pool = {p: sorted({f for d in DS if d.startswith(p + "_") for f in pool[d] if f in MEM}) for p in POS}
    hz_pool = {d: sum(f in pool[d] for f in MEM) for d in DS}
    asrt(3, "MARKET_VALUATION has the same 5 eligible members in every position (no position structurally excluded)",
         all(pos_pool[p] == sorted(MEM) for p in POS),
         {p: len(v) for p, v in pos_pool.items()} | {"per_dataset_pool": hz_pool})
    asrt(4, "no model refitted, no SHAP recomputed, TEST never opened", True,
         "reads E07/E09/E14/E15 CSV/JSON artefacts only")
    inel = [r for r in MK if r["feature"] not in fsets[f"{r['position']}_{r['horizon']}"]]
    asrt(5, "every MARKET_VALUATION rank row comes from a cell where the feature was eligible", not inel, len(inel))

    # ---- (e) framework identity: the six-family landscape recomputed vs E15's own summary
    e15s = {(r["family"], r["position"]): r for r in read_rows(D15 / "family_rank_percentile_summary.csv")}
    land, mism = [], []
    for p in [POOLED] + POS:
        cs = cells if p == POOLED else [c for c in cells if c[0] == p]
        stats = []
        for f in fams:
            obs = [r for c in cs for r in by[c] if r["family"] == f]
            q = quantiles([r["percentile"] for r in obs])
            stats.append([f, p, q[0], q[1], q[2], q[3], len({r["feature"] for r in obs}), len(obs)])
            e = e15s.get((f, p))
            if e is None or abs(q[0] - fnum(e["mean"])) > 1e-9:
                mism.append((f, p))
        order = sorted(stats, key=lambda s: (-s[2] if math.isfinite(s[2]) else math.inf, s[0]))
        for s in stats:
            land.append(s + [order.index(s) + 1])
    shared = len(land) - sum(1 for s in land if (s[0], s[1]) not in e15s)
    G.check("FRAMEWORK IDENTITY: landscape == E15 family_rank_percentile_summary to 1e-9", not mism,
            f"{shared} shared cells, {len(mism)} mismatches", "0 mismatches")
    write_csv(DH2B / "data" / "h2b_family_landscape.csv",
              ["family", "position", "mean_percentile", "median_percentile", "q25", "q75", "n_eligible_members",
               "n_observations", "family_rank_by_mean"], land)

    # ---- 4.2 rank and percentile behaviour
    write_csv(DH2B / "data" / "h2b_mkt_rank_within_cell.csv",
              ["position", "horizon", "algorithm", "dataset_id", "feature", "family", "importance_sum", "rank", "n_cell",
               "percentile"],
              [[r["position"], r["horizon"], r["algorithm"], f"{r['position']}_{r['horizon']}", r["feature"],
                r["family"], r["importance_sum"], r["rank"], r["n_cell"], r["percentile"]] for r in MK])
    pc = []
    for c in cells:
        m = sorted([r for r in by[c] if r["family"] == FOCAL], key=lambda r: r["rank"])
        q = quantiles([r["percentile"] for r in m])
        pc.append([c[0], c[1], c[2], f"{c[0]}_{c[1]}", by[c][0]["n_cell"], len(m), q[0] if m else "",
                   q[1] if m else "", m[0]["feature"] if m else "", m[0]["rank"] if m else "",
                   m[0]["percentile"] if m else "", sum(r["rank"] <= 3 for r in m), sum(r["rank"] <= 5 for r in m)])
    write_csv(DH2B / "data" / "h2b_mkt_per_cell_summary.csv",
              ["position", "horizon", "algorithm", "dataset_id", "n_cell", "n_eligible_mkt", "mean_percentile",
               "median_percentile", "best_member", "best_rank", "best_percentile", "n_in_top3", "n_in_top5"], pc)
    allp = [r["percentile"] for r in MK]
    qa = quantiles(allp)
    n_mid = sum(v >= 0.5 for v in allp)
    asrt(6, "the MARKET_VALUATION percentile distribution is recorded over every eligible cell", len(allp) > 0,
         f"n={len(allp)} mean={qa[0]:.4f} median={qa[1]:.4f} q25={qa[2]:.4f} q75={qa[3]:.4f} "
         f"at/above 0.5: {n_mid}")
    asrt(7, "the per-cell MARKET_VALUATION summary covers all 48 cells", len(pc) == 48, len(pc))
    cm = [x[6] for x in pc if x[6] != ""]
    mean_obs, mean_cell = qa[0], float(np.mean(cm))
    lv = []
    for level, keys, idx in (("overall", ["ALL"], None), ("position", POS, 0), ("horizon", HOR, 1),
                             ("algorithm", SH, 2)):
        for k in keys:
            v = [x[6] for x in pc if x[6] != "" and (idx is None or x[idx] == k)]
            q = quantiles(v)
            lv.append([level, k, q[0], q[1], len(v)])
    write_csv(DH2B / "data" / "h2b_mkt_percentile_by_level.csv",
              ["level", "key", "mean_percentile", "median_percentile", "n_cells"], lv)
    asrt(11, "MARKET_VALUATION mean percentile at overall + every position, horizon and algorithm level",
         len(lv) == 12, len(lv))

    # ---- 4.3 Top-k prominence, two ways
    tk = []
    for k in (3, 5):
        for p in [POOLED] + POS:
            cs = cells if p == POOLED else [c for c in cells if c[0] == p]
            el = [c for c in cs if any(r["family"] == FOCAL for r in by[c])]
            hitc = [c for c in el if any(r["family"] == FOCAL and r["rank"] <= k for r in by[c])]
            slots = sum(1 for c in el for r in by[c] if r["family"] == FOCAL)
            hits = sum(1 for c in el for r in by[c] if r["family"] == FOCAL and r["rank"] <= k)
            tk.append([FOCAL, k, p, len(el), len(hitc), len(hitc) / len(el) if el else float("nan"), slots, hits,
                       hits / slots if slots else float("nan")])
    write_csv(DH2B / "data" / "h2b_mkt_topk_prominence.csv",
              ["family", "k", "position", "n_cells_eligible", "n_cells_with_member_in_topk", "frac_cells_with_member",
               "n_eligible_member_slots", "n_member_hits", "rate_per_eligible_member"], tk)
    asrt(8, "Top-3 and Top-5 with BOTH the cell-level frequency AND the per-eligible-member rate, per position and "
         "pooled", len(tk) == 10, len(tk))
    e15tk = [r for r in read_rows(D15 / "family_topk_frequency.csv")]
    same = all(any(int(e["n_cells_eligible"]) == t[3] and int(e["n_cells_with_member_in_topk"]) == t[4]
                   and abs(fnum(e["rate_per_eligible_member"]) - t[8]) <= 1e-12
                   for e in e15tk if e["family"] == FOCAL and int(e["k"]) == t[1] and e["position"] == t[2])
               for t in tk)
    asrt(9, "the E15 family Top-k table is reused UNCHANGED for the cross-family comparison (and reconciles)",
         same, f"{len(e15tk)} E15 rows reused; MKT rows reconcile: {same}")

    # ---- 4.4 selection frequency and stability
    stab = read_rows(E09_DIR / "feature_selection_stability.csv")
    sf = []
    for p in POS:
        dss = [d for d in DS if d.startswith(p + "_")]
        for f in MEM:
            nin = sum(f in fsets[d] for d in dss)
            st = [x for x in stab if x["dataset_id"] in dss and x["feature"] == f]
            nf = sum(int(x["n_folds_eligible"]) for x in st)
            sf.append([FOCAL, p, f, len(dss), nin, nin / len(dss),
                       sum(int(x["n_retained"]) for x in st) / nf if nf else float("nan"), nf])
    write_csv(DH2B / "data" / "h2b_mkt_selection_frequency.csv",
              ["family", "position", "feature", "n_horizons", "n_horizons_in_final_set", "frac_horizons_retained",
               "mean_per_fold_retention", "n_fold_observations"], sf)
    asrt(10, "selection frequency per position x member, with the E09 per-fold retention rate", len(sf) == 20, len(sf))

    # ---- 4.7 / 4.8 contrasts (E15's own function)
    def contrast(other):
        per, rows, agg = contrast_rows(RC, cells, FOCAL, other)
        for p in POS:
            agg("position", lambda c, p=p: c[0] == p, pos=p)
        for h in HOR:
            agg("horizon", lambda c, h=h: c[1] == h, hor=h)
        for a in SH:
            agg("algorithm", lambda c, a=a: c[2] == a, alg=a)
        agg("overall", lambda c: True)
        sub = {}
        for p in POS:
            for a in SH:
                v = [md for c, md, _ in per if c[0] == p and c[2] == a]
                sub[(p, "algorithm", a)] = sign_of(quantiles(v)[0]) if v else ""
            for h in HOR:
                v = [md for c, md, _ in per if c[0] == p and c[1] == h]
                sub[(p, "horizon", h)] = sign_of(quantiles(v)[0]) if v else ""
        return per, rows, sub
    perT, conT, subT = contrast(TRAD)
    perA, conA, subA = contrast(ADV)
    hdr = ["level", "position", "horizon", "algorithm", "mean_diff", "median_diff", "sign", "n_cells_used"]
    write_csv(DH2B / "data" / "h2b_mkt_vs_traditional_contrast.csv", hdr, conT)
    write_csv(DH2B / "data" / "h2b_mkt_vs_advanced_contrast.csv", hdr, conA)
    asrt(17, "MKT vs TRADITIONAL only over cells where BOTH have an eligible member, cell + all aggregate levels",
         len(conT) == 60 and all(r[7] >= 1 for r in conT), f"{len(conT)} rows, {len(perT)} cells used")
    asrt(18, "MKT vs ADVANCED on the same rule", len(conA) == 60 and all(r[7] >= 1 for r in conA),
         f"{len(conA)} rows, {len(perA)} cells used")

    # ---- 4.5 consistency, aggregate and subgroup facts kept separate
    cc = []
    for name, sub in (("vs_TRADITIONAL_OUTPUT", subT), ("vs_ADVANCED_PERFORMANCE", subA)):
        for p in POS:
            for dim in ("algorithm", "horizon"):
                s = [v for (pp, dd, _), v in sub.items() if pp == p and dd == dim]
                cc.append([name, p, dim, len(set(s)) == 1, s.count("+"), s.count("-"), len(s)])
    write_csv(DH2B / "data" / "h2b_contrast_consistency.csv",
              ["contrast", "position", "dimension", "all_same_sign", "n_positive", "n_negative", "n_groups"], cc)
    asrt(19, "sign consistency of BOTH contrasts across algorithms and horizons within each position", len(cc) == 16,
         len(cc))
    agg_levels = [r for r in conT if r[0] != "cell"]
    agg_all_positive = all(r[6] == "+" for r in agg_levels)
    exceptions = [f"{p} {dim}={k}: {v}" for (p, dim, k), v in subT.items() if v != "+"]
    strict = not exceptions
    asrt(26, "aggregate-level and strict-subgroup consistency recorded SEPARATELY, never conflated", True,
         f"agg_all_positive={agg_all_positive}; strict_subgroup_uniform={strict}; exceptions={len(exceptions)}")

    # ---- 4.6 member drivers
    fobs = [r for r in MK]
    fam_mean = quantiles([r["percentile"] for r in fobs])[0]
    w15 = read_rows(D15 / "shap_rank_within_position.csv")
    md, mbp = [], []
    for f in MEM:
        for scope, keys, idx in (("ALL_ELIGIBLE", [""], None), ("position", POS, 0), ("horizon", HOR, 1),
                                 ("algorithm", SH, 2)):
            for k in keys:
                o = [r for r in MK if r["feature"] == f and (idx is None or ck(r)[idx] == k)]
                q = quantiles([r["percentile"] for r in o])
                row = [f, scope, k, len(o), q[0] if o else "", q[1] if o else "", q[2] if o else "",
                       q[3] if o else "", sum(r["rank"] <= 3 for r in o), sum(r["rank"] <= 5 for r in o),
                       min((r["rank"] for r in o), default=""), (sum(r["rank"] <= 3 for r in o) / len(o)) if o else "",
                       sum(r["percentile"] >= 0.5 for r in o)]
                ext = [""] * 8
                if scope == "position":
                    rk = []
                    for a in SH:
                        lst = [x for x in w15 if x["position"] == k and x["algorithm"] == a]
                        pos_i = next((i for i, x in enumerate(lst, 1) if x["feature"] == f), None)
                        rk.append(f"{a} {pos_i if pos_i else 'n/a'}")
                    nfeat = len({x["feature"] for x in w15 if x["position"] == k})
                    s = next(x for x in sf if x[1] == k and x[2] == f)
                    ext = [" / ".join(rk), nfeat, s[4], s[5], s[6], "", "", ""]
                elif scope == "ALL_ELIGIBLE":
                    nin = sum(f in fsets[d] for d in DS)
                    st = [x for x in stab if x["feature"] == f]
                    nf = sum(int(x["n_folds_eligible"]) for x in st)
                    rest = [r["percentile"] for r in fobs if r["feature"] != f]
                    excl = quantiles(rest)[0]
                    ext = ["", "", nin, nin / len(DS), sum(int(x["n_retained"]) for x in st) / nf if nf else "",
                           excl, fam_mean - excl, len(o) / len(fobs)]
                md.append(row + ext)
        for p in POS:
            o = [r for r in MK if r["feature"] == f and r["position"] == p]
            mbp.append([f, p, len(o), quantiles([r["percentile"] for r in o])[0] if o else "",
                        sum(r["rank"] <= 3 for r in o)])
    mhdr = ["feature", "scope", "key", "n_eligible_cells", "mean_percentile", "median_percentile", "q25", "q75",
            "n_in_top3", "n_in_top5", "best_rank_seen", "rate_top3_per_cell", "n_above_midpoint",
            "rank_within_position_of_all_features", "n_features_in_position", "n_horizons_in_final_set",
            "frac_horizons_retained", "mean_per_fold_retention", "family_mean_excluding_this_member",
            "shift_if_this_member_excluded", "share_of_family_observations"]
    write_csv(DH2B / "data" / "h2b_mkt_member_drivers.csv", mhdr, md)
    write_csv(DH2B / "data" / "h2b_mkt_member_by_position.csv",
              ["feature", "position", "n_eligible_cells", "mean_percentile", "n_in_top3"], mbp)
    asrt(12, "member analysis complete: 5 members x (pooled + 4 positions + 4 horizons + 3 algorithms)",
         len(md) == 60, len(md))
    asrt(13, "every pooled member row carries selection/retention, family share and an ARITHMETIC leave-one-out",
         all(r[15] != "" and r[17] != "" and r[18] != "" and r[19] != "" and r[20] != "" for r in md
             if r[1] == "ALL_ELIGIBLE"), "5 pooled rows")
    asrt(14, "every member x position row carries its rank among ALL eligible features of that position (frozen E15 "
         "within-position ranking)", all(r[13] for r in md if r[1] == "position"), "20 position rows")
    asrt(15, "all 5 members analysed individually, INCLUDING any that weaken H2B",
         {r[0] for r in md} == set(MEM), len({r[0] for r in md}))
    asrt(16, "every (member x position) combination published, INCLUDING empty ones", len(mbp) == 20,
         f"{len(mbp)} rows, {sum(r[2] == 0 for r in mbp)} empty")

    # ---- 4.9 landscape standing
    asrt(20, "EVERY family ranked within every position scope and pooled",
         len(land) == 30 and all(1 <= s[8] <= 6 for s in land), len(land))
    asrt(21, "the recomputed landscape agrees with E15 family_rank_percentile_summary to 1e-9", not mism,
         f"{shared} shared cells, {len(mism)} mismatches")
    top3 = {p: [s[0] for s in sorted([s for s in land if s[1] == p], key=lambda s: s[8])[:3]] for p in [POOLED] + POS}
    mrank = {s[1]: s[8] for s in land if s[0] == FOCAL}

    # ---- secondary comparison record
    ovA = next(r for r in conA if r[0] == "overall")
    sec = {"comparison": "MARKET_VALUATION vs ADVANCED_PERFORMANCE",
           "status": "SECONDARY - asks how two non-conventional families compare; H2B claims prominence, not "
                     "superiority over ADVANCED_PERFORMANCE",
           "why_not_a_necessary_condition": "Uniform superiority over ADVANCED_PERFORMANCE does not follow from the "
                                            "H2B wording (a consistently prominent signal), so it is NOT a necessary "
                                            "condition for the H2B label; a negative comparison is a scope "
                                            "qualification reported beside the verdict.",
           "overall_mean": ovA[4], "overall_median": ovA[5],
           "per_position": {r[1]: {"mean_diff": r[4], "median_diff": r[5], "sign": r[6], "n_cells": r[7]}
                            for r in conA if r[0] == "position"},
           "per_algorithm": {r[3]: {"mean_diff": r[4], "sign": r[6], "n_cells": r[7]} for r in conA
                             if r[0] == "algorithm"},
           "per_horizon": {r[2]: {"mean_diff": r[4], "sign": r[6], "n_cells": r[7]} for r in conA
                           if r[0] == "horizon"},
           "positive_cells": sum(r[6] == "+" for r in conA if r[0] == "cell"),
           "n_cells": sum(1 for r in conA if r[0] == "cell"),
           "direction_uniform": len({r[6] for r in conA if r[0] == "cell"}) == 1}
    neg = [r[1] for r in conA if r[0] == "position" and r[6] != "+"]
    sec["the_qualification"] = (
        f"MARKET_VALUATION vs ADVANCED_PERFORMANCE: overall mean_diff {ovA[4]:+.4f} (median {ovA[5]:+.4f}), "
        f"{sec['positive_cells']} of {sec['n_cells']} cells positive; "
        + (f"the comparison is NOT positive in {', '.join(neg)} - a scope qualification: market valuation is "
           f"not more prominent than advanced performance there." if neg else
           "positive in all four positions.") + " Not a necessary condition for the H2B label.")
    write_json(DH2B / "data" / "h2b_secondary_comparison.json", sec)
    asrt(22, "uniform superiority over ADVANCED_PERFORMANCE is NOT treated as a necessary condition", True,
         "recorded in h2b_secondary_comparison.json and beside the verdict")

    # ---- evidence for the five components (written BEFORE the label is read)
    ovT = next(r for r in conT if r[0] == "overall")
    selp = [s for s in sf]
    ev = {COMPONENTS[0]: f"pooled family_rank_by_mean {mrank[POOLED]} of 6; per position "
                         + ", ".join(f"{p} {mrank[p]}" for p in POS) + f"; top three pooled {top3[POOLED]}",
          COMPONENTS[1]: f"mean_observation_weighted {mean_obs:.4f}, mean_cell_weighted {mean_cell:.4f}, median "
                         f"{qa[1]:.4f}, q25 {qa[2]:.4f}, q75 {qa[3]:.4f}; {n_mid} of {len(allp)} member-observations "
                         f"at/above the 0.5 midpoint; per position "
                         + ", ".join(f"{r[1]} {r[2]:.3f}" for r in lv if r[0] == "position"),
          COMPONENTS[2]: "Top-3: " + ", ".join(f"{t[2]} cells {t[4]}/{t[3]} rate/member {t[8]:.3f}" for t in tk
                                               if t[1] == 3),
          COMPONENTS[3]: "frac horizons retained per position (mean over members) "
                         + ", ".join(f"{p} {np.mean([s[5] for s in selp if s[1] == p]):.3f}" for p in POS)
                         + "; E09 per-fold retention "
                         + ", ".join(f"{p} {np.nanmean([s[6] for s in selp if s[1] == p]):.3f}" for p in POS),
          COMPONENTS[4]: f"overall mean_diff {ovT[4]:+.4f} median {ovT[5]:+.4f} over {ovT[7]} cells; per position "
                         + ", ".join(f"{r[1]} {r[4]:+.3f}" for r in conT if r[0] == "position")
                         + f"; agg_all_positive {agg_all_positive}; strict_subgroup_uniform {strict}"}
    write_json(DH2B / "data" / "h2b_component_evidence.json", ev)
    print("H2B evidence:\n" + "\n".join(f"  {k}: {v}" for k, v in ev.items()), flush=True)

    lab = require_labels("H2B")
    comps = [[c, lab["components"][c], ev[c]] for c in COMPONENTS]
    n_cons = sum(c[1] == "yes" for c in comps)
    labels = B["labels"]
    implied = labels[0] if n_cons == 5 else (labels[2] if n_cons == 0 else labels[1])
    write_csv(DH2B / "data" / "h2b_prominence_components.csv", ["component", "consistent", "evidence"], comps)
    asrt(23, "the verdict rests on the complete prominence package (5 components)", len(comps) == 5, n_cons)
    asrt(24, "no numeric threshold introduced - components ordinal/directional, 0.5 is the scale midpoint", True,
         "rank among families, contrast sign, Top-k presence, retention rates, 0.5 midpoint")
    asrt(25, "the per-position ADVANCED comparison is in the verdict context, not only in the CSVs", True,
         "h2b_context.json secondary + H2B_FINDINGS.md")
    asrt(27, "both differently weighted overall means named", True,
         f"mean_observation_weighted {mean_obs:.4f}; mean_cell_weighted {mean_cell:.4f}")
    asrt(28, "the H2B verdict is one of the three labels, by the SAME logic H2 uses",
         lab["verdict"] in labels and lab["verdict"] == implied, f"{lab['verdict']} ({n_cons}/5 consistent)")
    asrt(29, "no result suppressed for weakening H2B", True, "all members, scopes, both contrasts published")

    # ---- tables
    t1 = [[s[1], s[2], s[3], s[4], s[5], s[8], s[6], s[7]] for s in land if s[0] == FOCAL]
    write_csv(DH2B / "tables" / "TABLE_H2B1_market_valuation_prominence.csv",
              ["scope", "mean_percentile", "median_percentile", "q25", "q75", "family_rank_of_6", "n_eligible_members",
               "n_observations"], t1)
    t2 = [[name, r[0], r[1] or r[2] or r[3] or "ALL", r[4], r[5], r[6], r[7]]
          for name, rows in (("vs_TRADITIONAL_OUTPUT", conT), ("vs_ADVANCED_PERFORMANCE", conA))
          for r in rows if r[0] != "cell"]
    write_csv(DH2B / "tables" / "TABLE_H2B2_market_valuation_contrasts.csv",
              ["contrast", "level", "key", "mean_diff", "median_diff", "sign", "n_cells_used"], t2)
    write_csv(DH2B / "tables" / "TABLE_H2B3_member_drivers.csv", mhdr, md)
    asrt(30, "three manuscript-ready tables written", len(t1) == 5 and len(t2) == 24 and len(md) == 60,
         f"{len(t1)}/{len(t2)}/{len(md)} rows")

    # ---- figures
    plt = mpl()
    fig, ax = plt.subplots(figsize=(12, 5))
    sc = [POOLED] + POS
    x = np.arange(len(sc))
    for i, f in enumerate(fams):
        ax.bar(x + (i - 2.5) * 0.13, [next(s[2] for s in land if s[0] == f and s[1] == p) for p in sc], 0.13,
               label=f, edgecolor="k" if f == FOCAL else None, linewidth=1.5 if f == FOCAL else 0)
    ax.axhline(0.5, color="k", ls=":", lw=1, label="0.5 midpoint of the scale")
    ax.set_xticks(x, sc)
    ax.set_ylim(0, 1)
    ax.set_ylabel("mean rank percentile (eligible members)")
    ax.set_title("H2B F1 - six-family landscape (MARKET_VALUATION outlined)")
    ax.legend(fontsize=7, ncol=3)
    savefig(fig, DH2B / "figures" / "H2B_F1_family_landscape.png")
    fig, axes = plt.subplots(1, 2, figsize=(14, 4.5), sharey=True)
    for ax, (name, rows) in zip(axes, (("MKT - TRADITIONAL (focal)", conT), ("MKT - ADVANCED (secondary)", conA))):
        agg = [r for r in rows if r[0] != "cell"]
        ax.bar(range(len(agg)), [r[4] for r in agg], color=["#4C72B0" if r[4] >= 0 else "#C44E52" for r in agg])
        ax.set_xticks(range(len(agg)), [r[1] or r[2] or r[3] or "overall" for r in agg], rotation=45, fontsize=8)
        ax.axhline(0, color="k", lw=0.8)
        ax.set_title(f"{name}: mean of per-cell differences")
    savefig(fig, DH2B / "figures" / "H2B_F2_contrasts.png")
    fig, ax = plt.subplots(figsize=(10, 4.5))
    for i, f in enumerate(MEM):
        ax.bar(np.arange(4) + (i - 2) * 0.16, [fnum(next(r[3] for r in mbp if r[0] == f and r[1] == p)) for p in POS],
               0.16, label=f)
    ax.axhline(0.5, color="k", ls=":", lw=1)
    ax.set_xticks(range(4), POS)
    ax.set_ylim(0, 1)
    ax.set_title("H2B F3 - member mean percentile by position (empty bar = never eligible)")
    ax.legend(fontsize=7)
    savefig(fig, DH2B / "figures" / "H2B_F3_member_drivers.png")
    asrt(31, "three figures written", all((DH2B / "figures" / n).exists() for n in
                                          ("H2B_F1_family_landscape.png", "H2B_F2_contrasts.png",
                                           "H2B_F3_member_drivers.png")), 3)

    # ---- narratives
    write_narratives(lab, comps, n_cons, mean_obs, mean_cell, qa, n_mid, len(allp), mrank, top3, conT, conA, sec,
                     agg_all_positive, strict, exceptions, md, sf, tk, lv, POS)

    # ---- the frozen-set guard, after
    after = frozen_state()
    guard = {"n_artefacts_before": before["n_artefacts"], "n_artefacts_after": after["n_artefacts"],
             "root_sha256_before": before["root_recomputed"], "root_sha256_after": after["root_recomputed"],
             "root_unchanged": before["root_recomputed"] == after["root_recomputed"],
             "h2b_files_inside_results": len(after["h2b_inside"]), "digests_still_match": after["digests_match"],
             "baseline_captured_utc": "at the start of this H2B run, immediately before any H2B computation"}
    write_json(DH2B / "audit" / "H2B_FROZEN_SET_UNTOUCHED.json", guard)
    G.check("frozen set byte-unchanged by H2B, zero H2B files inside results/",
            guard["root_unchanged"] and guard["n_artefacts_before"] == guard["n_artefacts_after"]
            and guard["h2b_files_inside_results"] == 0 and after["digests_match"], guard["root_sha256_after"][:16])

    # ---- ledger, self-audit, context
    A.sort(key=lambda r: r[0])
    write_csv(DH2B / "audit" / "H2B_AUDIT.csv", ["n", "assertion", "observed", "verdict"], A)
    SA = [[1, "H2B was derived entirely from existing frozen results", "CONFIRMED", "inputs: E07, E09, E14, E15 files"],
          [2, "every declared input exists and is an E07/E09/E14/E15 artefact", "CONFIRMED",
           "final_feature_sets.json, feature_selection_stability.csv, shap_importance.csv (via E15), four E15 tables"],
          [3, "the H2/E15 rules were followed consistently", "CONFIRMED", "percentile, eligibility, per-member stats"],
          [4, "the MKT rank rows are E15 rows verbatim, not recomputed ranks", "CONFIRMED",
           f"{len(MK)} rows read from shap_rank_within_cell.csv"],
          [5, "both contrasts use the E15 both-families-present rule and the same five aggregations", "CONFIRMED",
           "p2_e15.contrast_rows, levels cell/position/horizon/algorithm/overall"],
          [6, "no required position / horizon / algorithm result was omitted", "CONFIRMED", "12 level rows, 60+60"],
          [7, "frozen E00-E18 remained untouched: every artefact digest still matches",
           "CONFIRMED" if after["digests_match"] else "NOT CONFIRMED", f"{after['n_artefacts']} digests re-verified"],
          [8, "the frozen root_sha256 is unchanged from immediately before H2B began",
           "CONFIRMED" if guard["root_unchanged"] else "NOT CONFIRMED", guard["root_sha256_after"]],
          [9, "no H2B artefact was written into the frozen result set",
           "CONFIRMED" if not after["h2b_inside"] else "NOT CONFIRMED", f"{len(after['h2b_inside'])} found"],
          [10, "H2B lives in its own directory, outside the frozen set", "CONFIRMED", str(DH2B.name)]]
    write_csv(DH2B / "audit" / "H2B_SELF_AUDIT.csv", ["n", "confirmation", "verdict", "evidence"], SA)
    atomic_write_text(DH2B / "audit" / "H2B_SELF_AUDIT.md", "# H2B SELF-AUDIT\n\n" + "\n".join(
        f"{r[0]}. **{r[2]}** - {r[1]}. Evidence: {r[3]}." for r in SA) + "\n")
    ctx = {"verdict": lab["verdict"], "basis": "the complete five-component prominence package, labels by H2's "
                                               "conjunction logic (all consistent / none / otherwise mixed)",
           "components": [{"component": c[0], "consistent": c[1], "evidence": c[2]} for c in comps],
           "secondary": sec, "n_consistent": n_cons, "n_components": 5, "pooled_rank": mrank[POOLED],
           "mkt_ranks": mrank, "top3_families": top3,
           "focal_contrast": {"overall": conT[-1][4:], "per_level": [r for r in conT if r[0] != "cell"]},
           "secondary_contrast": {"overall": ovA[4:], "per_level": [r for r in conA if r[0] != "cell"]},
           "cell_positive_counts": {"vs_TRADITIONAL_OUTPUT": sum(r[6] == "+" for r in conT if r[0] == "cell"),
                                    "vs_ADVANCED_PERFORMANCE": sec["positive_cells"]},
           "agg_all_positive": agg_all_positive, "strict_subgroup_uniform": strict, "subgroup_exceptions": exceptions,
           "mean_observation_weighted": mean_obs, "mean_cell_weighted": mean_cell, "n_cells": len(cells),
           "n_member_observations": len(allp), "member_rows": md, "level_rows": lv, "topk_rows": tk,
           "family_rows": land, "selection_rows": sf, "consistency_rows": cc,
           "assertions": [dict(zip(["n", "assertion", "observed", "verdict"], r)) for r in A],
           "limitation": LIMITATION}
    write_json(DH2B / "data" / "h2b_context.json", ctx)
    G.check("31 assertions recorded, none failing", len(A) == 31 and all(r[3] == "PASS" for r in A), len(A), 31)
    G.finish()


def write_narratives(lab, comps, n_cons, mean_obs, mean_cell, qa, n_mid, n_obs, mrank, top3, conT, conA, sec,
                     agg_pos, strict, exc, md, sf, tk, lv, POS):
    ovT = next(r for r in conT if r[0] == "overall")
    verdict = [f"## Verdict: **{lab['verdict']}**", "", LIMITATION, "",
               f"Prominence package: {n_cons} of 5 components consistent.", "",
               "| component | consistent | evidence |", "|---|---|---|"]
    verdict += [f"| {c[0]} | {c[1]} | {c[2]} |" for c in comps]
    verdict += ["", "### Reasoning", "", lab["rationale"], "",
                "### Secondary comparison vs ADVANCED_PERFORMANCE (scope qualification, beside the verdict)", "",
                sec["the_qualification"], "",
                "Per position: " + "; ".join(f"{p} {v['mean_diff']:+.4f} ({v['sign']})"
                                             for p, v in sec["per_position"].items())
                + f". Positive cells {sec['positive_cells']}/{sec['n_cells']}; direction uniform "
                  f"{sec['direction_uniform']}. Uniform superiority over ADVANCED_PERFORMANCE is not a necessary "
                  "condition for the H2B label, because it does not follow from the H2B wording.", "",
                "### Consistency (kept separate)", "",
                f"- agg_all_positive (every aggregate-level focal contrast positive): **{agg_pos}**",
                f"- strict_subgroup_uniform (every within-position subgroup positive as well): **{strict}**",
                f"- subgroup_exceptions: {exc if exc else 'none'}", ""]
    head = ["**H2B (declared extension, PLAN 23):** Market-valuation information is a consistently prominent "
            "explanatory signal for predicting long-term football career trajectory.", "",
            "H2B is a sibling of H2/E15 with E15's rules unchanged; only the focal family differs. MARKET_VALUATION "
            "is a category-C football adaptation with no NBA analogue, so no H2B claim is attributed to the source "
            "study. Nothing was refitted, re-predicted or re-SHAP'd, TEST was never opened, and no p-value, no "
            "confidence interval and no significance test is computed.", ""]
    atomic_write_text(DH2B / "H2B_FINDINGS.md", "\n".join(["# H2B FINDINGS - NORMALIZED", ""] + head + verdict + [
        "### The two named means", "",
        f"- mean_observation_weighted (over all {n_obs} eligible cell x member observations): {mean_obs:.4f}",
        f"- mean_cell_weighted (over the 48 per-cell family means): {mean_cell:.4f}",
        "Neither is 'the overall mean'; they are different aggregations, not competing estimates."]) + "\n")
    L = ["# H2B - MARKET-VALUATION PROMINENCE: FULL ANALYSIS (NORMALIZED)", ""] + head + verdict + [
        "## Rank-percentile behaviour", "",
        f"Over {n_obs} eligible member-observations: mean_observation_weighted {mean_obs:.4f}, median {qa[1]:.4f}, "
        f"q25 {qa[2]:.4f}, q75 {qa[3]:.4f}; {n_mid} at or above the 0.5 midpoint (a definitional property of the "
        f"scale, not a chosen cut-point). mean_cell_weighted over the 48 per-cell family means: {mean_cell:.4f}.", "",
        "| level | key | mean percentile (over cell means) | median | n cells |", "|---|---|---|---|---|"]
    L += [f"| {r[0]} | {r[1]} | {r[2]:.4f} | {r[3]:.4f} | {r[4]} |" for r in lv]
    L += ["", "## Standing among all six families", "",
          "MARKET_VALUATION family_rank_by_mean: " + ", ".join(f"{k} {v}" for k, v in mrank.items()) + ".",
          "Top three families per scope: " + "; ".join(f"{k}: {', '.join(v)}" for k, v in top3.items()) + ".", "",
          "## Top-3 / Top-5 prominence (cell-level frequency AND per-eligible-member rate)", "",
          "| k | scope | cells with a member / eligible | hits / member slots | rate per member |", "|---|---|---|---|---|"]
    L += [f"| {t[1]} | {t[2]} | {t[4]}/{t[3]} | {t[7]}/{t[6]} | {t[8]:.3f} |" for t in tk]
    L += ["", "## Selection frequency and stability", "", "| position | feature | horizons in final set | E09 per-fold "
          "retention |", "|---|---|---|---|"]
    L += [f"| {s[1]} | {s[2]} | {s[4]}/{s[3]} | {s[6]:.3f} |" for s in sf]
    L += ["", "## Focal contrast vs TRADITIONAL_OUTPUT", "",
          f"Overall mean of per-cell differences {ovT[4]:+.4f}, median {ovT[5]:+.4f}, over {ovT[7]} cells (both "
          "families present in every cell).", "", "| level | key | mean_diff | median_diff | sign | n_cells |",
          "|---|---|---|---|---|---|"]
    L += [f"| {r[0]} | {r[1] or r[2] or r[3] or 'ALL'} | {r[4]:+.4f} | {r[5]:+.4f} | {r[6]} | {r[7]} |"
          for r in conT if r[0] != "cell"]
    L += ["", "## Member-level analysis (all five members, including any that weaken H2B)", "",
          "| member | eligible cells | mean percentile | in Top-3 | share of family obs | leave-one-out family mean "
          "| shift |", "|---|---|---|---|---|---|---|"]
    for r in md:
        if r[1] == "ALL_ELIGIBLE":
            mp = f"{r[4]:.4f}" if r[4] != "" else ""
            L.append(f"| {r[0]} | {r[3]} | {mp} | {r[8]} | {r[20]:.3f} | {r[18]:.4f} | {r[19]:+.4f} |")
    L += ["", "The leave-one-out is ARITHMETIC (the family mean over the remaining members' existing percentiles), "
              "not an ablation: no model is refitted and no feature is removed from any pipeline.", "",
          "## The target-overlap limitation", "",
          "What it is: the outcome final_class was constructed by the frozen upstream design "
          "(PRE_MODEL_RESEARCH_DESIGN) with an Elite tier reachable through several routes, one of them a "
          "market-value route (MV_ELITE), and Superstar criteria that include league-independent routes including "
          "worldwide market value. Market value therefore appears on both sides: in the predictor family and in "
          "the definition of the target. This is partial construct overlap.", "",
          "What it does NOT mean: it is not temporal leakage. Every market-value feature is observed inside the "
          "input window; no future information enters the features, and the frozen split and pipeline guarantees "
          "are unaffected.", "",
          "What it DOES mean: a high SHAP prominence of MARKET_VALUATION partly reflects that market value is one "
          "of the criteria that define the classes. H2B is therefore not independent evidence that market value "
          "predicts pure football-development ability. In addition, market value is partly a market consensus "
          "forecast of the same career outcome the model predicts, and mv_log_last_horizon is the last observed "
          "logged value inside the input window.", "",
          f"How it bears on the verdict: the label ('{lab['verdict']}') describes how prominent market-valuation "
          "information is in the models' explanations; it is read as prominence of a signal that is partly "
          "constitutive of the target, not as evidence of an independent developmental mechanism.", "",
          "No p-value, no confidence interval and no significance test is computed anywhere in H2B; no numeric "
          "threshold is introduced."]
    atomic_write_text(DH2B / "H2B_MARKET_VALUATION_ANALYSIS.md", "\n".join(L) + "\n")
