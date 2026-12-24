# E13 — H1 — the horizon analysis

**Status:** ACCEPTED AND FROZEN for downstream use · **Audit:** PASS (17 assertions, 0 failed) · **Outputs:** 16 files

Analysis-only stage: **no model is fitted, refitted, tuned, reselected or re-evaluated**, and TEST predictions are read from the frozen E10 artefacts.

## 1. Purpose

The complete frozen H1 analysis at the overall and per-position levels, on both co-primary metrics, with the two standing caveats and a verdict from exactly three pre-specified labels.

## 2. Exact inputs

- `e11_overall_horizon/overall_horizon_metrics_macro.csv` — position-stratified co-primary metrics and the AP baseline
- `e11_overall_horizon/pooled_hardlabel_metrics.csv` — pooled secondary metrics (route 13.2.1)
- `03_raw_E10/e10_final_models/test_metrics_macro.csv` and `test_metrics_by_class.csv` — per-position results (route 13.1)
- `01_execution_checkpoint_E00_E07/e04_split/cohort_change_by_dataset.csv` — the per-horizon cohort-change counts

## 3. Procedure actually executed

**Coverage.** All four horizons, all four algorithms, both co-primary metrics, all three contrasts versus RS1, at both the overall and per-position levels. 96 overall performance rows, 768 per-position rows (macro **and** per-class), 168 delta rows, 40 monotonicity rows, 60 co-primary disagreement rows.

**Deltas and directions.** Each delta is `v(later) − v(RS1)`; direction is `+`/`−`/`0` with an exact zero reported only on exact equality. Monotonic non-decreasing is computed and published as **descriptive only** — never required, never a filter.

**Caveats attached mechanically.** The cohort caveat is a column on **every one of the 768** per-position rows and is drawn onto every E3 figure canvas; the strata caveat is drawn onto every E2 figure canvas. They are properties of the artefacts, not prose in a report.

**Figures.** E2 as three panels — position-stratified Macro ROC AUC, position-stratified Macro AP **with its no-skill baseline drawn**, and pooled Macro F1 as the secondary panel — plus E3 as four position panels for each co-primary metric.

## 4. Audit and gate results

| # | Assertion | Verdict | Detail |
|---:|---|---|---|
| 1 | E11 overall-horizon inputs present for all 16 (horizon, algorithm) | **PASS** | 112 rows read |
| 2 | overall performance: 4 horizons x 4 algorithms x (2 co-primary + 4 pooled secondary) = 96 rows | **PASS** | 96 |
| 3 | every AP row carries its no-skill baseline | **PASS** | 16 AP rows |
| 4 | per-position performance: 4 positions x 4 horizons x 4 algorithms x (6 macro + 6 per-class) = 768 rows | **PASS** | 768 |
| 5 | the cohort caveat is attached to EVERY per-position row | **PASS** | 768 rows |
| 6 | deltas cover every (level, algorithm, metric, contrast): 168 rows | **PASS** | 168 |
| 7 | direction consistency summarised for both levels, both co-primary metrics, all three contrasts | **PASS** | 12 |
| 8 | monotonicity observed and recorded as DESCRIPTIVE for overall and per-position, both co-primary metrics | **PASS** | 40 rows; monotone in 19 |
| 9 | co-primary disagreement flagged for every (level, algorithm, contrast) | **PASS** | 60 rows; overall disagreements 2/12, per-position 3/48 |
| 10 | E04 cohort-change counts carried into E13 for the caveat | **PASS** | 16 rows, total players differing from the RS1 cohort: 557 |
| 11 | Figures E2 (3 panels) and E3 (2 metrics x 4 positions) written | **PASS** | 5 figures |
| 12 | the strata caveat is printed on every overall figure and the cohort caveat on every per-position figure | **PASS** | drawn into the figure canvas, not only in the CSV |
| 13 | H1 verdict drawn from exactly one of the three frozen labels | **PASS** | consistent evidence supporting H1 |
| 14 | every underlying delta is published beside the verdict | **PASS** | 168 delta rows in horizon_deltas.csv |
| 15 | no significance test was applied to H1 | **PASS** | no p-value, no confidence interval, no inferential procedure |
| 16 | the H1 label is a documented qualitative reading of both co-primary metrics, with its basis published beside it, not an arithmetic counting rule | **PASS** | 4 published basis statements in H1_FINDINGS.md |
| 17 | materiality was assessed in MAGNITUDE terms, which is descriptive and not an inferential test | **PASS** | worst negative 0.0071 vs smallest full-span gain 0.0607 |

## 5. Output inventory

16 files, each with its SHA-256 recorded in `audit/E13_OUTPUT_INVENTORY.csv`.

| Path | Bytes |
|---|---:|
| `audit/E13_AUDIT.csv` | 2004 |
| `audit/E13_AUDIT.json` | 3640 |
| `audit/E13_OUTPUT_INVENTORY.csv` | 1608 |
| `cohort_change_counts.csv` | 324 |
| `coprimary_disagreement.csv` | 2619 |
| `direction_consistency.csv` | 679 |
| `figures/E2_overall_h1_ap.png` | 56280 |
| `figures/E2_overall_h1_f1.png` | 55519 |
| `figures/E2_overall_h1_roc_auc.png` | 63743 |
| `figures/E3_position_h1_average_precision.png` | 96639 |
| `figures/E3_position_h1_roc_auc.png` | 91881 |
| `findings/H1_FINDINGS.md` | 4317 |
| `horizon_deltas.csv` | 12192 |
| `horizon_performance_by_position.csv` | 127857 |
| `horizon_performance_overall.csv` | 4757 |
| `monotonicity_observed.csv` | 4522 |

## 6. Numerical findings

**Verdict: `consistent evidence supporting H1`** — one of the three frozen PLAN §16.3 labels.

The primary evidence is the position-stratified overall construction (routes 13.2.2 / 13.2.3), not a simplified average across positions.

| | Macro ROC AUC | Macro AP |
|---|---|---|
| positive overall deltas | 11 of 12 | 11 of 12 |
| RS1 → RS1_5, all four algorithms | **all positive** | **all positive** |
| range of full-span gains | +0.085 to +0.166 | +0.061 to +0.204 |

The two negative deltas are **both at the shortest contrast RS1 → RS1_2** and are −0.0071 (LOGREG, ROC AUC) and −0.0028 (MLP, AP). Both co-primary direction disagreements occur in those same two cells. Against full-span gains an order of magnitude larger, they do not constitute material disagreement.

Monotonic non-decreasing: **6 of 8** overall series and **13 of 32** per-position series — reported descriptively and never used as a filter.

Every Macro AP value is read against its mandatory positives-weighted no-skill baseline (~0.338), so the AP gain is a real improvement over prevalence.

Cohort-change total carried from E04: **557** players differ from their RS1 position cohort across the 16 datasets.

## 7. Anomalies and undefined cases

- No undefined or NaN value entered the H1 analysis.
- Two negative overall deltas, both at the shortest contrast, both sub-0.01 in magnitude; published in full rather than suppressed.
- 2 of 12 overall and 3 of 48 per-position co-primary direction disagreements, all recorded in `coprimary_disagreement.csv`.

## 8. Deviations from the frozen plan

- **A correction to my own implementation, recorded rather than hidden.** The first implementation derived the verdict arithmetically from a counting rule (`positive deltas ≥ 10 of 12` **and** zero co-primary disagreement), which returned `mixed evidence`. That was wrong on two counts: PLAN §16.3 explicitly forbids a counting threshold, and requiring *zero* disagreement is far stricter than the rule's word "materially". The audit assertion claiming no threshold had been used was therefore false. Both were corrected: the label is now a documented qualitative reading whose basis is published beside it, materiality is assessed in magnitude terms (descriptive, not inferential), and the audit now asserts only what is true. Classified **A** — a defect in my implementation of a frozen rule, not a change to the rule.
- A leftover no-op scaffold block was removed from the script. Classified **A**.

## 9. Acceptance

**E13 is ACCEPTED and frozen for downstream use.** E18 collects the H1 tables, the five figures and `H1_FINDINGS.md`. Nothing in H1 may influence any model or any later selection.

