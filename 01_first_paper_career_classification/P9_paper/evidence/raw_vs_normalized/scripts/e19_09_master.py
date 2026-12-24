# -*- coding: utf-8 -*-
"""E19 stage 09 - E19_FINDINGS.md and the self-contained E19_ARTICLE_MASTER.md."""
import io, json, os, sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8')
from e19_lib import md, signed, plain, write  # noqa: E402

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
OUT = os.path.join(ROOT, "research", "academic_research", "E19_RAW_VS_NORMALIZED")
T = os.path.join(OUT, "tables")
PREP = os.path.join(ROOT, "research", "academic_research", "E19_PREPARATION")

RAW_ROOT = "01075d5141587b274587cbe5fc5ebe3c87b9e6cb1a545c69fea7f6307960b4a5"
NRM_ROOT = "5b236cb66fb2f9d13eada19f9e6028d5bb938279d042494176e5fd65e071e10f"
RAW_MASTER_SHA = "4f35d636d0340ca8156e9aafb5f4cd839742abfde2f3b47bb79127e98e362320"
NRM_MASTER_SHA = "9bc7b7843f769f44764cc73290ccd55e1657039ab04f1a55ed7c16516362991a"
DATE = "2026-10-20"
POS = ["GK", "DEF", "MID", "FWD"]
HOR = ["RS1", "RS1_2", "RS1_3", "RS1_5"]
ALG = ["LOGREG", "RF", "XGB", "MLP"]

t = {f[:-4]: pd.read_csv(os.path.join(T, f)) for f in os.listdir(T) if f.endswith(".csv")}
HJ = json.load(io.open(os.path.join(OUT, "audit", "E19_H3_VERDICT.json"), encoding='utf-8'))
SJ = json.load(io.open(os.path.join(OUT, "audit", "E19_SHAP_SUMMARY.json"), encoding='utf-8'))
EJ = json.load(io.open(os.path.join(OUT, "audit", "E19_ERROR_SUMMARY.json"), encoding='utf-8'))
FJ = json.load(io.open(os.path.join(OUT, "audit", "E19_FEATURE_SUMMARY.json"), encoding='utf-8'))
VJ = json.load(io.open(os.path.join(OUT, "audit", "E19_VALIDATION.json"), encoding='utf-8'))
H2BJ = json.load(io.open(os.path.join(OUT, "supplementary", "H2B_SUPPLEMENTARY_SUMMARY.json"), encoding='utf-8'))
FP = pd.read_csv(os.path.join(OUT, "provenance", "FIGURE_PROVENANCE.csv"))
CW = pd.read_csv(os.path.join(PREP, "METRIC_HARMONIZATION_CROSSWALK.csv"))
G = pd.read_csv(os.path.join(OUT, "audit", "PRE_E19_GATES.csv"))

J1, J2, J2b = t["TABLE_J1_coprimary_matched_cells"], t["TABLE_J2_coprimary_overall_horizon"], t["TABLE_J2b_ap_baseline_and_lift"]
J3, J4, J4b, J5 = t["TABLE_J3_delta_summaries"], t["TABLE_J4_coprimary_agreement_cells"], t["TABLE_J4b_coprimary_agreement_overall"], t["TABLE_J5_direction_consistency"]
J6b, J7 = t["TABLE_J6b_cv_delta_summaries"], t["TABLE_J7_cv_vs_test_agreement"]
J9b, J10, J11, J11b = t["TABLE_J9b_perclass_delta_summaries"], t["TABLE_J10_algorithm_leaders"], t["TABLE_J11_feature_set_overlap"], t["TABLE_J11b_feature_unique_lists"]
J13, J14, J15 = t["TABLE_J13_correlation_pruning_differences"], t["TABLE_J14_configuration_comparison"], t["TABLE_J15_shap_cell_agreement"]
J17, J17b, J20, J21 = t["TABLE_J17_family_standing_by_position"], t["TABLE_J17b_family_standing_overall"], t["TABLE_J20_adv_vs_trad_contrast"], t["TABLE_J21_component_d_members"]
J29, J31b, J32, J33 = t["TABLE_J29_extreme_error_shapes"], t["TABLE_J31b_error_transitions_by_group"], t["TABLE_J32_recurring_hard_cases"], t["TABLE_J33_e17_side_by_side"]
TJ = t["TABLE_J_representation_comparison"]

LABEL = HJ["H3_LABEL"]
CE = HJ["criteria_evaluation"]
S4, S3 = signed(4), signed(3)
P4 = plain(4)


def blk(path):
    """mean/median/counts from the verdict evidence tree."""
    d = HJ["evidence"]
    for k in path:
        d = d[k]
    return d


auc_o, ap_o = blk(["overall_horizon", "roc_auc_strat"]), blk(["overall_horizon", "average_precision_strat"])
auc_c, ap_c = blk(["matched_cells", "roc_auc"]), blk(["matched_cells", "average_precision"])
agr_c = HJ["evidence"]["coprimary_agreement"]["matched_cells_64"]
agr_o = HJ["evidence"]["coprimary_agreement"]["overall_horizon_16"]


def summary_row(b):
    return "mean %s · median %s · range %s to %s · %d positive / %d zero / %d negative (%.1f%% positive)" % (
        S4(b["mean"]), S4(b["median"]), S4(b["min"]), S4(b["max"]),
        b["n_positive"], b["n_zero"], b["n_negative"], 100 * b["proportion_positive"])


# ---------- rendered appendix tables -------------------------------------------------
def pivot_delta(df, metric_col, metric, value="delta"):
    s = df[df[metric_col] == metric]
    p = s.pivot_table(index="horizon", columns="algorithm", values=value).reindex(HOR)[ALG]
    p = p.reset_index()
    return md(p, ["horizon"] + ALG, ["Horizon"] + ALG,
              fmt={a: S4 for a in ALG}, align={"horizon": "l"})


A_overall = md(
    J2.pivot_table(index=["horizon", "algorithm"], columns="canonical_metric_id",
                   values=["raw", "normalized", "delta"]).reset_index().pipe(lambda d: d),
    None) if False else None

ov = []
for h in HOR:
    for a in ALG:
        r = {"horizon": h, "algorithm": a}
        for c, lab in [("roc_auc_strat", "auc"), ("average_precision_strat", "ap"),
                       ("pooled_f1", "f1")]:
            x = J2[(J2.canonical_metric_id == c) & (J2.horizon == h) & (J2.algorithm == a)]
            r[lab + "_raw"], r[lab + "_nrm"], r[lab + "_d"] = float(x.raw.iloc[0]), float(x.normalized.iloc[0]), float(x.delta.iloc[0])
        b = J2b[(J2b.horizon == h) & (J2b.algorithm == a)]
        r["ap_base"] = float(b.raw_ap_baseline.iloc[0])
        ov.append(r)
OV = pd.DataFrame(ov)
A1 = md(OV, ["horizon", "algorithm", "auc_raw", "auc_nrm", "auc_d", "ap_raw", "ap_nrm", "ap_d",
             "ap_base", "f1_raw", "f1_nrm", "f1_d"],
        ["Horizon", "Algorithm", "AUC RAW", "AUC NORM", "Δ AUC", "AP RAW", "AP NORM", "Δ AP",
         "AP baseline", "F1 RAW", "F1 NORM", "Δ F1"],
        fmt={c: P4 for c in ["auc_raw", "auc_nrm", "ap_raw", "ap_nrm", "ap_base", "f1_raw", "f1_nrm"]}
            | {c: S4 for c in ["auc_d", "ap_d", "f1_d"]},
        align={"horizon": "l", "algorithm": "l"})

cells = []
for p in POS:
    for h in HOR:
        for a in ALG:
            r = {"position": p, "horizon": h, "algorithm": a}
            for m, lab in [("roc_auc", "auc"), ("average_precision", "ap")]:
                x = J1[(J1.metric == m) & (J1.position == p) & (J1.horizon == h) & (J1.algorithm == a)]
                r[lab + "_raw"], r[lab + "_nrm"], r[lab + "_d"] = float(x.raw.iloc[0]), float(x.normalized.iloc[0]), float(x.delta.iloc[0])
            ag = J4[(J4.position == p) & (J4.horizon == h) & (J4.algorithm == a)]
            r["agree"] = ag.agreement.iloc[0] if len(ag) else ""
            cells.append(r)
CELLS = pd.DataFrame(cells)
A2 = md(CELLS, ["position", "horizon", "algorithm", "auc_raw", "auc_nrm", "auc_d",
                "ap_raw", "ap_nrm", "ap_d", "agree"],
        ["Pos", "Horizon", "Algorithm", "AUC RAW", "AUC NORM", "Δ AUC", "AP RAW", "AP NORM",
         "Δ AP", "co-primary agreement"],
        fmt={c: P4 for c in ["auc_raw", "auc_nrm", "ap_raw", "ap_nrm"]}
            | {c: S4 for c in ["auc_d", "ap_d"]},
        align={"position": "l", "horizon": "l", "algorithm": "l", "agree": "l"})

A3 = md(J3, ["metric", "grouping", "group_value", "n", "mean_delta", "median_delta", "min_delta",
             "max_delta", "n_positive", "n_negative", "proportion_positive"],
        ["Metric", "Grouping", "Group", "n", "mean Δ", "median Δ", "min Δ", "max Δ", "+", "−", "prop +"],
        fmt={c: S4 for c in ["mean_delta", "median_delta", "min_delta", "max_delta"]}
            | {"proportion_positive": plain(3)},
        align={"metric": "l", "grouping": "l", "group_value": "l"})

A4 = md(J6b, ["metric", "grouping", "group_value", "n", "mean_delta", "median_delta",
              "n_positive", "n_negative"],
        ["CV metric", "Grouping", "Group", "n", "mean Δ", "median Δ", "+", "−"],
        fmt={c: S4 for c in ["mean_delta", "median_delta"]},
        align={"metric": "l", "grouping": "l", "group_value": "l"})

A5 = md(J9b[J9b.grouping == "ALL"], ["metric", "n", "mean_delta", "median_delta", "min_delta",
                                     "max_delta", "n_positive", "n_negative"],
        ["Metric (class)", "n", "mean Δ", "median Δ", "min Δ", "max Δ", "+", "−"],
        fmt={c: S4 for c in ["mean_delta", "median_delta", "min_delta", "max_delta"]},
        align={"metric": "l"})

J11 = J11.copy()
J11["identical_sets"] = (J11.jaccard >= 1.0)
A6 = md(J11, ["dataset_id", "raw_selected", "normalized_selected", "intersection", "union",
              "raw_only", "normalized_only", "jaccard", "identical_sets"],
        ["Dataset", "RAW k", "NORM k", "∩", "∪", "RAW-only", "NORM-only", "Jaccard", "identical"],
        fmt={"jaccard": plain(4)}, align={"dataset_id": "l", "identical_sets": "c"})

A6b = md(J11b, ["dataset_id", "feature", "family", "unique_to"],
         ["Dataset", "Feature", "Family", "Selected only by"],
         align={c: "l" for c in ["dataset_id", "feature", "family", "unique_to"]})

A7 = md(J15, ["position", "horizon", "algorithm", "n_shared_eligible", "top3_overlap",
              "top5_overlap", "spearman_rho_of_rank_percentiles", "rank1_identical"],
        ["Pos", "Horizon", "Algorithm", "features", "Top-3 ∩", "Top-5 ∩", "Spearman ρ", "rank-1 same"],
        fmt={"spearman_rho_of_rank_percentiles": plain(3)},
        align={"position": "l", "horizon": "l", "algorithm": "l", "rank1_identical": "c"})

A8 = md(J17b, ["family", "mean_raw", "mean_nrm", "delta_mean", "raw_rank", "normalized_rank",
               "rank_changed"],
        ["Family", "RAW mean pct", "NORM mean pct", "Δ", "RAW rank", "NORM rank", "rank changed"],
        fmt={"mean_raw": plain(4), "mean_nrm": plain(4), "delta_mean": S4,
             "raw_rank": lambda v: "%d" % v, "normalized_rank": lambda v: "%d" % v},
        align={"family": "l", "rank_changed": "c"})

A8b = md(J17.sort_values(["position", "family"]),
         ["position", "family", "mean_raw", "mean_nrm", "delta_mean", "raw_family_rank",
          "normalized_family_rank", "family_rank_changed", "midpoint_side_stable"],
         ["Pos", "Family", "RAW mean pct", "NORM mean pct", "Δ", "RAW rank", "NORM rank",
          "rank changed", "side stable"],
         fmt={"mean_raw": plain(4), "mean_nrm": plain(4), "delta_mean": S4,
              "raw_family_rank": lambda v: "%d" % v, "normalized_family_rank": lambda v: "%d" % v},
         align={"position": "l", "family": "l", "family_rank_changed": "c", "midpoint_side_stable": "c"})

A9 = md(J31b, ["grouping", "group_value", "n_player_cells", "correct_in_both",
               "raw_wrong_normalized_correct", "raw_correct_normalized_wrong",
               "wrong_in_both_same_class", "wrong_in_both_different_class", "net_change_in_correct"],
        ["Grouping", "Group", "player-cells", "correct in both", "RAW✗→NORM✓", "RAW✓→NORM✗",
         "wrong both, same class", "wrong both, diff class", "net Δ correct"],
        align={"grouping": "l", "group_value": "l"})

A10 = md(J33, ["metric_family", "dataset_id", "friedman_statistic_raw", "p_holm_adjusted_raw",
               "significant_at_0_05_raw", "friedman_statistic_nrm", "p_holm_adjusted_nrm",
               "significant_at_0_05_nrm", "significance_status"],
         ["Metric", "Dataset", "RAW Friedman", "RAW Holm p", "RAW sig.", "NORM Friedman",
          "NORM Holm p", "NORM sig.", "Side-by-side status"],
         fmt={"friedman_statistic_raw": plain(3), "friedman_statistic_nrm": plain(3),
              "p_holm_adjusted_raw": plain(4), "p_holm_adjusted_nrm": plain(4)},
         align={"metric_family": "l", "dataset_id": "l", "significance_status": "l",
                "significant_at_0_05_raw": "c", "significant_at_0_05_nrm": "c"})

A11 = md(J10, ["level", "key", "metric", "raw_leader", "normalized_leader", "leader_changed"],
         ["Level", "Key", "Metric", "RAW leader", "NORM leader", "changed"],
         align={c: "l" for c in ["level", "key", "metric", "raw_leader", "normalized_leader"]})

A12 = md(J5, ["canonical_metric_id", "horizon", "signs_by_algorithm", "all_four_agree",
              "mean_delta", "n_positive"],
         ["Metric", "Horizon", "signs by algorithm (LOGREG/RF/XGB/MLP)", "all four agree",
          "mean Δ", "# positive"],
         fmt={"mean_delta": S4},
         align={"canonical_metric_id": "l", "horizon": "l", "signs_by_algorithm": "l"})

A13 = md(J13, ["dataset_id", "feature_pair", "raw_decision", "raw_abs_r", "raw_removed",
               "normalized_decision", "normalized_abs_r", "normalized_removed", "decision_differs"],
         ["Dataset", "Correlated pair", "RAW decision", "RAW |r|", "RAW removed",
          "NORM decision", "NORM |r|", "NORM removed", "differs"],
         fmt={"raw_abs_r": plain(4), "normalized_abs_r": plain(4)},
         align={c: "l" for c in ["dataset_id", "feature_pair", "raw_decision", "raw_removed",
                                 "normalized_decision", "normalized_removed"]})

A14 = md(J20[J20.level.isin(["overall", "position", "horizon", "algorithm"])],
         ["level", "position", "horizon", "algorithm", "mean_diff_raw", "mean_diff_nrm",
          "delta_mean_diff", "direction_stable"],
         ["Level", "Pos", "Horizon", "Algorithm", "RAW ADV−TRAD", "NORM ADV−TRAD", "Δ", "sign stable"],
         fmt={"mean_diff_raw": S4, "mean_diff_nrm": S4, "delta_mean_diff": S4},
         align={"level": "l", "position": "l", "horizon": "l", "algorithm": "l", "direction_stable": "c"})

A15 = md(J29, ["position", "horizon", "algorithm", "shape", "n_cases_raw", "n_cases_nrm",
               "delta_n_cases", "n_test_raw", "n_test_identical"],
         ["Pos", "Horizon", "Algorithm", "Shape", "RAW cases", "NORM cases", "Δ", "n_test",
          "n_test identical"],
         align={"position": "l", "horizon": "l", "algorithm": "l", "shape": "c",
                "n_test_identical": "c"})

A16 = md(TJ, ["plan_19_3_level", "tier", "metric_identity", "metric_route", "source_stage",
              "n_paired_units", "mean_delta", "median_delta", "n_positive", "n_negative",
              "proportion_positive", "detail_table"],
         ["PLAN 19.3 level", "Tier", "Metric identity", "Route", "Source", "n", "mean Δ",
          "median Δ", "+", "−", "prop +", "Detail table"],
         fmt={"mean_delta": S4, "median_delta": S4, "proportion_positive": plain(3)},
         align={c: "l" for c in ["plan_19_3_level", "tier", "metric_identity", "metric_route",
                                 "source_stage", "detail_table"]})

CWMD = md(CW, ["mapping_id", "stage", "raw_metric_name", "normalized_metric_name",
               "canonical_metric_id", "metric_route", "required_transformation",
               "semantic_equivalence_class", "e19_pre_registered_use"],
          ["Mapping", "Stage", "RAW name", "NORMALIZED name", "Canonical id", "Route",
           "Transformation", "Equivalence class", "Pre-registered E19 use"],
          align={c: "l" for c in CW.columns})

FIGMD = md(FP, ["figure", "source_table", "what_it_shows"],
           ["Figure", "Source table(s)", "What it shows"],
           align={"figure": "l", "source_table": "l", "what_it_shows": "l"})

io.open(os.path.join(OUT, "audit", "_rendered_sections.json"), 'w', encoding='utf-8').write(
    json.dumps({"ok": True}, indent=1))
print("rendered all appendix tables")

# the generator writes the two documents from parts defined in e19_09_text.py
from e19_09_text import build_findings, build_master  # noqa: E402

ctx = dict(DATE=DATE, RAW_ROOT=RAW_ROOT, NRM_ROOT=NRM_ROOT, RAW_MASTER_SHA=RAW_MASTER_SHA,
           NRM_MASTER_SHA=NRM_MASTER_SHA, LABEL=LABEL, HJ=HJ, CE=CE, SJ=SJ, EJ=EJ, FJ=FJ,
           VJ=VJ, H2BJ=H2BJ, G=G, auc_o=auc_o, ap_o=ap_o, auc_c=auc_c, ap_c=ap_c,
           agr_c=agr_c, agr_o=agr_o, summary_row=summary_row,
           A1=A1, A2=A2, A3=A3, A4=A4, A5=A5, A6=A6, A6b=A6b, A7=A7, A8=A8, A8b=A8b,
           A9=A9, A10=A10, A11=A11, A12=A12, A13=A13, A14=A14, A15=A15, A16=A16,
           CWMD=CWMD, FIGMD=FIGMD, tables=t, J32=J32, J14=J14, J7=J7, J21=J21)

write(os.path.join(OUT, "E19_FINDINGS.md"), build_findings(ctx))
write(os.path.join(OUT, "E19_ARTICLE_MASTER.md"), build_master(ctx))
print("\nstage 09 complete")
