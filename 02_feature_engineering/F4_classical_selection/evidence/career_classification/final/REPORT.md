# Closure report — classical career-classification feature engineering and statistical selection

**Status: COMPLETE.** The approved methodology is applied, the selection is frozen, and the result
is independently verified. Nothing downstream has begun: no model is trained, no LLM-Select run, no
MALMAS selection performed, and no feature engineering started for another objective.

Date: 2026-12-22 · Methodology: `METHODOLOGY.md` (byte-identical to `../PROPOSAL.md`) ·
Verification: `VALIDATION.txt` · Build log: `BUILD.txt`

---

## 1. What was approved, and what was applied

| | |
|---|---|
| **Relevance criteria** | η² · \|Spearman ρ\| · max\|Cliff δ\| over scoreable contrasts |
| **Thresholds** | **η² ≥ 0.0085 · \|ρ\| ≥ 0.085 · max\|δ\| ≥ 0.12495** — a uniform 15% relaxation of the literature benchmarks |
| **Decision rule** | pass **at least 2 of 3** |
| **Unordered categoricals** | pool at 10 distinct players → group **ω² ≥ 0.010** → one-hot, no dropped reference level |
| **Ordinal variables** | `tier`, `tier_best`, `club_tier` stay ordinal and are screened as numeric |
| **Redundancy** | \|Pearson r\| ≥ 0.90, iterative, five-step retention rule on each pair's common rows |
| **Fitting population** | **development rows only**, in all 16 datasets |

Applied exactly as approved. No threshold, rule, gate or procedure was changed during
implementation.

## 2. The result

**1,692 candidate variables → 925 relevant → 129 removed → 796 selected (47.0%)**, served as
**838 feature columns** (787 numeric + 51 indicators). 12 candidates parked at the validity gate
(4 for coverage, 8 constant at full coverage). 133 encoded-column removals, of which 4 are `foot`
indicators — hence 129 variable removals.

| dataset | rows | dev rows | cand | relevant | removed | **variables** | **columns** | numeric | ind |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| clsA_GK_single | 135 | 110 | 36 | 25 | 3 | 22 | **22** | 22 | 0 |
| clsA_DEF_single | 795 | 653 | 95 | 35 | 5 | 30 | **30** | 30 | 0 |
| clsA_MID_single | 681 | 553 | 95 | 44 | 6 | 38 | **38** | 38 | 0 |
| clsA_FWD_single | 490 | 398 | 95 | 73 | 12 | 62 | **67** | 60 | 7 |
| clsB_GK_single | 255 | 211 | 36 | 30 | 3 | 27 | **27** | 27 | 0 |
| clsB_DEF_single | 1,431 | 1,154 | 95 | 50 | 6 | 44 | **44** | 44 | 0 |
| clsB_MID_single | 1,156 | 938 | 95 | 58 | 10 | 48 | **48** | 48 | 0 |
| clsB_FWD_single | 912 | 733 | 95 | 70 | 11 | 59 | **63** | 58 | 5 |
| clsA_GK_multi | 405 | 330 | 68 | 39 | 3 | 36 | **36** | 36 | 0 |
| clsA_DEF_multi | 2,417 | 1,981 | 151 | 61 | 6 | 55 | **55** | 55 | 0 |
| clsA_MID_multi | 1,977 | 1,604 | 153 | 82 | 12 | 70 | **70** | 70 | 0 |
| clsA_FWD_multi | 1,504 | 1,227 | 153 | 86 | 14 | 73 | **82** | 71 | 11 |
| clsB_GK_multi | 395 | 319 | 68 | 43 | 6 | 38 | **38** | 37 | 1 |
| clsB_DEF_multi | 2,293 | 1,880 | 151 | 65 | 7 | 58 | **58** | 58 | 0 |
| clsB_MID_multi | 1,826 | 1,480 | 153 | 82 | 15 | 67 | **82** | 66 | 16 |
| clsB_FWD_multi | 1,444 | 1,172 | 153 | 82 | 14 | 69 | **78** | 67 | 11 |
| **TOTAL** | **18,116** | **14,743** | **1,692** | **925** | **133** | **796** | **838** | **787** | **51** |

`relevant` and `removed` are in feature-column units; `variables` is the candidate-variable unit.
Dataset dimensions range from **22 to 82 columns**. No count, quota or budget was imposed anywhere.

## 3. What was verified, and how

`select/verify.py` — **79 checks, 79 passed, 0 failed** (`VALIDATION.txt`). Separately,
`../scripts/s20_verify.py` re-derives every figure quoted in `METHODOLOGY.md` from the evidence
files — **172 checks, 172 passed, 0 failed** (`../VERIFICATION.txt`). It is independent of the
freeze in three ways: it recomputes the selection from the source datasets rather than trusting the
build log; it checks the result against `ev/s18_selected.csv`, produced by a different
implementation in an earlier round; and it re-runs the original redundancy code
(`s05_core.redundancy`, which rescans every pair after every drop) on four datasets.

| what was checked | result |
|---|---|
| the approved totals, 796 variables and 838 columns | reproduced |
| the expected dimensions for **every** dataset (7 figures each) | all 16 match |
| refitting from source on development rows | reproduces all 16 selections exactly |
| every stored statistic, recomputed from the frozen data's development rows | 787 statistics, max absolute difference **9.9 × 10⁻¹⁷** |
| agreement with the independent research-pipeline selection | all counts agree; sets agree in 15 of 16 datasets, with the one documented exception below |
| the original redundancy implementation, on 4 datasets | identical survivor counts; identical identities bar that same pair |
| identifiers, target, split assignment, every metadata column | identical row-for-row in all 16 |
| the decision record (1,692 relevance rows, 133 removals, 28 pooling specs, 12 parks) | reconciles exactly: 796 + 129 + 12 + 755 = 1,692 |
| the encoding on disk | only 0 / 1 / NaN, at most one 1 per row, NaN rows matching the source variable |
| the fold-refit path | a 70%-of-players fold fits its own selection and transforms held-out rows |
| scope boundary of `final/select/` | no estimator, resampling, imputation or scaling identifier |

**The one documented difference.** The investigation scripts call `s05_core.passes(st)` inside the
redundancy routine without threshold arguments, so redundancy **step 1** counted relevance criteria
at the *literature* benchmarks even when relevance had used the relaxed ones. The frozen
implementation applies the adopted thresholds throughout, as §5 of the methodology specifies. The
effect is eight decisions moving from step 1 to step 4 — the breakdown is **5 / 60 / 6 / 57 / 5**
rather than 13 / 60 / 6 / 49 / 5 — and **one tied pair in one dataset** resolving differently:
in `clsB_MID_multi` at |r| = 0.911, `BA_key_passes_vs_mean_prior` is kept rather than
`BA_key_passes_slope`. Every stage count and every per-dataset dimension is unchanged.
`decide/redundancy.csv` is authoritative; `ev/s18b_drops.csv` is retained as the record of the
pipeline's behaviour; the verifier asserts this is the only difference between them.

## 4. Documentation corrections applied before the freeze

All nine approved corrections, each measured rather than reworded (`ev/s21_*`):

| # | correction | where |
|---|---|---|
| 1 | η² measures the share of **the feature's own** variance lying between classes, not class-membership variance explained; descriptive effect-size estimation separated from ANOVA inference, with the earlier "inherits the ANOVA assumptions" claim withdrawn | §1.1, §1.2 |
| 2 | **129** candidate-variable removals distinguished from **133** encoded-column removals, reconciled by the 4 pruned indicators at every rung | §2.1, §4.5, §6 |
| 3 | the goalkeeper 32.4% labelled P(pass \| uninformative) and separated from the 29.9% estimated FDP; the ratio (1.90 against 9.33) given as the assumption-free statement | §2.6, §5.2, §8 |
| 4 | the professional-development median max\|δ\| of **0.097 exceeds the 50% threshold of 0.0735**, with the per-rung criterion pass rates that show why the category jumps there | §2.2, §3.2 |
| 5 | the category table split into candidate-variable and feature-column units; `other current-season context` corrected from 123/127/129/137 to **81/85/87/95** in the unit its denominator is in | §2.2 |
| 6 | the permutation-stage redundancy approximation disclosed in a note beside the null tables (10 of 133 pairs), and the observed-minus-null difference reframed as a **pass-rate gap**, not a quantity of signal; the FDP labelled assumption-dependent everywhere it appears | §2.3, §2.4, §3.1, §3.2, §5.2 |
| 7 | the η²-vs-ω² small-population bias corrected: the gap is ≈ 2/n and therefore **largest** where n is smallest — **0.0182 median in `clsA_GK_single`, more than twice the adopted threshold** — not "below 0.002 in the smallest dataset"; 35 of 1,652 selections would move under ω², and the procedure is unchanged | §4.4, §8 |
| 8 | the market-value temporal-validity conclusion scoped to what was verified: the window arithmetic and the registry provenance of the **eight** market-value-derived candidates, with the upstream valuation series explicitly not audited | §7, §8 |
| 9 | the full sensitivity analysis, literature, alternative-measure investigation, decision-rule comparison and limitations all preserved; limitations extended from 12 to 14 | throughout |

## 5. What was preserved, and what was not touched

- The **16 source candidate datasets**, their registries and their input lists under
  `career_classification/historical/data/` were read and **not modified**. The shared raw
  infrastructure is untouched.
- Every final dataset carries **all rows of all splits**, with `pid`, `obs_id`, `final_class`,
  `split`, `depth`, `cutoff_season` and the panel slot columns identical row-for-row to the source.
- **No selection decision saw a non-development row.** Verified by recomputing all 787 selected
  features' statistics from the development rows of the frozen data and matching to 10⁻¹⁷. The
  complementary experiment — refitting on the full population to show it gives a different answer —
  was deliberately **not** run, because it would read the test split.
- The two unencoded supporting categoricals (`passport_country`, `pos_list`) remain out of scope and
  are not carried into the final datasets; they are present, unchanged, in the source.

## 6. Reusability

`select/clsfs.py` is a self-contained implementation (numpy, pandas, scipy only) exposing
`fit(frame, candidates, ...) → Selection` and `transform(frame, selection) → DataFrame`. `fit` looks
only at the rows it is given, so refitting inside a cross-validation fold is the ordinary use, not a
special case; `transform` re-applies the fold's own pooling map and level list to held-out rows.
`Selection.to_dict()` serialises the fitted spec.

It takes any candidate pool, so it applies unchanged to MALMAS-generated and hybrid
career-classification pools under the same methodology. Two caveats are recorded in `README.md`: the
permutation null that calibrates the thresholds is specific to a pool and its populations and must
be re-measured for a new pool (`clsfs.restricted_permutation` is provided), and the correlation
stage is O(n²) in pool size, so a large pool should compute `clsfs.pair_matrix` once.

## 7. What this does and does not establish

A feature's presence in these datasets means it showed **measured marginal association** with the
target above a stated threshold, admitted at a stated and quantified rate of chance passage
(8.2% after the complete procedure, against 47.6% observed — a ratio of 5.84 to 1). It does **not**
mean the feature contributes to a model. A feature's absence means its measured marginal association
fell below that threshold; it does **not** mean the feature is uninformative, particularly in
combination with others. **No predictive evaluation has been run, so nothing here shows that the
adopted configuration is a predictive optimum** — it is a research-design decision informed by the
measured trade-off of the sensitivity ladder.

Carried forward for the paper, from `METHODOLOGY.md` §8: the goalkeeper small-population error rates
(32.4% null against 4.9% outside, 1.90 observed passes per null pass against 9.41, 29.9% estimated
FDP, 110–211 distinct players); the assumption-dependence of every FDP
estimate; the η² small-population bias; the market-value construct and criterion overlap; the
position-dependent retention; and the fact that mutual information ranks features differently and
was not adopted, so the features it would favour are never examined.

## 8. Not started

Model training, LLM-Select, MALMAS selection and feature engineering for the other objectives
remain unbegun, as instructed. The next step is whichever of those is approved.
