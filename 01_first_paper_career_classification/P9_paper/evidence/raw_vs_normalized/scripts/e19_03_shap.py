# -*- coding: utf-8 -*-
"""E19 stage 03 - explainability comparison, rank-based only (PLAN 19.3 'SHAP' row).

HARD RULE enforced here: raw SHAP magnitudes (`importance_sum`) are NEVER subtracted or
compared across representations. A SHAP magnitude is expressed in the units of the model's
own input space, and the two representations have different input scales, so a magnitude
difference carries no interpretable meaning. Only the eligibility-aware, within-cell rank
percentile (PLAN 17.3), Top-k incidence, Spearman rank agreement and the family-level
contrasts of PLAN 17.5 - all of which are scale-free - are compared.

Neither arm's H2 or H2B verdict is recomputed or changed here.

READ-ONLY on both freezes.  Usage: python -I e19_03_shap.py "<Final Data root>"
"""
import io, json, os, sys
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
RAW = os.path.join(ROOT, "research", "academic_research", "04_raw_E11_E18", "e18_freeze", "results")
NRM = os.path.join(ROOT, "sagi_pool", "SAGI_NORMALIZED_E10_E18", "e18_freeze", "results")
OUT = os.path.join(ROOT, "research", "academic_research", "E19_RAW_VS_NORMALIZED")
T = os.path.join(OUT, "tables")

POS = ["GK", "DEF", "MID", "FWD"]
HOR = ["RS1", "RS1_2", "RS1_3", "RS1_5"]
SHAP_ALG = ["RF", "XGB", "MLP"]
DIRECTION = "DELTA = NORMALIZED - RAW"
NOTE = "rank-percentile scale only; raw SHAP magnitudes are never compared across representations"


def sgn(x):
    if pd.isna(x):
        return "NA"
    return "+" if x > 0 else ("-" if x < 0 else "0")


cR = pd.read_csv(os.path.join(RAW, "shap", "shap_rank_within_cell.csv"))
cN = pd.read_csv(os.path.join(NRM, "shap", "shap_rank_within_cell.csv"))
for d in (cR, cN):
    d["cell"] = d.position + "_" + d.horizon + "_" + d.algorithm
print("per-cell rank rows: RAW %d, NORMALIZED %d; cells %d / %d"
      % (len(cR), len(cN), cR.cell.nunique(), cN.cell.nunique()))

# ------------------------------------------------------------------ 1. per-cell agreement
rows = []
for pos in POS:
    for hor in HOR:
        for alg in SHAP_ALG:
            cell = "%s_%s_%s" % (pos, hor, alg)
            a = cR[cR.cell == cell].set_index('feature')
            b = cN[cN.cell == cell].set_index('feature')
            shared = sorted(set(a.index) & set(b.index))
            t3a, t3b = set(a.nsmallest(3, 'rank').index), set(b.nsmallest(3, 'rank').index)
            t5a, t5b = set(a.nsmallest(5, 'rank').index), set(b.nsmallest(5, 'rank').index)
            if len(shared) >= 3:
                rho, p = spearmanr(a.loc[shared, 'percentile'].values, b.loc[shared, 'percentile'].values)
            else:
                rho, p = np.nan, np.nan
            rows.append({
                "position": pos, "horizon": hor, "algorithm": alg, "dataset_id": "%s_%s" % (pos, hor),
                "raw_n_cell": int(len(a)), "normalized_n_cell": int(len(b)),
                "n_shared_eligible": len(shared),
                "top3_overlap": len(t3a & t3b), "top3_jaccard": len(t3a & t3b) / len(t3a | t3b),
                "top5_overlap": len(t5a & t5b), "top5_jaccard": len(t5a & t5b) / len(t5a | t5b),
                "raw_top3": " | ".join(a.nsmallest(3, 'rank').index), "normalized_top3": " | ".join(b.nsmallest(3, 'rank').index),
                "raw_rank1": a.nsmallest(1, 'rank').index[0], "normalized_rank1": b.nsmallest(1, 'rank').index[0],
                "rank1_identical": a.nsmallest(1, 'rank').index[0] == b.nsmallest(1, 'rank').index[0],
                "spearman_rho_of_rank_percentiles": rho, "spearman_p_descriptive": p,
                "comparison_basis": NOTE, "direction_definition": DIRECTION})
S1 = pd.DataFrame(rows)
S1.to_csv(os.path.join(T, "TABLE_J15_shap_cell_agreement.csv"), index=False, encoding='utf-8')
print("TABLE_J15 %d cells; mean Top-3 overlap %.2f/3, mean Top-5 overlap %.2f/5, mean Spearman rho %.3f, rank-1 identical in %d/48"
      % (len(S1), S1.top3_overlap.mean(), S1.top5_overlap.mean(),
         S1.spearman_rho_of_rank_percentiles.mean(), int(S1.rank1_identical.sum())))

# ------------------------------------------------------------------ 2. per-feature pooled percentile
def pooled(d):
    g = d.groupby(['feature', 'family']).agg(
        mean_percentile=('percentile', 'mean'), median_percentile=('percentile', 'median'),
        n_eligible_cells=('percentile', 'size'), best_rank=('rank', 'min')).reset_index()
    t3 = d[d['rank'] <= 3].groupby('feature').size().rename('top3_count')
    t5 = d[d['rank'] <= 5].groupby('feature').size().rename('top5_count')
    return g.merge(t3, on='feature', how='left').merge(t5, on='feature', how='left').fillna({'top3_count': 0, 'top5_count': 0})


pR, pN = pooled(cR), pooled(cN)
m = pR.merge(pN, on=['feature', 'family'], how='outer', suffixes=('_raw', '_nrm'))
m["delta_mean_percentile"] = m.mean_percentile_nrm - m.mean_percentile_raw
m["sign"] = m.delta_mean_percentile.map(sgn)
m["delta_top3_count"] = m.top3_count_nrm - m.top3_count_raw
m["delta_top5_count"] = m.top5_count_nrm - m.top5_count_raw
m["delta_n_eligible_cells"] = m.n_eligible_cells_nrm - m.n_eligible_cells_raw
m["eligible_in_raw"] = m.mean_percentile_raw.notna()
m["eligible_in_normalized"] = m.mean_percentile_nrm.notna()
m["comparable_both_arms"] = m.eligible_in_raw & m.eligible_in_normalized
m["above_midpoint_raw"] = np.where(m.eligible_in_raw, m.mean_percentile_raw > 0.5, None)
m["above_midpoint_normalized"] = np.where(m.eligible_in_normalized, m.mean_percentile_nrm > 0.5, None)
m["midpoint_side_stable"] = np.where(m.comparable_both_arms,
                                     m.above_midpoint_raw == m.above_midpoint_normalized, None)
m["comparison_basis"] = NOTE
m["direction_definition"] = DIRECTION
m = m.sort_values("delta_mean_percentile")
m.to_csv(os.path.join(T, "TABLE_J16_shap_feature_percentiles.csv"), index=False, encoding='utf-8')
cmp_ = m[m.comparable_both_arms]
oneside = m[~m.comparable_both_arms]
print("TABLE_J16 %d features (%d comparable in both arms, %d eligible in one arm only: %s)"
      % (len(m), len(cmp_), len(oneside),
         "; ".join("%s -> %s only" % (r.feature, "NORMALIZED" if r.eligible_in_normalized else "RAW")
                   for r in oneside.itertuples())))
print("          midpoint side stable in %d/%d; largest gain %s (%+.3f), largest loss %s (%+.3f)"
      % (int((cmp_.midpoint_side_stable == True).sum()), len(cmp_),
         cmp_.iloc[-1].feature, cmp_.iloc[-1].delta_mean_percentile,
         cmp_.iloc[0].feature, cmp_.iloc[0].delta_mean_percentile))

# ------------------------------------------------------------------ 3. family x position standing
fR = pd.read_csv(os.path.join(RAW, "shap", "family_rank_percentile_summary.csv"))
fN = pd.read_csv(os.path.join(NRM, "shap", "family_rank_percentile_summary.csv"))
# COORDINATE-LABEL HARMONIZATION, recorded explicitly: the cross-position pooled scope is
# labelled `POOLED` in the RAW arm and `ALL` in the NORMALIZED arm. Same scope, same
# estimand, different label. The rename is deterministic and information-preserving in both
# directions; no value is altered.
POOLED_LABEL_MAP = {"ALL": "POOLED", "POOLED": "POOLED"}
fR["position"] = fR.position.astype(str).replace(POOLED_LABEL_MAP)
fN["position"] = fN.position.astype(str).replace(POOLED_LABEL_MAP)
print("coordinate-label harmonization applied: NORMALIZED scope label 'ALL' -> 'POOLED' "
      "(same cross-position pooled scope; rename only)")
k = ['family', 'position']
m2 = fR[k + ['mean', 'median', 'n_eligible_members']].merge(
    fN[k + ['mean', 'median', 'n_eligible_members']], on=k, how='outer', suffixes=('_raw', '_nrm'))
m2["delta_mean"] = m2.mean_nrm - m2.mean_raw
m2["delta_median"] = m2.median_nrm - m2.median_raw
m2["sign"] = m2.delta_mean.map(sgn)
m2["raw_above_midpoint"] = m2.mean_raw > 0.5
m2["normalized_above_midpoint"] = m2.mean_nrm > 0.5
m2["midpoint_side_stable"] = m2.raw_above_midpoint == m2.normalized_above_midpoint
m2["comparison_basis"] = NOTE
m2["direction_definition"] = DIRECTION
# within-arm family rank per position (1 = most prominent)
for col, tag in [("mean_raw", "raw_family_rank"), ("mean_nrm", "normalized_family_rank")]:
    m2[tag] = m2.groupby('position')[col].rank(ascending=False, method='min')
m2["family_rank_changed"] = m2.raw_family_rank != m2.normalized_family_rank
m2.to_csv(os.path.join(T, "TABLE_J17_family_standing_by_position.csv"), index=False, encoding='utf-8')
print("TABLE_J17 %d family x position rows; midpoint side stable in %d; family rank changed in %d"
      % (len(m2), int(m2.midpoint_side_stable.sum()), int(m2.family_rank_changed.sum())))

# overall (pooled across positions) family standing from the per-cell artefacts
def fam_overall(d):
    return d.groupby('family').percentile.agg(['mean', 'median', 'size']).rename(
        columns={'size': 'n_observations'})


oR, oN = fam_overall(cR), fam_overall(cN)
m2o = oR.join(oN, lsuffix='_raw', rsuffix='_nrm', how='outer').reset_index()
m2o["delta_mean"] = m2o.mean_nrm - m2o.mean_raw
m2o["sign"] = m2o.delta_mean.map(sgn)
m2o["raw_rank"] = m2o.mean_raw.rank(ascending=False, method='min')
m2o["normalized_rank"] = m2o.mean_nrm.rank(ascending=False, method='min')
m2o["rank_changed"] = m2o.raw_rank != m2o.normalized_rank
m2o["comparison_basis"] = NOTE
m2o["direction_definition"] = DIRECTION
m2o.to_csv(os.path.join(T, "TABLE_J17b_family_standing_overall.csv"), index=False, encoding='utf-8')
print("TABLE_J17b six-family landscape; rank changed for %d families" % int(m2o.rank_changed.sum()))

# ------------------------------------------------------------------ 4. family Top-k incidence
tR = pd.read_csv(os.path.join(RAW, "shap", "family_topk_frequency.csv"))
tN = pd.read_csv(os.path.join(NRM, "shap", "family_topk_frequency.csv"))
tR["position"] = tR.position.astype(str).replace(POOLED_LABEL_MAP)
tN["position"] = tN.position.astype(str).replace(POOLED_LABEL_MAP)
k = ['family', 'k', 'position']
cols = ['n_cells_eligible', 'n_cells_with_member_in_topk', 'rate_per_eligible_member']
m3 = tR[k + cols].merge(tN[k + cols], on=k, how='outer', suffixes=('_raw', '_nrm'))
m3["delta_rate_per_eligible_member"] = m3.rate_per_eligible_member_nrm - m3.rate_per_eligible_member_raw
m3["delta_n_cells_with_member_in_topk"] = m3.n_cells_with_member_in_topk_nrm - m3.n_cells_with_member_in_topk_raw
m3["sign"] = m3.delta_rate_per_eligible_member.map(sgn)
m3["comparison_basis"] = NOTE
m3["direction_definition"] = DIRECTION
m3.to_csv(os.path.join(T, "TABLE_J18_family_topk_incidence.csv"), index=False, encoding='utf-8')
print("TABLE_J18 %d family x k x position rows" % len(m3))

# ------------------------------------------------------------------ 5. family selection frequency
sfR = pd.read_csv(os.path.join(RAW, "shap", "family_selection_frequency.csv"))
sfN = pd.read_csv(os.path.join(NRM, "shap", "family_selection_frequency.csv"))
sfR["position"] = sfR.position.astype(str).replace(POOLED_LABEL_MAP)
sfN["position"] = sfN.position.astype(str).replace(POOLED_LABEL_MAP)
k = ['family', 'position']
cols = ['frac_eligible_retained', 'per_fold_retention_rate']
m4 = sfR[k + cols].merge(sfN[k + cols], on=k, how='outer', suffixes=('_raw', '_nrm'))
m4["delta_frac_eligible_retained"] = m4.frac_eligible_retained_nrm - m4.frac_eligible_retained_raw
m4["delta_per_fold_retention_rate"] = m4.per_fold_retention_rate_nrm - m4.per_fold_retention_rate_raw
m4["sign"] = m4.delta_frac_eligible_retained.map(sgn)
m4["direction_definition"] = DIRECTION
m4.to_csv(os.path.join(T, "TABLE_J19_family_selection_frequency.csv"), index=False, encoding='utf-8')
print("TABLE_J19 %d family x position selection-frequency rows" % len(m4))

# ------------------------------------------------------------------ 6. ADV vs TRAD contrast
avR = pd.read_csv(os.path.join(RAW, "shap", "advanced_vs_traditional_contrast.csv"))
avN = pd.read_csv(os.path.join(NRM, "shap", "advanced_vs_traditional_contrast.csv"))
k = ['level', 'position', 'horizon', 'algorithm']
for d in (avR, avN):
    for c in k:
        d[c] = d[c].fillna("ALL").astype(str)
m5 = avR[k + ['mean_diff', 'median_diff', 'sign', 'n_cells_used']].merge(
    avN[k + ['mean_diff', 'median_diff', 'sign', 'n_cells_used']], on=k, how='outer', suffixes=('_raw', '_nrm'))
m5["delta_mean_diff"] = m5.mean_diff_nrm - m5.mean_diff_raw
m5["direction_stable"] = (np.sign(m5.mean_diff_raw) == np.sign(m5.mean_diff_nrm))
m5["qualitative_change"] = np.where(m5.direction_stable, "stable",
                                    np.where(m5.mean_diff_raw.isna() | m5.mean_diff_nrm.isna(),
                                             "not comparable (level present in one arm only)", "SIGN REVERSES"))
m5["comparison_basis"] = "ADVANCED_PERFORMANCE minus TRADITIONAL_OUTPUT mean rank percentile (PLAN 17.5); " + NOTE
m5["direction_definition"] = DIRECTION
m5.to_csv(os.path.join(T, "TABLE_J20_adv_vs_trad_contrast.csv"), index=False, encoding='utf-8')
both = m5.dropna(subset=['mean_diff_raw', 'mean_diff_nrm'])
print("TABLE_J20 %d contrast levels (%d comparable on both sides); sign stable %d, reverses %d"
      % (len(m5), len(both), int(both.direction_stable.sum()), int((~both.direction_stable).sum())))

# ------------------------------------------------------------------ 7. Component D members
cdm = pd.read_csv(os.path.join(NRM, "shap", "component_d_members.csv"))
CD = list(cdm.feature)
sub = m[m.feature.isin(CD)][['feature', 'family', 'mean_percentile_raw', 'mean_percentile_nrm',
                             'delta_mean_percentile', 'sign', 'n_eligible_cells_raw', 'n_eligible_cells_nrm',
                             'top3_count_raw', 'top3_count_nrm', 'top5_count_raw', 'top5_count_nrm',
                             'above_midpoint_raw', 'above_midpoint_normalized', 'midpoint_side_stable',
                             'comparable_both_arms']].copy()
sub = sub.merge(cdm[['feature', 'sub_domain', 'prominent']].rename(
    columns={'prominent': 'normalized_arm_prominent_flag'}), on='feature', how='left')
sub["membership_source"] = "NORMALIZED arm component_d_members.csv (the RAW arm persists its Component D evidence in H2_FINDINGS.md, not as a frozen member table); membership itself is representation-independent"
sub["comparison_basis"] = NOTE
sub["direction_definition"] = DIRECTION
sub = sub.sort_values("delta_mean_percentile")
sub.to_csv(os.path.join(T, "TABLE_J21_component_d_members.csv"), index=False, encoding='utf-8')
print("TABLE_J21 %d Component D members; midpoint side stable in %d; mean delta %+.4f"
      % (len(sub), int((sub.midpoint_side_stable == True).sum()), sub.delta_mean_percentile.mean()))

# ------------------------------------------------------------------ 8. family member detail, by family
for fm, fname in [("ADVANCED_PERFORMANCE", "TABLE_J22_advanced_members.csv"),
                  ("DEVELOPMENT_TREND", "TABLE_J23_development_members.csv"),
                  ("MARKET_VALUATION", "TABLE_J24_market_members.csv"),
                  ("TRADITIONAL_OUTPUT", "TABLE_J25_traditional_members.csv"),
                  ("CONTEXT_EXPOSURE", "TABLE_J26_context_members.csv"),
                  ("PHYSICAL_DEMOGRAPHIC", "TABLE_J27_physical_members.csv")]:
    s = m[m.family == fm].copy().sort_values("delta_mean_percentile")
    s.to_csv(os.path.join(T, fname), index=False, encoding='utf-8')
    print("  %-22s %2d members; mean delta %+.4f; midpoint side stable %d/%d comparable"
          % (fm, len(s), s.delta_mean_percentile.mean(),
             int((s.midpoint_side_stable == True).sum()), int(s.comparable_both_arms.sum())))

# ------------------------------------------------------------------ 9. within-position feature ranks
rpR = pd.read_csv(os.path.join(RAW, "shap", "shap_rank_within_position.csv"))
rpN = pd.read_csv(os.path.join(NRM, "shap", "shap_rank_within_position.csv"))
k = ['position', 'algorithm', 'feature', 'family']
m6 = rpR[k + ['mean_percentile', 'n_eligible_cells']].merge(
    rpN[k + ['mean_percentile', 'n_eligible_cells']], on=k, how='outer', suffixes=('_raw', '_nrm'))
m6["delta_mean_percentile"] = m6.mean_percentile_nrm - m6.mean_percentile_raw
m6["sign"] = m6.delta_mean_percentile.map(sgn)
m6["comparison_basis"] = "PLAN 17.5 perspective 1 (within a position, per algorithm); " + NOTE
m6["direction_definition"] = DIRECTION
m6.to_csv(os.path.join(T, "TABLE_J28_within_position_feature_ranks.csv"), index=False, encoding='utf-8')
print("TABLE_J28 %d position x algorithm x feature rows" % len(m6))

summary = {
    "comparison_basis": NOTE,
    "magnitude_subtraction_performed": False,
    "per_cell": {"n_cells": int(len(S1)),
                 "mean_top3_overlap_of_3": float(S1.top3_overlap.mean()),
                 "mean_top5_overlap_of_5": float(S1.top5_overlap.mean()),
                 "mean_spearman_rho": float(S1.spearman_rho_of_rank_percentiles.mean()),
                 "median_spearman_rho": float(S1.spearman_rho_of_rank_percentiles.median()),
                 "min_spearman_rho": float(S1.spearman_rho_of_rank_percentiles.min()),
                 "max_spearman_rho": float(S1.spearman_rho_of_rank_percentiles.max()),
                 "rank1_identical_cells": int(S1.rank1_identical.sum())},
    "features": {"n_features": int(len(m)),
                 "n_comparable_both_arms": int(m.comparable_both_arms.sum()),
                 "n_eligible_one_arm_only": int((~m.comparable_both_arms).sum()),
                 "eligible_one_arm_only": [
                     {"feature": r.feature, "arm": ("NORMALIZED" if r.eligible_in_normalized else "RAW")}
                     for r in m[~m.comparable_both_arms].itertuples()],
                 "midpoint_side_stable": int((m.midpoint_side_stable == True).sum()),
                 "mean_abs_delta_percentile": float(m.delta_mean_percentile.abs().mean())},
    "families": {"n_family_position_rows": int(len(m2)),
                 "midpoint_side_stable": int(m2.midpoint_side_stable.sum()),
                 "family_rank_changed": int(m2.family_rank_changed.sum()),
                 "overall_rank_changed": int(m2o.rank_changed.sum())},
    "adv_vs_trad": {"levels_comparable": int(len(both)),
                    "sign_stable": int(both.direction_stable.sum()),
                    "sign_reverses": int((~both.direction_stable).sum())},
    "component_d": {"n_members": int(len(sub)),
                    "midpoint_side_stable": int((sub.midpoint_side_stable == True).sum()),
                    "mean_delta": float(sub.delta_mean_percentile.mean())},
    "coordinate_label_harmonization": "cross-position pooled scope: RAW label 'POOLED' == NORMALIZED label 'ALL'; rename only, no value altered",
    "direction_definition": DIRECTION,
}
io.open(os.path.join(OUT, "audit", "E19_SHAP_SUMMARY.json"), 'w', encoding='utf-8').write(
    json.dumps(summary, indent=2, ensure_ascii=False))
print("\nstage 03 complete")
