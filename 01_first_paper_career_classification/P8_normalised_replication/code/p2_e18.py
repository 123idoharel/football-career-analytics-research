"""
E18 - freeze the result set (E11-E18 instructions section 9). Assembles e18_freeze/results/ from E00-E17,
builds the canonical 16-column results_long.csv, asserts E19 self-sufficiency and the two key sets, then writes
ARTEFACT_MANIFEST.csv (byte-wise sorted, every file but itself and FROZEN.txt), the root hash, and FROZEN.txt
LAST. A results/ tree that already holds FROZEN.txt is immutable and is never rebuilt.
"""
from __future__ import annotations

import hashlib
import json
import math
import shutil

from p2_common import (AUDIT, CKPT, D11, D12, D13, D14, D15, D16, D17, E07_DIR, E08_CV, E09_DIR, E10_OUT,
                       RESULTS, RUN_DIR, Gates, atomic_write_text, csv_text, fmt, fnum, read_rows, sha256_file,
                       spec_lists, utc_now, write_json)

E10_DIR = E10_OUT


def plan_copies(spec):
    """(source, results-relative destination, producing_step)."""
    POS, HOR, DS, ALG, SH = spec_lists(spec)
    c = []

    def add(src, dst, step):
        c.append((src, dst, step))
    add(CKPT / "RUN_IDENTITY.json", "RUN_IDENTITY.json", "E00")
    add(CKPT / "environment_lock.json", "environment_lock.json", "E00")
    # tables
    add(E07_DIR / "TABLE_A.csv", "tables/TABLE_A.csv", "E07")
    add(E07_DIR / "TABLE_B_final_feature_sets.csv", "tables/TABLE_B_final_feature_sets.csv", "E07")
    add(E09_DIR / "TABLE_B2_selection_stability.csv", "tables/TABLE_B2_selection_stability.csv", "E09")
    add(E09_DIR / "TABLE_C_cv_performance.csv", "tables/TABLE_C_cv_performance.csv", "E09")
    add(E09_DIR / "TABLE_C_FOOTNOTES.txt", "tables/TABLE_C_FOOTNOTES.txt", "E09")
    add(E10_DIR / "TABLE_D_test_performance.csv", "tables/TABLE_D_test_performance.csv", "E10")
    add(D11 / "TABLE_D2_overall_horizon_performance.csv", "tables/TABLE_D2_overall_horizon_performance.csv", "E11")
    add(D12 / "TABLE_E1_algorithm_comparison.csv", "tables/TABLE_E1_algorithm_comparison.csv", "E12")
    add(D15 / "TABLE_G_shap_ranking.csv", "tables/TABLE_G_shap_ranking.csv", "E15")
    add(D16 / "TABLE_H_misclassification.csv", "tables/TABLE_H_misclassification.csv", "E16")
    add(D17 / "TABLE_I_statistical_comparison.csv", "tables/TABLE_I_statistical_comparison.csv", "E17")
    # figures
    for f in sorted((D13 / "figures").glob("*.png")):
        add(f, f"figures/{f.name}", "E13")
    for f in sorted((D14 / "figures").glob("*.png")):
        add(f, f"figures/{f.name}", "E14")
    for f in sorted((D16 / "figures").glob("*.png")):
        add(f, f"figures/{f.name}", "E16")
    for f in sorted((D17 / "figures").glob("*.png")):
        add(f, f"figures/{f.name}", "E17")
    for f in sorted((D12 / "figures").glob("*.png")):
        add(f, f"figures/{f.name}", "E12")
    # predictions
    for d in DS:
        for a in ALG:
            add(E10_DIR / "predictions" / f"{d}__{a}_test_pred.csv", f"predictions/{d}__{a}_test_pred.csv", "E10")
    for f in sorted((D11 / "pooled_predictions").glob("*.csv")):
        add(f, f"predictions/pooled/{f.name}", "E11")
    # shap
    for n in ("shap_importance.csv", "shap_explainer_registry.csv", "shap_additivity_audit.csv"):
        add(D14 / n, f"shap/{n}", "E14")
    for n in ("shap_rank_within_cell.csv", "shap_rank_within_position.csv", "shap_rank_within_dataset.csv",
              "family_topk_frequency.csv", "family_rank_percentile_summary.csv", "advanced_vs_traditional_contrast.csv",
              "contrast_consistency.csv", "family_selection_frequency.csv", "component_d_members.csv",
              "component_d_subdomain_summary.csv", "component_membership.csv", "feature_family_map.csv",
              "component_evidence_summary.csv", "component_d_vs_traditional_contrast.csv",
              "component_d_by_horizon.csv", "component_d_by_scope.csv"):
        add(D15 / n, f"shap/{n}", "E15")
    # feature sets
    for n in ("final_feature_sets.json", "final_feature_sets.csv", "feature_selection_provenance.csv",
              "correlation_decisions.csv", "feature_set_checksums.txt", "anova_selectivity_summary.csv"):
        add(E07_DIR / n, f"feature_sets/{n}", "E07")
    add(E09_DIR / "feature_selection_stability.csv", "feature_sets/feature_selection_stability.csv", "E09")
    # configurations
    add(E10_DIR / "final_configurations.csv", "configurations/final_configurations.csv", "E10")
    add(E08_CV / "fold_winners.csv", "configurations/fold_winners.csv", "E08")
    for n in ("cv_plan.csv", "smote_neighborhood.csv", "OUTER_FOLDS.csv", "INNER_SPLITS_CV.csv",
              "INNER_SPLIT_FINAL.csv"):
        add(CKPT / "e05_folds" / n, f"configurations/{n}", "E05")
    add(CKPT / "e04_split" / "SPLIT_MANIFEST.csv", "configurations/SPLIT_MANIFEST.csv", "E04")
    # audit
    add(D11 / "assert_10A_10D.csv", "audit/assert_10A_10D.csv", "E11")
    add(E10_DIR / "audit_09A.csv", "audit/audit_09A.csv", "E10")
    add(D14 / "shap_feature_name_audit.csv", "audit/shap_feature_name_audit.csv", "E14")
    add(E09_DIR / "macro_crosscheck.csv", "audit/macro_crosscheck.csv", "E09")
    add(E08_CV / "undefined_metric_folds_e08.csv", "audit/undefined_metric_folds_e08.csv", "E08")
    add(E09_DIR / "undefined_metric_folds.csv", "audit/undefined_metric_folds_e09.csv", "E09")
    add(E10_DIR / "undefined_metric_folds_e10.csv", "audit/undefined_metric_folds_e10.csv", "E10")
    add(CKPT / "e06_machinery" / "leakage_mutation_test.log", "audit/leakage_mutation_test.log", "E06")
    add(CKPT / "e06_machinery" / "weight_routing_tests.log", "audit/weight_routing_tests.log", "E06")
    add(E10_DIR / "test_evaluation_log.csv", "audit/test_evaluation_log.csv", "E10")
    add(CKPT / "e05_folds" / "assignment_hashes.txt", "audit/e05_assignment_hashes.txt", "E05")
    add(CKPT / "e03_fingerprints" / "cohort_target_fingerprints.csv", "audit/e03_cohort_target_fingerprints.csv", "E03")
    add(CKPT / "e03_fingerprints" / "package_fingerprint.txt", "audit/e03_package_fingerprint.txt", "E03")
    add(D14 / "shap_additivity_audit.csv", "audit/shap_additivity_audit.csv", "E14")
    add(RUN_DIR / "audit" / "E10_POSTTEST_VERIFICATION.json", "audit/E10_POSTTEST_VERIFICATION.json", "E10")
    # findings
    add(D13 / "findings" / "H1_FINDINGS.md", "findings/H1_FINDINGS.md", "E13")
    add(D15 / "findings" / "H2_FINDINGS.md", "findings/H2_FINDINGS.md", "E15")
    return c


def results_long(spec, rep, cks):
    POS, HOR, DS, ALG, SH = spec_lists(spec)
    rows = []

    def add(step, ds, pos, hor, alg, scope, metric, cls, value, n, route, cfg="", fsha=""):
        rows.append([rep, step, ds, pos, hor, alg, scope, metric, cls, value, n, route, cfg, fsha, "42", "1.0"])

    fw = {(r["dataset_id"], r["algorithm"], int(r["fold_index"])): r["config_id"]
          for r in read_rows(E08_CV / "fold_winners.csv")}
    for r in read_rows(E08_CV / "outer_fold_metrics.csv"):
        d = r["dataset_id"]
        p, h = d.split("_", 1)
        k = int(r["fold_index"])
        add("E09", d, p, h, r["algorithm"], f"fold_{k + 1:02d}", r["metric"], r["class"], r["value"], r["n_support"],
            "13.1", fw.get((d, r["algorithm"], k), ""))
    for r in read_rows(E09_DIR / "cv_summary.csv"):
        d = r["dataset_id"]
        p, h = d.split("_", 1)
        for stat in ("mean", "sd"):
            add("E09", d, p, h, r["algorithm"], "CV_AGGREGATE", f"{r['metric']}_{stat}", r["class"], r[stat],
                r["effective_n"], "13.1")
    fc = {(r["dataset_id"], r["algorithm"]): r for r in read_rows(E10_DIR / "final_configurations.csv")}
    for r in read_rows(E10_DIR / "test_metrics_by_class.csv"):
        d = r["dataset_id"]
        p, h = d.split("_", 1)
        add("E10", d, p, h, r["algorithm"], "FINAL", r["metric"], r["class"], r["value"], r["n_support"], "13.1",
            fc[(d, r["algorithm"])]["config_id"], cks[d][1])
    for r in read_rows(D11 / "pooled_hardlabel_metrics.csv"):
        add("E11", "", "", r["horizon"], r["algorithm"], "OVERALL", r["metric"], r["class"], r["value"],
            r["n_support"], r["route"])
    sup = {(r["horizon"], r["algorithm"], r["class"]): r["n_support"]
           for r in read_rows(D11 / "pooled_hardlabel_metrics.csv") if r["metric"] == "pooled_f1"}
    seen = set()
    for r in read_rows(D11 / "position_stratified_auc.csv"):
        k = (r["horizon"], r["algorithm"], r["class"])
        if k not in seen:
            seen.add(k)
            add("E11", "", "", k[0], k[1], "OVERALL", "roc_auc_strat", k[2], r["AUC_strat"], sup[k], "13.2.2")
    seen = set()
    for r in read_rows(D11 / "position_stratified_ap.csv"):
        k = (r["horizon"], r["algorithm"], r["class"])
        if k not in seen:
            seen.add(k)
            add("E11", "", "", k[0], k[1], "OVERALL", "average_precision_strat", k[2], r["AP_strat"], sup[k], "13.2.3")
            add("E11", "", "", k[0], k[1], "OVERALL", "average_precision_baseline_strat", k[2], r["baseline_strat"],
                sup[k], "13.2.3")
            add("E11", "", "", k[0], k[1], "OVERALL", "average_precision_lift_strat", k[2], r["lift_strat"], sup[k],
                "13.2.3")
    for r in read_rows(D11 / "overall_horizon_metrics_macro.csv"):
        if r["metric"].startswith(("macro_roc", "macro_average")):
            add("E11", "", "", r["horizon"], r["algorithm"], "OVERALL", r["metric"], "macro", r["value"],
                sup[(r["horizon"], r["algorithm"], "macro")], r["route"])
    for r in read_rows(D12 / "algorithm_ranking_by_dataset.csv"):
        d = r["dataset_id"]
        p, h = d.split("_", 1)
        add("E12", d, p, h, r["algorithm"], "FINAL", f"rank__{r['metric']}", "macro", r["rank"], r["n_tied"],
            r["route"], fc[(d, r["algorithm"])]["config_id"], cks[d][1])
    for r in read_rows(D12 / "algorithm_ranking_by_class.csv"):
        d = r["dataset_id"]
        p, h = d.split("_", 1)
        add("E12", d, p, h, r["algorithm"], "FINAL", f"rank__{r['metric']}", r["class"], r["rank"], r["n_tied"],
            r["route"], fc[(d, r["algorithm"])]["config_id"], cks[d][1])
    for r in read_rows(D12 / "algorithm_ranking_overall_horizon.csv"):
        add("E12", "", "", r["horizon"], r["algorithm"], "OVERALL", f"rank__{r['metric']}", "macro", r["rank"],
            r["n_tied"], r["route"])
    for r in read_rows(D13 / "horizon_deltas.csv"):
        met, cls = r["metric"], "macro"
        for c in ("Regular", "Elite", "Superstar"):
            if met.endswith("_" + c):
                met, cls = met[: -len(c) - 1], c
        t = r["contrast"].replace("RS1_to_", "")
        if r["level"] == "overall":
            add("E13", "", "", t, r["algorithm"], "OVERALL", f"delta_vs_RS1__{met}", cls, r["delta"], "", r["route"])
        else:
            d = f"{r['position']}_{t}"
            add("E13", d, r["position"], t, r["algorithm"], "FINAL", f"delta_vs_RS1__{met}", cls, r["delta"], "",
                r["route"], fc[(d, r["algorithm"])]["config_id"], cks[d][1])
    tok = {"Macro F1": "macro_f1", "Macro ROC AUC": "macro_roc_auc"}
    for r in read_rows(D17 / "friedman_results.csv"):
        d = r["dataset_id"]
        p, h = d.split("_", 1)
        for m in ("statistic", "p_raw", "p_holm_adjusted"):
            add("E17", d, p, h, "", "CV_AGGREGATE", f"friedman_{m}__{tok[r['metric']]}", "macro", r[m],
                r["n_blocks_used"], "13.1")
    for r in rows:
        r[9] = "NaN" if str(r[9]).strip().lower() in ("", "nan") else r[9]
    rows.sort(key=lambda r: (r[1], r[2], r[5], r[6], r[7], r[8]))
    return rows


def staleness():
    """No output stale relative to its inputs: every stage's OLDEST output is newer than its inputs' NEWEST file."""
    def mt(paths, f):
        v = [p.stat().st_mtime for p in paths if p.is_file()]
        return f(v) if v else None
    files = lambda d: list(d.rglob("*")) if d.exists() else []  # noqa: E731
    deps = {"E11": ([E10_OUT / "predictions"], D11), "E12": ([D11], D12), "E13": ([D11], D13),
            "E14": ([E10_OUT / "models"], D14), "E15": ([D14 / "shap_importance.csv"], D15),
            "E16": ([D14 / "shap_values", E10_OUT / "predictions"], D16)}
    out = {}
    for st, (ins, od) in deps.items():
        newest_in = max((mt(files(i) if i.is_dir() else [i], max) or 0) for i in ins)
        outs = [p for p in files(od) if p.is_file() and "checkpoints" not in p.parts]
        oldest_out = mt(outs, min)
        out[st] = oldest_out is not None and oldest_out >= newest_in
    return out


def run():
    from e10_common import load_spec
    from p2_common import feature_set_checksums
    spec = load_spec()
    POS, HOR, DS, ALG, SH = spec_lists(spec)
    G = Gates("E18")
    if (RESULTS / "FROZEN.txt").exists():
        print("results/FROZEN.txt exists: the set is frozen and immutable - E18 is never rerun.")
        return
    if RESULTS.exists():
        shutil.rmtree(RESULTS)                              # a partial, unfrozen assembly is rebuilt from scratch
    RESULTS.mkdir(parents=True)
    st = staleness()
    G.check("no stage output stale relative to its inputs", all(st.values()), st)
    copies = plan_copies(spec)
    missing = [str(s) for s, _, _ in copies if not s.exists()]
    G.check("every artefact to freeze exists", not missing, missing[:5], [])
    if missing:
        G.finish()
    step_of = {}
    for src, dst, step in copies:
        p = RESULTS / dst
        p.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, p)
        step_of[dst] = step

    rep = json.loads((RESULTS / "RUN_IDENTITY.json").read_text(encoding="utf-8"))["representation_id"]
    G.check("representation_id read from RUN_IDENTITY.json", rep == "NORMALIZED", rep, "NORMALIZED")
    cks = feature_set_checksums()
    RL = results_long(spec, rep, cks)
    cols = spec["e18"]["results_long_columns"]
    atomic_write_text(RESULTS / "results_long.csv", csv_text(cols, RL))
    step_of["results_long.csv"] = "E18"
    voc = spec["e18"]
    for i, (c, v) in enumerate((("step", voc["step_vocabulary"]), ("scope", voc["scope_vocabulary"]),
                                ("class", voc["class_vocabulary"]), ("metric_route", voc["metric_route_vocabulary"]))):
        j = cols.index(c)
        got = {r[j] for r in RL} - {""}
        G.check(f"results_long {c} drawn from the frozen vocabulary", got <= set(v), sorted(got - set(v)))
    bad = [r for r in RL if not (str(r[9]) == "NaN" or math.isfinite(fnum(r[9])))]
    G.check("every results_long value is numeric or NaN", not bad, len(bad), 0)
    fin = {(r[2], r[5]) for r in RL if r[6] == "FINAL" and r[1] == "E10"}
    G.check("matched-cell key set is the full 16 x 4 (scope FINAL)", fin >= {(d, a) for d in DS for a in ALG},
            len(fin), 64)
    ov = {(r[4], r[5]) for r in RL if r[6] == "OVERALL" and r[1] == "E11"}
    G.check("overall-horizon key set is the full 4 x 4", ov >= {(h, a) for h in HOR for a in ALG}, len(ov), 16)
    G.check("all 16 datasets present in every per-dataset record type (E13 deltas: the 12 later-horizon datasets)",
            all({r[2] for r in RL if r[1] == s and r[2]} >= set(DS) for s in ("E09", "E10", "E12", "E17"))
            and {r[2] for r in RL if r[1] == "E13" and r[2]} == {d for d in DS if not d.endswith("_RS1")}, "ok")

    # findings/EXPERIMENT_SUMMARY.md
    write_summary(spec, RL)
    step_of["findings/EXPERIMENT_SUMMARY.md"] = "E18"
    plan20 = {"TABLE_A", "TABLE_B", "TABLE_B2", "TABLE_C", "TABLE_D", "TABLE_D2", "TABLE_E1", "TABLE_G", "TABLE_H",
              "TABLE_I"}
    have = {"_".join(f.stem.split("_")[:2]) for f in (RESULTS / "tables").glob("TABLE_*.csv")}
    G.check("every PLAN 20 table present except Table J", plan20 <= have and not any("TABLE_J" in h for h in have),
            sorted(have))
    figs = [f.name for f in (RESULTS / "figures").glob("*.png")]
    need = {"E2": 3, "E3": 1, "F_": 1, "H2": 1, "I_": 1}
    G.check("every PLAN 20 figure present (E2 x3, E3, F, H2, I)",
            all(sum(n.startswith(k) for n in figs) >= v for k, v in need.items()),
            {k: sum(n.startswith(k) for n in figs) for k in need})

    # self-sufficiency, item by item
    req = voc["e19_required_inputs"]
    pre = [n for n in req if n not in ("FROZEN.txt", "ARTEFACT_MANIFEST.csv") and not (RESULTS / n.rstrip("/")).exists()]
    G.check("E19 self-sufficiency (before manifest): every required input exists inside results/", not pre, pre, [])

    # manifest + root hash, then FROZEN.txt LAST
    files = sorted((p for p in RESULTS.rglob("*") if p.is_file()), key=lambda p: p.relative_to(RESULTS).as_posix()
                   .encode("utf-8"))
    man = []
    for p in files:
        rel = p.relative_to(RESULTS).as_posix()
        if rel in ("FROZEN.txt", "ARTEFACT_MANIFEST.csv"):
            continue
        man.append([rel, p.stat().st_size, sha256_file(p), step_of.get(rel, "E18")])
    atomic_write_text(RESULTS / "ARTEFACT_MANIFEST.csv", csv_text(["path", "size_bytes", "sha256", "producing_step"],
                                                                  man))
    root = hashlib.sha256(b"".join(f"{r[0]}\0{r[1]}\0{r[2]}\n".encode("utf-8") for r in man)).hexdigest()
    G.check("manifest re-verifies from the bytes",
            all(sha256_file(RESULTS / r[0]) == r[2] for r in man), len(man))
    post = [n for n in req if n != "FROZEN.txt" and not (RESULTS / n.rstrip("/")).exists()]
    G.check("E19 self-sufficiency: every required input except FROZEN.txt present", not post, post, [])
    G.check("no TABLE_J anywhere in results/", not any("TABLE_J" in p.name.upper() for p in files), "ok")
    if G.n_fail:
        G.finish()                                          # raises: FROZEN.txt is never written over a failure
    amendments = ("PLAN 17.6 two-component H2 (2026-10-11); taxonomy version 2 (ADVANCED_PERFORMANCE 17, no "
                  "EFFICIENCY_RATE family)")
    researcher = json.loads((RESULTS / "RUN_IDENTITY.json").read_text(encoding="utf-8")).get("researcher", "")
    frozen = [f"utc: {utc_now()}", f"representation_id: {rep}", f"representation_label: {rep}",
              f"researcher: {researcher}", f"n_artefacts: {len(man)}", f"root_sha256: {root}",
              "taxonomy_version: 2", f"amendments: {amendments}", "schema_version: 1.0",
              f"results_long_rows: {len(RL)}"]
    atomic_write_text(RESULTS / "FROZEN.txt", "\n".join(frozen) + "\n")
    G.check("FROZEN.txt written LAST", (RESULTS / "FROZEN.txt").exists(), root[:16])
    write_json(AUDIT / "E18_SELF_SUFFICIENCY.json", {
        "utc": utc_now(), "required_inputs": req, "missing": post, "n_artefacts": len(man), "root_sha256": root,
        "results_long_rows": len(RL), "matched_cells": len(fin), "overall_horizon_keys": len(ov),
        "staleness": st, "verdict": "PASS"})
    G.finish()


def write_summary(spec, RL):
    POS, HOR, DS, ALG, SH = spec_lists(spec)
    from p2_common import D15 as _D15
    h1 = (D13 / "findings" / "H1_FINDINGS.md").read_text(encoding="utf-8")
    h2 = json.loads((_D15 / "findings" / "H2_labels.json").read_text(encoding="utf-8"))
    h1lab = next(l for l in spec["h1_labels"] if l in h1)
    ov = {(r[4], r[5], r[7]): fnum(r[9]) for r in RL if r[1] == "E11" and r[8] == "macro"}
    wins = read_rows(D12 / "win_summary.csv")
    fr = read_rows(D17 / "friedman_results.csv")
    em = read_rows(D16 / "error_rates.csv")
    L = ["# EXPERIMENT SUMMARY - NORMALIZED E10-E18", "",
         f"- H1: **{h1lab}** (findings/H1_FINDINGS.md)",
         f"- H2: Component A **{h2['component_A']}**, Component D **{h2['component_D']}** -> integrated "
         f"**{h2['integrated']}** (findings/H2_FINDINGS.md)", "",
         "## Overall horizon, position-stratified co-primary metrics (E11)", "",
         "| algorithm | metric | " + " | ".join(HOR) + " |", "|---|---|" + "---|" * len(HOR)]
    for a in ALG:
        for m in ("macro_roc_auc_strat", "macro_average_precision_strat"):
            L.append(f"| {a} | {m} | " + " | ".join(f"{ov[(h, a, m)]:.4f}" for h in HOR) + " |")
    L += ["", "## Datasets led per algorithm (E12, per-dataset route 13.1; a shared first place counts for each)", "",
          "| algorithm | led ROC AUC | led AP | led both |", "|---|---|---|---|"]
    L += [f"| {r['algorithm']} | {r['n_led_roc_auc']} | {r['n_led_ap']} | {r['n_led_both']} |" for r in wins]
    sig = {f: sum(r["significant_at_0_05"] == "True" for r in fr if r["metric"] == f) for f in ("Macro F1",
                                                                                              "Macro ROC AUC")}
    L += ["", f"## Statistics (E17): significant after Holm at 0.05 - Macro F1 {sig['Macro F1']}/16, "
              f"Macro ROC AUC {sig['Macro ROC AUC']}/16", "",
          f"## Extreme errors (E16, descriptive only): A {sum(int(r['n_cases']) for r in em if r['shape'] == 'A')}, "
          f"B {sum(int(r['n_cases']) for r in em if r['shape'] == 'B')}, "
          f"C {sum(int(r['n_cases']) for r in em if r['shape'] == 'C')} case-rows over 64 cells", "",
          "E19 is not run. No RAW-vs-NORMALIZED comparison exists anywhere in this set."]
    atomic_write_text(RESULTS / "findings" / "EXPERIMENT_SUMMARY.md", "\n".join(L) + "\n")
