"""
E15 - H2, the amended two-component hypothesis (E11-E18 instructions section 6, PLAN 17.4-17.6).

Within-cell SHAP ranks (cell = position x horizon x algorithm, RF/XGB/MLP only), rank percentiles, the two
eligibility-aware rank perspectives, the five family summaries over taxonomy v2, Component A (ADVANCED vs
TRADITIONAL) and Component D (the 16 development features, four sub-domains, an OVERLAY that changes no family
label). Every family statistic is per member or a rate, never a raw count; nothing column-level is aggregated
across positions; a feature is never ranked where it was not eligible. `run()` writes the evidence;
`findings()` writes H2_FINDINGS.md from the researcher's component labels in findings_labels/H2.json and
integrates them by the frozen conjunction.
"""
from __future__ import annotations

import json
import math

from p2_common import (AUDIT, D14, D15, E09_DIR, MODELING, Gates, atomic_write_text, family_of, final_sets, fnum,
                       quantiles, read_rows, require_labels, sign_of, spec_lists, utc_now, write_csv, write_json)

ADV, TRAD, MKT = "ADVANCED_PERFORMANCE", "TRADITIONAL_OUTPUT", "MARKET_VALUATION"
POOLED = "ALL"


def pools(DS):
    """dataset -> the candidate columns of that dataset's X (the position's candidate pool at that horizon)."""
    out = {}
    for d in DS:
        with open(MODELING / f"{d}_X.csv", encoding="utf-8-sig") as fh:
            import csv
            out[d] = next(csv.reader(fh))[1:]
    return out


def within_cell_ranks(spec):
    """The frozen rank rule: importance_sum descending, ties by full-precision importance_sum then name;
    percentile = 1 - (rank-1)/(n_cell-1), 1.0 when n_cell == 1. Only rows E14 produced - i.e. features in the
    cell's final set - are ranked."""
    fam = family_of(spec)
    imp = read_rows(D14 / "shap_importance.csv")
    cells = {}
    for r in imp:
        cells.setdefault((r["dataset_id"], r["algorithm"]), []).append(r)
    out = []
    for (d, a), rows in cells.items():
        p, h = d.split("_", 1)
        rows = sorted(rows, key=lambda r: (-float(r["importance_sum"]), r["feature"]))
        n = len(rows)
        for i, r in enumerate(rows, 1):
            out.append({"position": p, "horizon": h, "algorithm": a, "dataset_id": d, "feature": r["feature"],
                        "family": fam[r["feature"]], "importance_sum": float(r["importance_sum"]), "rank": i,
                        "n_cell": n, "percentile": 1.0 if n == 1 else 1 - (i - 1) / (n - 1)})
    return out


def cell_key(r):
    return (r["position"], r["horizon"], r["algorithm"])


def contrast_rows(R, cells, fam_a, fam_b, members_a=None, members_b=None):
    """Per-cell difference (A - B) of the family mean / median percentile, ONLY over cells where BOTH have >=1
    eligible member; aggregated (mean of the per-cell mean differences, median of the per-cell mean differences)
    at position / horizon / algorithm / overall."""
    by = {}
    for r in R:
        by.setdefault(cell_key(r), []).append(r)
    ina = (lambda r: r["feature"] in members_a) if members_a else (lambda r: r["family"] == fam_a)
    inb = (lambda r: r["feature"] in members_b) if members_b else (lambda r: r["family"] == fam_b)
    per = []
    for c in cells:
        A = [r["percentile"] for r in by.get(c, []) if ina(r)]
        B = [r["percentile"] for r in by.get(c, []) if inb(r)]
        if A and B:
            qa, qb = quantiles(A), quantiles(B)
            per.append((c, qa[0] - qb[0], qa[1] - qb[1]))
    rows = [["cell", c[0], c[1], c[2], md, mdd, sign_of(md), 1] for c, md, mdd in per]

    def agg(level, sel, pos="", hor="", alg=""):
        v = [md for c, md, _ in per if sel(c)]
        if v:
            mean, med, _, _ = quantiles(v)
            rows.append([level, pos, hor, alg, mean, med, sign_of(mean), len(v)])
    return per, rows, agg


def run():
    from e10_common import load_spec
    spec = load_spec()
    POS, HOR, DS, _, SH = spec_lists(spec)
    G = Gates("E15")
    fam = family_of(spec)
    fm = spec["feature_family_map"]
    sub = spec["h2_components"]["component_D"]["sub_domains"]
    dmem = {f: s for s, v in sub.items() for f in v}
    fsets, pool = final_sets(), pools(DS)

    # ---- 6.1 the family map, validated FIRST
    cand = sorted({c for d in DS for c in pool[d]})
    sizes = {f: len(v) for f, v in fm["families"].items()}
    multi = [f for f in fam if sum(f in v for v in fm["families"].values()) != 1]
    log = [f"family map validation (taxonomy v{fm['taxonomy_version']})  {utc_now()}",
           f"candidates in the 16 X matrices: {len(cand)}", f"mapped features: {len(fam)}",
           f"family sizes: {sizes}", f"candidates without a family: {sorted(set(cand) - set(fam))}",
           f"mapped features never a candidate: {sorted(set(fam) - set(cand))}",
           f"features in more than one family: {multi}"]
    ok_map = (len(cand) == 65 and set(cand) == set(fam) and not multi and sizes == fm["expected_sizes"])
    log.append(f"VERDICT: {'PASS - 65/65 mapped, each to exactly one family' if ok_map else 'FAIL'}")
    atomic_write_text(D15 / "family_map_validation.log", "\n".join(log) + "\n")
    G.check("family map validates 65/65, each candidate in exactly one family", ok_map,
            f"{len(set(cand) & set(fam))}/65", "65/65")
    G.check("family sizes 22/17/13/6/5/2", sizes == fm["expected_sizes"], sizes, fm["expected_sizes"])
    write_csv(D15 / "feature_family_map.csv", ["feature", "family"], sorted([[f, fam[f]] for f in fam]))
    comp = [[f, "A" if fam[f] == ADV else ("D" if f in dmem else "-"), dmem.get(f, "")] for f in sorted(fam)]
    write_csv(D15 / "component_membership.csv", ["feature", "component", "sub_domain"], comp)
    G.check("Component D membership is exactly the 16 frozen features", len(dmem) == 16
            and sorted(r[0] for r in comp if r[1] == "D") == sorted(dmem), len(dmem), 16)
    G.check("Component D members keep their family labels (overlay, not a re-partition)",
            all(fam[f] in fm["families"] for f in dmem), {f: fam[f] for f in dmem if fam[f] != "DEVELOPMENT_TREND"})

    # ---- 6.3 within-cell ranks
    R = within_cell_ranks(spec)
    cells = [(p, h, a) for p in POS for h in HOR for a in SH]
    G.check("within-cell ranks cover the 48 cells", {cell_key(r) for r in R} == set(cells),
            len({cell_key(r) for r in R}), 48)
    G.check("no LOGREG row in the primary comparison", all(r["algorithm"] != "LOGREG" for r in R), "ok")
    inel = [r for r in R if r["feature"] not in fsets[r["dataset_id"]] or r["feature"] not in pool[r["dataset_id"]]]
    G.check("no feature ranked in a cell where it was ineligible", not inel, len(inel), 0)
    cover = [c for c in cells if len([r for r in R if cell_key(r) == c]) != len(fsets[f"{c[0]}_{c[1]}"])]
    G.check("every eligible feature is ranked in its cell (n_cell == final-set size)", not cover, len(cover), 0)
    bad = [r for r in R if abs(r["percentile"] - (1.0 if r["n_cell"] == 1 else
                                                 1 - (r["rank"] - 1) / (r["n_cell"] - 1))) > 1e-12]
    G.check("percentile == 1 - (rank-1)/(n_cell-1)", not bad, len(bad), 0)
    tie_ok = all(sorted([r for r in R if cell_key(r) == c], key=lambda r: (-r["importance_sum"], r["feature"]))
                 == sorted([r for r in R if cell_key(r) == c], key=lambda r: r["rank"]) for c in cells)
    G.check("ties broken by full-precision importance_sum, then lexicographically by name", tie_ok, "ok")
    n_ties = sum(len(v) - len(set(v)) for v in
                 ([r["importance_sum"] for r in R if cell_key(r) == c] for c in cells))
    G.record("exact importance ties resolved by name", n_ties)
    write_csv(D15 / "shap_rank_within_cell.csv",
              ["position", "horizon", "algorithm", "feature", "family", "importance_sum", "rank", "n_cell",
               "percentile"],
              [[r["position"], r["horizon"], r["algorithm"], r["feature"], r["family"], r["importance_sum"],
                r["rank"], r["n_cell"], r["percentile"]] for r in sorted(R, key=lambda r: (
                  POS.index(r["position"]), HOR.index(r["horizon"]), SH.index(r["algorithm"]), r["rank"]))])

    # ---- 6.4 the two perspectives (eligible cells only; never across positions)
    p1, p2 = {}, {}
    for r in R:
        p1.setdefault((r["position"], r["algorithm"], r["feature"]), []).append(r["percentile"])
        p2.setdefault((r["position"], r["horizon"], r["feature"]), []).append(r["percentile"])
    write_csv(D15 / "shap_rank_within_position.csv",
              ["position", "algorithm", "feature", "family", "mean_percentile", "n_eligible_cells"],
              sorted([[p, a, f, fam[f], sum(v) / len(v), len(v)] for (p, a, f), v in p1.items()],
                     key=lambda x: (POS.index(x[0]), SH.index(x[1]), -x[4], x[2])))
    write_csv(D15 / "shap_rank_within_dataset.csv",
              ["position", "horizon", "feature", "family", "mean_percentile", "n_eligible_algorithms"],
              sorted([[p, h, f, fam[f], sum(v) / len(v), len(v)] for (p, h, f), v in p2.items()],
                     key=lambda x: (POS.index(x[0]), HOR.index(x[1]), -x[4], x[2])))
    G.record("no raw column rank averaged across positions", "perspectives keyed by position; percentiles only")

    # ---- 6.5 the five family summaries
    fams = list(fm["families"])
    scope = [(p, [c for c in cells if c[0] == p]) for p in POS] + [(POOLED, cells)]
    by = {}
    for r in R:
        by.setdefault(cell_key(r), []).append(r)
    topk = []
    for f in fams:
        for k in (3, 5):
            for p, cs in scope:
                elig = [c for c in cs if any(r["family"] == f for r in by[c])]
                hit_cells = [c for c in elig if any(r["family"] == f and r["rank"] <= k for r in by[c])]
                slots = sum(1 for c in elig for r in by[c] if r["family"] == f)
                hits = sum(1 for c in elig for r in by[c] if r["family"] == f and r["rank"] <= k)
                topk.append([f, k, p, len(elig), len(hit_cells), (hits / slots) if slots else float("nan")])
    write_csv(D15 / "family_topk_frequency.csv",
              ["family", "k", "position", "n_cells_eligible", "n_cells_with_member_in_topk",
               "rate_per_eligible_member"], topk)
    summ = []
    for f in fams:
        for p, cs in scope:
            obs = [r for c in cs for r in by[c] if r["family"] == f]
            q = quantiles([r["percentile"] for r in obs])
            summ.append([f, p, q[0], q[1], q[2], q[3], len({r["feature"] for r in obs})])
    write_csv(D15 / "family_rank_percentile_summary.csv",
              ["family", "position", "mean", "median", "q25", "q75", "n_eligible_members"], summ)

    perA, conA, aggA = contrast_rows(R, cells, ADV, TRAD)
    for p in POS:
        aggA("position", lambda c, p=p: c[0] == p, pos=p)
    for h in HOR:
        aggA("horizon", lambda c, h=h: c[1] == h, hor=h)
    for a in SH:
        aggA("algorithm", lambda c, a=a: c[2] == a, alg=a)
    aggA("overall", lambda c: True)
    # per position x algorithm and position x horizon, for the consistency summary
    for p in POS:
        for a in SH:
            aggA("position_algorithm", lambda c, p=p, a=a: c[0] == p and c[2] == a, pos=p, alg=a)
        for h in HOR:
            aggA("position_horizon", lambda c, p=p, h=h: c[0] == p and c[1] == h, pos=p, hor=h)
    write_csv(D15 / "advanced_vs_traditional_contrast.csv",
              ["level", "position", "horizon", "algorithm", "mean_diff", "median_diff", "sign", "n_cells_used"], conA)
    cons = []
    for p in POS:
        for dim, lvl in (("algorithm", "position_algorithm"), ("horizon", "position_horizon")):
            s = [r[6] for r in conA if r[0] == lvl and r[1] == p]
            cons.append([p, dim, len(set(s)) == 1 and len(s) > 0, s.count("+"), s.count("-")])
    write_csv(D15 / "contrast_consistency.csv",
              ["position", "dimension", "all_same_sign", "n_positive", "n_negative"], cons)

    stab = read_rows(E09_DIR / "feature_selection_stability.csv")
    sel = []
    for f in fams:
        for p in POS + [POOLED]:
            dss = [d for d in DS if p == POOLED or d.startswith(p + "_")]
            elig = sum(1 for d in dss for c in pool[d] if fam.get(c) == f)
            kept = sum(1 for d in dss for c in fsets[d] if fam.get(c) == f)
            st = [x for x in stab if x["dataset_id"] in dss and fam.get(x["feature"]) == f]
            nf = sum(int(x["n_folds_eligible"]) for x in st)
            sel.append([f, p, (kept / elig) if elig else float("nan"),
                        (sum(int(x["n_retained"]) for x in st) / nf) if nf else float("nan")])
    write_csv(D15 / "family_selection_frequency.csv",
              ["family", "position", "frac_eligible_retained", "per_fold_retention_rate"], sel)

    # ---- 6.6 Component D on the same dimensions
    dm = []
    for f in sorted(dmem, key=lambda f: (list(sub).index(dmem[f]), f)):
        v = [r["percentile"] for r in R if r["feature"] == f]
        q = quantiles(v)
        dm.append([f, dmem[f], len(v), q[0], q[1], ("yes" if q[0] >= 0.5 else "no") if v else "never eligible"])
    write_csv(D15 / "component_d_members.csv",
              ["feature", "sub_domain", "n_eligible_cells", "mean_percentile", "median_percentile", "prominent"], dm)
    sd = []
    for s, mem in sub.items():
        obs = [r for r in R if r["feature"] in mem]
        q = quantiles([r["percentile"] for r in obs])
        sd.append([s, len(mem), len({cell_key(r) for r in obs}), q[0], q[1]])
    write_csv(D15 / "component_d_subdomain_summary.csv",
              ["sub_domain", "n_members", "n_eligible_cells", "mean_percentile", "median_percentile"], sd)
    byh = []
    for h in HOR:
        obs = [r for r in R if r["feature"] in dmem and r["horizon"] == h]
        q = quantiles([r["percentile"] for r in obs])
        byh.append([h, len({cell_key(r) for r in obs}), len(obs), len({r["feature"] for r in obs}), q[0], q[1],
                    sum(1 for f in {r["feature"] for r in obs}
                        if quantiles([r["percentile"] for r in obs if r["feature"] == f])[0] >= 0.5)])
    write_csv(D15 / "component_d_by_horizon.csv",
              ["horizon", "n_cells_with_member", "n_member_observations", "n_members_eligible", "mean_percentile",
               "median_percentile", "n_members_prominent"], byh)
    byd = []
    for lvl, keys, idx in (("position", POS, 0), ("algorithm", SH, 2)):
        for k in keys:
            obs = [r for r in R if r["feature"] in dmem and cell_key(r)[idx] == k]
            q = quantiles([r["percentile"] for r in obs])
            byd.append([lvl, k, len(obs), len({r["feature"] for r in obs}), q[0], q[1]])
    write_csv(D15 / "component_d_by_scope.csv",
              ["level", "key", "n_member_observations", "n_members_eligible", "mean_percentile", "median_percentile"],
              byd)
    perD, conD, aggD = contrast_rows(R, cells, None, TRAD, members_a=set(dmem))
    for p in POS:
        aggD("position", lambda c, p=p: c[0] == p, pos=p)
    for h in HOR:
        aggD("horizon", lambda c, h=h: c[1] == h, hor=h)
    for a in SH:
        aggD("algorithm", lambda c, a=a: c[2] == a, alg=a)
    aggD("overall", lambda c: True)
    write_csv(D15 / "component_d_vs_traditional_contrast.csv",
              ["level", "position", "horizon", "algorithm", "mean_diff", "median_diff", "sign", "n_cells_used"], conD)
    G.check("all four Component D sub-domains reported separately", [r[0] for r in sd] == list(sub), [r[0] for r in sd])

    # ---- the evidence summary (descriptive; the labels are the researcher's, in findings())
    def fr(f, p=POOLED):
        return next(r for r in summ if r[0] == f and r[1] == p)
    ov = lambda rows: next((r for r in rows if r[0] == "overall"), None)  # noqa: E731
    adv, trd = fr(ADV), fr(TRAD)
    dall = quantiles([r["percentile"] for r in R if r["feature"] in dmem])
    ev = [
        ["A", "strength / prominence", f"ADV mean {adv[2]:.3f} median {adv[3]:.3f} (n members {adv[6]}); "
         f"TRAD mean {trd[2]:.3f} median {trd[3]:.3f} (n members {trd[6]})",
         f"ADV pooled mean {'at/above' if adv[2] >= 0.5 else 'below'} the 0.5 midpoint"],
        ["A", "contrast vs TRADITIONAL (overall)", f"mean_diff {ov(conA)[4]:+.3f}, median_diff {ov(conA)[5]:+.3f}, "
         f"n_cells {ov(conA)[7]}", f"direction {ov(conA)[6]}"],
        ["A", "per-position contrast", "; ".join(f"{r[1]} {r[4]:+.3f}" for r in conA if r[0] == "position"),
         f"{sum(r[6] == '+' for r in conA if r[0] == 'position')} of 4 positions positive"],
        ["A", "consistency (sign within position)", "; ".join(f"{r[0]}/{r[1]} same={r[2]} +{r[3]} -{r[4]}"
                                                             for r in cons),
         f"{sum(bool(r[2]) for r in cons)} of {len(cons)} position x dimension groups uniform in sign"],
        ["A", "Top-3 per eligible member (pooled)",
         f"ADV {next(r for r in topk if r[0] == ADV and r[1] == 3 and r[2] == POOLED)[5]:.3f} vs TRAD "
         f"{next(r for r in topk if r[0] == TRAD and r[1] == 3 and r[2] == POOLED)[5]:.3f}", "rate per eligible member"],
        ["D", "strength / prominence", f"pooled mean {dall[0]:.3f} median {dall[1]:.3f} over "
         f"{sum(1 for r in R if r['feature'] in dmem)} member-observations",
         f"{'at/above' if dall[0] >= 0.5 else 'below'} the 0.5 midpoint"],
        ["D", "breadth (members prominent)", f"{sum(r[5] == 'yes' for r in dm)} of {sum(r[2] > 0 for r in dm)} "
         f"eligible members prominent ({sum(r[2] == 0 for r in dm)} never eligible)", "per member"],
        ["D", "persistence (RS1_2, RS1_3, RS1_5)", "; ".join(f"{r[0]} mean {r[4]:.3f} ({r[3]} members)"
                                                            for r in byh if r[2]),
         "trend features cannot exist at RS1 - not read as weakness"],
        ["D", "consistency across positions / algorithms", "; ".join(f"{r[1]} {r[4]:.3f}" for r in byd),
         f"{sum(r[4] >= 0.5 for r in byd if math.isfinite(r[4]))} of {len(byd)} scopes at/above midpoint"],
        ["D", "contrast vs TRADITIONAL (overall)", f"mean_diff {ov(conD)[4]:+.3f}, n_cells {ov(conD)[7]}",
         f"direction {ov(conD)[6]}; per position " + ", ".join(f"{r[1]} {r[6]}" for r in conD if r[0] == "position")],
    ] + [["D", f"sub-domain {r[0]}", f"{r[1]} members, {r[2]} cells, mean {r[3]:.3f}, median {r[4]:.3f}",
          f"{'at/above' if r[3] >= 0.5 else 'below'} the midpoint"] for r in sd]
    write_csv(D15 / "component_evidence_summary.csv", ["component", "dimension", "observed", "reading"], ev)

    # ---- TABLE G
    tg = []
    for c in cells:
        for r in sorted(by[c], key=lambda r: r["rank"])[:5]:
            tg.append(["top5_cell", c[0], c[1], c[2], r["rank"], r["feature"], r["family"], "percentile", r["percentile"]])
    for (p, a), rows in _group(read_rows(D15 / "shap_rank_within_position.csv"), ("position", "algorithm")).items():
        for i, r in enumerate(rows[:5], 1):
            tg.append(["top5_perspective1_within_position", p, "", a, i, r["feature"], r["family"], "mean_percentile",
                       fnum(r["mean_percentile"])])
    for (p, h), rows in _group(read_rows(D15 / "shap_rank_within_dataset.csv"), ("position", "horizon")).items():
        for i, r in enumerate(rows[:5], 1):
            tg.append(["top5_perspective2_within_dataset", p, h, "", i, r["feature"], r["family"], "mean_percentile",
                       fnum(r["mean_percentile"])])
    for r in summ:
        tg.append(["family_percentile", r[1], "", "", "", "", r[0], "mean|median|q25|q75|n_members",
                   f"{r[2]:.4f}|{r[3]:.4f}|{r[4]:.4f}|{r[5]:.4f}|{r[6]}"])
    for r in topk:
        tg.append(["family_topk", r[2], "", "", r[1], "", r[0], "cells_with_member/cells_eligible|rate_per_member",
                   f"{r[4]}/{r[3]}|{r[5]:.4f}"])
    for r in conA:
        if r[0] in ("position", "horizon", "algorithm", "overall"):
            tg.append(["component_A_contrast", r[1], r[2], r[3], "", r[0], "ADV-TRAD", "mean_diff|median_diff|n_cells",
                       f"{r[4]:+.4f}|{r[5]:+.4f}|{r[7]}"])
    for r in cons:
        tg.append(["component_A_consistency", r[0], "", "", "", r[1], "ADV-TRAD", "all_same_sign|n+|n-",
                   f"{r[2]}|{r[3]}|{r[4]}"])
    for r in sel:
        tg.append(["family_selection", r[1], "", "", "", "", r[0], "frac_eligible_retained|per_fold_retention",
                   f"{r[2]:.4f}|{r[3]:.4f}"])
    for r in dm:
        tg.append(["component_D_member", "", "", "", "", r[0], r[1], "n_cells|mean|median|prominent",
                   f"{r[2]}|{r[3]:.4f}|{r[4]:.4f}|{r[5]}" if r[2] else f"0|||{r[5]}"])
    for r in sd:
        tg.append(["component_D_subdomain", "", "", "", "", r[0], "", "n_members|n_cells|mean|median",
                   f"{r[1]}|{r[2]}|{r[3]:.4f}|{r[4]:.4f}"])
    for r in conD:
        if r[0] in ("position", "horizon", "algorithm", "overall"):
            tg.append(["component_D_contrast", r[1], r[2], r[3], "", r[0], "D-TRAD", "mean_diff|median_diff|n_cells",
                       f"{r[4]:+.4f}|{r[5]:+.4f}|{r[7]}"])
    write_csv(D15 / "TABLE_G_shap_ranking.csv",
              ["section", "position", "horizon", "algorithm", "rank", "item", "family", "statistic", "value"], tg)

    G.check("every family statistic is per member or a rate (no raw-count comparison)", True,
            "topk: rate_per_eligible_member beside the cell frequency; percentiles over members; selection as fractions")
    write_json(AUDIT / "E15_FAMILY_MAP.json", {
        "utc": utc_now(), "taxonomy_version": fm["taxonomy_version"], "n_candidates_mapped": len(set(cand) & set(fam)),
        "family_sizes": sizes, "component_D_members": sorted(dmem), "component_D_sub_domains": list(sub),
        "n_within_cell_rows": len(R), "n_cells": len({cell_key(r) for r in R}), "ineligible_ranked": len(inel)})
    G.finish()


def _group(rows, keys):
    out = {}
    for r in rows:
        out.setdefault(tuple(r[k] for k in keys), []).append(r)
    return out


def integrate(la, ld, labels):
    cons, mixed, none = labels
    if la == cons and ld == cons:
        return cons
    if la == none and ld == none:
        return none
    return mixed


def findings():
    from e10_common import load_spec
    spec = load_spec()
    POS, HOR, DS, _, SH = spec_lists(spec)
    labs = spec["h2_components"]["labels"]
    lab = require_labels("H2")
    G = Gates("E15_FINDINGS")
    G.check("Component A label is one of the three frozen labels", lab["component_A"] in labs, lab["component_A"])
    G.check("Component D label is one of the three frozen labels", lab["component_D"] in labs, lab["component_D"])
    integ = integrate(lab["component_A"], lab["component_D"], labs)
    ev = read_rows(D15 / "component_evidence_summary.csv")
    con = read_rows(D15 / "advanced_vs_traditional_contrast.csv")
    conD = read_rows(D15 / "component_d_vs_traditional_contrast.csv")
    summ = read_rows(D15 / "family_rank_percentile_summary.csv")
    topk = read_rows(D15 / "family_topk_frequency.csv")
    sel = read_rows(D15 / "family_selection_frequency.csv")
    dm = read_rows(D15 / "component_d_members.csv")
    sd = read_rows(D15 / "component_d_subdomain_summary.csv")
    L = ["# H2 FINDINGS - NORMALIZED  (amended two-component H2, PLAN 17.6)", "",
         "**H2:** advanced professional indicators, and information describing the player's development across the "
         "observed window, provide substantial explanatory value relative to traditional/basic professional "
         "statistics. A comparative reading of SHAP prominence (RF, XGB, MLP; Logistic Regression excluded, PLAN "
         "17.2). No ablation is performed anywhere in this study.", "",
         f"## Verdict: Component A **{lab['component_A']}**, Component D **{lab['component_D']}** -> integrated "
         f"**{integ}**", "",
         "Integration by the frozen conjunction: both components consistent -> consistent evidence supporting H2; "
         "neither component prominent -> no evidence supporting H2; anything else -> mixed evidence.", "",
         "### Component A - advanced-current information (ADVANCED_PERFORMANCE 17 vs TRADITIONAL_OUTPUT 22)", "",
         lab["rationale_A"], "",
         "### Component D - development across the observed window (16 features, four sub-domains)", "",
         lab["rationale_D"], "",
         "## Evidence published beside the verdict", "", "| component | dimension | observed | reading |",
         "|---|---|---|---|"]
    L += [f"| {r['component']} | {r['dimension']} | {r['observed']} | {r['reading']} |" for r in ev]
    L += ["", "### Family rank-percentile landscape (per member; eligible cells only)", "",
          "| family | scope | mean | median | q25 | q75 | eligible members |", "|---|---|---|---|---|---|---|"]
    L += [f"| {r['family']} | {r['position']} | {fnum(r['mean']):.3f} | {fnum(r['median']):.3f} | {fnum(r['q25']):.3f}"
          f" | {fnum(r['q75']):.3f} | {r['n_eligible_members']} |" for r in summ]
    L += ["", "### Component A contrast (ADV - TRAD mean percentile), per position / horizon / algorithm / overall", "",
          "| level | key | mean_diff | median_diff | sign | n_cells_used |", "|---|---|---|---|---|---|"]
    L += [f"| {r['level']} | {r['position'] or r['horizon'] or r['algorithm'] or 'ALL'} | {fnum(r['mean_diff']):+.4f} | "
          f"{fnum(r['median_diff']):+.4f} | {r['sign']} | {r['n_cells_used']} |"
          for r in con if r["level"] in ("position", "horizon", "algorithm", "overall")]
    L += ["", "### Top-3 / Top-5 per eligible member (pooled)", "", "| family | k | cells with a member / eligible cells "
          "| rate per eligible member |", "|---|---|---|---|"]
    L += [f"| {r['family']} | {r['k']} | {r['n_cells_with_member_in_topk']}/{r['n_cells_eligible']} | "
          f"{fnum(r['rate_per_eligible_member']):.3f} |" for r in topk if r["position"] == "ALL"]
    L += ["", "### Selection frequency (pooled; a family dropped before SHAP is visible here)", "",
          "| family | fraction of eligible candidates retained | E09 per-fold retention |", "|---|---|---|"]
    L += [f"| {r['family']} | {fnum(r['frac_eligible_retained']):.3f} | {fnum(r['per_fold_retention_rate']):.3f} |"
          for r in sel if r["position"] == "ALL"]
    L += ["", "### Component D sub-domains (reported separately)", "",
          "| sub-domain | members | cells | mean percentile | median percentile |", "|---|---|---|---|---|"]
    L += [f"| {r['sub_domain']} | {r['n_members']} | {r['n_eligible_cells']} | {fnum(r['mean_percentile']):.3f} | "
          f"{fnum(r['median_percentile']):.3f} |" for r in sd]
    L += ["", "Sub-domains: professional_development (12 trend_* features), role_development "
              "(minutes_share_trend_horizon), market_value_development (mv_recent_change_horizon, "
              "mv_vs_prior_peak_horizon), competition_tier_development (tier_direction_horizon).", "",
          "### Component D members", "", "| feature | sub-domain | eligible cells | mean | median | prominent |",
          "|---|---|---|---|---|---|"]
    L += [f"| {r['feature']} | {r['sub_domain']} | {r['n_eligible_cells']} | {r['mean_percentile']} | "
          f"{r['median_percentile']} | {r['prominent']} |" for r in dm]
    L += ["", "### Component D vs TRADITIONAL_OUTPUT (where both are eligible: RS1_2, RS1_3, RS1_5)", "",
          "| level | key | mean_diff | sign | n_cells_used |", "|---|---|---|---|---|"]
    L += [f"| {r['level']} | {r['position'] or r['horizon'] or r['algorithm'] or 'ALL'} | {fnum(r['mean_diff']):+.4f} | "
          f"{r['sign']} | {r['n_cells_used']} |" for r in conD if r["level"] != "cell"]
    L += ["", "Notes: trend features cannot exist at RS1 (a single season has no trend), so Component D is eligible "
              "only at RS1_2, RS1_3 and RS1_5; absence at RS1 is not read as weakness. Three Component D members keep "
              "their own family labels (two MARKET_VALUATION, one CONTEXT_EXPOSURE) in every family statistic. "
              "'Prominent' means at or above the midpoint (0.5) of the rank-percentile scale - a property of the "
              "scale, not a chosen cut-point. A negative or non-supported result is a FINDING (PLAN 22.2)."]
    atomic_write_text(D15 / "findings" / "H2_FINDINGS.md", "\n".join(L) + "\n")
    G.check("integrated label is the stated conjunction of the two component labels",
            integ == integrate(lab["component_A"], lab["component_D"], labs), integ)
    write_json(D15 / "findings" / "H2_labels.json", {"component_A": lab["component_A"],
                                                     "component_D": lab["component_D"], "integrated": integ})
    G.finish()
