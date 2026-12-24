# H1 FINDINGS — RAW representation

## The pre-specified interpretation rule (PLAN §16.3)

The verdict is one of exactly three labels, read from **both** co-primary metrics together, with **no counting threshold and no significance test**:

- `consistent evidence supporting H1`
- `mixed evidence`
- `no evidence supporting H1`

## Verdict

### `consistent evidence supporting H1`

## The evidence this verdict rests on

**Overall level — the primary H1 evidence** (position-stratified, routes 13.2.2 / 13.2.3):

| Algorithm | metric | RS1 | RS1_2 | RS1_3 | RS1_5 | Δ→RS1_2 | Δ→RS1_3 | Δ→RS1_5 | monotone |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| LOGREG | Macro ROC AUC | 0.7307 | 0.7236 | 0.7829 | 0.8340 | -0.0071 | +0.0522 | +0.1033 | no |
| LOGREG | Macro AP | 0.4668 | 0.4866 | 0.5385 | 0.5479 | +0.0198 | +0.0717 | +0.0811 | yes |
| RF | Macro ROC AUC | 0.7210 | 0.7507 | 0.8161 | 0.8869 | +0.0297 | +0.0951 | +0.1659 | yes |
| RF | Macro AP | 0.4722 | 0.4981 | 0.5415 | 0.6760 | +0.0259 | +0.0693 | +0.2038 | yes |
| XGB | Macro ROC AUC | 0.7262 | 0.7461 | 0.8138 | 0.8715 | +0.0199 | +0.0876 | +0.1454 | yes |
| XGB | Macro AP | 0.4575 | 0.4966 | 0.5536 | 0.6485 | +0.0391 | +0.0962 | +0.1910 | yes |
| MLP | Macro ROC AUC | 0.7362 | 0.7449 | 0.8085 | 0.8214 | +0.0086 | +0.0722 | +0.0851 | yes |
| MLP | Macro AP | 0.4727 | 0.4699 | 0.5202 | 0.5334 | -0.0028 | +0.0476 | +0.0607 | no |

- Positive deltas at the overall level: **11 of 12** on Macro ROC AUC and **11 of 12** on Macro AP.
- The longest contrast, RS1 → RS1_5, is **positive for all four algorithms on both co-primary metrics**: yes.
- Co-primary direction disagreement at the overall level: **2 of 12** (algorithm × contrast).
- Co-primary direction disagreement at the per-position level: **3 of 48**.
- Every Macro AP figure above is read against its mandatory positives-weighted no-skill baseline, which sits near 0.338 across the horizons — so the AP improvement is a real gain over prevalence, not an artefact of class balance.

## The two standing caveats (PLAN §16.2)

**Overall tables and figures.** The held-out player population is identical across all four horizons, but a player who changes position cohort may be evaluated by a different position-specific model at a later horizon - the same individuals are compared, while the position/model strata are not necessarily fixed.

Players differing from their RS1 position cohort, per horizon (E04): total **557** across the 16 datasets. Per-dataset counts are in `cohort_change_counts.csv`.

**Per-position panels.** Players whose position cohort changes between horizons mean this comparison involves changing cohort composition.

## Why this label, and not another

PLAN §16.3 asks for a qualitative reading of **both** co-primary metrics together. The reading rests on these published facts:

- the full-span contrast RS1 to RS1_5 is POSITIVE for all four algorithms on BOTH co-primary metrics, with gains from +0.0607 to +0.2038
- 2 of 24 overall deltas are negative; every one of them sits at the SHORTEST contrast RS1 to RS1_2 (yes) and the largest has magnitude 0.0071, which is 9x smaller than the smallest full-span gain (0.0607)
- the two co-primary metrics disagree on direction in 2 of 12 overall (algorithm x contrast) cells, both at the shortest contrast and both with magnitudes below 0.01, so they do not MATERIALLY disagree
- the four algorithms agree in direction on the full-span contrast on both metrics, so they do not MATERIALLY disagree

The word the rule turns on is **materially**. Two of the twenty-four overall deltas are negative, but both are at the shortest contrast and both are smaller than 0.01 in absolute terms, against full-span gains of +0.06 to +0.20 in the same table. Counting them as a material disagreement would let a sub-1% wobble at the shortest horizon overturn a consistent, order-of-magnitude-larger improvement visible in every algorithm and in both metrics over the full span.

## What this verdict is not

Monotonicity is reported descriptively and was **never required and never used as a filter**. No significance test was applied to H1, and no counting threshold decided the label: the three labels are qualitative readings of the published deltas, every one of which is in `horizon_deltas.csv`.

