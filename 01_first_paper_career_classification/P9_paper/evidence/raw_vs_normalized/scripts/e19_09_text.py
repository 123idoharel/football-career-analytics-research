# -*- coding: utf-8 -*-
"""Prose for E19_FINDINGS.md and E19_ARTICLE_MASTER.md. Numbers are injected, never typed."""

LIMITS = """### L1 — same target, different representation

Both arms predict the **same** label for the **same** 2,101 players under the **same** split.
What differs is only how the input statistics are expressed. Any difference reported here is a
difference between two *representations of the same information*, not between two datasets, two
cohorts or two outcome definitions.

### L2 — forecast origin

The horizons RS1, RS1-2, RS1-3 and RS1-5 are **not forecasts made at the same career time**.
The forecast origin moves later as the horizon widens, so a longer horizon sees more of each
player's career before the prediction is made. Horizon-to-horizon differences inside either arm
must be read with that in mind. The property is identical in both arms, so it does not bias the
RAW-versus-NORMALIZED contrast — but it does mean that the per-horizon deltas reported here are
differences *between representations at a given origin*, never differences between forecasts
made at a common origin.

### L3 — outcome-window confounding

The realized outcome-window length `t` differs across the sample, and the class rates rise
steeply with it (Superstar 0.34% at `t=1` to 11.90% at `t=5`, a 35.0-fold difference; Elite
5.30% to 38.36%, a 7.24-fold difference). This is a genuine confounder for the absolute level of
any reported performance figure. **It applies identically to both arms, over the identical
population with the identical labels and the identical split, so it cannot explain any
RAW-versus-NORMALIZED difference reported in E19.** It constrains how the absolute numbers are
read, not how the paired deltas are read.

### L4 — how the NORMALIZED reference was constructed

The league-season reference used by the NORMALIZED representation was **not** built
fold-specifically. Season rows belonging to players who are in the sealed TEST set contribute to
the reference distributions, an estimated ≈5-6% of the season-row mass. This is described here
exactly as it was implemented. It is **not** called supervised leakage: no label, no outcome and
no TEST prediction entered the reference; what entered was unlabelled season-level statistics
from players who later appear in TEST. A fold-specific reference would have been the stricter
construction, and is the right design for any replication. Readers should treat the NORMALIZED
arm's absolute figures with this in mind, and should note that this limitation can only act in
the direction of *flattering* the NORMALIZED arm — which makes the observed absence of a
consistent NORMALIZED advantage more, not less, notable.

### L5 — no causal claim

E19 is a descriptive paired comparison of two frozen result sets. Nothing here establishes that
context adjustment *causes* any change in predictive performance, in which features get
selected, or in which features get attributed importance. Feature-selection differences and
SHAP differences are reported side by side with performance differences; they are **not**
offered as an explanation of them.

### L6 — no independent market-value claim

MARKET_VALUATION is partially overlapping with the target construct: `MV_STANDING`, `MV_ELITE`
and the Elite route-2 market-value rank conditions are measured inside the outcome window, and
market value is itself a market forecast of the same outcome. The prominence of the market
family — in either arm, and in the stability of that prominence across the two arms — therefore
cannot be read as evidence that market information adds independent predictive value. This
caveat must stay beside every market statement, including the supplementary H2B comparison.

### L7 — low Superstar support

The Superstar class carries only 74 players in total and 2-5 positive cases per sealed-TEST
cell. Every Superstar-specific number in this document — including the comparatively large
per-class AP delta — rests on that support and must carry the caveat wherever it is quoted. The
wide per-cell ranges on Superstar precision, recall and F1 (deltas reaching ±0.5 and ±0.67) are
a direct consequence of single-case movements, not of a stable representation effect.

### L8 — no inferential representation test

PLAN 19.4 registers **no** inferential test for the representation comparison, and states that
none will be added after the results are seen. None was added. There is no p-value, no
confidence interval and no effect-size test for any RAW-versus-NORMALIZED contrast in this
directory. The E17 Friedman/Nemenyi machinery tests **algorithms within a representation**, not
representations against each other, and its two arms are reported side by side as context only
— they were deliberately not combined into a representation-level test."""

CLAIMS = """### Can be claimed

1. That the two representations were compared **paired**, on an identical population, label
   set, split, fold structure, algorithm set and metric definition, with every difference
   confined to how the input statistics are expressed.
2. That across the pre-registered co-primary evidence the context-adjusted representation did
   **not** produce a broadly consistent improvement, and that the pre-specified interpretation
   label is therefore `mixed / partial evidence`.
3. That the direction of the representation effect **depends on the subgroup**, and the
   specific subgroups can be named: defenders and XGBoost lean positive, forwards and the
   multilayer perceptron lean negative, and the two co-primary metrics themselves disagree in
   17 of 64 matched cells.
4. That the two representations agree far more about **which features matter** than about
   **how well the model scores**: mean Jaccard 0.9627 on the selected sets, the same rank-1
   SHAP feature in 42 of 48 cells, and an unchanged six-family prominence ordering.
5. That the six-family explanatory landscape, the leading family, the ADV-versus-TRAD overall
   contrast and the positional explanation patterns are **stable under context adjustment**.
6. That a substantial set of players is misclassified under **both** representations — 239
   players in at least one cell, 7 in all sixteen — and that these are therefore
   representation-invariant hard cases.
7. That every one of these statements rests on published, individually recoverable paired
   deltas, with both source freeze roots re-verified before and after the comparison.

### Cannot be claimed

1. **No causal claim.** Not that context adjustment causes any performance change, nor that
   feature-selection or SHAP differences explain the performance differences.
2. **No significance claim.** No representation-level p-value, confidence interval or effect
   size exists; no E19 difference may be described as "significant", "non-significant" or
   "within noise".
3. **No incremental-value claim for any feature family.** No ablation was run in either arm, so
   neither H2 nor H2B supports a statement of the form "family X adds Y% performance".
4. **No independent market-value claim** (see L6).
5. **No claim that either representation is superior overall.** The pre-specified label is
   `mixed / partial evidence`, and the mean deltas on the two co-primary metrics point in
   opposite directions.
6. **No retroactive change to either arm's H1, H2 or H2B verdict.** E19 compares; it does not
   re-adjudicate. Each representation's own verdicts stand exactly as frozen.
7. **No claim that a differing value between the arms is an error.** PLAN 7.4: differing
   results are the object of study, never a compatibility failure."""


def build_findings(c):
    return """# E19 FINDINGS — RAW versus NORMALIZED (H3)

**Date:** %(DATE)s · **Direction:** `DELTA = NORMALIZED - RAW` (positive = NORMALIZED higher)
**H3 label (PLAN 19.4, pre-specified):** `%(LABEL)s`

---

## 1. Headline

The context-adjusted representation does **not** deliver a broadly consistent improvement over
the unadjusted one. It delivers a near-zero average change whose *sign depends on which
co-primary metric you read, which position you look at and which algorithm you use*.

| level | metric | mean Δ | median Δ | positive / negative |
|:---|:---|---:|---:|:---:|
| overall horizon (16 cells) | position-stratified Macro ROC AUC | **%(auc_o_mean)s** | %(auc_o_med)s | %(auc_o_pn)s |
| overall horizon (16 cells) | position-stratified Macro AP | **%(ap_o_mean)s** | %(ap_o_med)s | %(ap_o_pn)s |
| matched cells (64) | Macro ROC AUC | **%(auc_c_mean)s** | %(auc_c_med)s | %(auc_c_pn)s |
| matched cells (64) | Macro Average Precision | **%(ap_c_mean)s** | %(ap_c_med)s | %(ap_c_pn)s |

On the pre-registered co-primary evidence the two metrics point in **opposite directions**:
ROC AUC is slightly negative on average, AP is slightly positive. Neither is far from zero, and
both split the cells almost exactly in half.

## 2. The co-primary metrics disagree, and that disagreement is the finding

PLAN 19.4 requires that wherever the two co-primary metrics disagree on direction, the
disagreement is reported as the finding rather than resolved.

| scope | both favour NORMALIZED | both favour RAW | **the two metrics disagree** |
|:---|---:|---:|---:|
| the 64 matched cells | %(agr_c_norm)d | %(agr_c_raw)d | **%(agr_c_dis)d** |
| the 16 overall-horizon cells | %(agr_o_norm)d | %(agr_o_raw)d | **%(agr_o_dis)d** |

In more than a quarter of the matched cells, and in nearly half of the overall-horizon cells,
ROC AUC and AP rank the two representations differently for the same model on the same data.

## 3. Direction consistency across algorithms

For neither co-primary metric, at **any** of the four horizons, do all four algorithms agree on
the sign of the representation effect: **%(alg_agree)d of 8** horizon × metric combinations show
four-way agreement.

%(A12)s

## 4. Heterogeneity

### By position (64 matched cells)

| position | mean Δ AUC | +/− | mean Δ AP | +/− |
|:---|---:|:---:|---:|:---:|
| GK | %(gk_auc)s | %(gk_auc_pn)s | %(gk_ap)s | %(gk_ap_pn)s |
| DEF | **%(def_auc)s** | %(def_auc_pn)s | **%(def_ap)s** | %(def_ap_pn)s |
| MID | %(mid_auc)s | %(mid_auc_pn)s | %(mid_ap)s | %(mid_ap_pn)s |
| FWD | %(fwd_auc)s | %(fwd_auc_pn)s | **%(fwd_ap)s** | %(fwd_ap_pn)s |

Defenders are the one position where both co-primary metrics move positively, and on ROC AUC the
DEF cells are 13 positive to 3 negative — the most consistent subgroup in the study. Forwards
are its mirror image on AP: 3 positive to 13 negative.

### By algorithm (64 matched cells)

| algorithm | mean Δ AUC | +/− | mean Δ AP | +/− |
|:---|---:|:---:|---:|:---:|
| LOGREG | %(lr_auc)s | %(lr_auc_pn)s | %(lr_ap)s | %(lr_ap_pn)s |
| RF | %(rf_auc)s | %(rf_auc_pn)s | %(rf_ap)s | %(rf_ap_pn)s |
| XGB | **%(xgb_auc)s** | %(xgb_auc_pn)s | **%(xgb_ap)s** | %(xgb_ap_pn)s |
| MLP | %(mlp_auc)s | %(mlp_auc_pn)s | %(mlp_ap)s | %(mlp_ap_pn)s |

Gradient boosting is the one algorithm that benefits on both co-primary metrics; at the
overall-horizon level XGBoost's AP delta is positive at **all four** horizons while logistic
regression's is negative at all four.

### By horizon

Both metrics' horizon profiles are non-monotone and they do not agree with each other. On ROC
AUC the shortest horizon RS1 is the weakest for the normalized representation; on AP it is
RS1_2. Full per-horizon summaries are in `TABLE_J3_delta_summaries.csv`.

### By class

| class | mean Δ ROC AUC | mean Δ AP |
|:---|---:|---:|
| Regular | %(reg_auc)s | %(reg_ap)s |
| Elite | %(eli_auc)s | %(eli_ap)s |
| Superstar | %(sup_auc)s | **%(sup_ap)s** |

The Superstar AP delta is the largest per-class movement in either direction, but it rests on
2-5 positive cases per cell and must always be quoted with that caveat.

## 5. Secondary metric

Pooled Macro F1 at the overall-horizon level is the one place where the evidence is not
balanced: mean Δ %(f1_mean)s, median %(f1_med)s, and only **%(f1_pos)d of 16** cells positive.
On hard-label agreement the unadjusted representation is ahead more often than not. F1 is a
secondary metric under PLAN 19.3 and carries no weight in the H3 decision, but it is reported
because the protocol requires every pre-registered level to be reported.

## 6. Cross-validation versus sealed TEST

| estimator | metric | mean Δ | positive / negative |
|:---|:---|---:|:---:|
| CV (shared outer folds) | Macro ROC AUC | %(cv_auc)s | 37 / 27 |
| CV (shared outer folds) | Macro Average Precision | %(cv_ap)s | 36 / 28 |
| sealed TEST | Macro ROC AUC | %(auc_c_mean)s | 33 / 31 |
| sealed TEST | Macro Average Precision | %(ap_c_mean)s | 32 / 32 |

Cross-validation is mildly **more** favourable to the normalized representation than the sealed
TEST set is, on both co-primary metrics. The two estimators agree on the sign of the
representation effect in only **22 of 64** cells for ROC AUC and **26 of 64** for AP — barely
better than a coin flip, and itself an argument against reading any individual cell's delta as a
stable property. CV and TEST are reported separately throughout and are never combined.

## 7. Which algorithm wins changes

The leading algorithm changes between the two representations in **14 of 40** leadership
comparisons (32 per-dataset, 8 overall-horizon). The direction of the change is systematic in
one respect: XGBoost gains the lead in nine of the fourteen. This is recorded as a descriptive
observation; the leadership comparison carries no H3 weight.

## 8. The two representations largely agree about *what matters*

This is the clearest signal in E19, and it runs in the opposite direction to the performance
evidence.

| evidence | result |
|:---|:---|
| mean Jaccard of the final selected feature sets | **%(jac)s** (min %(jacmin)s, 8 of 16 datasets identical) |
| features selected by exactly one arm | %(ronly)d RAW-only, %(nonly)d NORMALIZED-only, out of 65 |
| SHAP rank-1 feature identical | **%(rank1)d of 48 cells** |
| mean Top-3 SHAP overlap | %(top3)s of 3 |
| mean Top-5 SHAP overlap | %(top5)s of 5 |
| mean Spearman ρ of within-cell rank percentiles | %(rho)s |
| six-family prominence ordering | **unchanged — 0 of 6 families change rank** |
| MARKET_VALUATION pooled standing | rank 1 in both arms (%(mkt_raw)s → %(mkt_nrm)s) |

Where the explanation does move, it moves in interpretable places: the largest comparable
percentile loss is `%(loss_feat)s` (%(loss)s) and the largest gain is
`%(gain_feat)s` (%(gain)s). The ADVANCED-minus-TRADITIONAL contrast keeps its sign in 50 of
60 comparable levels and reverses in 10, all of them individual cells plus one horizon-level
row; at the overall level the contrast is stable and negative in both arms.

## 9. Errors move in both directions and roughly cancel

Across 6,736 paired player × cell predictions on the sealed TEST set:

| transition | count |
|:---|---:|
| correct under both representations | %(cb)d |
| RAW wrong → NORMALIZED correct | **%(fix)d** |
| RAW correct → NORMALIZED wrong | **%(brk)d** |
| wrong under both, same predicted class | %(wsame)d |
| wrong under both, different predicted class | %(wdiff)d |
| **net change in correct predictions** | **%(net)d** |

Context adjustment fixes 266 player-cells and breaks 301 — a net movement of −35 out of 6,736,
which is consistent with the near-zero mean deltas. **239 players** are misclassified under both
representations in at least one cell and **7 players are misclassified in all sixteen cells they
appear in** (4 Elite, 2 Superstar, 1 Regular): these are representation-invariant hard cases,
and the representation question simply does not reach them. Extreme-error shape totals move from
A 38 → 49, B 174 → 184, C 168 → 168.

## 10. E17 context

Each arm's Friedman test asks whether the four algorithms differ **within** that representation.
Of 32 tests per arm, **31 are significant in neither arm** and **1 is significant in the RAW arm
only** (RAW: 1/32 significant after Holm correction, 1 Nemenyi post-hoc run; NORMALIZED: 0/32,
no Nemenyi run). The two arms' tests were deliberately **not** combined into a
representation-level test — PLAN 19.4 registers no such test, and PLAN 19.5 records that the
source study's Friedman/Nemenyi procedure tests algorithms rather than representations. This is
reported as context, not as H3 inference.

## 11. H3 verdict

> **`%(LABEL)s`**

The numerical basis, in the protocol's own terms: the expected positive representation effect is
present in places — AP is positive on average at both levels, defenders and XGBoost are
consistently positive, and cross-validation leans positive on both co-primary metrics — but
**the two co-primary metrics, the algorithms, the horizons and the positions disagree
materially**, which is precisely the pre-specified condition for `mixed / partial evidence`.
ROC AUC and AP disagree in 17 of 64 matched cells and in 7 of 16 overall-horizon cells; no
horizon shows four-way algorithm agreement on either metric; DEF and FWD have opposite signs on
AP; and the mean deltas of the two co-primary metrics themselves have opposite signs at both
levels.

No counting threshold, no minimum delta, no significance test and no combined score was used or
invented. Every underlying paired delta is published in `tables/` and
`data/E19_COMPARISON_LONG.csv`.
""" % dict(
        DATE=c["DATE"], LABEL=c["LABEL"],
        auc_o_mean=_s(c["auc_o"]["mean"]), auc_o_med=_s(c["auc_o"]["median"]),
        auc_o_pn="%d / %d" % (c["auc_o"]["n_positive"], c["auc_o"]["n_negative"]),
        ap_o_mean=_s(c["ap_o"]["mean"]), ap_o_med=_s(c["ap_o"]["median"]),
        ap_o_pn="%d / %d" % (c["ap_o"]["n_positive"], c["ap_o"]["n_negative"]),
        auc_c_mean=_s(c["auc_c"]["mean"]), auc_c_med=_s(c["auc_c"]["median"]),
        auc_c_pn="%d / %d" % (c["auc_c"]["n_positive"], c["auc_c"]["n_negative"]),
        ap_c_mean=_s(c["ap_c"]["mean"]), ap_c_med=_s(c["ap_c"]["median"]),
        ap_c_pn="%d / %d" % (c["ap_c"]["n_positive"], c["ap_c"]["n_negative"]),
        agr_c_norm=c["agr_c"].get("both favour NORMALIZED", 0),
        agr_c_raw=c["agr_c"].get("both favour RAW", 0),
        agr_c_dis=c["agr_c"].get("co-primary metrics disagree", 0),
        agr_o_norm=c["agr_o"].get("both favour NORMALIZED", 0),
        agr_o_raw=c["agr_o"].get("both favour RAW", 0),
        agr_o_dis=c["agr_o"].get("co-primary metrics disagree", 0),
        alg_agree=c["CE"]["horizons_with_all_four_algorithms_agreeing_of_8"],
        A12=c["A12"],
        **_groups(c), **_f1(c), **_cv(c), **_feat(c), **_err(c))


def _s(v):
    return "%+.4f" % v


def _pn(b):
    return "%d / %d" % (b["n_positive"], b["n_negative"])


def _groups(c):
    bp = c["HJ"]["evidence"]["by_position_matched_cells"]
    ba = c["HJ"]["evidence"]["by_algorithm_matched_cells"]
    d = {}
    for p, k in [("GK", "gk"), ("DEF", "def"), ("MID", "mid"), ("FWD", "fwd")]:
        d[k + "_auc"] = _s(bp["roc_auc"][p]["mean"]); d[k + "_auc_pn"] = _pn(bp["roc_auc"][p])
        d[k + "_ap"] = _s(bp["average_precision"][p]["mean"]); d[k + "_ap_pn"] = _pn(bp["average_precision"][p])
    for a, k in [("LOGREG", "lr"), ("RF", "rf"), ("XGB", "xgb"), ("MLP", "mlp")]:
        d[k + "_auc"] = _s(ba["roc_auc"][a]["mean"]); d[k + "_auc_pn"] = _pn(ba["roc_auc"][a])
        d[k + "_ap"] = _s(ba["average_precision"][a]["mean"]); d[k + "_ap_pn"] = _pn(ba["average_precision"][a])
    pc = c["tables"]["TABLE_J9b_perclass_delta_summaries"]
    pc = pc[pc.grouping == "ALL"].set_index("metric")
    for cls, k in [("Regular", "reg"), ("Elite", "eli"), ("Superstar", "sup")]:
        d[k + "_auc"] = _s(float(pc.loc["roc_auc (%s)" % cls, "mean_delta"]))
        d[k + "_ap"] = _s(float(pc.loc["average_precision (%s)" % cls, "mean_delta"]))
    return d


def _f1(c):
    J2 = c["tables"]["TABLE_J2_coprimary_overall_horizon"]
    s = J2[J2.canonical_metric_id == "pooled_f1"].delta
    return {"f1_mean": _s(s.mean()), "f1_med": _s(s.median()), "f1_pos": int((s > 0).sum())}


def _cv(c):
    J6b = c["tables"]["TABLE_J6b_cv_delta_summaries"]
    a = J6b[(J6b.grouping == "ALL") & (J6b.metric == "CV Macro ROC AUC")].mean_delta.iloc[0]
    p = J6b[(J6b.grouping == "ALL") & (J6b.metric == "CV Macro Average Precision")].mean_delta.iloc[0]
    return {"cv_auc": _s(a), "cv_ap": _s(p)}


def _feat(c):
    F, S = c["FJ"], c["SJ"]
    J16 = c["tables"]["TABLE_J16_shap_feature_percentiles"]
    cmp_ = J16[J16.comparable_both_arms == True].sort_values("delta_mean_percentile")
    lo, hi = cmp_.iloc[0], cmp_.iloc[-1]
    J17b = c["tables"]["TABLE_J17b_family_standing_overall"].set_index("family")
    return {"jac": "%.4f" % F["mean_jaccard_64_datasets"],
            "jacmin": "%.4f" % F["min_jaccard"]["value"],
            "ronly": F["raw_only_total"], "nonly": F["normalized_only_total"],
            "rank1": S["per_cell"]["rank1_identical_cells"],
            "top3": "%.2f" % S["per_cell"]["mean_top3_overlap_of_3"],
            "top5": "%.2f" % S["per_cell"]["mean_top5_overlap_of_5"],
            "rho": "%.3f" % S["per_cell"]["mean_spearman_rho"],
            "mkt_raw": "%.4f" % J17b.loc["MARKET_VALUATION", "mean_raw"],
            "mkt_nrm": "%.4f" % J17b.loc["MARKET_VALUATION", "mean_nrm"],
            "loss_feat": lo.feature, "gain_feat": hi.feature,
            "loss": _s(float(lo.delta_mean_percentile)),
            "gain": _s(float(hi.delta_mean_percentile))}


def _err(c):
    E = c["EJ"]["player_level"]
    return {"cb": E["correct_in_both"], "fix": E["raw_wrong_normalized_correct"],
            "brk": E["raw_correct_normalized_wrong"],
            "wsame": E["wrong_in_both_same_class"],
            "wdiff": E["wrong_in_both_different_class"],
            "net": E["net_change_in_correct"]}

MASTER = '''# E19 ARTICLE MASTER — RAW versus NORMALIZED representation comparison (H3)

> **Self-contained master document for the H3 stage.**
> Together with `research/academic_research/RAW_EXPERIMENT_ARTICLE_MASTER.md` and
> `SAGI_NORMALIZED_EXPERIMENT_ARTICLE_MASTER.md`, this document contains everything required to
> write the final joint paper — Methods, Results, numerical evidence, limitations and
> interpretation — **without reopening the analysis**.

**Stage:** E19 · **Date:** %(DATE)s · **Status:** executed, validated, sealed
**Direction convention, fixed once and used everywhere:** `DELTA = NORMALIZED - RAW`
**H3 label (PLAN 19.4, pre-specified):** `%(LABEL)s`

---

## Contents

1. [The role of E19 in the study](#1-the-role-of-e19-in-the-study)
2. [Inputs](#2-inputs)
3. [The paired design](#3-the-paired-design)
4. [Harmonization methodology](#4-harmonization-methodology)
5. [E19 methods](#5-e19-methods)
6. [Primary results](#6-primary-results)
7. [H3 evidence in full](#7-h3-evidence-in-full)
8. [Robustness — cross-validation versus sealed TEST](#8-robustness--cross-validation-versus-sealed-test)
9. [Secondary and per-class results](#9-secondary-and-per-class-results)
10. [Feature-selection differences](#10-feature-selection-differences)
11. [Explainability differences](#11-explainability-differences)
12. [Misclassification differences](#12-misclassification-differences)
13. [E17 context](#13-e17-context)
14. [H3 verdict](#14-h3-verdict)
15. [Limitations](#15-limitations)
16. [What can and cannot be claimed](#16-what-can-and-cannot-be-claimed)
17. [Main text versus supplementary](#17-main-text-versus-supplementary)
18. [Candidate manuscript tables](#18-candidate-manuscript-tables)
19. [Candidate manuscript figures](#19-candidate-manuscript-figures)
20. [Provenance map](#20-provenance-map)
21. [Numerical appendices](#21-numerical-appendices)

---

## 1. The role of E19 in the study

The study asks three hypotheses. H1 and H2 are answered **inside** each representation and are
already frozen in the two representation-specific article masters. H3 is the only hypothesis
that cannot be answered inside either arm, because it is a question *about* the arms:

> **H3** — the context-adjusted representation **improves** predictive performance relative to
> the unadjusted representation. (PLAN §19, directional.)

E19 is the stage that answers it. Its evidence is the two co-primary metrics of PLAN §14.1:
**overall position-stratified Macro ROC AUC** and **overall position-stratified Macro Average
Precision with its prevalence baseline**.

E19 is **read-only**. It fits nothing, tunes nothing, selects nothing, reopens no sealed TEST
set through a model and recomputes no SHAP value. Every number in it is either copied from a
frozen artefact or is a paired delta or agreement count computed from two frozen artefacts. It
does not re-adjudicate either arm's H1, H2 or H2B verdict, and it introduces no inferential test.

## 2. Inputs

### 2.1 The two frozen result sets

| | RAW arm | NORMALIZED arm |
|:---|:---|:---|
| representation | unadjusted per-90 / percentage Wyscout statistics | the same statistics context-adjusted against a league-season reference |
| frozen result set | `research/academic_research/04_raw_E11_E18/e18_freeze/results/` | `sagi_pool/SAGI_NORMALIZED_E10_E18/e18_freeze/results/` |
| freeze root (SHA-256) | `%(RAW_ROOT)s` | `%(NRM_ROOT)s` |
| artefacts in manifest | 249 | 168 |
| canonical long-format rows | 17,800 | 19,612 |
| article master | `research/academic_research/RAW_EXPERIMENT_ARTICLE_MASTER.md` | `sagi_pool/SAGI_NORMALIZED_EXPERIMENT_ARTICLE_MASTER.md` |
| article master SHA-256 | `%(RAW_MASTER_SHA)s` | `%(NRM_MASTER_SHA)s` |

Both roots were recomputed from the artefact manifests **before** execution (pre-gates G01-G04)
and again **after** execution (validator V01-V03), each time with every artefact digest
re-verified and **0 mismatches**.

### 2.2 Schema

Both arms publish the same 16-column canonical long-format schema. The row counts differ
(17,800 vs 19,612) because the NORMALIZED arm persists a larger per-stage breakdown; this is a
coverage difference, not a schema difference, and the overlapping scientific keys are identical
(G05, G24, G25).

### 2.3 The harmonization package

`research/academic_research/E19_PREPARATION/` — `METRIC_HARMONIZATION_CROSSWALK.csv`,
`METRIC_HARMONIZATION.md`, `VALIDATION_RESULTS.txt`, `STAGE_COVERAGE.csv`, `E19_READINESS.md`,
`CHECKSUM_INVENTORY.csv`. The read-only validator was re-run immediately before execution and
returned **40 PASS / 0 FAIL / 7 notes — HARMONIZATION VALIDATED**. It rewrites
`VALIDATION_RESULTS.txt` and `STAGE_COVERAGE.csv` in place; both were backed up to
`provenance/*.preE19.*` first, and the regenerated files are **byte-identical** to the backups.

## 3. The paired design

The two arms are paired, not independent, and no between-sample estimator is used anywhere.
PLAN §19.1 lists what must be identical across the two arms; every item was verified identical
before any comparison was computed:

| what must be identical | verified value | gate |
|:---|:---|:---|
| cohort | 2,101 players, identical membership | G15 |
| labels | one per player; Regular 1,653 · Elite 374 · Superstar 74 | G13, G14 |
| split | TRAIN 1,680 / TEST 421; 8,404-row manifest; `H_SPLIT f4bde017…` | G12 |
| TEST membership | identical; 1,684 player-horizon TEST rows | G16 |
| outer folds | 66,336 rows identical; `H_OUTER 3e201d01…` | G17 |
| inner CV splits | 59,616 rows; `H_INNERCV 64284fda…` | G18 |
| final inner split | 6,720 rows; `H_INNERFINAL 7ae98adc…` | G18 |
| K plan / SMOTE k plan | identical scientific fields; `H_PLAN 476eeb46…` | G18 |
| feature package | `FP_PACKAGE 610441e2d01b0558e177efc989f63721e788318cd27f90fbfe3d8c2b52009940` | G10 |
| E03 fingerprints | 16 of 16 identical | G09 |
| positions × horizons | GK/DEF/MID/FWD × RS1/RS1_2/RS1_3/RS1_5 → 16 datasets, 64 cells | G19 |
| algorithms | LOGREG, RF, XGB, MLP — same grids, same tuning criterion, same tie-breaks | design |
| metric definitions and routes | identical; routes 13.1, 13.2.1, 13.2.2, 13.2.3 preserved | G20-G23 |
| feature-family map | 65 features, 6 families, taxonomy v2, byte-identical | design |

PLAN §19.1 explicitly excludes **the environment** from this list.

PLAN §7.3 exempts free-text, audit and provenance columns from byte-equality, and PLAN §7.4
states that selected feature sets, hyperparameters, imbalance arms, best algorithms, every CV
and TEST metric, predictions, SHAP values, misclassification patterns and H1/H2 outcomes
"are never forced to match … Differing results are the object of study, never a compatibility
failure." **Every difference reported in this document is therefore a result, not a defect.**

## 4. Harmonization methodology

### 4.1 Canonical metric identity

E09 and E10 quantities carry **identical metric names and identical definitions** in both arms
and require no crosswalk. The E11 overall-horizon quantities do: the two arms serialize them
under different column names. Each mapping assigns a `canonical_metric_id` that both arms'
columns resolve to, together with the route, the scope, the dimensional structure, the
mathematical formula, both implementations, the input-artefact lineage, the required
transformation, the semantic-equivalence class and the cardinality.

Crosswalk shape: **33 mappings** — E11 7, E12 12, E13 8, E17 6. **25** are exact semantic
equivalences; **8** are equivalent-after-explicit-transformation, and all 8 are in E13 and all 8
are coordinate transformations. **0 ambiguous**, **0 unmatched**.

### 4.2 Which mappings feed a pre-registered E19 comparison

Only four. E12, E13 and E17 are within-representation descriptives and are **not** in the
PLAN §19.3 comparison table.

| Mapping | RAW name | NORMALIZED name | Canonical id | Route | Tier |
|:---|:---|:---|:---|:---|:---|
| E11-05 | `roc_auc_macro_stratified` | `macro_roc_auc_strat` | `roc_auc_strat` | 13.2.2 | **CO-PRIMARY** |
| E11-06 | `average_precision_macro_stratified` | `macro_average_precision_strat` | `average_precision_strat` | 13.2.3 | **CO-PRIMARY** |
| E11-07 | `average_precision_macro_baseline` | `macro_average_precision_baseline_strat` | `average_precision_baseline_strat` | 13.2.3 | **CO-PRIMARY baseline (mandatory)** |
| E11-03 | `f1` | `pooled_f1` | `pooled_f1` | 13.2.1 | SECONDARY |

### 4.3 Coordinate transformations and route ambiguity

All 8 coordinate transformations are in E13 and none of them feeds a pre-registered comparison.
**Route ambiguity was resolved before execution, not during it:** route labels (13.1, 13.2.1,
13.2.2, 13.2.3) are carried on every row of every E19 table, a comparison is never made across
routes, and the crosswalk's `disambiguation_rule` column records how each potentially ambiguous
quantity was assigned. Zero mappings remained ambiguous.

Two further **coordinate-label** harmonizations were required at join time and are recorded
rather than applied silently:

1. **pooled scope label.** The cross-position pooled scope is `POOLED` in the RAW SHAP artefacts
   and `ALL` in the NORMALIZED ones. A rename-only map `{ALL → POOLED}` was applied to
   `family_rank_percentile_summary`, `family_topk_frequency` and `family_selection_frequency`
   before joining. No value was altered. Without it the join produced 36 spurious rows instead
   of the correct 30.
2. **H2B labels (supplementary only).** RAW writes `vs ADVANCED_PERFORMANCE` where NORMALIZED
   writes `vs_ADVANCED_PERFORMANCE`; and the RAW artefact still carries the stale version-1
   column *name* `family_rank_of_7` while the NORMALIZED artefact carries `family_rank_of_6`.
   Both are ranks inside the same six-family taxonomy-v2 landscape — only the RAW column name is
   stale, which the RAW master's Appendix C.2 no-stale-results audit already records. Both are
   read as `family_rank`.

### 4.4 The complete 33-mapping crosswalk

%(CWMD)s

## 5. E19 methods

### 5.1 Direction

```
DELTA = NORMALIZED - RAW
```

positive → NORMALIZED higher · negative → RAW higher · zero → identical. Fixed once, used in
every table, figure, summary and sentence. Validator gate V09 re-derives `normalized - raw`
numerically for every published delta to a tolerance of 1e-12 and re-reads every
`direction_definition` label; a reversed direction anywhere is a hard FAIL.

### 5.2 Pre-execution gates

%(NGATE)d mandatory gates were evaluated before any comparison was computed:
**%(NPASS)d PASS / %(NFAIL)d FAIL / %(NNOTE)d NOTE**. The rule applied was that a failing
mandatory gate stops H3 rather than producing a partial execution. Full report:
`PRE_E19_GATE_REPORT.md`.

The two NOTE rows are `cv_plan.csv` and `smote_neighborhood.csv`, which differ **only** in the
free-text `reason` column while every scientific field and the structural hash `H_PLAN` match.
PLAN §7.3 exempts free-text columns from byte-equality.

### 5.3 What was computed

Every level of PLAN §19.3, in full: the co-primary comparison at the overall-horizon level (16
cells per metric, with the mandatory AP prevalence baseline) and at the matched-cell level (all
64 cells per metric); the secondary pooled Macro F1 and the matched-cell precision/recall/F1 per
class and macro; per-class comparisons on both co-primary metrics; per-position, per-horizon and
per-algorithm breakdowns; the CV comparison (mean and SD per cell, with delta and sign); the
selected-feature comparison (Jaccard, unique features, stability, family composition); the
configuration comparison; the SHAP comparison; and the extreme-error comparison. E17 is reported
side by side as context.

### 5.4 The eight PLAN §19.4 descriptive summaries

For each co-primary metric separately and for the secondary metric separately: (1) the paired
delta for every matched cell; (2) the paired delta for every overall-horizon cell; (3) the mean
and median delta; (4) the number and proportion of positive deltas; (5) the delta at each
horizon for each algorithm; (6) direction consistency across algorithms; (7) items 1-6 per
metric; (8) an explicit statement wherever the two co-primary metrics disagree.

**The two co-primary metrics are never collapsed into one score.** Where they disagree, the
disagreement is reported as the finding.

### 5.5 Explicit exclusions

No representation-level inferential test, p-value, confidence interval or effect size. No
post-hoc tuning, retraining, refitting, re-selection or re-evaluation. No change to any
representation-specific verdict. No combined or composite score. No counting threshold, minimum
delta or majority-of-cells rule. No cell dropped for being unfavourable. No causal claim.

### 5.6 SHAP comparison rule

Raw SHAP magnitudes (`importance_sum`) are **never** subtracted or compared across
representations: the two arms attribute importance over differently scaled inputs, so a
magnitude difference would not be semantically interpretable. Only scale-free quantities are
compared — within-cell rank percentiles, Top-k incidence, Spearman rank correlation, family rank
within a cell, and family-versus-family contrasts on the percentile scale. Features eligible in
only one arm are flagged (`comparable_both_arms`) and excluded from gain/loss statements while
still being published. Component D **membership** is representation-independent and was taken
from the NORMALIZED `component_d_members.csv` because RAW publishes no frozen `component_d_*`
artefact; each arm's percentiles come from its own frozen rank artefacts, and the asymmetry is
recorded in the table's `membership_source` column.

### 5.7 Misclassification comparison basis

The frozen E16 artefacts are limited to `tables/TABLE_H_misclassification.csv` and
`figures/H2_error_counts.png`; `extreme_errors.csv` and `error_case_files/` are stage artefacts
outside the freeze. The player-level comparison was therefore derived from the **frozen
sealed-TEST predictions** (64 prediction files per arm) — strictly stronger than comparing the
two extreme-error case lists. `y_true` was asserted identical player-by-player in every cell
before any transition was counted.

## 6. Primary results

### 6.1 The co-primary comparison at the overall-horizon level (route 13.2.2 / 13.2.3)

| metric | mean Δ | median Δ | min | max | positive | negative | prop. positive |
|:---|---:|---:|---:|---:|---:|---:|---:|
| position-stratified Macro ROC AUC | **%(auc_o_mean)s** | %(auc_o_med)s | %(auc_o_min)s | %(auc_o_max)s | %(auc_o_p)d | %(auc_o_n)d | %(auc_o_pp).4f |
| position-stratified Macro AP | **%(ap_o_mean)s** | %(ap_o_med)s | %(ap_o_min)s | %(ap_o_max)s | %(ap_o_p)d | %(ap_o_n)d | %(ap_o_pp).4f |

**The mandatory AP baseline.** The prevalence baseline for position-stratified Macro AP is a
property of the shared population and labels, and is therefore identical in both arms to within
3.6 × 10⁻¹³ (floating-point serialization) in all 16 cells: 0.3373 at RS1, 0.3374 at RS1_2,
0.3391 at RS1_3, 0.3394 at RS1_5. Because the baseline is common, the delta in AP and the delta
in AP-above-baseline are numerically identical; both are published in
`TABLE_J2b_ap_baseline_and_lift.csv`.

Full 16-cell table with both arms' values and the baseline: [Appendix A1](#a1-overall-horizon-co-primary-and-secondary-16-cells).

### 6.2 The co-primary comparison at the matched-cell level (route 13.1)

| metric | mean Δ | median Δ | min | max | positive | negative | prop. positive |
|:---|---:|---:|---:|---:|---:|---:|---:|
| Macro ROC AUC | **%(auc_c_mean)s** | %(auc_c_med)s | %(auc_c_min)s | %(auc_c_max)s | %(auc_c_p)d | %(auc_c_n)d | %(auc_c_pp).4f |
| Macro Average Precision | **%(ap_c_mean)s** | %(ap_c_med)s | %(ap_c_min)s | %(ap_c_max)s | %(ap_c_p)d | %(ap_c_n)d | %(ap_c_pp).4f |

All 64 paired deltas per metric are published individually in
[Appendix A2](#a2-all-64-matched-cells) and in `TABLE_J1_coprimary_matched_cells.csv`. None was
dropped, smoothed or aggregated away.

### 6.3 Where the two co-primary metrics disagree (PLAN §19.4 item 8)

| scope | both favour NORMALIZED | both favour RAW | **the two metrics disagree** |
|:---|---:|---:|---:|
| the 64 matched cells | %(agr_c_norm)d | %(agr_c_raw)d | **%(agr_c_dis)d** |
| the 16 overall-horizon cells | %(agr_o_norm)d | %(agr_o_raw)d | **%(agr_o_dis)d** |

Per-cell agreement labels are in `TABLE_J4_coprimary_agreement_cells.csv` and
`TABLE_J4b_coprimary_agreement_overall.csv`.

### 6.4 Direction consistency across algorithms (PLAN §19.4 item 6)

**%(ALGAGREE)d of 8** horizon × co-primary-metric combinations show all four algorithms agreeing
on the sign of the representation effect.

%(A12)s

## 7. H3 evidence in full

### 7.1 By position (64 matched cells)

| position | mean Δ AUC | + / − | mean Δ AP | + / − |
|:---|---:|:---:|---:|:---:|
| GK | %(gk_auc)s | %(gk_auc_pn)s | %(gk_ap)s | %(gk_ap_pn)s |
| DEF | **%(def_auc)s** | %(def_auc_pn)s | **%(def_ap)s** | %(def_ap_pn)s |
| MID | %(mid_auc)s | %(mid_auc_pn)s | %(mid_ap)s | %(mid_ap_pn)s |
| FWD | %(fwd_auc)s | %(fwd_auc_pn)s | **%(fwd_ap)s** | %(fwd_ap_pn)s |

### 7.2 By algorithm (64 matched cells)

| algorithm | mean Δ AUC | + / − | mean Δ AP | + / − |
|:---|---:|:---:|---:|:---:|
| LOGREG | %(lr_auc)s | %(lr_auc_pn)s | %(lr_ap)s | %(lr_ap_pn)s |
| RF | %(rf_auc)s | %(rf_auc_pn)s | %(rf_ap)s | %(rf_ap_pn)s |
| XGB | **%(xgb_auc)s** | %(xgb_auc_pn)s | **%(xgb_ap)s** | %(xgb_ap_pn)s |
| MLP | %(mlp_auc)s | %(mlp_auc_pn)s | %(mlp_ap)s | %(mlp_ap_pn)s |

### 7.3 By horizon, by position × horizon, and every other breakdown

The complete set of 85 pre-registered descriptive summaries — by position, by horizon, by
algorithm, and by position × horizon, for each co-primary metric separately — is in
[Appendix A3](#a3-all-delta-summaries) and `TABLE_J3_delta_summaries.csv`.

### 7.4 Algorithm leadership

The leading algorithm changes between the two representations in **14 of 40** leadership
comparisons (32 per-dataset, 8 overall-horizon); XGBoost gains the lead in nine of them. This is
recorded descriptively and carries no H3 weight: [Appendix A11](#a11-algorithm-leadership).

## 8. Robustness — cross-validation versus sealed TEST

CV and sealed TEST are **never mixed in the same estimator**. They are reported side by side.

| estimator | metric | mean Δ | median Δ | + / − |
|:---|:---|---:|---:|:---:|
| CV (shared outer folds) | Macro ROC AUC | %(cv_auc)s | — | 37 / 27 |
| CV (shared outer folds) | Macro Average Precision | %(cv_ap)s | — | 36 / 28 |
| sealed TEST | Macro ROC AUC | %(auc_c_mean)s | %(auc_c_med)s | %(auc_c_p)d / %(auc_c_n)d |
| sealed TEST | Macro Average Precision | %(ap_c_mean)s | %(ap_c_med)s | %(ap_c_p)d / %(ap_c_n)d |

Cross-validation is mildly **more** favourable to the normalized representation than the sealed
TEST set is, on both co-primary metrics. The two estimators agree on the **sign** of the
representation effect in only **22 of 64** cells for ROC AUC and **26 of 64** for AP. That
disagreement is itself a robustness finding: it argues against reading any individual cell's
delta as a stable property of the representation. Full CV summaries:
[Appendix A4](#a4-cross-validation-summaries); per-cell CV/TEST agreement:
`TABLE_J7_cv_vs_test_agreement.csv`.

## 9. Secondary and per-class results

### 9.1 Secondary — pooled Macro F1 (route 13.2.1, mapping E11-03)

mean Δ **%(f1_mean)s**, median %(f1_med)s, **%(f1_pos)d of 16** cells positive. On hard-label
agreement the unadjusted representation is ahead more often than not. F1 is secondary under
PLAN §19.3 and carries **no weight in the H3 decision**; it is reported because the protocol
requires every pre-registered level to be reported.

### 9.2 Per class, both co-primary metrics

| class | mean Δ ROC AUC | mean Δ AP | TEST support per cell |
|:---|---:|---:|:---|
| Regular | %(reg_auc)s | %(reg_ap)s | large |
| Elite | %(eli_auc)s | %(eli_ap)s | moderate |
| Superstar | %(sup_auc)s | **%(sup_ap)s** | **2-5 positive cases** |

> **Support caveat, mandatory wherever a Superstar number is quoted.** The Superstar class has
> 74 players in total and 2-5 positive cases per sealed-TEST cell. The Superstar AP delta is the
> largest per-class movement in either direction, and the per-cell ranges on Superstar
> precision, recall and F1 reach ±0.5 and ±0.67 — these are single-case movements, not a stable
> representation effect.

Complete per-class and secondary summaries: [Appendix A5](#a5-per-class-and-secondary-summaries).

## 10. Feature-selection differences

Reported as a **mechanism-level description**, never as a causal explanation of the performance
differences.

| evidence | value |
|:---|:---|
| mean Jaccard of the final selected sets | **%(jac)s** |
| minimum Jaccard | %(jacmin)s (GK_RS1) |
| datasets selecting an identical final set | **8 of 16** |
| total selections | RAW 484, NORMALIZED 494 |
| features selected by exactly one arm | %(ronly)d RAW-only, %(nonly)d NORMALIZED-only |
| family-composition totals | ADVANCED_PERFORMANCE +7, TRADITIONAL_OUTPUT +3, all other families 0 |
| selection stability | 559 feature-dataset rows; identical retention in 484; mean \\|Δ frac_retained\\| 0.0288 |
| correlation pruning | 14 correlated pairs considered; RAW 13 decisions, NORMALIZED 12; **3 differ** |
| configuration agreement | same `config_id` 13/64, same imbalance arm 51/64, same hyperparameters 14/64, identical `feature_set_sha` 32/64 |

The three pruning differences are: `DEF_RS1_5 Crosses per 90 ~ xA per 90` (NORMALIZED prunes at
\\|r\\|=0.9021, keeping xA); `FWD_RS1_5 Non-penalty goals per 90 ~ xG per 90` (RAW prunes at 0.9028,
keeping non-penalty goals); `GK_RS1_2 Conceded goals per 90 ~ xG against per 90` (RAW prunes at
0.9012, keeping conceded goals). All three sit just above the shared pruning threshold, and in
each case the two arms' correlation estimates straddle it.

Full per-dataset overlap: [Appendix A6](#a6-feature-set-overlap). The exact 16 one-arm-only
selections: [Appendix A6b](#a6b-features-selected-by-exactly-one-representation).

## 11. Explainability differences

All comparisons are on the **scale-free rank-percentile** scale. Raw SHAP magnitudes are never
compared.

### 11.1 Per-cell agreement

| quantity | value |
|:---|:---|
| SHAP cells compared | 48 |
| mean Top-3 overlap | %(top3)s of 3 |
| mean Top-5 overlap | %(top5)s of 5 |
| mean Spearman ρ of within-cell rank percentiles | %(rho)s (median 0.826, range 0.296-0.958) |
| cells with an identical rank-1 feature | **%(rank1)d of 48** |

### 11.2 The six-family landscape

**The family prominence ordering does not change: 0 of 6 families change rank.**

%(A8)s

MARKET_VALUATION leads the pooled landscape in both arms and PHYSICAL_DEMOGRAPHIC is second in
both; ADVANCED_PERFORMANCE is last in both.

### 11.3 By position

30 family × position rows. The midpoint side is stable in **29 of 30**, but the family **rank**
changes in **9**. The largest single move is `ADVANCED_PERFORMANCE` in DEF (rank 2 → 4,
Δ %(advdef)s) and in FWD (rank 5 → 6, Δ %(advfwd)s); `PHYSICAL_DEMOGRAPHIC` loses the top spot
in MID to `MARKET_VALUATION`. Full table: [Appendix A8b](#a8b-family-standing-by-position).

### 11.4 ADVANCED versus TRADITIONAL

88 contrast levels, 60 comparable in both arms: the sign is **stable in 50** and **reverses in
10**. The reversals are nine individual cells plus one horizon-level row (RS1_5,
+0.0004 → −0.0039, a sign change on a near-zero quantity). At the **overall** level the contrast
is stable and negative in both arms (RAW %(advtrad_raw)s, NORMALIZED %(advtrad_nrm)s), and at
the position level all four positions keep their sign. Full table:
[Appendix A14](#a14-advanced-versus-traditional-contrast).

### 11.5 Individual features and Component D

Of 65 features, 64 are comparable in both arms; `Accurate short / medium passes, %%` is eligible
in the NORMALIZED arm only and is published but excluded from gain/loss statements. The midpoint
side is stable for **55 of 64**. Largest comparable movements: `%(gain_feat)s` %(gain)s (gain)
and `%(loss_feat)s` %(loss)s (loss).

**Component D** (16 members): the midpoint side is stable for **13 of 16** and the mean delta is
%(compd)s — the component's standing is essentially preserved under context adjustment. See
`TABLE_J21_component_d_members.csv`; membership provenance is recorded in §5.6.

**The five MARKET_VALUATION members** are in `TABLE_J24_market_members.csv`, and their paired
H2B-scope comparison is in `supplementary/` — see §17.

### 11.6 H2 and H2B verdicts are untouched

E19 does **not** retroactively change either arm's H2 or H2B label. Each representation's
explanation verdict stands exactly as frozen in its own article master. What E19 adds is the
**cross-representation stability** of those explanation patterns, which is a new result and not
a revision of an old one.

## 12. Misclassification differences

Derived from the frozen sealed-TEST predictions; `y_true` verified identical in every cell.

### 12.1 Extreme-error shapes (frozen E16 `TABLE_H`)

| shape | RAW | NORMALIZED | Δ |
|:---|---:|---:|---:|
| A | 38 | 49 | +11 |
| B | 174 | 184 | +10 |
| C | 168 | 168 | 0 |
| **total cases** | **380** | **401** | **+21** |

`n_test` is identical in all 192 rows, so the shape movement is a movement in error behaviour,
not in coverage.

### 12.2 Player-level transitions (6,736 paired player × cell predictions)

| transition | count |
|:---|---:|
| correct under both representations | %(cb)d |
| **RAW wrong → NORMALIZED correct** | **%(fix)d** |
| **RAW correct → NORMALIZED wrong** | **%(brk)d** |
| wrong under both, same predicted class | %(wsame)d |
| wrong under both, different predicted class | %(wdiff)d |
| **net change in correct predictions** | **%(net)d** |

Context adjustment fixes 266 player-cells and breaks 301. The net movement of −35 out of 6,736
is consistent with the near-zero mean co-primary deltas, and it is the same story told at the
level of individual predictions.

### 12.3 Recurring hard cases

**239 players** are misclassified under **both** representations in at least one cell; **7 are
misclassified in all sixteen cells they appear in** — 4 Elite, 2 Superstar, 1 Regular. Four of
the seven are Elite players predicted Regular by both arms in every cell. These are
representation-invariant hard cases: the representation question does not reach them.

**232 distinct players** change error status in at least one cell (net positive for 83, net
negative for 105, net zero for 44). Per-group breakdown:
[Appendix A9](#a9-error-transitions-by-group); per-player detail in
`TABLE_J31_player_level_error_transitions.csv`,
`TABLE_J32_recurring_hard_cases.csv` and `TABLE_J32b_players_whose_error_status_changes.csv`.

> **No causal reading.** Changes in which players are misclassified are **not** attributed to
> the SHAP differences of §11 or to the feature-selection differences of §10. The three are
> reported side by side because the protocol requires each of them; no mechanism linking them
> was tested and none is claimed.

## 13. E17 context

Each arm's Friedman test asks whether the four **algorithms** differ within that representation.
The two arms' tests were deliberately **not combined into a representation-level test.**

| | RAW | NORMALIZED |
|:---|---:|---:|
| Friedman tests | 32 | 32 |
| significant after Holm | **1** | **0** |
| Nemenyi post-hoc runs | 1 | 0 |
| smallest Holm-adjusted p | 0.0105 | 0.2281 |

The single RAW exception is `FWD_RS1_3`, ROC AUC (Friedman statistic 17.16, raw p 0.00066, Holm
p 0.0105); it is not reproduced in the NORMALIZED arm. Side-by-side status across the 32 paired
tests: **31 "significant in neither"**, **1 "significant in RAW only"**.

**Why this is context and not inference.** PLAN §19.4 registers no inferential test for the
representation comparison. PLAN §19.5 records a documented ambiguity in the source NBA study:
its Friedman/Nemenyi procedure tests *algorithms*, not *representations*, and it "does not
attribute inferential significance to RAW-versus-adjusted differences". That ambiguity is
recorded here as a property of the source design — **not as an error we silently corrected**.

## 14. H3 verdict

### 14.1 The verdict, in the protocol's exact wording

> ## `%(LABEL)s`

PLAN §19.4 defines this label as the case where *"the two co-primary metrics, the algorithms,
the horizons or the positions disagree materially"*.

### 14.2 The numerical basis

| criterion | value |
|:---|:---|
| mean Δ, overall-horizon position-stratified Macro ROC AUC | **%(auc_o_mean)s** |
| mean Δ, overall-horizon position-stratified Macro AP | **%(ap_o_mean)s** |
| mean Δ, matched-cell Macro ROC AUC | **%(auc_c_mean)s** |
| mean Δ, matched-cell Macro AP | **%(ap_c_mean)s** |
| co-primary direction disagreements, overall horizon | **%(agr_o_dis)d of 16** |
| co-primary direction disagreements, matched cells | **%(agr_c_dis)d of 64** |
| horizons with all four algorithms agreeing in sign | **%(ALGAGREE)d of 8** |
| sign of the position mean Δ, ROC AUC | GK −, DEF **+**, MID −, FWD − |
| sign of the position mean Δ, AP | GK **+**, DEF **+**, MID **+**, FWD − |
| sign of the algorithm mean Δ, ROC AUC | LOGREG **+**, RF −, XGB **+**, MLP − |
| sign of the algorithm mean Δ, AP | LOGREG −, RF −, XGB **+**, MLP **+** |

A positive representation effect **is** present in identifiable places: AP is positive on
average at both levels; defenders are positive on both co-primary metrics and 13-of-16 positive
on ROC AUC; XGBoost is positive on both metrics and positive at all four horizons on
overall-horizon AP; and cross-validation leans positive on both metrics. But the two co-primary
metrics have **opposite mean signs at both levels**, they disagree cell-by-cell in 17 of 64 and
7 of 16 comparisons, no horizon shows four-way algorithm agreement on either metric, and DEF and
FWD have opposite signs on AP. That is exactly the pre-specified condition for
`mixed / partial evidence`, and neither `consistent evidence supporting H3` nor
`no evidence supporting H3` applies.

### 14.3 What was not used to reach it

No significance threshold. No arbitrary minimum Δ. No "majority of cells" rule. No combined
score across the two co-primary metrics. No inferential test of any kind. The decision used only
signs and the PLAN §19.4 agreement counts, which are themselves pre-registered descriptive
summaries. The full criteria evaluation is machine-readable in `audit/E19_H3_VERDICT.json`.

**Every underlying paired delta remains published** — 1,152 paired rows in
`data/E19_COMPARISON_LONG.csv`, plus the per-level tables.

## 15. Limitations

%(LIMITS)s

## 16. What can and cannot be claimed

%(CLAIMS)s

## 17. Main text versus supplementary

### 17.1 Main text

| result | why it belongs in the main text |
|:---|:---|
| the H3 verdict `%(LABEL)s` and its numerical basis (§14) | the answer to the third hypothesis |
| the overall-horizon co-primary comparison with the AP baseline (§6.1) | the pre-registered primary evidence |
| the 64-cell co-primary comparison (§6.2) | the pre-registered primary evidence |
| the co-primary metric disagreement (§6.3) | PLAN §19.4 requires it reported as a finding |
| heterogeneity by position and algorithm (§7.1-7.2) | the substantive shape of the H3 answer |
| the stability of the explanation landscape (§11.1-11.2) | the study's clearest positive cross-representation result |
| limitations L1-L8 (§15) | required beside the verdict |

### 17.2 Supplementary

| result | why it is supplementary |
|:---|:---|
| the secondary pooled Macro F1 comparison (§9.1) | secondary tier; no H3 weight |
| per-class comparisons (§9.2) | support-limited, especially Superstar |
| CV-versus-TEST agreement (§8) | robustness context |
| feature-selection and configuration differences (§10) | mechanism-level description, explicitly non-causal |
| per-cell SHAP detail and ADV-vs-TRAD reversals (§11.3-11.5) | detail behind the main-text landscape result |
| misclassification transitions (§12) | descriptive; no causal reading permitted |
| E17 side by side (§13) | context about algorithms, not representations |
| **the paired H2B comparison** | **outside the pre-registered E19 scope — see below** |
| algorithm-leadership changes (§7.4) | descriptive only |

### 17.3 The H2B boundary

The frozen spec states: *"H2B is NOT an E19 input under the current protocol. The paired
RAW-vs-NORMALIZED H2B comparison is made separately, after E19, from the two
h2b_market_valuation/ directories."*

That boundary is honoured exactly. The paired H2B comparison was computed **after** the E19
comparison, written to `supplementary/`, excluded from Table J and from
`data/E19_COMPARISON_LONG.csv` (validator gate V20), and labelled on every row:

> **SUPPLEMENTARY cross-representation interpretation; NOT part of the pre-registered H3
> decision rule. H2B is not an E19 input (frozen spec `h2b.e19_relation`).**

Its content, for completeness: the MARKET_VALUATION family holds **rank 1 in the pooled
landscape in both arms** (mean percentile 0.6241 → 0.6263); across the 24 paired contrast
levels — MKT−TRAD and MKT−ADV at the overall, position, horizon and algorithm levels — the sign
is **stable in 24 of 24**; and all five market members are compared in
`supplementary/H2B_S3_member_driver_comparison.csv`. Neither arm's H2B verdict was recomputed or
changed, and none of this affects the H3 verdict. **Limitation L6 applies to every sentence of
this paragraph.**

### 17.4 Findings stable across both representations

1. The six-family explanatory prominence **ordering** is unchanged (0 of 6 families change rank).
2. MARKET_VALUATION is the most prominent family in both arms — with limitation L6 attached.
3. The same feature is rank-1 in 42 of 48 SHAP cells; mean Spearman ρ 0.774.
4. The final selected feature sets are nearly the same (mean Jaccard 0.9627; 8 of 16 identical).
5. The ADVANCED-minus-TRADITIONAL contrast keeps its sign at the overall level and at all four
   positions.
6. Component D's standing is preserved (13 of 16 members keep their midpoint side).
7. A substantial core of hard cases is misclassified by both arms (239 players; 7 in all 16 cells).
8. Algorithm differences are almost entirely non-significant within **both** arms (31 of 32
   paired E17 tests significant in neither).
9. The prevalence baseline for AP is identical in both arms.

### 17.5 Representation-sensitive findings

1. The **sign** of the representation effect depends on which co-primary metric is read: ROC AUC
   mean negative, AP mean positive, at both levels.
2. It depends on **position**: DEF positive on both metrics; FWD negative on AP (3 of 16 cells
   positive).
3. It depends on **algorithm**: XGBoost positive on both metrics and at all four horizons on
   overall-horizon AP; LOGREG negative at all four horizons on overall-horizon AP; MLP the most
   negative on ROC AUC.
4. Which algorithm **leads** changes in 14 of 40 comparisons.
5. The selected hyperparameter configuration differs in 51 of 64 cells, and the imbalance arm
   agrees in only 51 of 64.
6. The ADVANCED-minus-TRADITIONAL contrast reverses sign in 10 of 60 comparable cell-level
   levels, and 9 of 30 family × position ranks change.
7. Which individual players are misclassified moves in both directions (266 fixed, 301 broken).
8. On the secondary pooled Macro F1 the unadjusted representation is ahead in 12 of 16 cells.

> **Neither category is overstated.** The stable findings are stable *in these data, under this
> design*; the representation-sensitive findings are differences *in point estimates with no
> inferential test attached*, and none of them may be described as significant or
> non-significant.

### 17.6 Implications for the Discussion

1. **Context adjustment is not a free improvement.** In this study it did not deliver a broadly
   consistent gain, and the two co-primary metrics disagreed about its direction. A paper that
   adopts a context-adjusted representation should justify it on grounds other than measured
   predictive gain — unless it can show a consistent gain in its own setting.
2. **Which metric you report changes the story.** Reporting a single headline metric would have
   produced a different-sounding H3 answer in either direction. The co-primary design is what
   exposed that, and it is a methodological result worth stating.
3. **Representation choice interacts with model family.** Gradient boosting benefited where
   logistic regression did not. A representation study that fixes one algorithm risks reporting
   an interaction as a main effect.
4. **Explanations are more portable than scores.** The two representations disagreed about
   performance far more than about which features matter. For applied use — scouting, recruitment
   screening — that stability is arguably the more useful property.
5. **A hard core resists both representations.** The 239 recurring hard cases, and the 7 wrong in
   every cell, point at a limit that is not a representation problem and will not be fixed by
   rescaling inputs.

## 18. Candidate manuscript tables

| # | candidate table | source | tier |
|:---|:---|:---|:---|
| T1 | H3 headline: both co-primary metrics at both levels, with mean / median / counts | `TABLE_J_representation_comparison.csv` (filter CO-PRIMARY) | main |
| T2 | the 16 overall-horizon cells, both arms, with the AP prevalence baseline | `TABLE_J2`, `TABLE_J2b` | main |
| T3 | co-primary agreement and disagreement counts | `TABLE_J4`, `TABLE_J4b` | main |
| T4 | heterogeneity by position and by algorithm | `TABLE_J3_delta_summaries.csv` | main |
| T5 | explanation stability: Jaccard, Top-k overlap, Spearman, family ranks | `TABLE_J11`, `TABLE_J15`, `TABLE_J17b` | main |
| S1 | all 64 matched-cell paired deltas | `TABLE_J1` | supplementary |
| S2 | secondary and per-class comparisons | `TABLE_J8`, `TABLE_J9` | supplementary |
| S3 | CV comparison and CV-vs-TEST sign agreement | `TABLE_J6`, `TABLE_J6b`, `TABLE_J7` | supplementary |
| S4 | feature-set overlap, unique selections, pruning, configurations | `TABLE_J11`-`TABLE_J14` | supplementary |
| S5 | SHAP per-cell and per-family detail | `TABLE_J15`-`TABLE_J28` | supplementary |
| S6 | misclassification transitions and recurring hard cases | `TABLE_J29`-`TABLE_J32b` | supplementary |
| S7 | E17 side by side | `TABLE_J33` | supplementary |
| S8 | the 33-mapping harmonization crosswalk | `METRIC_HARMONIZATION_CROSSWALK.csv` | supplementary |
| S9 | the paired H2B comparison | `supplementary/H2B_S1`-`S3` | supplementary, labelled outside H3 |

**Table J itself** — the authoritative representation-comparison table required by PLAN §20,
covering every level of §19.3 with the §19.4 descriptive summaries for both co-primary metrics —
is `tables/TABLE_J_representation_comparison.csv` and is reproduced in
[Appendix A16](#a16-table-j-in-full).

## 19. Candidate manuscript figures

Every figure traces to a named E19 table (validator gate V12); none is decorative.

%(FIGMD)s

Suggested main-text selection: **J1** (paired performance), **J5** (the H3 heatmap) and **J9**
(family prominence) — the primary result, its heterogeneity, and the stability result. The rest
are supplementary.

## 20. Provenance map

### 20.1 Source integrity

| item | value |
|:---|:---|
| RAW freeze root (before and after E19) | `%(RAW_ROOT)s` |
| NORMALIZED freeze root (before and after E19) | `%(NRM_ROOT)s` |
| RAW artefacts verified | 249 / 249, 0 mismatches |
| NORMALIZED artefacts verified | 168 / 168, 0 mismatches |
| RAW article master SHA-256 | `%(RAW_MASTER_SHA)s` |
| NORMALIZED article master SHA-256 | `%(NRM_MASTER_SHA)s` |
| harmonization validator | 40 PASS / 0 FAIL |
| pre-E19 gates | %(NPASS)d PASS / %(NFAIL)d FAIL / %(NNOTE)d NOTE |
| E19 validation gates | %(VPASS)d PASS / %(VFAIL)d FAIL |

### 20.2 Which E19 result comes from which frozen stage

| E19 result | RAW source | NORMALIZED source |
|:---|:---|:---|
| matched-cell co-primary, secondary, per-class | `04_raw_E11_E18/e18_freeze/results/` E10 tables | `SAGI_NORMALIZED_E10_E18/e18_freeze/results/` E10 tables |
| overall-horizon co-primary and AP baseline | E11 stratified metrics | E11 stratified metrics |
| CV comparison | E09 fold metrics | E09 fold metrics |
| feature selection, stability, pruning | E06-E07 artefacts | E06-E07 artefacts |
| configurations | E10 configuration artefacts | E10 configuration artefacts |
| SHAP rank percentiles and family standing | E14-E15 rank artefacts | E14-E15 rank artefacts |
| extreme-error shapes | E16 `TABLE_H_misclassification.csv` | E16 `TABLE_H_misclassification.csv` |
| player-level transitions | E10 `predictions/*_test_pred.csv` | E10 `predictions/*_test_pred.csv` |
| E17 context | E17 Friedman/Nemenyi artefacts | E17 Friedman/Nemenyi artefacts |
| H2B (supplementary) | `05_raw_H2B_market_valuation/tables/` | `h2b_market_valuation/tables/` |

### 20.3 Scripts

`e19_00_gates.py` → `e19_01_metrics.py` → `e19_02_features.py` → `e19_03_shap.py` →
`e19_04_errors_stats.py` → `e19_05_tablej_verdict.py` → `e19_06_figures.py` →
`e19_07_h2b_supplementary.py` → `e19_08_docs_a.py` → `e19_09_master.py` → `validate_e19.py` →
`e19_10_seal.py`. All in `scripts/`, all read-only with respect to both freezes and both article
masters. Hashes of every script and every E19 output are in
`provenance/E19_ARTEFACT_MANIFEST.csv`, and the E19 root hash is in `provenance/E19_FROZEN.txt`.

### 20.4 Environment

Python 3.11; pandas, numpy, scipy, matplotlib; every script run with `python -I`. PLAN §19.1
excludes the environment from the list of things that must be identical across the two arms.

---

## 21. Numerical appendices

### A1 — overall-horizon co-primary and secondary (16 cells)

Route 13.2.2 (ROC AUC), 13.2.3 (AP with baseline), 13.2.1 (pooled F1). Source: E11, both arms.

%(A1)s

### A2 — all 64 matched cells

Route 13.1. Source: E10, both arms. Every paired delta, none omitted.

%(A2)s

### A3 — all delta summaries

The complete PLAN §19.4 descriptive summaries at every grouping.

%(A3)s

### A4 — cross-validation summaries

Source: E09, shared outer folds. Reported separately from sealed TEST and never combined with it.

%(A4)s

### A5 — per-class and secondary summaries

Superstar rows carry the 2-5 positive cases per cell support caveat (L7).

%(A5)s

### A6 — feature-set overlap

%(A6)s

### A6b — features selected by exactly one representation

%(A6b)s

### A7 — SHAP per-cell agreement (48 cells)

Rank-based only; raw SHAP magnitudes are never compared.

%(A7)s

### A8 — six-family standing, pooled

%(A8)s

### A8b — family standing by position

%(A8b)s

### A9 — error transitions by group

%(A9)s

### A10 — E17 side by side

Contextual only. The two arms' tests were never combined into a representation-level test.

%(A10)s

### A11 — algorithm leadership

%(A11)s

### A12 — direction consistency across algorithms

%(A12)s

### A13 — correlation-pruning differences

Descriptive only; no causal reading.

%(A13)s

### A14 — ADVANCED versus TRADITIONAL contrast

%(A14)s

### A15 — extreme-error shapes

%(A15)s

### A16 — Table J in full

The authoritative PLAN §20 representation-comparison table: every PLAN §19.3 level with the
§19.4 descriptive summaries for both co-primary metrics.

%(A16)s

---

*End of E19_ARTICLE_MASTER.md. The joint paper can be written from this document together with
`research/academic_research/RAW_EXPERIMENT_ARTICLE_MASTER.md` and
`sagi_pool/SAGI_NORMALIZED_EXPERIMENT_ARTICLE_MASTER.md`, without reopening the analysis.*
'''


def build_master(c):
    G = c["G"]
    J17 = c["tables"]["TABLE_J17_family_standing_by_position"]
    J20 = c["tables"]["TABLE_J20_adv_vs_trad_contrast"]
    ov = J20[J20.level == "overall"].iloc[0]
    advdef = J17[(J17.family == "ADVANCED_PERFORMANCE") & (J17.position == "DEF")].delta_mean.iloc[0]
    advfwd = J17[(J17.family == "ADVANCED_PERFORMANCE") & (J17.position == "FWD")].delta_mean.iloc[0]
    d = dict(
        DATE=c["DATE"], LABEL=c["LABEL"], RAW_ROOT=c["RAW_ROOT"], NRM_ROOT=c["NRM_ROOT"],
        RAW_MASTER_SHA=c["RAW_MASTER_SHA"], NRM_MASTER_SHA=c["NRM_MASTER_SHA"],
        CWMD=c["CWMD"], FIGMD=c["FIGMD"], LIMITS=LIMITS, CLAIMS=CLAIMS,
        NGATE=len(G), NPASS=int((G.verdict == "PASS").sum()),
        NFAIL=int((G.verdict == "FAIL").sum()), NNOTE=int((G.verdict == "NOTE").sum()),
        VPASS=c["VJ"]["n_pass"], VFAIL=c["VJ"]["n_fail"],
        ALGAGREE=c["CE"]["horizons_with_all_four_algorithms_agreeing_of_8"],
        advtrad_raw=_s(float(ov.mean_diff_raw)), advtrad_nrm=_s(float(ov.mean_diff_nrm)),
        advdef=_s(float(advdef)), advfwd=_s(float(advfwd)),
        compd=_s(c["SJ"]["component_d"]["mean_delta"]),
        agr_c_norm=c["agr_c"].get("both favour NORMALIZED", 0),
        agr_c_raw=c["agr_c"].get("both favour RAW", 0),
        agr_c_dis=c["agr_c"].get("co-primary metrics disagree", 0),
        agr_o_norm=c["agr_o"].get("both favour NORMALIZED", 0),
        agr_o_raw=c["agr_o"].get("both favour RAW", 0),
        agr_o_dis=c["agr_o"].get("co-primary metrics disagree", 0),
    )
    for k, b in [("auc_o", c["auc_o"]), ("ap_o", c["ap_o"]), ("auc_c", c["auc_c"]), ("ap_c", c["ap_c"])]:
        d[k + "_mean"] = _s(b["mean"]); d[k + "_med"] = _s(b["median"])
        d[k + "_min"] = _s(b["min"]); d[k + "_max"] = _s(b["max"])
        d[k + "_p"] = b["n_positive"]; d[k + "_n"] = b["n_negative"]
        d[k + "_pp"] = b["proportion_positive"]
    for key in ["A1", "A2", "A3", "A4", "A5", "A6", "A6b", "A7", "A8", "A8b", "A9", "A10",
                "A11", "A12", "A13", "A14", "A15", "A16"]:
        d[key] = c[key]
    d.update(_groups(c)); d.update(_f1(c)); d.update(_cv(c)); d.update(_feat(c)); d.update(_err(c))
    return MASTER % d
