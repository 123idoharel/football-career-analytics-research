# Statistical feature selection for career classification — authoritative methodology

**Status: APPROVED and IMPLEMENTED.** The consolidated methodology and the 15% uniform threshold
relaxation were approved on 2026-12-22; the nine approved documentation corrections are applied in
this revision; the selection is frozen and applied to all 16 datasets under `final/`.

This file is the single source. `final/METHODOLOGY.md` is a byte-identical copy published inside the
final-selection directory, and `final/select/verify.py` asserts that the two are identical, so they
cannot diverge.

No model is fitted, no cross-validation is run, no hyperparameter is tuned, the test split is never
read for any selection decision, and no approved dataset, population, target or split is modified.

**Corrections applied in this revision** (each measured, not merely reworded; `evidence/s21_*`):
η² is a decomposition of the **feature's** variance, not of class membership (§1.1, §1.2);
descriptive effect-size estimation is separated from ANOVA inference (§1.2);
**129** candidate-variable removals are distinguished from **133** encoded-column removals
(§2.1, §4.5, §6); the goalkeeper null pass rate is labelled P(pass | uninformative) and separated
from the 29.9% estimated FDP (§2.6, §5.2, §8); the professional-development median max|δ| of
**0.097 exceeds the 50% threshold of 0.0735** (§2.2, §3.2); the mixed-unit category table is split
into two units (§2.2); the permutation-stage redundancy approximation is disclosed beside the null
tables (§2.3); the observed-minus-null difference is reframed as a pass-rate gap and not a quantity
of signal (§2.4, §3.2); the η²-versus-ω² small-population bias is corrected — **0.0182 in the
smallest dataset, not "below 0.002"** (§4.4); and the market-value temporal-validity conclusion is
scoped to the eight inputs actually verified (§7).

**One further correction, found by the freeze itself:** the investigation scripts counted the
redundancy step-1 relevance criteria at the **literature** thresholds rather than the adopted ones.
The frozen implementation is consistent; the step breakdown is **5 / 60 / 6 / 57 / 5**, not
13 / 60 / 6 / 49 / 5; every count and every per-dataset dimension is unchanged, and one tied pair in
one dataset resolves differently (§4.5).

## The adopted specification

| | |
|---|---|
| **Relevance criteria** | η² · \|Spearman ρ\| · max\|Cliff δ\| over scoreable contrasts |
| **Decision rule** | pass **at least 2 of 3** |
| **Thresholds** | **η² ≥ 0.0085 · \|ρ\| ≥ 0.085 · max\|δ\| ≥ 0.12495** (a uniform 15% relaxation of the literature benchmarks) |
| **Unordered categoricals** | pool at 10 distinct players → group ω² ≥ 0.010 → one-hot encode |
| **Ordinal variables** | `tier`, `tier_best`, `club_tier` stay ordinal and are screened as numeric |
| **Redundancy** | \|Pearson r\| ≥ 0.90, iterative, five-step retention rule on common rows |
| **Result** | **1,692 candidate variables → 796 selected (47.0%)**, served as **838 feature columns** |

### A note on units, used consistently throughout

Two counts are reported everywhere and are never mixed:

- **Candidate variables — 1,692** = 1,664 numeric features + **28 unordered categorical variables**.
  A categorical variable is one candidate however many levels it has.
- **Feature columns** = what a model receives: numeric features + **one-hot indicator columns**.
  The 9 selected categorical variables expand to 55 indicators, of which 51 survive redundancy.

A percentage is quoted within one unit only. "838 columns out of 1,692 candidates" would be a
category error, which earlier drafts committed; the correct statements are **796 of 1,692 candidate
variables (47.0%)** and **838 feature columns**.

---

## 1. Literature-based starting point

### 1.1 The three criteria and what each measures

| criterion | statistic | what it measures | why it is in the set |
|---|---|---|---|
| 1 | **η²** = SS_between-class / SS_total | the share of **the feature's own** variance that lies between the three classes | the only criterion sensitive to a difference in *level* between classes regardless of ordering |
| 2 | **Spearman ρ** between feature and class rank | monotone ordinal association | the only criterion that uses the *order* Regular < Elite < Superstar |
| 3 | **max\|Cliff δ\|** over the three class contrasts | the largest stochastic dominance between any two classes | the only criterion that can fire on a **single class boundary** |

**η² is a decomposition of the feature, not of the target.** The feature is the response in the
one-way layout and the class is the grouping factor, so η² answers "how much of the spread in this
metric is between classes rather than within them." It is **not** the share of class-membership
variance explained by the feature, and it is not a measure of how well the feature would predict the
class. The direction matters for interpretation and the document keeps it consistent throughout.

**Why these three complement one another.** They fail in different places, and that is the point:

- η² is built from group **means** and a total sum of squares, so it is scale-dependent, sensitive to
  outliers, and not invariant to a monotone transformation of the feature — the two rank-based
  criteria are invariant to all three.
- Spearman ρ is blind to any **non-monotone** relationship. A feature that separates Superstars from
  everyone while leaving Regular and Elite indistinguishable has ρ near zero.
- Cliff's δ ignores the ordinal structure across all three classes and can be large on one contrast
  while the overall trend is flat.

The complementarity is measurable rather than asserted. Across the 1,652 screened feature-cells
there are **216 cells where the Elite→Superstar contrast separates (\|δ\| ≥ 0.147) while
Regular→Elite does not (< 0.10)** — the class-specific case a purely monotone criterion cannot see.
Of the 80 of those that are selected, **53 fail Spearman entirely** and qualify on η² and Cliff. The
clearest instances are two goalkeeper features with ρ = −0.003 and ρ = +0.004 — no monotone trend
whatever — carrying Cliff deltas of 0.230 and 0.259.

### 1.2 The original thresholds, their meaning and their sources

| threshold | statistical meaning | source | status |
|---|---|---|---|
| η² ≥ 0.01 | **1% of the feature's own variance lies between the three classes** rather than within them | Cohen (1988) | **established effect-size convention** |
| \|ρ\| ≥ 0.10 | a "small" correlation | Cohen (1988) | **established effect-size convention** |
| max\|δ\| ≥ 0.147 | a "small" stochastic dominance; ≈ 57% of cross-pairs favour one class | Romano et al. (2006), calibrated to Cohen's d = 0.20 | **established effect-size convention** |
| \|r\| ≥ 0.90 | near-collinearity between two predictors | Hall (1999); also the preliminary study's own threshold | **convention, plus continuity** |

**These are conventions for describing an effect, not thresholds validated for feature selection.**
This distinction matters and is made explicitly in the paper. Cohen's benchmarks were proposed to
help researchers interpret the magnitude of a reported effect in behavioural research; they were
never derived, and have never been validated, as decision boundaries for admitting a predictor to a
model. Romano et al. calibrate δ to Cohen's d and inherit the same status. Nothing in that
literature licenses the claim that a feature at η² = 0.011 belongs in a model and one at η² = 0.009
does not.

**Descriptive effect-size estimation is not ANOVA inference, and only the first is used here.**
η² is computed as `F(k−1) / (F(k−1) + (n−k))`, which for a one-way layout is algebraically identical
to SS_between / SS_total. As a **description of the sample** that ratio is exact and assumes nothing
about the distribution of the feature: it is a sum-of-squares decomposition, not a test. The
normality and equal-variance assumptions of ANOVA govern something different — the *inferential*
reading of the F statistic, meaning its p-value, its confidence interval, and how faithfully the
sample η² estimates the population quantity. **No p-value is taken from the F statistic anywhere in
this study**; the only calibration used is the restricted permutation null of §4.7, which makes no
distributional assumption at all. The consequences of the assumption violation are therefore
confined to estimation quality — a heavy-tailed or heteroscedastic feature gives a noisier η², and
a small population gives a positively biased one (§4.4) — and not to the validity of η² as a
description of the sample. Earlier drafts stated that η² "inherits the ANOVA assumptions", which
conflated the two; that claim is withdrawn and replaced by the narrower one just made.

They were adopted as the **starting point** for three reasons, all of which survive the relaxation:

1. They are external to this data, so the initial reference point is not chosen from the thing being
   measured.
2. They are citable, which makes the methodology reproducible by a reader who does not have our
   data.
3. They are on the natural scale of each statistic, so one threshold vector applies to all three
   criteria without a rescaling step.

What they are **not** is a validated operating point for this task. §2 and §3 therefore treat the
relaxation as a research-design decision, measured against the permutation null, rather than as a
departure from an established standard.

### 1.3 Thresholds that *are* validated on our data

| element | basis |
|---|---|
| **2-of-3 decision rule** | no literature convention exists; chosen on the measured null calibration of §1.4 |
| **ω² ≥ 0.010 for categoricals** | forced by measurement: η² ≥ 0.01 admits 77.3% of pure noise at 20 levels, 96.3% at 26 |
| coverage ≥ 50%, ≥ 20 complete cases | validity gates, §5 |
| ≥ 10 distinct players per scored Cliff contrast | support gate, §5 |
| ≥ 100 rows / ≥ 50 distinct players per correlated pair | redundancy gate, §5 |
| 10 distinct players for categorical pooling | §5 |
| **the 15% relaxation factor** | §2–§3: a research-design decision, measured, not a published benchmark |

### 1.4 How the investigation supports 2-of-3

Five decision rules were compared on identical statistics, each with a stated justification
(`evidence/s14_*`). All figures are at the **original** thresholds unless stated.

| rule | columns | null (relevance) | null (complete) | observed/null ratio (complete) |
|---|---:|---:|---:|---:|
| 1-of-3 | 980 | 26.5% | 23.3% | 2.41 |
| **2-of-3** | **749** | **6.0%** | **5.4%** | **7.81** |
| 2-of-3, or 3-of-3 at −15% | 763 | 6.6% | 5.9% | 7.24 |
| 2-of-3 at −15% *(the adopted configuration)* | 838 | 9.1% | 8.2% | 5.84 |
| Fisher + Benjamini-Hochberg, q = 0.10 | 837 | 0.2% | 0.2% | — |

Every ratio in this document is computed after the **complete** procedure, so that the figures here
and in §2.4 are on one basis. (At the relevance stage alone the ordering is identical — 2.47 / 8.24 /
7.60 / 6.06 — because redundancy removal is close to proportional across rules.)

**2-of-3 has the highest ratio of observed to null passes of any fixed-threshold rule.** Requiring
only one criterion admits noise at 26.5%; requiring all three would reject features carried by two
strong criteria, including `A5_max_fee_log`, which in three datasets passes on Spearman and Cliff
while η² is below the line.

Two further findings bear on the rule:

- **A "consistent but sub-threshold" escape route has almost nothing to act on.** The rule "2-of-3
  at the original thresholds, **or all three** at −15%" — exactly the intersection-union form
  (Berger 1982) that would rescue a feature just below every line — admits **14 feature-cells out of
  1,652 (0.85%)**. Features are not clustering just under all three thresholds.
- **A p-value-combining rule is not usable in this design.** Fisher's method over permutation
  p-values with BH control is well calibrated under a complete null, but its severity **tracks how
  much data a dataset holds**. Relative to 2-of-3 it selects between **0.50×** (`clsA_GK_single`, 110
  rows) and **1.50×** (`clsB_DEF_single`, 1,154 rows) as many features — a threefold swing, with a
  rank correlation of **0.879 against population size** and 0.735 against candidate-pool size. A
  permutation p-value gets smaller as the population grows, so the same effect size clears BH in a
  large dataset and fails in a small one. Since this research compares feature-engineering approaches
  across datasets of very different sizes, a screen whose stringency moves with the population would
  make those comparisons unequal: the goalkeeper sets would be penalised twice, once by noise and
  once by the rule. Its 0.2% figure is also **not** an FDP estimate — see §5.2.

---

## 2. Threshold sensitivity analysis

A **uniform** ladder: every threshold relaxed by the same proportion, so the configurations differ
in one parameter. All keep 2-of-3, the approved categorical procedure and the approved redundancy
procedure. Evidence: `evidence/s18_*`. The non-uniform single-criterion variants from the earlier
round (η² alone at 0.005/0.015, ρ alone at 0.05/0.15, δ alone at 0.10/0.20) are retained in
`evidence/s06_sensitivity.csv` and are consistent with what follows.

| relaxation | η² | \|ρ\| | max\|δ\| | |
|---|---:|---:|---:|---|
| 0% | 0.01000 | 0.1000 | 0.14700 | the literature benchmarks |
| **15%** | **0.00850** | **0.0850** | **0.12495** | **ADOPTED** |
| 30% | 0.00700 | 0.0700 | 0.10290 | |
| 50% | 0.00500 | 0.0500 | 0.07350 | excessive permissiveness |

### 2.1 Retained before and after redundancy removal

**Candidate variables** (of 1,692):

| relaxation | relevant | rel % | removed by redundancy | final | final % |
|---|---:|---:|---:|---:|---:|
| 0% | 829 | 49.0% | 122 | 707 | 41.8% |
| **15%** | **925** | **54.7%** | **129** | **796** | **47.0%** |
| 30% | 1022 | 60.4% | 141 | 881 | 52.1% |
| 50% | 1183 | 69.9% | 161 | 1022 | 60.4% |

**Feature columns**:

| relaxation | relevant | removed by redundancy | final | numeric | indicators |
|---|---:|---:|---:|---:|---:|
| 0% | 875 | 126 | 749 | 698 | 51 |
| **15%** | **971** | **133** | **838** | **787** | **51** |
| 30% | 1068 | 145 | 923 | 872 | 51 |
| 50% | 1229 | 165 | 1064 | 1013 | 51 |

**The two removal counts are different quantities and are reported separately.** At the adopted
configuration redundancy makes **133 encoded-column removals**, of which **4 are `foot` indicator
columns**; it therefore removes **129 candidate variables**. Dropping one indicator does not remove
the categorical variable it came from — the variable's other levels remain encoded and the variable
stays selected — so 133 − 4 = 129 reconciles the two units exactly. The same arithmetic holds at
every rung (126 − 4 = 122, 145 − 4 = 141, 165 − 4 = 161), because the same four indicators are
pruned in every configuration.

The indicator count is constant because the ω² criterion for categorical variables is untouched by
the relaxation.

### 2.2 Retention by feature category

The "offered" denominator is in **candidate variables**, so the retention percentages are quoted in
that unit. Feature-column counts follow in a separate table, without percentages — the two units do
not share a denominator, and earlier drafts mixed them in the single row where it matters (`other
current-season context` is the category that holds all 28 categorical variables).

**Candidate variables retained, after redundancy** (of 1,692):

| category | offered | 0% | 15% | 30% | 50% |
|---|---:|---:|---:|---:|---:|
| **raw professional metrics** | 924 | 416 (45%) | **473 (51%)** | 525 (57%) | 598 (65%) |
| engineered current-season | 156 | 112 (72%) | 121 (78%) | 127 (81%) | 131 (84%) |
| economic information | 32 | 32 (100%) | 32 (100%) | 32 (100%) | 32 (100%) |
| other current-season context | 172 | 81 (47%) | 85 (49%) | 87 (51%) | 95 (55%) |
| economic development | 48 | 41 (85%) | 43 (90%) | 44 (92%) | 46 (96%) |
| **professional development** | 312 | 21 (7%) | **35 (11%)** | 55 (18%) | 102 (33%) |
| other historical | 48 | 4 (8%) | 7 (15%) | 11 (23%) | 18 (38%) |
| **TOTAL** | **1692** | **707 (41.8%)** | **796 (47.0%)** | **881 (52.1%)** | **1022 (60.4%)** |

**Feature columns retained, after redundancy** (counts only; the 28 categorical variables have no
fixed column count until they are encoded, so no percentage of 1,692 is meaningful here):

| category | 0% | 15% | 30% | 50% |
|---|---:|---:|---:|---:|
| raw professional metrics | 416 | 473 | 525 | 598 |
| engineered current-season | 112 | 121 | 127 | 131 |
| economic information | 32 | 32 | 32 | 32 |
| other current-season context | 123 | 127 | 129 | 137 |
| economic development | 41 | 43 | 44 | 46 |
| professional development | 21 | 35 | 55 | 102 |
| other historical | 4 | 7 | 11 | 18 |
| **TOTAL** | **749** | **838** | **923** | **1064** |

Only the `other current-season context` row differs between the two tables, by exactly the
indicator expansion: 85 selected variables there become 127 columns at the adopted configuration,
because 9 of them are categorical variables contributing 51 indicators between them.

The two categories of particular interest (feature columns):

| | 0% | 15% | 30% | 50% |
|---|---:|---:|---:|---:|
| raw professional metrics | 416 | **473** (+57) | 525 (+109) | 598 (+182) |
| professional development | 21 | **35** (+14) | 55 (+34) | 102 (+81) |

Professional development is the most threshold-sensitive category in the pool: it rises nearly
fivefold across the ladder, against 1.44-fold for raw professional metrics. Its median measured
association across all 312 candidates is **η² = 0.0023, \|ρ\| = 0.035, max\|δ\| = 0.097** (medians
over the eight multi-season datasets, the only place these features exist). The η² and \|ρ\| medians
sit below every rung on the ladder. **The max\|δ\| median does not: 0.097 exceeds the 50% threshold
of 0.0735**, and that is the mechanism behind the fivefold rise. Measured per rung, the share of
professional-development cells clearing each criterion is:

| relaxation | η² passes | \|ρ\| passes | max\|δ\| passes | selected 2-of-3 |
|---|---:|---:|---:|---:|
| 0% | 8.7% | 4.8% | 28.5% | 7.7% |
| **15%** | 12.5% | 9.3% | 35.9% | **13.1%** |
| 30% | 15.7% | 16.3% | 47.8% | 21.5% |
| 50% | 25.0% | 33.0% | 65.7% | 39.1% |

At 50% the Cliff criterion crosses the category's own median and fires on nearly two thirds of its
cells, which is enough to carry a large share of them to a second criterion. At the three stricter
rungs all three medians sit below the line, so what is admitted there is drawn from the upper tail
of the category rather than from its centre.

### 2.3 Permutation null pass rates, before and after redundancy

50 restricted player-block permutations per dataset, as shares of the 1,652 screened numeric
candidates. Each player's whole label block is permuted among players with the same number of rows,
which preserves the class multiset, the within-player label pattern and the cluster sizes.

| relaxation | null, relevance | null, complete | observed, relevance | observed, complete |
|---|---:|---:|---:|---:|
| 0% | 6.0% | 5.4% | 49.6% | 42.3% |
| **15%** | **9.1%** | **8.2%** | **55.4%** | **47.6%** |
| 30% | 14.2% | 12.5% | 61.3% | 52.8% |
| 50% | 26.9% | 23.5% | 71.1% | 61.3% |

> **One approximation, and it is confined to the "complete" null columns.** Every **observed**
> figure in this document uses the approved five-step retention rule, which recomputes both features
> on each correlated pair's common rows. The **null** figures in the "complete" columns apply the
> same walk order and the same \|r\| ≥ 0.90 criterion but resolve retention ties on **full-row**
> statistics, because recomputing common-row statistics inside 50 permutations × 16 datasets × 4
> configurations is not affordable. The two rules can differ only where a correlated pair has
> **incomplete overlap**, which is the case for **10 of the 133 decisions** at the adopted
> configuration (6 resolved on coverage, 4 on a material η² margin); for the other 123 the common
> rows *are* the full rows and the two rules coincide by construction. The approximation touches
> only the null columns of the tables in §2.3, §2.4, §2.5, §2.6 and §3.1. What it changes directly
> is **which** member of a correlated pair survives, not how many are removed at that step — one goes
> either way — though a different survivor can in principle lead to a different number of later
> decisions. **The relevance-stage null columns are exact**, since they involve no redundancy step at
> all. All of this is a property of the null estimates only; no selected feature set depends on it.

### 2.4 Information retained against susceptibility to chance

| relaxation | observed (complete) | null (complete) | **pass-rate gap** | **ratio** | estimated FDP |
|---|---:|---:|---:|---:|---:|
| 0% | 42.3% | 5.4% | 36.8 pts | **7.81** | 7.8% |
| **15%** | **47.6%** | **8.2%** | **39.5 pts** | **5.84** | **9.8%** |
| 30% | 52.8% | 12.5% | 40.3 pts | 4.21 | 12.8% |
| 50% | 61.3% | 23.5% | 37.8 pts | 2.60 | 19.4% |

**What the gap column is, and what it is not.** It is the arithmetic difference between two measured
pass rates: the share of candidates the rule admits on the real labels, minus the share it admits on
permuted labels. It is **not** a count or a proportion of genuine predictive signal, and it must not
be read as "39.5% of candidates are real." A univariate filter cannot identify which individual
features are informative, and the permutation null describes the behaviour of the *rule*, not the
status of any feature. The gap is used here for one narrow purpose — comparing configurations of the
same rule on the same data — and no quantity derived from it is interpreted as a measurement of
signal.

**On that comparison, the marginal return on relaxation turns after 15%.** The gap widens by
**+2.7 points** from 0% to 15%, by a further **+0.8 points** from 15% to 30%, and then **narrows by
2.5 points** from 30% to 50%: past the middle of the ladder the null pass rate grows faster than the
observed one. The ratio falls monotonically throughout, so there is no configuration at which
relaxation is free. The estimated FDP column rises monotonically and is **assumption-dependent** —
it is an estimate under the three conditions set out in §5.2, not a measurement and not a bound.

### 2.5 Position and history setting

Feature columns retained / null pass rate after the complete procedure:

| dataset | cand | 0% | 15% | 30% | 50% |
|---|---:|---|---|---|---|
| clsA_GK_single | 36 | 20 / 31% | 22 / 39% | 24 / 48% | 26 / 61% |
| clsA_DEF_single | 95 | 24 / 4% | 30 / 7% | 37 / 13% | 48 / 27% |
| clsA_MID_single | 95 | 23 / 6% | 38 / 10% | 47 / 17% | 54 / 32% |
| clsA_FWD_single | 95 | 60 / 12% | 67 / 18% | 70 / 26% | 75 / 42% |
| clsB_GK_single | 36 | 26 / 31% | 27 / 39% | 27 / 48% | 27 / 63% |
| clsB_DEF_single | 95 | 36 / 0% | 44 / 1% | 47 / 3% | 57 / 10% |
| clsB_MID_single | 95 | 43 / 1% | 48 / 2% | 51 / 5% | 62 / 15% |
| clsB_FWD_single | 95 | 61 / 2% | 63 / 5% | 67 / 10% | 72 / 23% |
| clsA_GK_multi | 68 | 31 / 17% | 36 / 24% | 40 / 32% | 48 / 46% |
| clsA_DEF_multi | 151 | 49 / 1% | 55 / 2% | 67 / 4% | 75 / 11% |
| clsA_MID_multi | 153 | 64 / 2% | 70 / 3% | 79 / 5% | 100 / 15% |
| clsA_FWD_multi | 153 | 74 / 3% | 82 / 5% | 94 / 9% | 107 / 21% |
| clsB_GK_multi | 68 | 37 / 26% | 38 / 34% | 41 / 42% | 49 / 55% |
| clsB_DEF_multi | 151 | 51 / 0% | 58 / 1% | 61 / 3% | 68 / 9% |
| clsB_MID_multi | 153 | 78 / 1% | 82 / 3% | 88 / 6% | 99 / 15% |
| clsB_FWD_multi | 153 | 72 / 5% | 78 / 8% | 83 / 13% | 97 / 24% |

Two stable patterns. **Version B datasets run markedly lower null rates than Version A** at every
configuration, because their populations are roughly twice as large. **Forward datasets retain far
more than defender datasets** — 67 against 30 in the single-season Version A cells — and this is a
genuine difference in measured association, not a threshold artefact. Restricted to the 87–88
candidates shared by all outfield positions, clsA_FWD_single shows a median η² of **0.0258** against
clsA_DEF_single's **0.0048**, and all three criteria move together rather than one carrying the
difference:

| on the shared candidates | η² passes | \|ρ\| passes | max\|δ\| passes |
|---|---:|---:|---:|
| clsA_FWD_single | 69.0% | 63.2% | 79.3% |
| clsA_DEF_single | 34.5% | 29.9% | 50.6% |

(Over each dataset's *full* screened set rather than the shared restriction the rates are 70.3 /
64.8 / 80.2 against 33.3 / 29.0 / 49.5 — the same picture, but the shared-candidate figures above
are the controlled comparison and are the ones the argument rests on.)

It is also not a sample-size effect: forwards have **fewer** rows (398 against 653) and yet larger
effects, which is the opposite of what a noise explanation predicts. The likely substantive reason
is that attacking output separates career outcomes more sharply than defensive output does, but that
is an interpretation of the measurement, **not something this filter establishes** — and it does not
license any inference about how well models will perform by position.

### 2.6 The goalkeeper limitation

| relaxation | GK columns | GK null | other columns | other null | disparity |
|---|---:|---:|---:|---:|---:|
| 0% | 114 | 24.6% | 635 | 2.8% | 8.8× |
| **15%** | **123** | **32.4%** | **715** | **4.9%** | **6.7×** |
| 30% | 132 | 40.7% | 791 | 8.7% | 4.7× |
| 50% | 150 | 54.5% | 914 | 19.3% | 2.8× |

The goalkeeper populations hold 110–211 distinct players against up to 1,154 elsewhere, so every
effect size there is estimated far more noisily and more estimates cross a fixed line by chance.
**The disparity is a property of the populations, not of the thresholds** — it is present at every
configuration, including the literature benchmarks — but the relaxation widens it in absolute terms,
from 24.6% to 32.4%.

**What the 32.4% is, stated precisely.** It is the proportion of goalkeeper candidates that the
complete procedure admits **when the labels carry no information** — an estimate of P(pass \| the
feature is uninformative). **It is not the proportion of the 123 retained goalkeeper columns that is
noise.** Those are different quantities with different denominators: the null rate is conditioned on
a feature being uninformative, while the second conditions on a feature having been selected. Naming
them together, measured on the same cells:

| | 0% | **15%** | 30% | 50% |
|---|---:|---:|---:|---:|
| GK null pass rate — P(pass \| uninformative) | 24.6% | **32.4%** | 40.7% | 54.5% |
| GK observed pass rate | 57.1% | **61.6%** | 66.2% | 75.3% |
| GK observed-to-null ratio | 2.32 | **1.90** | 1.62 | 1.38 |
| GK estimated FDP — **assumption-dependent** | 24.6% | **29.9%** | 35.2% | 39.5% |

Against 4.9% / 45.7% / 9.41 / **6.1%** respectively for the twelve outfield datasets at the adopted
configuration. The goalkeeper estimated FDP of **29.9%** is the figure that speaks to how much of
what was *kept* may be noise, and it is an estimate resting on the three §5.2 assumptions — not a
measurement and not a bound. Goalkeeper results must be reported with the population sizes
(110–211 distinct players), with the null pass rate, and with the estimated FDP labelled as an
estimate; the single most defensible statement is the ratio, **1.90 observed passes per null pass
against 9.41 outside goalkeepers**, because it involves no mixture assumption at all.

---

## 3. Justification for the adopted 15% relaxation

### 3.1 The quantitative case

| | 0% | **15%** | change |
|---|---:|---:|---|
| candidate variables selected | 707 (41.8%) | **796 (47.0%)** | +89 |
| **feature columns** | 749 | **838** | **+89** |
| candidate variables removed by redundancy | 122 | 129 | +7 |
| feature columns removed by redundancy | 126 | 133 | +7 |
| raw professional metrics recovered (columns) | — | — | **+57** |
| professional-development features recovered (columns) | — | — | **+14** |
| features lost from the 0% selection | — | — | **0** |
| null pass rate, relevance | 6.0% | 9.1% | +3.1 pts |
| **null pass rate, complete procedure** | **5.4%** | **8.2%** | **+2.8 pts** |
| estimated FDP, complete procedure *(assumption-dependent)* | 7.8% | 9.8% | +2.0 pts |
| goalkeeper null, complete procedure | 24.6% | 32.4% | +7.8 pts |
| goalkeeper estimated FDP *(assumption-dependent)* | 24.6% | 29.9% | +5.3 pts |
| observed-minus-null pass-rate gap | 36.8 pts | 39.5 pts | **+2.7 pts** |
| observed-to-null ratio | 7.81 | 5.84 | −1.97 |

**The selection is strictly nested.** Every one of the 749 columns selected at the literature
benchmarks is also selected at 15% (Jaccard 0.887, 0 losses). The relaxation is therefore purely
additive: it cannot remove anything the stricter configuration would have kept, and the decision
carries no risk of discarding a feature that the original specification would have retained. Of the
96 feature-cells gained at the relevance stage, 89 survive redundancy and 7 are displaced by a newly
relevant correlate.

### 3.2 Why 15% and not more

The ladder in §2.4 identifies 15% as the point at which the marginal return turns. Going from 0% to
15% widens the observed-minus-null **pass-rate gap by +2.7 points** for +2.8 points of null pass
rate. Going from 15% to 30% widens it by only **+0.8 further points** while the null rises another
4.3 points and the estimated FDP reaches 12.8%; going to 50% **narrows the gap by 2.5 points** while
the null reaches 23.5% and the estimated FDP 19.4%. (As §2.4 states, the gap is a difference of two
measured pass rates and not a quantity of signal; it is used only to compare configurations of the
same rule.)

The category evidence points the same way. Between 15% and 50%, professional development rises from
35 to 102 columns — in a category whose median measured association across all 312 candidates is
η² 0.0023, \|ρ\| 0.035, max\|δ\| 0.097. The first two medians sit below every rung; **the Cliff
median of 0.097 sits below the first three rungs but above the 50% threshold of 0.0735**, so at that
last rung the criterion starts firing on the centre of the category's distribution rather than its
tail (§2.2 measures the per-rung pass rates). Raw professional metrics rise more slowly (473 → 598)
from a category whose median association (η² 0.0149, \|ρ\| 0.115, max\|δ\| 0.250) straddles the
thresholds from above. **Both medians are computed on the eight multi-season datasets**, the only
place historical features exist, so the two are compared on the same populations. The stronger
relaxations draw disproportionately from the category whose centre sits closest to what chance
produces.

### 3.3 The reasoning, stated plainly

A moderate relaxation reduces the risk of prematurely discarding potentially informative
professional and historical information, while keeping a screening mechanism that remains
statistically meaningful: at the adopted configuration an uninformative feature passes 8.2% of the
time, against 47.6% for the observed pool — a ratio of 5.84 to 1.

**This is a research-design decision informed by a measured trade-off. It is not an empirically
established predictive optimum.** No predictive evaluation has been run, so nothing here
demonstrates — or could demonstrate — that the relaxed configuration produces better predictive
performance than the literature benchmarks, or that the 89 additional columns contribute to a model.
The claim made is narrower and is the only one the evidence supports: **the additional columns show
measured association with the target above a stated threshold, admitted at a stated and quantified
rate of chance passage.** Equally, nothing here shows that the features *excluded* at this
configuration are uninformative; a feature below the threshold has small measured marginal
association, which is not the same as having no predictive contribution, particularly in combination
with others. A univariate filter cannot settle either question, and the paper will say so.

---

## 4. The consolidated selection-methodology investigation

Each component below was investigated, and the finding is recorded with the evidence that produced
it. Together they constitute the methodological case for the procedure specified in §5.

### 4.1 Why these three association measures, and not others

Four alternatives were examined. Each was asked one question: does adopting it change a selection
decision, and is the change defensible?

| candidate | what it would address | measured result | decision |
|---|---|---|---|
| **Kruskal-Wallis ε²** | η²'s ANOVA assumptions, which the data violate | rank correlation with η² **0.9351**; same verdict on **92.1%** of cells; substitution moves **61 selections (3.69%)**, and **all 61 of those cells passed at least one rank-based criterion anyway** | **not adopted** — the 2-of-3 rule already prevents selection on a skew-inflated F alone |
| **Somers' D(Y\|X)** and other ordinal coefficients | the three ordered, imbalanced classes | ranks features almost identically to Spearman (0.9707; Kendall τ-b 0.9989, Stuart τ-c 0.9934); at a rate-matched threshold, substitution moves **8 of 1,652 selections (0.48%)** | **not adopted** — see §4.2 |
| **Distance correlation** | nonlinear and non-monotonic relationships | of the **120 genuinely non-monotonic cells** (\|ρ\| < 0.05 with max\|δ\| ≥ 0.147), dCor flags **6 (5.0%)** — exactly the nominal rate of its own 0.05 threshold — while 2-of-3 selects 16 (13.3%) | **not adopted** — it fails to detect the cases it was considered for |
| **Mutual information** | general dependence | ranks features **differently** from η² (rank correlation only **0.6808**), but **no published threshold exists on its scale**; estimator-dependent and upward-biased in small samples | **not adopted** — see below |

**Mutual information deserves a fuller note, because it is the one alternative whose ranking really
does differ.** Its rank correlation with η² is 0.6808 — far from the 0.93–0.99 of the other three —
so unlike them it cannot be dismissed on the grounds that it would change nothing. It is not adopted
for a different reason: **there is no value of mutual information that corresponds to a "small"
effect.** Its scale depends on the estimator, the binning or neighbour count, and the sample size,
and it is biased upward in small samples, which are exactly the goalkeeper datasets where a wrong
threshold would do the most damage. Adopting it would mean choosing a cut-off from our own data —
the one thing the relevance criteria are designed to avoid — and the divergence therefore cannot be
acted on, only recorded. **This is a limitation of the chosen criteria, not a demonstration that the
features MI ranks differently are uninformative**, and it is listed as such in §8.

Two structural points apply to the whole question:

- **Repeated observations of players are not a measure problem.** No association measure — not
  Spearman, Cliff, Somers' D or distance correlation — accounts for the clustering of rows within
  players. Clustering affects the *sampling variability* of an estimate, not the quantity estimated.
  It is handled by the restricted player-block permutation null, and substituting any measure would
  leave it exactly where it is.
- **Adding a fourth criterion to a 2-of-*m* rule makes selection strictly easier.** Every feature
  passing two of the original three still passes, and new pairings qualify, so the null pass rate
  rises. Holding the error rate fixed would require *k* = 3, which changes the rule rather than
  supplementing the measures.

Model-based and budget-based selectors — mRMR, stepwise selection, ReliefF, Boruta, embedded
importance — were excluded on design grounds rather than by measurement: mRMR and stepwise require a
feature budget, which is ruled out; the rest require fitting a model, which would make the selection
specific to one estimator and defeat a comparison across feature-engineering approaches.

### 4.2 Correction: Somers' D, accurately described

An earlier draft reported a column headed "Somers' D" that was in fact **Stuart's τ-c**
(`scipy.stats.kendalltau(variant='c')`). These are different coefficients:

| coefficient | formula | character |
|---|---|---|
| Kendall τ-b | (C − D) / √((n₀ − T_x)(n₀ − T_y)) | symmetric; ties penalised in both margins |
| Stuart τ-c | 2m(C − D) / (n²(m − 1)) | symmetric; rescaled for an r × c table |
| **Somers' D(Y\|X)** | **(C − D) / (n₀ − T_x)** | **asymmetric: Y dependent, X independent** |

where n₀ = n(n−1)/2, C and D are concordant and discordant pairs, and T_x, T_y are pairs tied on the
feature and on the target. Somers' D(Y|X) is the one properly named here, because it treats the
career class as the dependent variable and excludes pairs tied on the **feature** rather than on the
target.

Recomputed correctly (`evidence/s19_*`), the coefficients differ in **scale**, not in ranking:

| coefficient | median | mean | max | rank corr. with \|ρ\| |
|---|---:|---:|---:|---:|
| Spearman \|ρ\| | 0.0881 | 0.1126 | 0.7188 | — |
| **Somers' \|D(Y\|X)\|** | **0.0465** | 0.0651 | 0.5297 | **0.9707** |
| Stuart \|τ-c\| | 0.0648 | 0.0868 | 0.6733 | 0.9934 |
| Kendall \|τ-b\| | 0.0726 | 0.0931 | 0.5977 | 0.9989 |

Somers' D(Y|X) runs systematically smaller than Spearman because, with a continuous feature and a
three-level target, almost no pairs are tied on the feature and most are tied on the target.
**Applying Cohen's 0.10 benchmark — stated for a correlation coefficient — to any of them would be a
category error.** At a threshold matched to Spearman's own pass rate, substituting Somers' D moves
**8 of 1,652 selections (0.48%)**. Spearman is retained not because it performs better on these data
but because \|ρ\| ≥ 0.10 is a published benchmark for a correlation coefficient and the alternatives
would require a threshold chosen from our own data.

### 4.3 The decision rule

Covered in §1.4. Summary: 2-of-3 has the best observed-to-null ratio of any fixed-threshold rule
(7.81 at the literature benchmarks); the intersection-union escape route has 14 cells to act on; and
a p-value-combining rule applies a stringency that varies with candidate-pool size.

### 4.4 The categorical-variable procedure — unchanged

**Order of operations: pool → assess → select → encode.** Pooling precedes assessment so that the
representation screened is exactly the representation later encoded.

1. **Pool** categories with fewer than 10 **distinct players** into one `__other__` level. Missing
   stays missing and never becomes a category.
2. **Assess** the pooled variable by group **ω²** against the ordinal target, on the rows where it
   is observed.
3. **Select** the variable as a whole if ω² ≥ 0.010.
4. **Encode** the selected, pooled variable as one-hot indicators, with no hand-dropped reference
   level.

**Why ω² and not η².** Group η² rises with the number of levels even under pure noise, because every
extra group is an extra parameter. Measured against the real target with a *random* k-level
categorical, 300 draws each:

| levels | η² ≥ 0.010 passes | ω² ≥ 0.010 passes |
|---:|---:|---:|
| 2 | 0.0% | 0.0% |
| 10 | 12.3% | 0.3% |
| 15 | 41.3% | 0.7% |
| 20 | **77.3%** | 2.3% |
| 26 | **96.3%** | 3.7% |

The same 0.010 threshold applies with no new parameter: ω² is the bias-corrected estimator of the
quantity Cohen's benchmark describes.

**Correction: the η²-versus-ω² gap for the numeric criterion, stated the right way round.** An
earlier draft said the two "differ by a term below 0.002 in the smallest dataset." That is backwards.
For a one-way layout the difference is approximately **(k − 1)(1 − η²) / n**, which with k = 3 is
about **2/n** — it is *largest* where the population is *smallest*. Measured directly on all 1,652
screened numeric cells (`evidence/s21_omega_bias.csv`):

| dataset | rows | median η² − ω² | ≈ 2/n |
|---|---:|---:|---:|
| clsA_GK_single | 110 | **0.0182** | 0.0182 |
| clsB_GK_single | 211 | 0.0094 | 0.0095 |
| clsB_GK_multi | 319 | 0.0063 | 0.0063 |
| clsA_GK_multi | 330 | 0.0061 | 0.0061 |
| clsA_FWD_single | 398 | 0.0050 | 0.0050 |
| … | … | … | … |
| clsA_DEF_multi | 1,981 | **0.0010** | 0.0010 |

The "below 0.002" figure is what holds in the **largest** datasets, not the smallest. In
`clsA_GK_single` the median gap of **0.0182 is more than twice the adopted η² threshold of 0.0085**,
so an η² sitting at the line there corresponds to a bias-corrected estimate near zero. Substituting
ω² for η² in the numeric criterion at the same threshold would change **35 of 1,652 selections
(2.1%)**, concentrated in the goalkeeper cells.

**The approved procedure is unchanged: η² is retained for the numeric criterion**, because the
0.010 benchmark is stated for η², because the three-class layout is fixed so no level-count
inflation arises across numeric features, and because changing the estimator is outside the approved
scope. The consequence is recorded instead: in the four goalkeeper datasets the numeric η² criterion
is measurably optimistic relative to the population quantity, which is one more mechanism behind the
goalkeeper null pass rates of §2.6, and it is listed in §8.

**Why not Cramér's V**: it discards the target's order; its minimum expected cell count falls to 0.1
even after pooling against a usual requirement of 5; and it carries the same level-count bias, with
a measured null pass rate reaching 91.5% at V ≥ 0.10 for a 10-level variable.

**Why unordered categoricals are judged on one criterion, not three.** Spearman and Cliff's δ both
require an ordering of the feature's values. An unordered categorical has none, so there is no
quantity for them to compute. The single-criterion rule is stated as such rather than presented as a
2-of-3 rule.

**Decisions, all 16 datasets.** 9 of 28 variable-cells select, identically under every configuration
on the ladder since ω² is untouched by the relaxation: `foot` in clsB_GK_multi (ω² 0.0282),
clsA_FWD_single (0.0170), clsA_FWD_multi (0.0296) and clsB_FWD_multi (0.0103); `pos_primary` in
clsA_FWD_single (0.0141), clsB_FWD_single (0.0227), clsA_FWD_multi (0.0219), clsB_FWD_multi (0.0121)
and clsB_MID_multi (0.0137). **For defenders neither variable selects anywhere.** Full table in
`evidence/s07_categorical.csv`. Pooling costs 256 of 19,825 player-observations (1.3%).

### 4.5 The Pearson redundancy procedure — unchanged

\|Pearson r\| ≥ 0.90 on pairwise-complete intersections, with a floor of ≥ 100 rows and ≥ 50
distinct players; pruned iteratively with recomputation after every drop; walk order
`(−|r|, name_a, name_b)`. Numeric features and categorical indicators go through **one shared pass**.

**Association strengths are compared on each pair's common valid observations**, because an η²
computed on 100% of rows and one on 85% estimate different populations, and preferring the larger
would sometimes prefer the easier population rather than the better feature. Retention rule, in
order:

1. more relevance criteria passed **on the common rows** (3 beats 2 beats 1);
2. higher η² on the common rows, where the difference is material (≥ 0.005, half the relevance
   threshold);
3. higher coverage over the whole dataset;
4. higher η² at any margin — an **ordering device**, explicitly not a claim of significance;
5. lexicographic.

At the adopted configuration the procedure makes **133 encoded-column removals**, which are
**129 candidate-variable removals** — the difference is the 4 pruned `foot` indicators, whose
variable stays selected through its remaining levels. The 133 decisions resolve as
(`final/decide/redundancy.csv`):

| resolved by | decisions |
|---|---:|
| step 1 — criteria count on common rows | 5 |
| step 2 — η² on common rows, material margin | 60 |
| step 3 — coverage | 6 |
| step 4 — η² on common rows, immaterial margin | 57 |
| step 5 — lexicographic | 5 |

**Step 4 earns its place.** Without it, 62 of the 133 decisions would fall through to the alphabet;
with it, 5 do, and those are exact statistical ties. It is named explicitly as an ordering device
because an η² difference below 0.005 is not evidence of a real difference — it is simply a
deterministic way to break a tie, and the document does not claim otherwise.

**Step 1 decides the cases where comparing on η² alone would be unfair** — a feature that passed
*via* η² would otherwise beat one that passed via Spearman and Cliff by construction. It resolves 5
decisions, in every case retaining the more broadly corroborated feature:
`Offensive duels per 90` (3 criteria) over `Dribbles per 90` (2) at r = 0.952;
`Crosses per 90` (3) over `Deep completed crosses per 90` (2) at r = 0.913 and r = 0.924;
`BB_pass_pct_vs_mean_prior` (3) over `BB_pass_pct_slope` (2) at r = 0.916; and
`BA_xa_slope` (3) over `BA_xa_vs_mean_prior` (2) at r = 0.907.

> **A correction the freeze exposed, and the one figure it moves.** The investigation scripts call
> `s05_core.passes(st)` inside the redundancy routine **without threshold arguments**, so step 1
> counted relevance criteria at the **literature benchmarks** (η² 0.010 / \|ρ\| 0.100 / max\|δ\|
> 0.147) even when relevance itself had used the relaxed ones. The earlier breakdown of
> **13 / 60 / 6 / 49 / 5** (`evidence/s18b_drops.csv`) is that mixed configuration. The frozen
> implementation (`final/select/clsfs.py`) applies **the adopted thresholds throughout**, which is
> what §5 specifies, and gives **5 / 60 / 6 / 57 / 5**: eight decisions move from step 1 to step 4,
> because under the relaxed thresholds both members of those pairs now pass all three criteria.
>
> **The consequences for the selection are one feature.** Every stage count is unchanged — 925
> relevant, 133 removals, 796 variables, 838 columns, and the per-dataset dimensions of §6 to the
> last column. The two implementations choose a different survivor for exactly **one tied pair in
> one dataset**: in `clsB_MID_multi`, at \|r\| = 0.911, the pipeline kept `BA_key_passes_slope`
> (3 criteria at the benchmarks against 2) while the frozen implementation keeps
> `BA_key_passes_vs_mean_prior` (both pass all three at the adopted thresholds, and it has the
> higher η² on the common rows: 0.0143 against 0.0135). **`final/decide/redundancy.csv` is the
> authoritative record**; `evidence/s18b_drops.csv` is retained as the record of the pipeline's
> behaviour, and `final/select/verify.py` asserts that this is the *only* difference between them.

**The pair floor is non-binding at the adopted configuration**: 0 pairs are blocked across all 16
datasets, the smallest intersection anywhere being 102 rows / 102 players (`clsA_GK_single`). It is
retained as a safety net, and note that blocking a pair does not drop a feature — it keeps **both** —
so the floor can only ever make the selection larger (`evidence/s18b_pair_floor.csv`).

**Four indicator columns are pruned at the adopted configuration, all `foot` indicators**, at
\|r\| 0.973 to 1.000. No `pos_primary` indicator is pruned — their maximum pairwise correlation is
0.504 — which is why their count must be controlled by pooling rather than by redundancy.

### 4.6 What the historical constructions retain, by operator

The eight multi-season datasets offer 408 historical candidates, of which 312 are professional
development — each a raw metric combined with one of four historical operators. Because that
category is the most threshold-sensitive in the pool (§2.2), it is worth recording *which*
construction the relaxation actually recovers (`evidence/s12_historical.csv`, `evidence/s18_selected.csv`):

| operator | meaning | offered | 0% | **15%** | 30% | 50% |
|---|---|---:|---:|---:|---:|---:|
| `slope` | OLS slope over the observed seasons | 80 | 10 | **15** | 25 | 36 |
| `vs_peak` | standing against the player's own best | 82 | 5 | **10** | 15 | 30 |
| `vs_mean_prior` | latest season against the mean of earlier ones | 70 | 6 | **9** | 12 | 25 |
| `vs_prev` | latest season against the one before | 80 | **0** | **1** | 3 | 11 |

**`vs_prev` is a systematically weak construction, and the relaxation does not rescue it**: 0 of 80
at the literature benchmarks, 1 at the adopted configuration, and still only 3 at 30%. A single
season-on-season difference is the noisiest of the four summaries — it uses two observations where
`slope` and `vs_mean_prior` use up to five — and the measured associations reflect that. The
relaxation therefore adds mostly `slope` and `vs_peak` features, which is the expected direction if
the gain is drawn from constructions that were near the line rather than from ones that fail for
structural reasons. At the adopted configuration the 35 retained professional-development columns
represent **25 distinct raw metrics**. (Single-season datasets contain no historical features by
construction, so their zero is a property of the design, not a selection outcome.)

### 4.7 The permutation null

The null is a **restricted player-block permutation**: each player's entire label block is permuted
among players with the same number of rows. This preserves the class multiset exactly, the multiset
of per-player label *patterns*, and the cluster sizes.

The restriction is necessary, not decorative. A naive row-wise permutation gives the same answer in
the single-season datasets (12.0% against 11.4%, as it must at one row per player — which doubles as
a check on the implementation) but **differs by a factor of 2.5 in the multi-season datasets (7.6%
against 3.1%)**. That divergence is the within-player dependence, and it is why **effect sizes alone
do not neutralise clustering**: an effect size does not inflate its point value with n, but its
sampling variability shrinks with the amount of independent information, not with the row count.

---

## 5. The specified procedure

### Stage 0 — validity gate
Coverage ≥ 50% of dataset rows · non-constant on own complete cases · ≥ 20 complete cases. Failing
features are **parked with a recorded reason, not silently dropped**: 12 feature-cells (4 for
coverage, 8 constant at full coverage).

### Stage 1 — categorical pooling
Categories with < 10 distinct players pooled into `__other__`. Missing stays missing.

### Stage 2 — relevance

| feature type | criteria | rule |
|---|---|---|
| numeric and ordinal | **η² ≥ 0.0085 · \|ρ\| ≥ 0.085 · max\|δ\| ≥ 0.12495** over scoreable contrasts | **pass ≥ 2 of 3** |
| unordered categorical | group **ω² ≥ 0.010** on the pooled variable | pass the single criterion |

A Cliff contrast is scored only where both classes hold ≥ 10 **distinct players**; an unscoreable
contrast is **absent evidence, not a failure**. `tier`, `tier_best` and `club_tier` remain ordinal
and are screened as numeric.

### Stage 3 — encoding
One-hot on the pooled levels, with no hand-dropped reference level.

### Stage 4 — redundancy
As §4.5, numeric features and indicators in one shared pass.

### Stage 5 — final representation
The survivors are the selection. **No fixed count, percentage, quota, budget, position-specific
threshold or preferential rule for any feature category.**

### Nesting discipline
In use, the entire procedure is refitted **inside each cross-validation fold** on that fold's
fitting rows only. The figures in this document are fitted on the full development population and
are a description of the methodology's behaviour, not an estimate of out-of-sample performance.
`final/select/clsfs.py` exposes the procedure as a fit/transform pair for exactly this purpose.

### 5.2 Null pass rates and false-discovery proportions are different quantities

They are reported separately throughout and must not be conflated.

- A **null pass rate** is the proportion of feature-cells the rule admits **when the labels carry no
  information** — measured directly by the restricted permutation. At the adopted configuration it
  is **8.2%** after the complete procedure, and **32.4%** in the goalkeeper cells. It is a property
  of the rule and the populations. It involves no assumption beyond the validity of the permutation
  scheme — save, for the complete-procedure figures only, the tie-resolution approximation disclosed
  in §2.3. It is a statement about **uninformative features**, conditioned on a feature being
  uninformative: it is **not** the share of the selected set that is noise.
- An **estimated FDP** is the proportion of the features the rule **actually selects** that are
  uninformative — **9.8%** overall and **29.9%** in the goalkeeper cells. It is an estimate obtained
  from Storey's π₀ = (1 − observed) / (1 − null), and it assumes: (a) the permutation null pass rate
  estimates the probability that a truly uninformative feature passes; (b) the candidate pool is a
  mixture whose uninformative part behaves as the permuted data do; and (c) the rule applies a
  **fixed** threshold and does not adapt to the data. **It is an estimate, not a bound, and it
  carries no confidence statement.** Assumption (b) in particular is untestable here: the pool is not
  a random sample of features, it is a designed set, and a feature can fail to be "uninformative"
  while still being useless in a model.

Neither quantity is a measurement of how much genuine signal the selection contains, and the
difference between an observed and a null pass rate is not one either (§2.4). The two quantities
above coincide numerically only when the pool is roughly half null, which is approximately the case
here — hence their similarity, which is a coincidence of this data and not a general relationship.

Assumption (c) is why the Fisher + Benjamini-Hochberg rule's 0.2% figure in §1.4 is **not** an FDP
estimate and is not comparable to the others: BH is adaptive, so the π₀ estimator does not apply.
What BH offers is a guarantee of FDR ≤ q = 0.10 under its own assumptions, which additionally
require a dependence structure that three statistics computed on one sample are not shown to satisfy.

---

## 6. Final dimensions, all 16 datasets

At the adopted configuration. `cand` columns are **candidate variables**; `col` columns are
**feature columns**.

| dataset | cand | cand relevant | cand final | col relevant | **col final** | numeric | indicators |
|---|---:|---:|---:|---:|---:|---:|---:|
| clsA_GK_single | 36 | 25 | 22 | 25 | **22** | 22 | 0 |
| clsA_DEF_single | 95 | 35 | 30 | 35 | **30** | 30 | 0 |
| clsA_MID_single | 95 | 44 | 38 | 44 | **38** | 38 | 0 |
| clsA_FWD_single | 95 | 73 | 62 | 79 | **67** | 60 | 7 |
| clsB_GK_single | 36 | 30 | 27 | 30 | **27** | 27 | 0 |
| clsB_DEF_single | 95 | 50 | 44 | 50 | **44** | 44 | 0 |
| clsB_MID_single | 95 | 58 | 48 | 58 | **48** | 48 | 0 |
| clsB_FWD_single | 95 | 70 | 59 | 74 | **63** | 58 | 5 |
| clsA_GK_multi | 68 | 39 | 36 | 39 | **36** | 36 | 0 |
| clsA_DEF_multi | 151 | 61 | 55 | 61 | **55** | 55 | 0 |
| clsA_MID_multi | 153 | 82 | 70 | 82 | **70** | 70 | 0 |
| clsA_FWD_multi | 153 | 86 | 73 | 96 | **82** | 71 | 11 |
| clsB_GK_multi | 68 | 43 | 38 | 44 | **38** | 37 | 1 |
| clsB_DEF_multi | 151 | 65 | 58 | 65 | **58** | 58 | 0 |
| clsB_MID_multi | 153 | 82 | 67 | 97 | **82** | 66 | 16 |
| clsB_FWD_multi | 153 | 82 | 69 | 92 | **78** | 67 | 11 |
| **TOTAL** | **1692** | **925** | **796** | **971** | **838** | **787** | **51** |

12 feature-cells parked at the validity gate. Redundancy removes **133 feature columns = 129
candidate variables**. Final dimensions range from 22 to 82 columns. No number was imposed anywhere.
Complete feature lists are in `evidence/s18_selected.csv` and, as implemented, in
`final/inputs/IN_<dataset>.txt`.

---

## 7. The market-value inputs: construct overlap, not temporal leakage

`mv_end_eur` and `mv_start_eur` are **retained**, as approved. They select in all 16 datasets with
the largest measured associations in the study — η² from **0.044 to 0.479** (0.247 to 0.479 in the
multi-season datasets), \|ρ\| to 0.719, max\|δ\| to 0.951, against a next-highest category median of
0.037. The reason must be stated precisely, because two different things could produce it and only
one of them is a defect.

**No temporal leakage was found in the inputs that were checked, and the claim is scoped to those.**
Two things were verified directly:

1. **The windows are disjoint and ordered.** Version A determines the class from qualifying seasons
   6–10 (`win = ys[5:10]`) while the inputs are seasons 1–5; Version B at input depth *H* determines
   the class from `ys[H:H+5]`, the five qualifying seasons **after** the input depth, while the
   inputs run to season *H* — the `_s1` cutoff slot
   (`stage_01_data_construction/scripts/s08_classification_b.py:256, 281`).
2. **Every market-value-derived candidate resolves to an input-panel slot.** Checked against the
   `source` and `formula` fields of all 1,692 candidate registry entries
   (`evidence/s21_mv_provenance.csv`): the **eight** market-value-derived columns are
   `mv_end_eur` and `mv_start_eur` (the cutoff-season levels), `F041` = `mv_end_eur − mv_start_eur`
   and `F042` = `mv_end_eur / mv_start_eur` (both within the cutoff season, classified as engineered
   current-season), and the four economic-development derivatives `A1_mv_vs_peak`,
   `A2_mv_log_change`, `A3_mv_log_slope`, `A4_seasons_since_peak`, all built from `mv_end_eur_s1..s5`.
   **Every one of these resolves to slots `s1..s5`, which lie at or before the cutoff**, and no
   candidate in any of the 16 registries references a slot beyond the input panel.

A market value recorded at the cutoff is therefore information genuinely available to a
decision-maker at that moment, which is exactly the prediction setting the study models.

**What this verification does not cover.** It establishes the window arithmetic and the registry
provenance of the market-value inputs at this layer. It says nothing about the upstream valuation
series itself — whether a value stamped to a given season was later revised in the provider's own
history is a property of the raw collection and was **not** audited here. It also does not amount to
a leakage audit of the other 1,684 candidates beyond the slot check just described; the claim made
is the one that was measured, and no wider one.

**What is present is a conceptual relationship between the predictor and the outcome construct**,
of two kinds:

1. **Construct overlap.** A player's transfer-market valuation during the observation window is a
   market assessment of the same latent quality that the later career classification measures. A
   strong association is the expected consequence of two measurements of one underlying construct,
   taken at different times.
2. **Criterion overlap.** The classification rule itself contains market-value routes — `MV_ELITE`
   (market-value rank ≤ 28, or positional percentile ≤ 0.60) and `A_market` (rank ≤ 70 with minutes
   and season qualifications). Of the **311** Version B Elite assignments that rest on a single
   criterion, **151 (48.6%)** rest on a market-value criterion alone. Those criteria are evaluated in
   the *outcome* window, not the input window, so this is not leakage — but it means the label and
   this predictor are partly expressed in the same currency.

**Consequences for the paper, and what follows for interpretation.** The near-universal retention of
the economic-information category is therefore partly definitional rather than purely empirical, and
model performance attributable to these two features should be interpreted as reflecting the
continuity of market valuation across the two windows rather than as discovery of an independent
predictive signal. The selection methodology is not implicated and requires no change: these
features pass every criterion by a wide margin and would do so under any threshold on the ladder.
The recommended treatment is to **retain them, as approved, and report the relationship explicitly**
— and, if a robustness check is wanted later, to report the models with and without them, which is a
modelling decision outside the scope of this document.

The six further market-value-derived features are **changes, ratios, slopes and recency counts
rather than levels**, and their measured associations are correspondingly ordinary, so the construct
and criterion overlap applies to them far more weakly:

| feature | what it is | η² range over the datasets where it exists | selected |
|---|---|---|---:|
| `F041` | `mv_end_eur − mv_start_eur`, within the cutoff season | 0.050 – 0.170 | 16 of 16 |
| `F042` | `mv_end_eur / mv_start_eur`, within the cutoff season | 0.001 – 0.049 | 13 of 16 |
| `A1_mv_vs_peak` | standing against the player's own best | 0.016 – 0.045 | 8 of 8 |
| `A2_mv_log_change` | one-season log change | 0.013 – 0.052 | 8 of 8 |
| `A3_mv_log_slope` | OLS slope of log value | 0.010 – 0.104 | 8 of 8 |
| `A4_seasons_since_peak` | seasons since the player's best valuation | 0.008 – 0.034 | 8 of 8 |

Against `mv_end_eur` at η² 0.126–0.479 and `mv_start_eur` at 0.044–0.418, every derivative peaks
below 0.17 and most below 0.05. `F041` is the strongest of them, which is expected — it is a
within-season *level* difference and so retains part of the level information.

---

## 8. Limitations to acknowledge

1. **Small-population error rates.** Goalkeeper cells run a **32.4% null pass rate after the complete
   procedure, against 4.9% elsewhere**, at the adopted configuration. That rate is
   P(pass \| uninformative) — **not** the share of the 123 retained goalkeeper columns that is noise;
   the corresponding estimated FDP is 29.9% and is assumption-dependent (§2.6, §5.2). No threshold on
   the ladder closes the gap. Goalkeeper results must be reported with their population sizes
   (110–211 distinct players) and both figures attached, each labelled for what it is.
2. **The estimated FDP is approximately 9.8%** at the adopted configuration. It is an
   **assumption-dependent estimate**, not a measurement and not a bound. See §5.2 for the three
   assumptions it rests on.
3. **Redundancy removal is not a second filter against noise.** It lowers the null pass rate
   (9.1% → 8.2%) but raises the estimated FDP (8.1% → 9.8%), because it removes proportionally more
   associated features than null ones. The null side of that comparison also carries the one
   approximation disclosed in §2.3.
4. **The thresholds are not validated operating points.** The literature benchmarks describe effect
   magnitudes; they were not derived as feature-selection boundaries, and the 15% relaxation is a
   research-design decision measured against the permutation null, not a published standard.
5. **Within-player dependence is accounted for in the calibration, not removed.** No association
   measure addresses it.
6. **η² is scale-dependent and, in small populations, positively biased.** As a description of the
   sample it assumes nothing (§1.2), but the sample value overstates the population quantity by
   about 2/n: a median of **0.0182 in `clsA_GK_single`, more than twice the adopted threshold**,
   against 0.0010 in the largest dataset (§4.4). Substituting the bias-corrected ω² at the same
   threshold would move **35 of 1,652 selections**, concentrated in goalkeepers; substituting the
   rank-based Kruskal-Wallis ε² would move **61 (3.69%)**, every affected feature having independent
   rank support. η² is retained as approved, and both substitutions are recorded rather than made.
7. **2-of-3 has no literature convention behind it**, only the measured null calibration of §1.4.
8. **Professional-development features are retained at 11%** at the adopted configuration. Their
   median measured association is η² 0.0023. A large share of their variance (45.0%, against 22.2%
   for raw current-season metrics, both medians over the eight multi-season datasets) lies *within*
   player, and in Version A, where class is constant
   across a player's rows, that variance is within-class by construction. A falsifiable test
   confirmed the mechanism: collapsing each player to a single row raises professional-development η²
   by **2.14×** in Version A against **1.47×** for raw metrics, and the gap narrows to **1.32×**
   against **1.27×** in Version B, exactly as predicted (`evidence/s16b_variance.csv`). **That
   collapse is a diagnostic, not a proposal** — it would destroy the panel structure the study is
   built on. This is a measured property of those constructions and of the panel design. **It is not
   evidence that they lack predictive value**, which a univariate filter cannot establish.
9. **Retention differs sharply by position** — 67 columns for forwards against 30 for defenders in
   the single-season Version A cells — for genuine reasons of measured association. Position-specific
   model quality should be expected to differ accordingly, and the two should not be compared as
   though the feature sets were equivalent.
10. **The target is partly expressed in market-value terms** (§7).
11. **Selection is exploratory until nested.** All figures are fitted on the full development
    population.
12. **Mutual information ranks features differently** (rank correlation 0.6808 with η²) and was not
    adopted, because no published threshold exists on its scale (§4.1). Features that MI would rank
    highly and the chosen criteria do not are therefore **never examined**, and nothing in this study
    shows them to be uninformative.
13. **The "complete-procedure" null figures carry one approximation**, disclosed in full beside the
    tables in §2.3: null redundancy resolves retention ties on full-row statistics rather than
    common-row statistics, which can differ for the **10 of 133** pairs with incomplete overlap. No
    observed figure and no selected feature set depends on it, and the relevance-stage null figures
    are exact.
14. **The temporal-validity check is scoped to what was measured** (§7): the window arithmetic of the
    two label constructions and the registry provenance of the eight market-value-derived candidates.
    The upstream valuation series was not audited for later revision, and no wider leakage audit of
    the remaining candidates was performed beyond the input-slot check.

---

## 9. Supporting literature

- **Cohen, J. (1988).** *Statistical Power Analysis for the Behavioral Sciences*, 2nd ed. — η² = 0.01
  and r = 0.10 small-effect benchmarks.
- **Cliff, N. (1993).** "Dominance statistics: Ordinal analyses to answer ordinal questions."
  *Psychological Bulletin* 114(3), 494–509.
- **Romano, J., Kromrey, J. D., Coraggio, J., & Skowronek, J. (2006).** "Appropriate statistics for
  ordinal level data." *Florida Association of Institutional Research* — δ benchmarks 0.147/0.33/0.474.
- **Somers, R. H. (1962).** "A new asymmetric measure of association for ordinal variables."
  *American Sociological Review* 27(6), 799–811.
- **Stuart, A. (1953).** "The estimation and comparison of strengths of association in contingency
  tables." *Biometrika* 40(1–2), 105–110 — τ-c.
- **Kendall, M. G. (1945).** "The treatment of ties in ranking problems." *Biometrika* 33(3),
  239–251 — τ-b.
- **Hays, W. L. (1963).** *Statistics for Psychologists* — ω² as the bias-corrected effect size.
- **Olejnik, S., & Algina, J. (2003).** "Generalized eta and omega squared statistics."
  *Psychological Methods* 8(4), 434–447 — why η² overstates as groups multiply.
- **Bergsma, W. (2013).** "A bias-correction for Cramér's V and Tschuprow's T."
  *Journal of the Korean Statistical Society* 42(3), 323–328.
- **Kelley, T. L. (1935).** "An unbiased correlation ratio measure." *PNAS* 21(9), 554–559 — ε².
- **Székely, G. J., Rizzo, M. L., & Bakirov, N. K. (2007).** "Measuring and testing dependence by
  correlation of distances." *Annals of Statistics* 35(6), 2769–2794.
- **Simon, N., & Tibshirani, R. (2014).** "Comment on 'Detecting Novel Associations in Large Data
  Sets'" — the power deficit of omnibus dependence measures, which §4.1 reproduces.
- **Fisher, R. A. (1932).** *Statistical Methods for Research Workers*, 4th ed. — combining p-values.
- **Benjamini, Y., & Hochberg, Y. (1995).** "Controlling the false discovery rate." *JRSS-B* 57(1),
  289–300.
- **Benjamini, Y., & Yekutieli, D. (2001).** "The control of the false discovery rate under
  dependency." *Annals of Statistics* 29(4), 1165–1188.
- **Storey, J. D. (2002).** "A direct approach to false discovery rates." *JRSS-B* 64(3), 479–498 —
  the π₀ estimator and its assumptions.
- **Berger, R. L. (1982).** "Multiparameter hypothesis testing and acceptance sampling."
  *Technometrics* 24(4), 295–300 — the intersection-union rule.
- **Guyon, I., & Elisseeff, A. (2003).** "An introduction to variable and feature selection."
  *JMLR* 3, 1157–1182.
- **Yu, L., & Liu, H. (2004).** "Efficient feature selection via analysis of relevance and
  redundancy." *JMLR* 5, 1205–1224.
- **Hall, M. A. (1999).** *Correlation-based Feature Selection for Machine Learning.*
- **Good, P. (2005).** *Permutation, Parametric and Bootstrap Tests of Hypotheses*, 3rd ed. — a
  permutation must respect the data's dependence structure.
- **Kish, L. (1965).** *Survey Sampling* — design effect.

---

## 10. Reproducibility

```bash
F=research/academic_research/full_research/feature_engineering/stage_02_classical/career_classification/feature_selection

python -X utf8 -W ignore -I $F/scripts/s18_sensitivity.py  # the sensitivity ladder (section 2)
python -X utf8 -W ignore -I $F/scripts/s19_somers.py       # the ordinal-coefficient correction
python -X utf8 -W ignore -I $F/scripts/s14_rules.py        # decision rules (section 1.4)
python -X utf8 -W ignore -I $F/scripts/s15_measures.py     # association measures (section 4.1)
python -X utf8 -W ignore -I $F/scripts/s07_categorical.py  # the categorical procedure (section 4.4)
python -X utf8 -W ignore -I $F/scripts/s16_discrepancy.py  # position and category diagnostics
python -X utf8 -W ignore -I $F/scripts/s16b_variance.py    # the variance-allocation test
python -X utf8 -W ignore -I $F/scripts/s12_historical.py   # the historical-feature inventory
python -X utf8 -W ignore -I $F/scripts/s18b_drops.py       # redundancy decisions at 15% (4.5)
python -X utf8 -W ignore -I $F/scripts/s21_corrections.py  # measurements for the corrections
python -X utf8 -W ignore -I $F/scripts/s20_verify.py       # verify every figure in this document

python -X utf8 -W ignore -I $F/final/select/apply.py       # FREEZE: build the 16 final datasets
python -X utf8 -W ignore -I $F/final/select/verify.py      # independently verify the final datasets
```

`s05_core.py` holds the shared machinery — loaders, statistics, the restricted permutation, the
decision rule and the redundancy stage — so every script applies identical definitions.
`s05b_prune.py` is an exact but faster equivalent of `s05_core.redundancy`: correlations do not
depend on the labels and do not change when a feature is removed, so they are computed once and the
per-iteration rescan becomes a cached argmax, while the retention decision is still taken by
recomputing both features on the pair's common rows. **Its equivalence is verified feature-for-feature
by `s20_verify.py`.**

Caches, all safe to delete: `s06_stats.npz` (permutation statistics), `s13_rmatrix.npz` (correlation
matrices), `s08_naive_null.npz`. Seeds: 20261222–20261226 by script, all fixed. No `hash()` anywhere,
because Python salts it per process.

**One approximation, confined to the null** — stated in full in §2.3, beside the tables it affects,
and summarised here for the reproducibility record: null redundancy resolves retention ties on
full-row statistics instead of common-row statistics, which can differ for the **10 of 133** pairs
with incomplete overlap. **No observed number anywhere in this study uses the approximation**, and
no feature in any of the sixteen final datasets was selected or removed under it.

**Inputs consumed, none modified:** the sixteen candidate datasets, registries and input lists under
`career_classification/historical/data/`. Earlier-round scripts are retained for the record; where
rounds disagree, the later supersedes. The frozen selection and its artefacts live under
`feature_selection/final/`, described in `final/README.md`.
