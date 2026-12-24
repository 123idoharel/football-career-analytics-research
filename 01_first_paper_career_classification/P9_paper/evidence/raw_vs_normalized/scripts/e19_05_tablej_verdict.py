# -*- coding: utf-8 -*-
"""E19 stage 05 - Table J (PLAN 20) and the H3 verdict (PLAN 19.4).

Table J is the authoritative paper-facing representation-comparison table: one row per
PLAN 19.3 comparison level, carrying the PLAN 19.4 descriptive summaries for BOTH
co-primary metrics plus a pointer to the detail table that holds every underlying paired
delta.

The H3 label is taken ONLY from the three pre-specified strings of PLAN 19.4. No
significance threshold, no minimum delta, no majority-of-cells rule and no combined score
is introduced. The decision uses signs and the pre-specified agreement/disagreement
counts, which are themselves pre-registered descriptive summaries (PLAN 19.4 items 1-8).

READ-ONLY on both freezes.  Usage: python -I e19_05_tablej_verdict.py "<Final Data root>"
"""
import io, json, os, sys
import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
OUT = os.path.join(ROOT, "research", "academic_research", "E19_RAW_VS_NORMALIZED")
T = os.path.join(OUT, "tables")
DIRECTION = "DELTA = NORMALIZED - RAW"

J1 = pd.read_csv(os.path.join(T, "TABLE_J1_coprimary_matched_cells.csv"))
J2 = pd.read_csv(os.path.join(T, "TABLE_J2_coprimary_overall_horizon.csv"))
J2b = pd.read_csv(os.path.join(T, "TABLE_J2b_ap_baseline_and_lift.csv"))
J4 = pd.read_csv(os.path.join(T, "TABLE_J4_coprimary_agreement_cells.csv"))
J4b = pd.read_csv(os.path.join(T, "TABLE_J4b_coprimary_agreement_overall.csv"))
J5 = pd.read_csv(os.path.join(T, "TABLE_J5_direction_consistency.csv"))
J6 = pd.read_csv(os.path.join(T, "TABLE_J6_cv_comparison.csv"))
J8 = pd.read_csv(os.path.join(T, "TABLE_J8_secondary_matched_cells.csv"))
J9 = pd.read_csv(os.path.join(T, "TABLE_J9_perclass_comparison.csv"))
J10 = pd.read_csv(os.path.join(T, "TABLE_J10_algorithm_leaders.csv"))
J11 = pd.read_csv(os.path.join(T, "TABLE_J11_feature_set_overlap.csv"))
J14 = pd.read_csv(os.path.join(T, "TABLE_J14_configuration_comparison.csv"))
J15 = pd.read_csv(os.path.join(T, "TABLE_J15_shap_cell_agreement.csv"))
J29 = pd.read_csv(os.path.join(T, "TABLE_J29_extreme_error_shapes.csv"))
J30 = pd.read_csv(os.path.join(T, "TABLE_J30_error_transitions_by_cell.csv"))

POS = ["GK", "DEF", "MID", "FWD"]
HOR = ["RS1", "RS1_2", "RS1_3", "RS1_5"]
ALG = ["LOGREG", "RF", "XGB", "MLP"]

rows = []


def srow(plan_level, tier, metric, route, stage, n, d, detail, extra=""):
    d = pd.Series(d).astype(float)
    rows.append({
        "plan_19_3_level": plan_level, "tier": tier, "metric_identity": metric,
        "metric_route": route, "source_stage": stage, "n_paired_units": n,
        "mean_delta": d.mean(), "median_delta": d.median(),
        "min_delta": d.min(), "max_delta": d.max(),
        "n_positive": int((d > 0).sum()), "n_zero": int((d == 0).sum()), "n_negative": int((d < 0).sum()),
        "proportion_positive": float((d > 0).mean()),
        "direction_definition": DIRECTION,
        "detail_table": detail, "notes": extra,
    })


# --- CO-PRIMARY: overall horizon (the headline level of PLAN 19.3) --------------------
for canon, label, route in [("roc_auc_strat", "Position-stratified Macro ROC AUC", "13.2.2"),
                            ("average_precision_strat", "Position-stratified Macro AP", "13.2.3")]:
    s = J2[J2.canonical_metric_id == canon]
    srow("CO-PRIMARY - overall horizon (16 horizon x algorithm cells)", "CO-PRIMARY", label, route,
         "E11", len(s), s.delta, "TABLE_J2_coprimary_overall_horizon.csv",
         "crosswalk mapping %s; AP baseline carried in TABLE_J2b" % s.crosswalk_mapping.iloc[0])
s = J2[J2.canonical_metric_id == "average_precision_baseline_strat"]
srow("CO-PRIMARY baseline - overall horizon", "CO-PRIMARY baseline",
     "Position-stratified Macro AP prevalence baseline", "13.2.3", "E11", len(s), s.delta,
     "TABLE_J2b_ap_baseline_and_lift.csv",
     "mandatory under PLAN 14.3 route 3; baselines identical to 1e-9 in %d/16 cells, "
     "max |baseline difference| %.3g (floating-point serialization only)"
     % (int(J2b["baselines_identical_to_1e-9"].sum()), J2b.baseline_delta.abs().max()))
srow("CO-PRIMARY - overall horizon, AP lift above baseline (descriptive)", "CO-PRIMARY (descriptive lift)",
     "Position-stratified Macro AP minus its prevalence baseline", "13.2.3", "E11", len(J2b),
     J2b.delta_ap_lift_descriptive, "TABLE_J2b_ap_baseline_and_lift.csv",
     "descriptive companion; the pre-registered co-primary quantity is raw AP with its baseline carried alongside")

# --- CO-PRIMARY: matched cells -------------------------------------------------------
for metric, label in [("roc_auc", "Macro ROC AUC"), ("average_precision", "Macro Average Precision")]:
    s = J1[J1.metric == metric]
    srow("CO-PRIMARY - matched cells (64 position x horizon x algorithm)", "CO-PRIMARY", label,
         "13.1", "E10", len(s), s.delta, "TABLE_J1_coprimary_matched_cells.csv",
         "no crosswalk required - identical metric identity on both sides")
    for p in POS:
        ss = s[s.position == p]
        srow("Per position - %s (16 cells)" % p, "CO-PRIMARY by position", label, "13.1", "E10",
             len(ss), ss.delta, "TABLE_J3_delta_summaries.csv")
    for h in HOR:
        ss = s[s.horizon == h]
        srow("Per horizon - %s (16 cells)" % h, "CO-PRIMARY by horizon", label, "13.1", "E10",
             len(ss), ss.delta, "TABLE_J3_delta_summaries.csv")
    for a in ALG:
        ss = s[s.algorithm == a]
        srow("Per algorithm - %s (16 cells)" % a, "CO-PRIMARY by algorithm", label, "13.1", "E10",
             len(ss), ss.delta, "TABLE_J3_delta_summaries.csv")

# --- SECONDARY -----------------------------------------------------------------------
s = J2[J2.canonical_metric_id == "pooled_f1"]
srow("Secondary - overall horizon, pooled Macro F1 (16 cells)", "SECONDARY", "Pooled Macro F1",
     "13.2.1", "E11", len(s), s.delta, "TABLE_J2_coprimary_overall_horizon.csv",
     "crosswalk mapping E11-03")
for metric in ["precision", "recall", "f1"]:
    s = J8[(J8.metric == metric) & (J8["class"] == "macro")]
    srow("Secondary - matched cells, macro %s (64 cells)" % metric, "SECONDARY",
         "Macro " + metric.capitalize(), "13.1", "E10", len(s), s.delta,
         "TABLE_J8_secondary_matched_cells.csv")
    for cls in ["Regular", "Elite", "Superstar"]:
        s = J8[(J8.metric == metric) & (J8["class"] == cls)]
        srow("Secondary - matched cells, %s %s (64 cells)" % (cls, metric), "SECONDARY (per class)",
             "%s %s" % (cls, metric), "13.1", "E10", len(s), s.delta,
             "TABLE_J8_secondary_matched_cells.csv",
             "minority-support caveat applies for Superstar (2-5 TEST positives per cell)" if cls == "Superstar" else "")
s = J8[(J8.metric == "accuracy") & (J8["class"] == "macro")]
if len(s):
    srow("Secondary - matched cells, accuracy (64 cells)", "SECONDARY (descriptive)", "Accuracy",
         "13.1", "E10", len(s), s.delta, "TABLE_J8_secondary_matched_cells.csv")

# --- Per class, co-primary metrics ---------------------------------------------------
for metric, label in [("roc_auc", "ROC AUC"), ("average_precision", "Average Precision")]:
    for cls in ["Regular", "Elite", "Superstar"]:
        s = J9[(J9.metric == metric) & (J9["class"] == cls)]
        srow("Per class - %s %s (64 cells)" % (cls, label), "Per class", "%s %s" % (cls, label),
             "13.1", "E10", len(s), s.delta, "TABLE_J9_perclass_comparison.csv",
             "TEST support 2-5 positives per cell - small-n caveat mandatory" if cls == "Superstar" else "")

# --- CV ------------------------------------------------------------------------------
for metric, label in [("roc_auc", "CV Macro ROC AUC"), ("average_precision", "CV Macro Average Precision"),
                      ("f1", "CV Macro F1")]:
    s = J6[J6.metric == metric]
    srow("CV - matched cells, mean (64 cells)", "CV (robustness)", label, "13.1", "E09",
         len(s), s.delta_cv_mean, "TABLE_J6_cv_comparison.csv",
         "shared outer folds; CV is model-selection/robustness evidence and is never mixed with sealed TEST")
    srow("CV - matched cells, SD (64 cells)", "CV (robustness)", label + " SD", "13.1", "E09",
         len(s), s.delta_cv_sd, "TABLE_J6_cv_comparison.csv")

# --- Descriptive levels without a single scalar delta --------------------------------
rows.append({"plan_19_3_level": "Selected features - Jaccard overlap per cell", "tier": "Descriptive",
             "metric_identity": "Jaccard similarity of the two final feature sets", "metric_route": "-",
             "source_stage": "E07 (frozen feature sets)", "n_paired_units": len(J11),
             "mean_delta": float(J11.jaccard.mean()), "median_delta": float(J11.jaccard.median()),
             "min_delta": float(J11.jaccard.min()), "max_delta": float(J11.jaccard.max()),
             "n_positive": int((J11.jaccard < 1).sum()), "n_zero": int((J11.jaccard == 1).sum()),
             "n_negative": 0, "proportion_positive": float((J11.jaccard < 1).mean()),
             "direction_definition": "Jaccard is a similarity, not a signed delta; n_zero counts identical sets",
             "detail_table": "TABLE_J11_feature_set_overlap.csv, TABLE_J11b_feature_unique_lists.csv",
             "notes": "RAW-only %d selections, NORMALIZED-only %d; descriptive mechanism-level result, no causal reading"
                      % (int(J11.raw_only.sum()), int(J11.normalized_only.sum()))})
rows.append({"plan_19_3_level": "Configurations - hyperparameters and imbalance arm", "tier": "Descriptive",
             "metric_identity": "agreement rate of the selected final configuration", "metric_route": "-",
             "source_stage": "E10 (frozen configurations)", "n_paired_units": len(J14),
             "mean_delta": float(J14.delta_inner_score.mean()), "median_delta": float(J14.delta_inner_score.median()),
             "min_delta": float(J14.delta_inner_score.min()), "max_delta": float(J14.delta_inner_score.max()),
             "n_positive": int(J14.same_imbalance_arm.sum()), "n_zero": int(J14.same_hyperparameters.sum()),
             "n_negative": int(J14.same_config_id.sum()),
             "proportion_positive": float(J14.same_imbalance_arm.mean()),
             "direction_definition": "mean/median/min/max are the inner-score delta (NORMALIZED - RAW); "
                                     "n_positive = cells with the same imbalance arm, n_zero = same hyperparameters, "
                                     "n_negative = same config_id",
             "detail_table": "TABLE_J14_configuration_comparison.csv",
             "notes": "agreement: same imbalance arm %d/64, same hyperparameters %d/64, same config_id %d/64"
                      % (int(J14.same_imbalance_arm.sum()), int(J14.same_hyperparameters.sum()),
                         int(J14.same_config_id.sum()))})
rows.append({"plan_19_3_level": "SHAP - Top-3 / Top-5 overlap and Spearman of rank percentiles", "tier": "Descriptive",
             "metric_identity": "within-cell rank-percentile agreement (scale-free)", "metric_route": "-",
             "source_stage": "E14 (frozen SHAP rank artefacts)", "n_paired_units": len(J15),
             "mean_delta": float(J15.spearman_rho_of_rank_percentiles.mean()),
             "median_delta": float(J15.spearman_rho_of_rank_percentiles.median()),
             "min_delta": float(J15.spearman_rho_of_rank_percentiles.min()),
             "max_delta": float(J15.spearman_rho_of_rank_percentiles.max()),
             "n_positive": int(J15.rank1_identical.sum()), "n_zero": int(J15.top3_overlap.sum()),
             "n_negative": int(J15.top5_overlap.sum()),
             "proportion_positive": float(J15.rank1_identical.mean()),
             "direction_definition": "mean/median/min/max are Spearman rho of the within-cell rank percentiles; "
                                     "n_positive = cells with the same rank-1 feature, n_zero = total Top-3 overlap, "
                                     "n_negative = total Top-5 overlap. These are symmetric agreement measures, so no signed "
                                     "delta applies. Raw SHAP magnitudes are never compared across representations.",
             "detail_table": "TABLE_J15_shap_cell_agreement.csv, TABLE_J16_shap_feature_percentiles.csv, "
                             "TABLE_J17_family_standing_by_position.csv, TABLE_J20_adv_vs_trad_contrast.csv",
             "notes": "mean Top-3 overlap %.2f/3, mean Top-5 overlap %.2f/5, rank-1 identical in %d/48 cells"
                      % (J15.top3_overlap.mean(), J15.top5_overlap.mean(), int(J15.rank1_identical.sum()))})
rows.append({"plan_19_3_level": "Extreme errors - the two extreme-error sets", "tier": "Descriptive",
             "metric_identity": "extreme-error case counts by shape A / B / C", "metric_route": "-",
             "source_stage": "E16 (frozen TABLE_H)", "n_paired_units": len(J29),
             "mean_delta": float(J29.delta_n_cases.mean()), "median_delta": float(J29.delta_n_cases.median()),
             "min_delta": float(J29.delta_n_cases.min()), "max_delta": float(J29.delta_n_cases.max()),
             "n_positive": int((J29.delta_n_cases > 0).sum()), "n_zero": int((J29.delta_n_cases == 0).sum()),
             "n_negative": int((J29.delta_n_cases < 0).sum()),
             "proportion_positive": float((J29.delta_n_cases > 0).mean()),
             "direction_definition": DIRECTION,
             "detail_table": "TABLE_J29_extreme_error_shapes.csv, TABLE_J31_player_level_error_transitions.csv, "
                             "TABLE_J32_recurring_hard_cases.csv",
             "notes": "shape totals A 38->49, B 174->184, C 168->168"})
rows.append({"plan_19_3_level": "Extreme errors - players misclassified under one representation only",
             "tier": "Descriptive",
             "metric_identity": "player-level error-status transitions on the sealed TEST set", "metric_route": "-",
             "source_stage": "E10 predictions (frozen)", "n_paired_units": len(J30),
             "mean_delta": float(J30.delta_correct.mean()), "median_delta": float(J30.delta_correct.median()),
             "min_delta": float(J30.delta_correct.min()), "max_delta": float(J30.delta_correct.max()),
             "n_positive": int(J30.raw_wrong_normalized_correct.sum()),
             "n_zero": int(J30.correct_in_both.sum()),
             "n_negative": int(J30.raw_correct_normalized_wrong.sum()),
             "proportion_positive": float((J30.delta_correct > 0).mean()),
             "direction_definition": "mean/median/min/max are the per-cell change in the number of correct "
                                     "predictions (NORMALIZED - RAW); n_positive = RAW wrong -> NORMALIZED correct, "
                                     "n_negative = RAW correct -> NORMALIZED wrong, n_zero = correct in both",
             "detail_table": "TABLE_J30_error_transitions_by_cell.csv, TABLE_J31b_error_transitions_by_group.csv",
             "notes": "266 player-cells fixed, 301 broken, net -35 of 6,736 player-cells"})

TJ = pd.DataFrame(rows)
TJ.insert(0, "table", "Table J")
TJ.insert(1, "comparison", "NORMALIZED vs RAW (H3)")
TJ.to_csv(os.path.join(T, "TABLE_J_representation_comparison.csv"), index=False, encoding='utf-8')
print("TABLE_J  %d levels (PLAN 20 Table J; PLAN 19.3 levels x PLAN 19.4 summaries)" % len(TJ))

# =====================================================================================
# H3 verdict - PLAN 19.4, pre-specified labels only
# =====================================================================================
def block(df, dcol="delta"):
    d = df[dcol].astype(float)
    return {"n": int(len(d)), "mean": float(d.mean()), "median": float(d.median()),
            "min": float(d.min()), "max": float(d.max()),
            "n_positive": int((d > 0).sum()), "n_zero": int((d == 0).sum()),
            "n_negative": int((d < 0).sum()), "proportion_positive": float((d > 0).mean())}


ev = {
    "overall_horizon": {
        "roc_auc_strat": block(J2[J2.canonical_metric_id == "roc_auc_strat"]),
        "average_precision_strat": block(J2[J2.canonical_metric_id == "average_precision_strat"]),
    },
    "matched_cells": {
        "roc_auc": block(J1[J1.metric == "roc_auc"]),
        "average_precision": block(J1[J1.metric == "average_precision"]),
    },
    "coprimary_agreement": {
        "overall_horizon_16": J4b.agreement.value_counts().to_dict(),
        "matched_cells_64": J4.agreement.value_counts().to_dict(),
    },
    "direction_consistency_across_algorithms": {
        r.canonical_metric_id + " @ " + r.horizon: {"signs": r.signs_by_algorithm,
                                                    "all_four_agree": bool(r.all_four_agree),
                                                    "mean_delta": float(r.mean_delta)}
        for r in J5[J5.canonical_metric_id.isin(["roc_auc_strat", "average_precision_strat"])].itertuples()
    },
    "by_position_matched_cells": {
        m: {p: block(J1[(J1.metric == m) & (J1.position == p)]) for p in POS}
        for m in ["roc_auc", "average_precision"]},
    "by_algorithm_matched_cells": {
        m: {a: block(J1[(J1.metric == m) & (J1.algorithm == a)]) for a in ALG}
        for m in ["roc_auc", "average_precision"]},
    "by_horizon_matched_cells": {
        m: {h: block(J1[(J1.metric == m) & (J1.horizon == h)]) for h in HOR}
        for m in ["roc_auc", "average_precision"]},
}

auc_o = ev["overall_horizon"]["roc_auc_strat"]
ap_o = ev["overall_horizon"]["average_precision_strat"]
auc_c = ev["matched_cells"]["roc_auc"]
ap_c = ev["matched_cells"]["average_precision"]
dis_o = int(J4b.agreement.value_counts().get("co-primary metrics disagree", 0))
dis_c = int(J4.agreement.value_counts().get("co-primary metrics disagree", 0))
alg_agree = int(J5[J5.canonical_metric_id.isin(["roc_auc_strat", "average_precision_strat"])].all_four_agree.sum())
pos_signs_auc = {p: np.sign(ev["by_position_matched_cells"]["roc_auc"][p]["mean"]) for p in POS}
pos_signs_ap = {p: np.sign(ev["by_position_matched_cells"]["average_precision"][p]["mean"]) for p in POS}
alg_signs_auc = {a: np.sign(ev["by_algorithm_matched_cells"]["roc_auc"][a]["mean"]) for a in ALG}
alg_signs_ap = {a: np.sign(ev["by_algorithm_matched_cells"]["average_precision"][a]["mean"]) for a in ALG}

both_metrics_consistently_positive = (
    auc_o["mean"] > 0 and ap_o["mean"] > 0 and auc_c["mean"] > 0 and ap_c["mean"] > 0
    and dis_o == 0 and alg_agree == 8
    and len(set(pos_signs_auc.values())) == 1 and len(set(pos_signs_ap.values())) == 1)

any_positive_signal = (
    auc_o["mean"] > 0 or ap_o["mean"] > 0 or auc_c["mean"] > 0 or ap_c["mean"] > 0
    or any(v > 0 for v in pos_signs_auc.values()) or any(v > 0 for v in pos_signs_ap.values())
    or any(v > 0 for v in alg_signs_auc.values()) or any(v > 0 for v in alg_signs_ap.values()))

material_disagreement = (
    dis_o > 0 or dis_c > 0
    or len(set(pos_signs_auc.values())) > 1 or len(set(pos_signs_ap.values())) > 1
    or len(set(alg_signs_auc.values())) > 1 or len(set(alg_signs_ap.values())) > 1
    or np.sign(auc_o["mean"]) != np.sign(ap_o["mean"])
    or np.sign(auc_c["mean"]) != np.sign(ap_c["mean"]))

if both_metrics_consistently_positive:
    label = "consistent evidence supporting H3"
elif any_positive_signal and material_disagreement:
    label = "mixed / partial evidence"
elif not any_positive_signal:
    label = "no evidence supporting H3"
else:
    label = "mixed / partial evidence"

verdict = {
    "stage": "E19",
    "hypothesis": "H3 - the context-adjusted (NORMALIZED) representation improves predictive "
                  "performance relative to the unadjusted (RAW) representation. Directional.",
    "evidence_basis": "the two co-primary metrics of PLAN 14.1: overall position-stratified Macro ROC AUC "
                      "and overall position-stratified Macro AP with its prevalence baseline",
    "interpretation_rule": "PLAN 19.4 - read from BOTH co-primary metrics together; no counting threshold "
                           "and no inferential test is introduced",
    "available_labels": ["consistent evidence supporting H3", "mixed / partial evidence",
                         "no evidence supporting H3"],
    "operationalisation_of_the_rule": {
        "consistent evidence supporting H3": "a broadly consistent POSITIVE change in BOTH co-primary metrics: "
            "mean delta > 0 for both metrics at both the overall-horizon and matched-cell levels, no co-primary "
            "direction disagreement at the overall-horizon level, sign agreement across all four algorithms at "
            "every horizon for both metrics (8/8), and a single sign of the mean delta across all four positions "
            "for both metrics",
        "mixed / partial evidence": "a positive representation effect is present somewhere, but the two "
            "co-primary metrics, the algorithms, the horizons or the positions disagree materially",
        "no evidence supporting H3": "the expected positive representation effect is not observed anywhere",
        "note": "only signs and the PLAN 19.4 agreement counts are used; no new numeric threshold was created",
    },
    "criteria_evaluation": {
        "both_co_primary_metrics_consistently_positive": bool(both_metrics_consistently_positive),
        "any_positive_signal_present": bool(any_positive_signal),
        "material_disagreement_present": bool(material_disagreement),
        "mean_delta_overall_horizon_roc_auc_strat": auc_o["mean"],
        "mean_delta_overall_horizon_average_precision_strat": ap_o["mean"],
        "mean_delta_matched_cells_roc_auc": auc_c["mean"],
        "mean_delta_matched_cells_average_precision": ap_c["mean"],
        "co_primary_direction_disagreements_overall_horizon_of_16": dis_o,
        "co_primary_direction_disagreements_matched_cells_of_64": dis_c,
        "horizons_with_all_four_algorithms_agreeing_of_8": alg_agree,
        "position_mean_delta_signs_roc_auc": {p: int(pos_signs_auc[p]) for p in POS},
        "position_mean_delta_signs_average_precision": {p: int(pos_signs_ap[p]) for p in POS},
        "algorithm_mean_delta_signs_roc_auc": {a: int(alg_signs_auc[a]) for a in ALG},
        "algorithm_mean_delta_signs_average_precision": {a: int(alg_signs_ap[a]) for a in ALG},
    },
    "H3_LABEL": label,
    "inferential_test": "NONE. PLAN 19.4 states the source study supports no inferential test for the "
                        "representation comparison and that none is registered; none was added. No p-value, "
                        "confidence interval or effect-size test for the representation contrast exists.",
    "direction_definition": DIRECTION,
    "evidence": ev,
}
io.open(os.path.join(OUT, "audit", "E19_H3_VERDICT.json"), 'w', encoding='utf-8').write(
    json.dumps(verdict, indent=2, ensure_ascii=False))

print("\n" + "=" * 100)
print("H3 LABEL (PLAN 19.4 pre-specified): %s" % label)
print("=" * 100)
print("overall horizon  AUC mean %+.5f median %+.5f  %d+/%d-  |  AP mean %+.5f median %+.5f  %d+/%d-"
      % (auc_o["mean"], auc_o["median"], auc_o["n_positive"], auc_o["n_negative"],
         ap_o["mean"], ap_o["median"], ap_o["n_positive"], ap_o["n_negative"]))
print("64 matched cells AUC mean %+.5f median %+.5f  %d+/%d-  |  AP mean %+.5f median %+.5f  %d+/%d-"
      % (auc_c["mean"], auc_c["median"], auc_c["n_positive"], auc_c["n_negative"],
         ap_c["mean"], ap_c["median"], ap_c["n_positive"], ap_c["n_negative"]))
print("co-primary disagreement: %d/16 overall-horizon cells, %d/64 matched cells" % (dis_o, dis_c))
print("horizons where all four algorithms agree in sign: %d/8" % alg_agree)
print("\nstage 05 complete")
