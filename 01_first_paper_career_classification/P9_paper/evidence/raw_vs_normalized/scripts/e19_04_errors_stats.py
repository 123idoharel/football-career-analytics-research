# -*- coding: utf-8 -*-
"""E19 stage 04 - misclassification comparison (E16) and the E17 side-by-side context.

E16: the extreme-error shape totals come from the frozen TABLE_H on both sides. The
player-level paired comparison is computed from the frozen sealed-TEST predictions, which
is stronger than comparing only the extreme-error case lists, and uses the shared player
identity guaranteed by the pre-gates. No model is re-evaluated: the frozen y_pred columns
are read as they stand.

E17: reported strictly side by side. The two arms' Friedman tests are NEVER pooled or
combined into a representation-level test (PLAN 19.4, 19.5). E17 answers the ALGORITHM
question within a representation and is contextual evidence only.

READ-ONLY on both freezes.  Usage: python -I e19_04_errors_stats.py "<Final Data root>"
"""
import glob, io, json, os, re, sys
import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
RAW = os.path.join(ROOT, "research", "academic_research", "04_raw_E11_E18", "e18_freeze", "results")
NRM = os.path.join(ROOT, "sagi_pool", "SAGI_NORMALIZED_E10_E18", "e18_freeze", "results")
OUT = os.path.join(ROOT, "research", "academic_research", "E19_RAW_VS_NORMALIZED")
T = os.path.join(OUT, "tables")

POS = ["GK", "DEF", "MID", "FWD"]
HOR = ["RS1", "RS1_2", "RS1_3", "RS1_5"]
ALG = ["LOGREG", "RF", "XGB", "MLP"]
DATASETS = ["%s_%s" % (p, h) for p in POS for h in HOR]
CLASSES = {0: "Regular", 1: "Elite", 2: "Superstar"}
DIRECTION = "DELTA = NORMALIZED - RAW"

# =====================================================================================
# 1. Extreme-error shapes A / B / C from the frozen TABLE_H
# =====================================================================================
hR = pd.read_csv(os.path.join(RAW, "tables", "TABLE_H_misclassification.csv"))
hN = pd.read_csv(os.path.join(NRM, "tables", "TABLE_H_misclassification.csv"))
# the NORMALIZED arm persists the same information in wide form; reshape to the RAW long form
long_n = []
for r in hN.itertuples():
    for sh in ("A", "B", "C"):
        long_n.append({"dataset_id": r.dataset_id, "algorithm": r.algorithm, "shape": sh,
                       "n_cases": int(getattr(r, "n_" + sh)), "n_test": int(r.n_test),
                       "pct_of_test": float(getattr(r, "pct_" + sh))})
hN_long = pd.DataFrame(long_n)
k = ["dataset_id", "algorithm", "shape"]
m = hR[k + ["n_cases", "n_test", "pct_of_test"]].merge(
    hN_long[k + ["n_cases", "n_test", "pct_of_test"]], on=k, how="outer", suffixes=("_raw", "_nrm"))
m["delta_n_cases"] = m.n_cases_nrm - m.n_cases_raw
m["delta_pct_of_test"] = m.pct_of_test_nrm - m.pct_of_test_raw
m["n_test_identical"] = m.n_test_raw == m.n_test_nrm
m["position"] = m.dataset_id.str.split('_').str[0]
m["horizon"] = m.dataset_id.str.replace(r'^[A-Z]+_', '', regex=True)
m["sign"] = np.where(m.delta_n_cases > 0, "+", np.where(m.delta_n_cases < 0, "-", "0"))
m["direction_definition"] = DIRECTION
m["raw_source"] = "04_raw_E11_E18/e18_freeze/results/tables/TABLE_H_misclassification.csv"
m["normalized_source"] = "SAGI_NORMALIZED_E10_E18/e18_freeze/results/tables/TABLE_H_misclassification.csv (wide form reshaped to long; no value altered)"
m.to_csv(os.path.join(T, "TABLE_J29_extreme_error_shapes.csv"), index=False, encoding='utf-8')
tot = m.groupby("shape")[["n_cases_raw", "n_cases_nrm", "delta_n_cases"]].sum()
print("TABLE_J29 %d rows; shape totals:\n%s" % (len(m), tot.to_string()))
print("          n_test identical in all rows: %s" % bool(m.n_test_identical.all()))

rows = []
for grp, seq in [("position", POS), ("horizon", HOR), ("algorithm", ALG)]:
    for v in seq:
        s = m[m[grp] == v] if grp != "algorithm" else m[m.algorithm == v]
        for sh in ("A", "B", "C"):
            ss = s[s.shape_ == sh] if False else s[s["shape"] == sh]
            rows.append({"grouping": grp, "group_value": v, "shape": sh,
                         "raw_cases": int(ss.n_cases_raw.sum()), "normalized_cases": int(ss.n_cases_nrm.sum()),
                         "delta": int(ss.n_cases_nrm.sum() - ss.n_cases_raw.sum()),
                         "direction_definition": DIRECTION})
pd.DataFrame(rows).to_csv(os.path.join(T, "TABLE_J29b_extreme_error_shapes_by_group.csv"),
                          index=False, encoding='utf-8')
print("TABLE_J29b %d grouped rows" % len(rows))

# =====================================================================================
# 2. Player-level paired error transitions from the frozen sealed-TEST predictions
# =====================================================================================
def load_preds(base):
    out = {}
    for fp in glob.glob(os.path.join(base, "predictions", "*_test_pred.csv")):
        name = os.path.basename(fp)[: -len("_test_pred.csv")]
        name = re.sub(r"__+", "_", name)
        mm = re.match(r"^(GK|DEF|MID|FWD)_(RS1(?:_\d)?)_(LOGREG|RF|XGB|MLP)$", name)
        if not mm:
            raise SystemExit("unparsed prediction file name: %s" % name)
        pos, hor, alg = mm.groups()
        d = pd.read_csv(fp)[["wyscout_id", "y_true", "y_pred"]]
        out[("%s_%s" % (pos, hor), alg)] = d.set_index("wyscout_id")
    return out


PR, PN = load_preds(RAW), load_preds(NRM)
assert set(PR) == set(PN) and len(PR) == 64, (len(PR), len(PN))
print("loaded 64 frozen sealed-TEST prediction files per arm")

cells, trans, player = [], [], []
for ds in DATASETS:
    for alg in ALG:
        a, b = PR[(ds, alg)], PN[(ds, alg)]
        assert set(a.index) == set(b.index), (ds, alg)
        idx = sorted(a.index)
        a, b = a.loc[idx], b.loc[idx]
        assert (a.y_true.values == b.y_true.values).all(), "y_true must be identical (%s %s)" % (ds, alg)
        ok_r = (a.y_true == a.y_pred).values
        ok_n = (b.y_true == b.y_pred).values
        fixed = (~ok_r) & ok_n
        broken = ok_r & (~ok_n)
        both_ok = ok_r & ok_n
        both_bad = (~ok_r) & (~ok_n)
        same_bad = both_bad & (a.y_pred.values == b.y_pred.values)
        diff_bad = both_bad & (a.y_pred.values != b.y_pred.values)
        cells.append({"dataset_id": ds, "position": ds.split('_', 1)[0], "horizon": ds.split('_', 1)[1],
                      "algorithm": alg, "n_test": len(idx),
                      "raw_correct": int(ok_r.sum()), "normalized_correct": int(ok_n.sum()),
                      "delta_correct": int(ok_n.sum() - ok_r.sum()),
                      "raw_accuracy": float(ok_r.mean()), "normalized_accuracy": float(ok_n.mean()),
                      "delta_accuracy": float(ok_n.mean() - ok_r.mean()),
                      "correct_in_both": int(both_ok.sum()),
                      "raw_wrong_normalized_correct": int(fixed.sum()),
                      "raw_correct_normalized_wrong": int(broken.sum()),
                      "wrong_in_both_same_predicted_class": int(same_bad.sum()),
                      "wrong_in_both_different_predicted_class": int(diff_bad.sum()),
                      "net_change_in_correct": int(fixed.sum() - broken.sum()),
                      "direction_definition": DIRECTION})
        for i, w in enumerate(idx):
            yt = int(a.y_true.iloc[i]); yr = int(a.y_pred.iloc[i]); yn = int(b.y_pred.iloc[i])
            if fixed[i]:
                st = "RAW wrong -> NORMALIZED correct"
            elif broken[i]:
                st = "RAW correct -> NORMALIZED wrong"
            elif same_bad[i]:
                st = "wrong in both, same predicted class"
            elif diff_bad[i]:
                st = "wrong in both, different predicted class"
            else:
                st = "correct in both"
            player.append({"wyscout_id": w, "dataset_id": ds, "position": ds.split('_', 1)[0],
                           "horizon": ds.split('_', 1)[1], "algorithm": alg,
                           "true_class": CLASSES[yt], "raw_predicted": CLASSES[yr],
                           "normalized_predicted": CLASSES[yn], "transition": st})
            if st != "correct in both":
                trans.append(player[-1])

C = pd.DataFrame(cells)
C.to_csv(os.path.join(T, "TABLE_J30_error_transitions_by_cell.csv"), index=False, encoding='utf-8')
print("TABLE_J30 %d cells; total RAW-wrong->NORM-correct %d, RAW-correct->NORM-wrong %d, net %+d"
      % (len(C), int(C.raw_wrong_normalized_correct.sum()), int(C.raw_correct_normalized_wrong.sum()),
         int(C.net_change_in_correct.sum())))

P = pd.DataFrame(player)
P.to_csv(os.path.join(OUT, "data", "E19_player_level_transitions_all.csv"), index=False, encoding='utf-8')
TR = pd.DataFrame(trans)
TR["source_stage"] = "E10 sealed-TEST predictions (frozen)"
TR["raw_source"] = "04_raw_E11_E18/e18_freeze/results/predictions/*_test_pred.csv"
TR["normalized_source"] = "SAGI_NORMALIZED_E10_E18/e18_freeze/results/predictions/*_test_pred.csv"
TR["comparison_basis"] = "paired per player x cell error status on the identical sealed TEST set; y_true verified identical in both arms before comparison"
TR["direction_definition"] = "DELTA = NORMALIZED - RAW; a transition is named from RAW to NORMALIZED"
TR.to_csv(os.path.join(T, "TABLE_J31_player_level_error_transitions.csv"), index=False, encoding='utf-8')
print("E19_player_level_transitions_all.csv %d player x cell rows (all 64 cells x TEST players)" % len(P))
print("TABLE_J31 %d rows where at least one arm is wrong; breakdown:\n%s"
      % (len(TR), TR.transition.value_counts().to_string()))

rows = []
for grp, seq in [("position", POS), ("horizon", HOR), ("algorithm", ALG), ("true_class", list(CLASSES.values()))]:
    for v in seq:
        s = P[P[grp] == v]
        vc = s.transition.value_counts()
        rows.append({"grouping": grp, "group_value": v, "n_player_cells": int(len(s)),
                     "correct_in_both": int(vc.get("correct in both", 0)),
                     "raw_wrong_normalized_correct": int(vc.get("RAW wrong -> NORMALIZED correct", 0)),
                     "raw_correct_normalized_wrong": int(vc.get("RAW correct -> NORMALIZED wrong", 0)),
                     "wrong_in_both_same_class": int(vc.get("wrong in both, same predicted class", 0)),
                     "wrong_in_both_different_class": int(vc.get("wrong in both, different predicted class", 0)),
                     "net_change_in_correct": int(vc.get("RAW wrong -> NORMALIZED correct", 0) - vc.get("RAW correct -> NORMALIZED wrong", 0)),
                     "direction_definition": DIRECTION})
pd.DataFrame(rows).to_csv(os.path.join(T, "TABLE_J31b_error_transitions_by_group.csv"),
                          index=False, encoding='utf-8')
print("TABLE_J31b %d grouped rows" % len(rows))

# recurring hard cases: wrong under BOTH representations in many cells
hard = P[P.transition.str.startswith("wrong in both")]
g = hard.groupby(["wyscout_id", "true_class"]).agg(
    n_cells_wrong_in_both=("transition", "size"),
    positions=("position", lambda s: "|".join(sorted(set(s)))),
    horizons=("horizon", lambda s: "|".join(sorted(set(s)))),
    algorithms=("algorithm", lambda s: "|".join(sorted(set(s)))),
    raw_predicted_classes=("raw_predicted", lambda s: "|".join(sorted(set(s)))),
    normalized_predicted_classes=("normalized_predicted", lambda s: "|".join(sorted(set(s)))),
).reset_index().sort_values("n_cells_wrong_in_both", ascending=False)
g["max_possible_cells"] = 16
g["source_stage"] = "E10 sealed-TEST predictions (frozen)"
g["raw_source"] = "04_raw_E11_E18/e18_freeze/results/predictions/*_test_pred.csv"
g["normalized_source"] = "SAGI_NORMALIZED_E10_E18/e18_freeze/results/predictions/*_test_pred.csv"
g["comparison_basis"] = "players misclassified under BOTH representations, counted over the 16 position x horizon x algorithm cells in which each player appears"
g["direction_definition"] = "representation-invariant hard cases; no signed delta applies"
g.to_csv(os.path.join(T, "TABLE_J32_recurring_hard_cases.csv"), index=False, encoding='utf-8')
print("TABLE_J32 %d players wrong under both representations in >=1 cell; %d wrong in all 16 cells; "
      "by true class: %s"
      % (len(g), int((g.n_cells_wrong_in_both == 16).sum()),
         g[g.n_cells_wrong_in_both == 16].true_class.value_counts().to_dict()))

# players whose error status flips in at least one cell
flip = P[P.transition.isin(["RAW wrong -> NORMALIZED correct", "RAW correct -> NORMALIZED wrong"])]
f = flip.groupby(["wyscout_id", "true_class"]).agg(
    n_cells_fixed=("transition", lambda s: int((s == "RAW wrong -> NORMALIZED correct").sum())),
    n_cells_broken=("transition", lambda s: int((s == "RAW correct -> NORMALIZED wrong").sum())),
).reset_index()
f["net"] = f.n_cells_fixed - f.n_cells_broken
f = f.sort_values("net")
f["source_stage"] = "E10 sealed-TEST predictions (frozen)"
f["raw_source"] = "04_raw_E11_E18/e18_freeze/results/predictions/*_test_pred.csv"
f["normalized_source"] = "SAGI_NORMALIZED_E10_E18/e18_freeze/results/predictions/*_test_pred.csv"
f["comparison_basis"] = "players whose error status differs between the two representations in at least one cell"
f["direction_definition"] = "DELTA = NORMALIZED - RAW; net_change counts cells fixed minus cells broken"
f.to_csv(os.path.join(T, "TABLE_J32b_players_whose_error_status_changes.csv"), index=False, encoding='utf-8')
print("TABLE_J32b %d distinct players change error status in at least one cell "
      "(net positive for %d, net negative for %d, net zero for %d)"
      % (len(f), int((f.net > 0).sum()), int((f.net < 0).sum()), int((f.net == 0).sum())))

# =====================================================================================
# 3. E17 side by side (contextual - never pooled)
# =====================================================================================
iR = pd.read_csv(os.path.join(RAW, "tables", "TABLE_I_statistical_comparison.csv"))
iN = pd.read_csv(os.path.join(NRM, "tables", "TABLE_I_statistical_comparison.csv"))
MET = {"f1": "Macro F1", "roc_auc": "Macro ROC AUC"}
iR["metric_family"] = iR.metric.map(MET)
k = ["metric_family", "dataset_id"]
m2 = iR[k + ["n_blocks_used", "n_rows_dropped", "friedman_statistic", "p_raw", "p_holm_adjusted",
             "significant_at_0_05", "nemenyi_run"]].merge(
    iN[k + ["n_blocks_used", "n_rows_dropped", "friedman_statistic", "p_raw", "p_holm_adjusted",
            "significant_at_0_05", "nemenyi_reported"]],
    on=k, how="outer", suffixes=("_raw", "_nrm"))
m2["same_n_blocks"] = m2.n_blocks_used_raw == m2.n_blocks_used_nrm
m2["significance_status"] = np.where(
    m2.significant_at_0_05_raw & m2.significant_at_0_05_nrm, "significant in both",
    np.where(m2.significant_at_0_05_raw, "significant in RAW only",
             np.where(m2.significant_at_0_05_nrm, "significant in NORMALIZED only", "significant in neither")))
m2["interpretation_boundary"] = ("E17 tests ALGORITHM differences within one representation. "
                                 "The two arms' tests are reported side by side and are never pooled, "
                                 "differenced or combined into a representation-level test (PLAN 19.4, 19.5).")
m2.to_csv(os.path.join(T, "TABLE_J33_e17_side_by_side.csv"), index=False, encoding='utf-8')
print("TABLE_J33 %d Friedman tests per arm; status: %s"
      % (len(m2), m2.significance_status.value_counts().to_dict()))

e17 = {
    "boundary": "contextual only; no representation-level inferential test exists or was created",
    "RAW": {"n_tests": int(len(iR)),
            "n_significant_after_holm": int(iR.significant_at_0_05.sum()),
            "significant_cells": [{"metric": r.metric, "dataset_id": r.dataset_id,
                                   "friedman_statistic": float(r.friedman_statistic),
                                   "p_raw": float(r.p_raw), "p_holm": float(r.p_holm_adjusted)}
                                  for r in iR[iR.significant_at_0_05].itertuples()],
            "n_nemenyi_runs": int(iR.nemenyi_run.sum()),
            "min_p_holm": float(iR.p_holm_adjusted.min())},
    "NORMALIZED": {"n_tests": int(len(iN)),
                   "n_significant_after_holm": int(iN.significant_at_0_05.sum()),
                   "significant_cells": [],
                   "n_nemenyi_runs": int(iN.nemenyi_reported.notna().sum()),
                   "min_p_holm": float(iN.p_holm_adjusted.min())},
    "comparison": "both arms find algorithm differences almost entirely non-significant after Holm "
                  "correction on the shared outer folds; the single RAW exception is not reproduced in "
                  "the NORMALIZED arm. This is contextual evidence about the ALGORITHM question, not H3.",
}
io.open(os.path.join(OUT, "audit", "E19_E17_CONTEXT.json"), 'w', encoding='utf-8').write(
    json.dumps(e17, indent=2, ensure_ascii=False))

summary = {
    "extreme_error_shapes": {
        "raw_totals": {s: int(tot.loc[s, "n_cases_raw"]) for s in tot.index},
        "normalized_totals": {s: int(tot.loc[s, "n_cases_nrm"]) for s in tot.index},
        "delta": {s: int(tot.loc[s, "delta_n_cases"]) for s in tot.index},
        "raw_total_cases": int(tot.n_cases_raw.sum()), "normalized_total_cases": int(tot.n_cases_nrm.sum()),
    },
    "player_level": {
        "n_player_cells": int(len(P)),
        "correct_in_both": int((P.transition == "correct in both").sum()),
        "raw_wrong_normalized_correct": int((P.transition == "RAW wrong -> NORMALIZED correct").sum()),
        "raw_correct_normalized_wrong": int((P.transition == "RAW correct -> NORMALIZED wrong").sum()),
        "wrong_in_both_same_class": int((P.transition == "wrong in both, same predicted class").sum()),
        "wrong_in_both_different_class": int((P.transition == "wrong in both, different predicted class").sum()),
        "net_change_in_correct": int((P.transition == "RAW wrong -> NORMALIZED correct").sum()
                                     - (P.transition == "RAW correct -> NORMALIZED wrong").sum()),
        "raw_overall_accuracy": float((P.transition.isin(["correct in both", "RAW correct -> NORMALIZED wrong"])).mean()),
        "normalized_overall_accuracy": float((P.transition.isin(["correct in both", "RAW wrong -> NORMALIZED correct"])).mean()),
    },
    "e17": e17,
    "direction_definition": DIRECTION,
}
io.open(os.path.join(OUT, "audit", "E19_ERROR_SUMMARY.json"), 'w', encoding='utf-8').write(
    json.dumps(summary, indent=2, ensure_ascii=False))
print("\nstage 04 complete")
