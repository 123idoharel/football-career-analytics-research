# -*- coding: utf-8 -*-
"""E19 stage 02 - selected features, selection stability, correlation pruning, configurations.

Descriptive mechanism-level comparison (PLAN 19.3 rows 'Selected features' and
'Configurations'). No causal interpretation of predictive differences is drawn here.

READ-ONLY on both freezes.  Usage: python -I e19_02_features.py "<Final Data root>"
"""
import io, json, os, sys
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
DIRECTION = "DELTA = NORMALIZED - RAW"

fam = pd.read_csv(os.path.join(RAW, "shap", "feature_family_map.csv"))[["feature", "family"]]
famN = pd.read_csv(os.path.join(NRM, "shap", "feature_family_map.csv"))[["feature", "family"]]
assert fam.sort_values("feature").reset_index(drop=True).equals(famN.sort_values("feature").reset_index(drop=True)), \
    "the frozen feature-family map must be identical in both arms"
FAM = dict(zip(fam.feature, fam.family))
print("shared frozen family map: %d features, %d families" % (len(FAM), fam.family.nunique()))

fsR = pd.read_csv(os.path.join(RAW, "feature_sets", "final_feature_sets.csv"))
fsN = pd.read_csv(os.path.join(NRM, "feature_sets", "final_feature_sets.csv"))
SR = {d: set(fsR[fsR.dataset_id == d].feature) for d in DATASETS}
SN = {d: set(fsN[fsN.dataset_id == d].feature) for d in DATASETS}

# ------------------------------------------------------------------ per-dataset overlap
rows, uniq = [], []
for d in DATASETS:
    a, b = SR[d], SN[d]
    inter, ro, no = a & b, a - b, b - a
    jac = len(inter) / len(a | b) if (a | b) else np.nan
    rows.append({"dataset_id": d, "position": d.split('_', 1)[0], "horizon": d.split('_', 1)[1],
                 "raw_selected": len(a), "normalized_selected": len(b),
                 "delta_selected_count": len(b) - len(a),
                 "intersection": len(inter), "raw_only": len(ro), "normalized_only": len(no),
                 "union": len(a | b), "jaccard": jac,
                 "raw_only_features": " | ".join(sorted(ro)),
                 "normalized_only_features": " | ".join(sorted(no)),
                 "direction_definition": DIRECTION,
                 "raw_source": "04_raw_E11_E18/e18_freeze/results/feature_sets/final_feature_sets.csv",
                 "normalized_source": "SAGI_NORMALIZED_E10_E18/e18_freeze/results/feature_sets/final_feature_sets.csv"})
    for f in sorted(ro):
        uniq.append({"dataset_id": d, "position": d.split('_', 1)[0], "horizon": d.split('_', 1)[1],
                     "feature": f, "family": FAM.get(f, "UNMAPPED"), "unique_to": "RAW"})
    for f in sorted(no):
        uniq.append({"dataset_id": d, "position": d.split('_', 1)[0], "horizon": d.split('_', 1)[1],
                     "feature": f, "family": FAM.get(f, "UNMAPPED"), "unique_to": "NORMALIZED"})
F1 = pd.DataFrame(rows)
F1.to_csv(os.path.join(T, "TABLE_J11_feature_set_overlap.csv"), index=False, encoding='utf-8')
F2 = pd.DataFrame(uniq)
F2["source_stage"] = "E07 feature selection (frozen)"
F2["raw_source"] = "04_raw_E11_E18/e18_freeze/results/tables/TABLE_C_selected_features.csv"
F2["normalized_source"] = "SAGI_NORMALIZED_E10_E18/e18_freeze/results/tables/TABLE_C_selected_features.csv"
F2["comparison_basis"] = "set membership of the final selected feature set per dataset; a feature is listed once per dataset where exactly one representation selects it"
F2["direction_definition"] = "selected_by = the representation that selected the feature; no signed delta applies"
F2.to_csv(os.path.join(T, "TABLE_J11b_feature_unique_lists.csv"), index=False, encoding='utf-8')
print("TABLE_J11  %d datasets; mean Jaccard %.4f (min %.4f %s, max %.4f %s)"
      % (len(F1), F1.jaccard.mean(), F1.jaccard.min(), F1.loc[F1.jaccard.idxmin(), 'dataset_id'],
         F1.jaccard.max(), F1.loc[F1.jaccard.idxmax(), 'dataset_id']))
print("TABLE_J11b %d representation-unique selections (RAW-only %d, NORMALIZED-only %d)"
      % (len(F2), int((F2.unique_to == 'RAW').sum()), int((F2.unique_to == 'NORMALIZED').sum())))

# ------------------------------------------------------------------ by position / horizon
rows = []
for name, seq, col in [("position", POS, "position"), ("horizon", HOR, "horizon")]:
    for v in seq:
        s = F1[F1[col] == v]
        ra = set().union(*[SR[d] for d in s.dataset_id])
        na = set().union(*[SN[d] for d in s.dataset_id])
        rows.append({"grouping": name, "group_value": v,
                     "raw_selected_total": int(s.raw_selected.sum()),
                     "normalized_selected_total": int(s.normalized_selected.sum()),
                     "delta_selected_total": int(s.normalized_selected.sum() - s.raw_selected.sum()),
                     "mean_jaccard": float(s.jaccard.mean()),
                     "raw_only_total": int(s.raw_only.sum()), "normalized_only_total": int(s.normalized_only.sum()),
                     "distinct_features_raw": len(ra), "distinct_features_normalized": len(na),
                     "distinct_intersection": len(ra & na), "distinct_jaccard": len(ra & na) / len(ra | na),
                     "direction_definition": DIRECTION})
F3 = pd.DataFrame(rows)
F3.to_csv(os.path.join(T, "TABLE_J11c_feature_overlap_by_group.csv"), index=False, encoding='utf-8')
print("TABLE_J11c %d grouped rows" % len(F3))

# ------------------------------------------------------------------ family composition
rows = []
fams = sorted(set(FAM.values()))
for d in DATASETS:
    for fm in fams:
        a = sum(1 for f in SR[d] if FAM.get(f) == fm)
        b = sum(1 for f in SN[d] if FAM.get(f) == fm)
        if a == 0 and b == 0:
            continue
        rows.append({"dataset_id": d, "position": d.split('_', 1)[0], "horizon": d.split('_', 1)[1],
                     "family": fm, "raw_members_selected": a, "normalized_members_selected": b,
                     "delta": b - a, "sign": "+" if b > a else ("-" if b < a else "0"),
                     "direction_definition": DIRECTION})
F4 = pd.DataFrame(rows)
F4.to_csv(os.path.join(T, "TABLE_J11d_family_composition_of_final_sets.csv"), index=False, encoding='utf-8')
agg = F4.groupby('family')[['raw_members_selected', 'normalized_members_selected']].sum()
agg['delta'] = agg.normalized_members_selected - agg.raw_members_selected
agg = agg.reset_index()
agg["source_stage"] = "E07 feature selection (frozen) x the shared frozen feature-family map"
agg["raw_source"] = "04_raw_E11_E18/e18_freeze/results/tables/TABLE_C_selected_features.csv"
agg["normalized_source"] = "SAGI_NORMALIZED_E10_E18/e18_freeze/results/tables/TABLE_C_selected_features.csv"
agg["comparison_basis"] = "count of selected features per family, summed over the 16 datasets; the family map is byte-identical in both arms (65 features, 6 families, taxonomy v2)"
agg["direction_definition"] = "DELTA = NORMALIZED - RAW"
agg.to_csv(os.path.join(T, "TABLE_J11e_family_composition_totals.csv"), index=False, encoding='utf-8')
print("TABLE_J11d/e family composition; totals delta = %s" % agg.delta.to_dict())

# ------------------------------------------------------------------ selection stability
stR = pd.read_csv(os.path.join(RAW, "feature_sets", "feature_selection_stability.csv"))
stN = pd.read_csv(os.path.join(NRM, "feature_sets", "feature_selection_stability.csv"))
k = ["dataset_id", "feature"]
m = stR[k + ["n_folds_eligible", "n_survived_anova", "n_survived_corr", "n_retained", "frac_retained", "mean_F"]].merge(
    stN[k + ["n_folds_eligible", "n_survived_anova", "n_survived_corr", "n_retained", "frac_retained", "mean_F"]],
    on=k, suffixes=("_raw", "_nrm"))
m["delta_frac_retained"] = m.frac_retained_nrm - m.frac_retained_raw
m["delta_n_survived_anova"] = m.n_survived_anova_nrm - m.n_survived_anova_raw
m["delta_mean_F"] = m.mean_F_nrm - m.mean_F_raw
m["family"] = m.feature.map(FAM)
m["position"] = m.dataset_id.str.split('_').str[0]
m["horizon"] = m.dataset_id.str.replace(r'^[A-Z]+_', '', regex=True)
m["direction_definition"] = DIRECTION
m.to_csv(os.path.join(T, "TABLE_J12_selection_stability_comparison.csv"), index=False, encoding='utf-8')
print("TABLE_J12  %d feature x dataset stability rows; mean |delta frac_retained| = %.4f; identical retention in %d rows"
      % (len(m), m.delta_frac_retained.abs().mean(), int((m.delta_frac_retained == 0).sum())))

# ------------------------------------------------------------------ correlation pruning
cdR = pd.read_csv(os.path.join(RAW, "feature_sets", "correlation_decisions.csv"))
cdN = pd.read_csv(os.path.join(NRM, "feature_sets", "correlation_decisions.csv"))


def norm_pair(a, b):
    return " ~ ".join(sorted([str(a), str(b)]))


cdR["pair"] = [norm_pair(a, b) for a, b in zip(cdR.feature_a, cdR.feature_b)]
cdN["pair"] = [norm_pair(a, b) for a, b in zip(cdN.feature_a, cdN.feature_b)]
rows = []
keys = sorted(set(zip(cdR.dataset_id, cdR.pair)) | set(zip(cdN.dataset_id, cdN.pair)))
for ds, pair in keys:
    r = cdR[(cdR.dataset_id == ds) & (cdR.pair == pair)]
    n = cdN[(cdN.dataset_id == ds) & (cdN.pair == pair)]
    fa, fb = pair.split(" ~ ")
    rows.append({
        "dataset_id": ds, "position": ds.split('_', 1)[0], "horizon": ds.split('_', 1)[1],
        "feature_pair": pair, "family_a": FAM.get(fa, "UNMAPPED"), "family_b": FAM.get(fb, "UNMAPPED"),
        "raw_decision": ("prune |r|=%.4f: retained %s, removed %s" % (float(r.abs_r.iloc[0]), r.retained.iloc[0], r.removed.iloc[0])) if len(r) else "no pruning decision (|r| <= 0.90)",
        "normalized_decision": ("prune |r|=%.4f: retained %s, removed %s" % (float(n.abs_r.iloc[0]), n.retained.iloc[0], n.removed.iloc[0])) if len(n) else "no pruning decision (|r| <= 0.90)",
        "raw_abs_r": float(r.abs_r.iloc[0]) if len(r) else np.nan,
        "normalized_abs_r": float(n.abs_r.iloc[0]) if len(n) else np.nan,
        "raw_retained": r.retained.iloc[0] if len(r) else "", "raw_removed": r.removed.iloc[0] if len(r) else "",
        "normalized_retained": n.retained.iloc[0] if len(n) else "", "normalized_removed": n.removed.iloc[0] if len(n) else "",
        "decision_differs": not (len(r) and len(n) and r.retained.iloc[0] == n.retained.iloc[0] and r.removed.iloc[0] == n.removed.iloc[0]),
        "final_sets_differ_for_this_dataset": bool(SR[ds] != SN[ds]),
        "pair_members_in_raw_final_set": "|".join(sorted([f for f in (fa, fb) if f in SR[ds]])),
        "pair_members_in_normalized_final_set": "|".join(sorted([f for f in (fa, fb) if f in SN[ds]])),
    })
F5 = pd.DataFrame(rows)
F5["source_stage"] = "E06 correlation pruning (frozen)"
F5["raw_source"] = "04_raw_E11_E18/e18_freeze/results/audit/correlation_pruning.csv"
F5["normalized_source"] = "SAGI_NORMALIZED_E10_E18/e18_freeze/results/audit/correlation_pruning.csv"
F5["comparison_basis"] = "per correlated feature pair, which member each representation pruned and at what |r|; the pruning rule and threshold are identical in both arms"
F5["direction_definition"] = "descriptive mechanism-level comparison; no signed performance delta and no causal reading"
F5.to_csv(os.path.join(T, "TABLE_J13_correlation_pruning_differences.csv"), index=False, encoding='utf-8')
print("TABLE_J13  %d pruning decisions across both arms (RAW %d, NORMALIZED %d); %d differ"
      % (len(F5), len(cdR), len(cdN), int(F5.decision_differs.sum())))

# ------------------------------------------------------------------ configurations
cR = pd.read_csv(os.path.join(RAW, "configurations", "final_configurations.csv"))
cN = pd.read_csv(os.path.join(NRM, "configurations", "final_configurations.csv"))
cols = ["dataset_id", "algorithm", "config_id", "grid_position", "imbalance", "hyperparameters",
        "inner_score", "n_tied_at_top", "tie_break_applied", "n_selected", "feature_set_sha"]
m = cR[cols].merge(cN[cols], on=["dataset_id", "algorithm"], suffixes=("_raw", "_nrm"))
m["position"] = m.dataset_id.str.split('_').str[0]
m["horizon"] = m.dataset_id.str.replace(r'^[A-Z]+_', '', regex=True)
m["same_config_id"] = m.config_id_raw == m.config_id_nrm
m["same_imbalance_arm"] = m.imbalance_raw == m.imbalance_nrm
m["same_hyperparameters"] = m.hyperparameters_raw == m.hyperparameters_nrm
m["delta_inner_score"] = m.inner_score_nrm.astype(float) - m.inner_score_raw.astype(float)
m["delta_n_selected"] = m.n_selected_nrm.astype(int) - m.n_selected_raw.astype(int)
m["feature_set_sha_identical"] = m.feature_set_sha_raw == m.feature_set_sha_nrm
m["direction_definition"] = DIRECTION
m.to_csv(os.path.join(T, "TABLE_J14_configuration_comparison.csv"), index=False, encoding='utf-8')
print("TABLE_J14  %d cells; identical config_id %d/64, identical imbalance arm %d/64, identical hyperparameters %d/64, identical feature_set_sha %d/64"
      % (len(m), int(m.same_config_id.sum()), int(m.same_imbalance_arm.sum()),
         int(m.same_hyperparameters.sum()), int(m.feature_set_sha_identical.sum())))

summary = {
    "mean_jaccard_64_datasets": float(F1.jaccard.mean()),
    "median_jaccard": float(F1.jaccard.median()),
    "min_jaccard": {"dataset": F1.loc[F1.jaccard.idxmin(), "dataset_id"], "value": float(F1.jaccard.min())},
    "max_jaccard": {"dataset": F1.loc[F1.jaccard.idxmax(), "dataset_id"], "value": float(F1.jaccard.max())},
    "raw_selected_total": int(F1.raw_selected.sum()),
    "normalized_selected_total": int(F1.normalized_selected.sum()),
    "raw_only_total": int(F1.raw_only.sum()),
    "normalized_only_total": int(F1.normalized_only.sum()),
    "n_datasets_with_identical_final_set": int((F1.jaccard == 1.0).sum()),
    "configuration_agreement": {
        "same_config_id": int(m.same_config_id.sum()),
        "same_imbalance_arm": int(m.same_imbalance_arm.sum()),
        "same_hyperparameters": int(m.same_hyperparameters.sum()),
        "identical_feature_set_sha": int(m.feature_set_sha_identical.sum()),
        "n_cells": int(len(m)),
    },
    "pruning": {"raw_decisions": int(len(cdR)), "normalized_decisions": int(len(cdN)),
                "pairs_considered": int(len(F5)), "pairs_whose_decision_differs": int(F5.decision_differs.sum())},
    "direction_definition": DIRECTION,
}
io.open(os.path.join(OUT, "audit", "E19_FEATURE_SUMMARY.json"), 'w', encoding='utf-8').write(
    json.dumps(summary, indent=2, ensure_ascii=False))
print("\nstage 02 complete")
