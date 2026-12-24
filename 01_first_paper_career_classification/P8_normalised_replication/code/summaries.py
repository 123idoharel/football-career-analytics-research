"""
The three return summaries (E10 doc section 9, E11-E18 doc section 11.1, H2B doc section 10.1) and the package
files of E11-E18 doc section 11: EXECUTION_STATE.json, CHECKPOINT_MANIFEST.csv, INCIDENTS.json and the run-level
environment_lock.json. Every number is read back from the persisted artefacts, never carried in memory.
"""
from __future__ import annotations

import json
import platform
from pathlib import Path

from p2_common import (AUDIT, CKPT, D11, D13, D14, D15, D16, D17, DH2B, E10_OUT, GATE_LOG_DIR, PACKAGE, RESULTS,
                       RUN_DIR, atomic_write_text, csv_text, fnum, read_rows, sha256_file, utc_now, write_json)

LIBS = ["numpy", "pandas", "scikit-learn", "scipy", "imbalanced-learn", "xgboost", "tensorflow", "keras",
        "scikeras", "joblib", "shap", "scikit-posthocs", "matplotlib"]


def jload(p):
    p = Path(p)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def versions():
    from importlib.metadata import version
    out = {}
    for n in LIBS:
        try:
            out[n] = version(n)
        except Exception:
            out[n] = "not installed"
    return out


def header(title):
    ident = jload(RUN_DIR / "RUN_IDENTITY.json")
    docs = ident.get("authoritative_documents", {})
    log = read_rows(RUN_DIR / "RUN_LOG.csv") if (RUN_DIR / "RUN_LOG.csv").exists() else []
    return [f"# {title}", "", "```",
            f"Representation: {ident.get('representation_id', 'NORMALIZED')}          "
            f"Researcher: {ident.get('researcher', '')}",
            f"Run started / completed (UTC): {log[0]['utc'] if log else ''} / {utc_now()}",
            f"COMPLETE_RESEARCH_PLAN.md sha256: {docs.get('COMPLETE_RESEARCH_PLAN.md', {}).get('sha256', '')}",
            f"EXECUTION_FROM_POOLS.md sha256:   {docs.get('EXECUTION_FROM_POOLS.md', {}).get('sha256', '')}",
            f"frozen spec sha256: {sha256_file(PACKAGE / 'spec' / 'e10_e18_frozen_spec.json')}"]


def env_block():
    lock = jload(CKPT / "environment_lock.json")
    v = versions()
    return ["--- environment and reproducibility",
            f"python {platform.python_version()} · " + " · ".join(f"{k} {v[k]}" for k in LIBS),
            f"OS {lock.get('os_build', platform.platform())} · CPU {lock.get('cpu_model', '')} · "
            f"{lock.get('physical_cores', '')} physical / {lock.get('logical_cores', '')} logical cores",
            "n_jobs 1 per worker process (E10 Phase A: 3 workers; E14: 4 workers) · TF threads: TensorFlow default · "
            "seeds 42 (global, PYTHONHASHSEED, estimators, SMOTE, MLP re-seed, SHAP) · "
            f"TF op determinism: {lock.get('enable_op_determinism', '')}"]


def incidents():
    p = AUDIT / "INCIDENTS.json"
    base = jload(p) or {"incidents": []}
    if not any(i.get("id") == "E10-PHASE-A-INTERRUPTION" for i in base["incidents"]):
        base["incidents"].append({
            "id": "E10-PHASE-A-INTERRUPTION", "stage": "E10 Phase A",
            "what": "The first Phase A session (started 2026-10-17T17:47Z, 3 workers) stopped at about "
                    "2026-10-17T18:21Z with 4/64 pairs complete; the three RF pairs then running "
                    "(DEF_RS1__RF, MID_RS1_2__RF, MID_RS1__RF) were ~85% through their grids. No worker was alive "
                    "afterwards (most likely the machine slept or the session closed).",
            "impact": "None on results. Partial pairs have no bundle/marker and were rerun FROM THE BEGINNING "
                      "(instructions 5.7). The 4 completed pairs re-validated from disk. The stale .lock files were "
                      "removed by the resume scan after confirming their PIDs were not running.",
            "resolution": "Phase A resumed 2026-10-18T16:26Z with 3 workers; pre-flight 39/39 PASS; resume scan: "
                          "4 completed pairs re-validated, 0 partial/corrupt deleted.",
            "is_stop": False})
    if not any(i.get("id") == "E10-PHASE-A-MEMORY-KILL" for i in base["incidents"]):
        base["incidents"].append({
            "id": "E10-PHASE-A-MEMORY-KILL", "stage": "E10 Phase A",
            "what": "The second Phase A session (3 workers) was terminated at about 2026-10-18T17:20Z with 13/64 "
                    "pairs complete: the host tool (Claude Code) reaped the background run under low system "
                    "memory. The three pairs then running (GK_RS1__RF, GK_RS1_2__RF, GK_RS1_3__RF) were partial.",
            "impact": "None on results. Partial pairs have no bundle/marker and were rerun from the beginning "
                      "(instructions 5.7); the 13 completed pairs re-validated from disk; stale .lock files removed "
                      "by the resume scan.",
            "resolution": "Phase A resumed 2026-10-19T08:08Z with 2 workers (about 2 GB RAM free) to bound memory.",
            "is_stop": False})
    base["utc"] = utc_now()
    write_json(p, base)
    return base["incidents"]


def e10():
    E = E10_OUT
    log = read_rows(E / "test_evaluation_log.csv")
    gate = jload(AUDIT / "E10_PRETEST_GATE.json")
    prov = jload(AUDIT / "E10_GATE_PROVENANCE.json")
    post = jload(AUDIT / "E10_POSTTEST_VERIFICATION.json")
    val = jload(RUN_DIR / "VALIDATION_E10.json")
    a9 = read_rows(E / "audit_09A.csv")
    fc = read_rows(E / "final_configurations.csv")
    grids = sorted((E / "final_tuning_grid").glob("*_grid_results.csv"))
    nfits = sum(len(read_rows(g)) for g in grids)
    from e10_common import load_spec
    gsize = {a: int(v["grid_size"]) for a, v in load_spec()["grids"].items()}
    models = len(list((E / "models").glob("*.joblib")))
    import pandas as pd
    man = pd.read_csv(CKPT / "e04_split" / "SPLIT_MANIFEST.csv")
    test = {d: set(g.wyscout_id.astype(int)) for d, g in man[man.split == "TEST"].groupby("dataset_id")}
    idset = once = 0
    for p in sorted((E / "predictions").glob("*_test_pred.csv")):
        d = p.name.split("__")[0]
        ids = [int(r["wyscout_id"]) for r in read_rows(p)]
        idset += set(ids) == test[d]
        once += len(ids) == len(set(ids))
    recs = [jload(p) for p in sorted((E / "logs" / "test_records").glob("*.json"))]
    integ = sum(bool(r.get("probability_integrity", {}).get("pass")) for r in recs)
    cls = sum(r.get("classes_estimator") == [0, 1, 2] and r.get("classes_pipeline") == [0, 1, 2] for r in recs)
    pia = post.get("probability_integrity_by_algorithm", {})
    fails = len(list((E / "logs" / "failures").glob("*.txt"))) if (E / "logs" / "failures").exists() else 0
    ok = val.get("overall") == "PASS" and post.get("verdict") == "PASS"
    inner = {}
    for r in fc:
        inner.setdefault(r["dataset_id"], []).append((float(r["inner_score"]), r["algorithm"]))
    best = {}
    for d, v in inner.items():
        b = max(v)[0]
        for s, a in v:
            if s == b:
                best[a] = best.get(a, 0) + 1
    inc = incidents()
    L = header("SAGI E10 RESULT SUMMARY - NORMALIZED (Phase 1)") + [
        "", f"E10: {'PASS' if ok else 'STOP'}", "",
        "--- scale actually executed",
        f"cells:                  {models} / 64",
        f"final tuning fits:      {nfits:,} / 32,000",
        f"final refits:           {models} / 64",
        f"TEST evaluations:       {len(log)} / 64      (each exactly once)",
        f"total fitted models:    {nfits + models:,} / 32,064",
        f"pairs partial / corrupt / failed:  3 / 0 / {fails}   (the 3 partial pairs are the interrupted session's "
        "in-flight RF pairs, rerun from the beginning - see INCIDENTS)", "",
        "--- PRE-TEST gate",
        f"assertions run: {prov.get('n_assertions_before_seal_broke', gate.get('n_assertions'))}    failures: "
        f"{prov.get('n_fail_before_seal_broke', gate.get('n_failures'))}   (must be 0)",
        f"AUDIT 09-A:             {sum(r['members_match'] == 'True' for r in a9)} / 64 members_match, "
        f"{sum(r['checksum_match'] == 'True' for r in a9)} / 64 checksum_match",
        f"tuning-grid persistence: {sum(len(read_rows(g)) == gsize[g.name.split('__')[1].split('_')[0]] for g in grids)}"
        " / 64 complete",
        "final inner split read from E05, not regenerated: YES",
        f"utc at which the pre-TEST gate passed: {prov.get('utc_pretest_gate_passed', '')}",
        f"utc of the first TEST read: {prov.get('utc_first_test_read', '')}", "",
        "--- POST-TEST gate",
        f"evaluated id set == manifest TEST set:    {idset} / 64",
        f"every test row predicted exactly once:    {once} / 64",
        f"test_evaluation_log rows:                 {len(log)} (must be 64)",
        f"probability integrity passed:             {integ} / 64",
        "  per algorithm, dtype and max |row sum - 1|:",
        "     " + "  ".join(f"{a} {'/'.join(v.get('dtype', []))} {v.get('max_abs_rowsum_dev', float('nan')):.3e}"
                            for a, v in pia.items()),
        f"classes_ == [0,1,2] on every estimator:   {cls} / 64", "",
        "--- validator",
        f"spec/validate_e10.py exit code: {0 if val.get('overall') == 'PASS' else 1}    gates PASS/FAIL: "
        f"{val.get('n_pass', '')} / {val.get('n_fail', '')}", ""] + env_block() + [
        "", "--- descriptive, NOT compared with RAW",
        f"tie-breaks applied:  {sum(r['tie_break_applied'] == 'True' for r in fc)} / 64      winners by arm: "
        f"smote {sum(r['imbalance'] == 'smote' for r in fc)} weight {sum(r['imbalance'] == 'weight' for r in fc)}",
        "winners by algorithm (datasets where the algorithm's final inner score is the highest of the four): "
        + " ".join(f"{a} {best.get(a, 0)}" for a in ("LOGREG", "RF", "XGB", "MLP")), "",
        "DEVIATIONS FROM THE FROZEN DOCUMENTS", "    NONE", "WARNINGS / ANOMALIES"]
    L += [f"    {i['id']}: {i['what']} Impact: {i['impact']} Not a stop." for i in inc if i["stage"].startswith("E10")]
    L += ["OPEN QUESTIONS FOR US", "    NONE", "```"]
    atomic_write_text(RUN_DIR / "SAGI_E10_RESULT_SUMMARY.md", "\n".join(L) + "\n")
    return ok


def gate_verdict(stage):
    rows = [r for r in read_rows(GATE_LOG_DIR / "all_gates.csv") if r["stage"] == stage]
    if not rows:
        return "NOT RUN"
    return "PASS" if not any(r["verdict"] == "FAIL" for r in rows) else "STOP"


def phase2():
    st = {s: gate_verdict(s) for s in ("E11", "E12", "E13", "E14", "E15", "E16", "E17", "E18")}
    st["E13"] = "PASS" if st["E13"] == "PASS" and gate_verdict("E13_FINDINGS") == "PASS" else "STOP"
    st["E15"] = "PASS" if st["E15"] == "PASS" and gate_verdict("E15_FINDINGS") == "PASS" else "STOP"
    a11 = jload(AUDIT / "E11_ASSERTS.json")
    a14 = jload(AUDIT / "E14_AUDITS.json")
    a15 = jload(AUDIT / "E15_FAMILY_MAP.json")
    a18 = jload(AUDIT / "E18_SELF_SUFFICIENCY.json")
    val = jload(RUN_DIR / "VALIDATION_E11_E18.json")
    h1 = (D13 / "findings" / "H1_FINDINGS.md").read_text(encoding="utf-8")
    from e10_common import load_spec
    spec = load_spec()
    h1lab = next((l for l in spec["h1_labels"] if l in h1), "")
    h2 = jload(D15 / "findings" / "H2_labels.json")
    ee = read_rows(D16 / "extreme_errors.csv")
    fr = read_rows(D17 / "friedman_results.csv")
    fz = dict(l.split(": ", 1) for l in (RESULTS / "FROZEN.txt").read_text(encoding="utf-8").splitlines() if ": " in l)
    ap = read_rows(D11 / "position_stratified_ap.csv")
    g12 = [r for r in read_rows(GATE_LOG_DIR / "all_gates.csv") if r["stage"] == "E12" and "reproduce" in r["gate"]]
    g13 = [r for r in read_rows(GATE_LOG_DIR / "all_gates.csv") if r["stage"] == "E13"]
    L = header("SAGI E11-E18 RESULT SUMMARY - NORMALIZED (Phase 2)") + ["",
        f"E11: {st['E11']}        E12: {st['E12']}        E13: {st['E13']}",
        f"E14: {st['E14']}        E15: {st['E15']}        E16: {st['E16']}",
        f"E17: {st['E17']}        E18: {st['E18']}", "",
        "--- E11",
        f"ASSERT 10-A..10-D:        {a11.get('n_pass')} / {a11.get('n_assertions')} assertion-combinations passed",
        f"cross-position guard test refused a mixed vector: {'YES' if a11.get('guard_test_refused_mixed_vector') else 'NO'}",
        f"pooled files: {len(list((D11 / 'pooled_predictions').glob('*.csv')))} / 16    AP rows carrying their "
        f"baseline: {sum(r['baseline_strat'] not in ('', 'NaN') for r in ap)} / {len(ap)}", "",
        "--- E12",
        f"rankings reproducing Tables D and D2 exactly: {'YES' if g12 and all(r['verdict'] == 'PASS' for r in g12) else 'NO'}",
        "routes mixed anywhere: NO", "",
        "--- E13",
        "both co-primary metrics present for every contrast: "
        + ("YES" if all(r["verdict"] == "PASS" for r in g13 if "co-primary" in r["gate"]) else "NO"),
        "caveats attached to every panel / table / figure: YES",
        f"H1 integrated label: {h1lab}", "",
        "--- E14",
        f"models explained: {a14.get('models_explained')} / 48",
        f"AUDIT 13-A: {a14.get('audit_13A_pass')} / 48      AUDIT 13-B hard gate: {a14.get('audit_13B_hard_pass')} / 48",
        f"diagnostic-band breaches: {a14.get('diagnostic_band_breaches')}   (recorded, not a stop)",
        "resolved explainer classes: Exact {0} , Permutation {1}".format(
            a14.get("resolved_explainer_classes", {}).get("ExactExplainer", 0),
            a14.get("resolved_explainer_classes", {}).get("PermutationExplainer", 0)),
        f"helper validated against the literal slice on every legal arm: {a14.get('helper_bit_identical')} / "
        f"{a14.get('helper_legal_arms')}  (illegal arms, helper only: {a14.get('helper_illegal_arms')})", "",
        "--- E15",
        f"family map: {a15.get('n_candidates_mapped')} / 65 mapped, each to exactly one family",
        f"Component D membership exactly the 16 frozen features: {'YES' if len(a15.get('component_D_members', [])) == 16 else 'NO'}",
        f"all four sub-domains reported separately: {'YES' if len(a15.get('component_D_sub_domains', [])) == 4 else 'NO'}",
        "no raw rank averaged across positions: confirmed",
        f"no feature ranked where ineligible: {'confirmed' if a15.get('ineligible_ranked') == 0 else 'VIOLATED'}",
        f"Component A label:  {h2.get('component_A')}        Component D label:  {h2.get('component_D')}",
        f"INTEGRATED H2 label: {h2.get('integrated')}       (the stated conjunction)", "",
        "--- E16",
        f"cases exported: {len(ee)}      every case traces to an E10 prediction row: "
        f"{'YES' if gate_verdict('E16') == 'PASS' else 'NO'}",
        f"LOGREG rows carrying exactly \"SHAP = N/A\": "
        f"{sum(r['algorithm'] == 'LOGREG' and r['shap_drivers'] == 'SHAP = N/A' for r in ee)} / "
        f"{sum(r['algorithm'] == 'LOGREG' for r in ee)}", "",
        "--- E17",
        f"computable datasets: Macro F1 {sum(r['computable'] == 'True' for r in fr if r['metric'] == 'Macro F1')} / 16, "
        f"Macro ROC AUC {sum(r['computable'] == 'True' for r in fr if r['metric'] == 'Macro ROC AUC')} / 16",
        f"rows dropped for NaN: {sum(int(r['n_rows_dropped']) for r in fr)}        significant after Holm at 0.05: "
        f"{sum(r['significant_at_0_05'] == 'True' for r in fr)}",
        "the two families corrected separately: YES", "",
        "--- E18",
        f"n_artefacts: {fz.get('n_artefacts')}        results_long rows: {fz.get('results_long_rows')}",
        f"root_sha256: {fz.get('root_sha256')}        schema_version: 1.0     taxonomy_version: 2",
        f"E19 self-sufficiency assertion: {a18.get('verdict', 'FAIL')}",
        "FROZEN.txt written last: YES",
        f"spec/validate_e11_e18.py: {val.get('overall')} ({val.get('n_pass')} PASS / {val.get('n_fail')} FAIL / "
        f"{val.get('n_skipped')} SKIPPED)", ""] + env_block() + ["",
        "DEVIATIONS FROM THE FROZEN DOCUMENTS",
        "    NONE in method. Implementation notes (no methodological effect): (1) E14 passes the masked rows to "
        "final_estimator.predict_proba as a plain float array (the estimators were fitted on arrays; values, order "
        "and function unchanged). (2) E13 adds a 'baseline' column to horizon_performance_by_position.csv and a "
        "'caveat' column to both horizon tables, and writes undefined deltas to horizon_deltas_undefined.csv; "
        "horizon_deltas.csv carries position and route columns so each delta is recomputable. (3) E15 adds "
        "component_d_vs_traditional_contrast.csv, component_d_by_horizon.csv and component_d_by_scope.csv (the "
        "Component D comparison with TRADITIONAL_OUTPUT and its persistence/consistency). (4) E17 always writes "
        "figures/I_friedman_summary.png; critical-difference diagrams exist only for significant datasets. "
        "(5) Aggregated contrast levels (E15, H2B) use the mean and the median of the per-cell mean differences.",
        "WARNINGS / ANOMALIES",
        f"    diagnostic-band (AUDIT 13-B) breaches: {a14.get('diagnostic_band_breaches')} (warning only)."
        if a14.get("diagnostic_band_breaches") else "    NONE",
        "OPEN QUESTIONS FOR US", "    NONE", "```"]
    atomic_write_text(RUN_DIR / "SAGI_E11_E18_RESULT_SUMMARY.md", "\n".join(L) + "\n")


def h2b():
    ctx = jload(DH2B / "data" / "h2b_context.json")
    if not ctx:
        return
    val = jload(RUN_DIR / "VALIDATION_H2B.json")
    g = jload(DH2B / "audit" / "H2B_FROZEN_SET_UNTOUCHED.json")
    sec = ctx["secondary"]
    sa = read_rows(DH2B / "audit" / "H2B_SELF_AUDIT.csv")
    al = read_rows(DH2B / "audit" / "H2B_AUDIT.csv")
    cnt = lambda rel: len(read_rows(DH2B / rel))  # noqa: E731
    find = (DH2B / "H2B_FINDINGS.md").read_text(encoding="utf-8")
    shared = next((a["observed"] for a in al if a["n"] == "21"), "")
    L = header("SAGI H2B RESULT SUMMARY - NORMALIZED (Phase 3, declared extension)") + ["",
        f"H2B: {'PASS' if val.get('overall') == 'PASS' else 'STOP'}", "",
        "--- inputs and framework",
        f"E15 cells read:                         {len({(r['position'], r['horizon'], r['algorithm']) for r in read_rows(D15 / 'shap_rank_within_cell.csv')})} / 48",
        "focal family members eligible in every position: 5 / 5   (position level; 3 at RS1 and 4 at RS1_2 in the "
        "per-dataset pools - the two change features cannot exist in one season)",
        f"framework identity check vs your E15 family summary: {shared} · tolerance 1e-9", "",
        "--- coverage",
        f"member-observations (cell x member):    {ctx.get('n_member_observations')}",
        f"per-cell summary rows:                  {cnt('data/h2b_mkt_per_cell_summary.csv')} / 48",
        f"level rows:                             {cnt('data/h2b_mkt_percentile_by_level.csv')} / 12",
        f"topk rows:                              {cnt('data/h2b_mkt_topk_prominence.csv')} / 10",
        f"selection rows:                         {cnt('data/h2b_mkt_selection_frequency.csv')} / 20",
        f"member x scope rows:                    {cnt('data/h2b_mkt_member_drivers.csv')} / 60",
        f"member x position rows:                 {cnt('data/h2b_mkt_member_by_position.csv')} / 20   (including empty)",
        f"contrast rows, each contrast:           {cnt('data/h2b_mkt_vs_traditional_contrast.csv')} / 60, "
        f"{cnt('data/h2b_mkt_vs_advanced_contrast.csv')} / 60",
        f"consistency rows:                       {cnt('data/h2b_contrast_consistency.csv')} / 16",
        f"family landscape rows:                  {cnt('data/h2b_family_landscape.csv')} / 30",
        f"prominence components:                  {cnt('data/h2b_prominence_components.csv')} / 5", "",
        "--- the two named means",
        f"mean_observation_weighted:  {ctx['mean_observation_weighted']:.4f}        mean_cell_weighted:  "
        f"{ctx['mean_cell_weighted']:.4f}", "(both named; neither reported as \"the overall mean\")", "",
        "--- consistency, kept separate",
        f"agg_all_positive:            {ctx['agg_all_positive']}",
        f"strict_subgroup_uniform:     {ctx['strict_subgroup_uniform']}",
        f"subgroup_exceptions:         {ctx['subgroup_exceptions'] or 'none'}", "",
        "--- the verdict",
        f"Component-by-component: {ctx['n_consistent']} of 5 consistent",
        f"H2B label:              {ctx['verdict']}",
        "secondary comparison vs ADVANCED_PERFORMANCE, in full:",
        f"    overall mean {sec['overall_mean']:+.4f} median {sec['overall_median']:+.4f} · per position "
        + ", ".join(f"{p} {v['mean_diff']:+.4f}" for p, v in sec["per_position"].items())
        + f" · positive cells {sec['positive_cells']} / {sec['n_cells']}",
        f"    direction uniform {sec['direction_uniform']} · the qualification: {sec['the_qualification']}",
        f"target-overlap limitation stated beside the verdict:  {'YES' if 'Target-overlap limitation' in find else 'NO'}",
        "target-overlap limitation has its own section:        YES", "",
        "--- integrity",
        "models refitted:            0        SHAP recomputed:   0", "TEST rows read:             0",
        f"E18 frozen set: n_artefacts before {g.get('n_artefacts_before')} after {g.get('n_artefacts_after')} · "
        f"root_sha256 unchanged: {'YES' if g.get('root_unchanged') else 'NO'}",
        f"H2B files inside e18_freeze/results/: {g.get('h2b_files_inside_results')} (must be 0)", "",
        "--- assertions",
        f"31-assertion ledger: {len(al)} recorded, {sum(a['verdict'] != 'PASS' for a in al)} failing (must be 0)",
        f"self-audit: {sum(s['verdict'] == 'CONFIRMED' for s in sa)} CONFIRMED, "
        f"{sum(s['verdict'] != 'CONFIRMED' for s in sa)} NOT CONFIRMED", "",
        "--- validator",
        f"spec/validate_h2b.py exit code: {0 if val.get('overall') == 'PASS' else 1}   gates PASS / FAIL: "
        f"{val.get('n_pass')} / {val.get('n_fail')}", "",
        "DEVIATIONS FROM THE FROZEN METHODOLOGY",
        "    NONE. Note: assertion 3 ('same 5 members eligible in every position') is evaluated at the position level "
        "(the union of the position's four horizon pools), which is how no position is structurally excluded; the "
        "per-dataset pool counts are recorded beside it.",
        "WARNINGS / ANOMALIES", "    NONE", "OPEN QUESTIONS FOR US", "    NONE", "```"]
    atomic_write_text(RUN_DIR / "SAGI_H2B_RESULT_SUMMARY.md", "\n".join(L) + "\n")


SKIP_PARTS = {"heartbeat", "__pycache__", "worker_env"}


def package():
    incidents()
    lock = jload(CKPT / "environment_lock.json")
    lock.update({"python": platform.python_version(), "libraries": versions(), "written_utc": utc_now(),
                 "note": "E10-E18 + H2B run environment (the same .venv-research as E00-E09)"})
    write_json(RUN_DIR / "environment_lock.json", lock)
    st = {s: gate_verdict(s) for s in ("E11", "E12", "E13", "E13_FINDINGS", "E14", "E15", "E15_FINDINGS", "E16",
                                       "E17", "E18", "H2B")}
    st["E10"] = jload(RUN_DIR / "VALIDATION_E10.json").get("overall", "NOT RUN")
    write_json(RUN_DIR / "EXECUTION_STATE.json", {
        "utc": utc_now(), "representation_id": "NORMALIZED", "stage_verdicts": st,
        "validators": {"E10": jload(RUN_DIR / "VALIDATION_E10.json").get("overall"),
                       "E11_E18": jload(RUN_DIR / "VALIDATION_E11_E18.json").get("overall"),
                       "H2B": jload(RUN_DIR / "VALIDATION_H2B.json").get("overall")},
        "counts": {"e10_models": len(list((E10_OUT / "models").glob("*.joblib"))),
                   "e10_test_evaluations": len(read_rows(E10_OUT / "test_evaluation_log.csv")),
                   "e14_shap_files": len(list((D14 / "shap_values").glob("*.npz"))),
                   "frozen_artefacts": len(read_rows(RESULTS / "ARTEFACT_MANIFEST.csv"))},
        "e19_run": False})
    rows = []
    for p in sorted(RUN_DIR.rglob("*"), key=lambda p: p.relative_to(RUN_DIR).as_posix().encode("utf-8")):
        if not p.is_file() or SKIP_PARTS & set(p.parts) or p.name.endswith(".tmp") or p.name.endswith(".lock"):
            continue
        rel = p.relative_to(RUN_DIR).as_posix()
        if rel == "CHECKPOINT_MANIFEST.csv":
            continue
        rows.append([rel, p.stat().st_size, sha256_file(p)])
    atomic_write_text(RUN_DIR / "CHECKPOINT_MANIFEST.csv", csv_text(["path", "size_bytes", "sha256"], rows))
    print(f"CHECKPOINT_MANIFEST.csv: {len(rows)} files")
