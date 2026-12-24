# Manuscript review and paste-ready corrections

**Reviewed:** the full article as supplied (Chapters 1, 2, 4, 5, 6, 7; Chapter 3 not written).
**Reviewed against:** the two frozen experiment masters, the joint-comparison master, the frozen
result tables of both arms, the population and league-scope artefacts, the league-scope
verification report of 2026-10-22, and the reference NBA article (Milošević et al. 2026,
*Journal of Sports Analytics* 12(0): 1–21).
**Date:** 2026-10-23.

Nothing frozen was altered. Every new artefact produced for this review lives in this folder.

---

## 0. Verdict

The manuscript is scientifically sound and close to submittable. I checked every reportable
number in Chapters 4, 5 and 6 against the frozen artefacts: every aggregate held-out value,
every per-position held-out value, every representation difference, every SHAP family value,
every statistical-test value and every population, feature and split count **matched**. The
structure follows the reference article closely and the limitations discipline is unusually
strong.

Five numerical or factual defects exist, three substantive and two cosmetic, plus five
disclosure gaps where the frozen masters require something the article does not yet state. All
ten are fixed below with complete replacement text.

| | Status |
|---|---|
| Completeness against the reference article | Complete except Chapter 3, the abstract and the back matter. The back matter and the appendix are now written (this folder). |
| Numerical accuracy | 5 defects out of several hundred checked values. All located, all corrected below. |
| Disclosure against the frozen masters | 5 gaps. All drafted below. |
| Organization | Sound. Three local reordering suggestions in §4 of this report. |
| Ready to send | **Not yet.** Apply §2 and §3 of this report, write Chapter 3, write the abstract (draft in §5), and fill the eleven bracketed placeholders in `BACK_MATTER.md`. |

---

## 1. Completeness against the reference article

### 1.1 Section-by-section mapping

| Reference article | This manuscript | Status |
|---|---|---|
| Abstract | — | **Missing.** Draft in §5 of this report. |
| Keywords | — | **Missing.** Draft in §5. |
| 1. Introduction | Chapter 1 | Present, and stronger: it states the research questions, the hypotheses and the two-representation design up front. |
| 2. Literature review | Chapter 3 | **Deliberately not written.** Left as the author instructed. |
| 3. Methodology | Chapters 4 and 5 | Present and substantially more detailed than the reference. |
| 4. Results | Chapter 6 | Present. The reference reports one representation; this reports two plus a paired comparison. |
| 5. Discussion | Chapter 7 | Present. |
| 6. Conclusion | Chapter 7 closing | Present. |
| Limitations | §7.4 | Present, and far more thorough than the reference. |
| Acknowledgment | — | **Written** → `BACK_MATTER.md` |
| ORCID iDs | — | **Written** → `BACK_MATTER.md` |
| Ethical approval and informed consent | — | **Written** → `BACK_MATTER.md` |
| Author contributions | — | **Written** → `BACK_MATTER.md` |
| Funding | — | **Written** → `BACK_MATTER.md` |
| Declaration of conflicting interests | — | **Written** → `BACK_MATTER.md` |
| Data availability statement | — | **Written** → `BACK_MATTER.md` |
| Notes | — | **Written** → `BACK_MATTER.md` |
| References | five works cited in text | **Written** → `BACK_MATTER.md`, 42 entries |
| *(no appendix in the reference)* | promised repeatedly in the body | **Written** → `APPENDIX.md`, Appendices A–I |

The reference article has **no appendix**. Ours is therefore an addition rather than a parallel —
but the body promises one in at least four places ("provided in the appendix", "the results
appendix"), so it is obligatory. `APPENDIX.md` in this folder supplies Appendices A to I,
generated directly from the frozen CSVs by `build_appendix.py` and `build_appendix2.py` so that
no value is retyped.

### 1.2 Where this manuscript must *not* follow the reference

Three things the reference does that this manuscript correctly does not, and should keep not
doing. If a reviewer asks for them, these are the answers:

1. **Reporting one representation as the result.** This study pre-registered two and a paired
   comparison. The verdict is `mixed / partial evidence` and must stay that.
2. **Claiming feature-family contribution.** No ablation was run in either arm. The manuscript's
   SHAP results are attribution-within-model, never incremental value, and §6.9 and §7.2 are
   already careful about this. Do not let a revision soften that into "advanced metrics
   contribute X".
3. **Reporting a significance test on anything but algorithms.** The Friedman/Nemenyi procedure
   compares algorithms within a representation on cross-validation folds. There is no test of
   any hypothesis and no test between representations. §7.4 says so; keep it.

---

## 2. Numerical and factual corrections

Each item gives the defect, the frozen source, and the replacement text to paste.

### C1 — §6.2, cross-validation table: eleven cells are wrong by one unit in the third decimal

**Cause.** Round-half-even (Python's `round`) instead of round-half-up on values sitting exactly
on a 0.0005 boundary. Affected: GK RS1 LogReg mean, GK RS1 RF sd, GK RS1 XGB mean, GK RS1-2 RF
sd, GK RS1-5 RF mean, DEF RS1 RF sd, DEF RS1-5 RF mean, MID RS1-2 RF mean, MID RS1-3 NN sd,
FWD RS1-5 RF sd, FWD RS1-5 XGB sd.

**Source.** `04_raw_E11_E18/e18_freeze/results/tables/TABLE_C_cv_performance.csv`.

**Replace the whole §6.2 table with:**

| Dataset | Logistic Regression | Random Forest | XGBoost | Neural Network |
|---|---|---|---|---|
| GK RS1 | 0.600 ± 0.186 | 0.522 ± 0.183 | 0.474 ± 0.152 | 0.597 ± 0.164 |
| GK RS1-2 | 0.592 ± 0.213 | 0.581 ± 0.208 | 0.654 ± 0.145 | 0.610 ± 0.185 |
| GK RS1-3 | 0.747 ± 0.121 | 0.746 ± 0.136 | 0.657 ± 0.134 | 0.756 ± 0.148 |
| GK RS1-5 | 0.849 ± 0.154 | 0.889 ± 0.078 | 0.892 ± 0.093 | 0.848 ± 0.164 |
| DEF RS1 | 0.734 ± 0.067 | 0.720 ± 0.090 | 0.720 ± 0.079 | 0.714 ± 0.110 |
| DEF RS1-2 | 0.786 ± 0.047 | 0.803 ± 0.068 | 0.817 ± 0.053 | 0.790 ± 0.064 |
| DEF RS1-3 | 0.793 ± 0.070 | 0.827 ± 0.074 | 0.824 ± 0.075 | 0.791 ± 0.078 |
| DEF RS1-5 | 0.858 ± 0.050 | 0.881 ± 0.040 | 0.863 ± 0.047 | 0.846 ± 0.070 |
| MID RS1 | 0.650 ± 0.081 | 0.648 ± 0.094 | 0.683 ± 0.099 | 0.671 ± 0.052 |
| MID RS1-2 | 0.756 ± 0.069 | 0.790 ± 0.051 | 0.762 ± 0.050 | 0.733 ± 0.061 |
| MID RS1-3 | 0.782 ± 0.035 | 0.817 ± 0.056 | 0.797 ± 0.046 | 0.754 ± 0.053 |
| MID RS1-5 | 0.848 ± 0.059 | 0.896 ± 0.042 | 0.899 ± 0.036 | 0.843 ± 0.052 |
| FWD RS1 | 0.710 ± 0.114 | 0.740 ± 0.087 | 0.725 ± 0.072 | 0.714 ± 0.089 |
| FWD RS1-2 | 0.748 ± 0.086 | 0.747 ± 0.127 | 0.752 ± 0.082 | 0.728 ± 0.070 |
| FWD RS1-3 | 0.762 ± 0.088 | 0.828 ± 0.071 | 0.789 ± 0.076 | 0.712 ± 0.096 |
| FWD RS1-5 | 0.834 ± 0.056 | 0.875 ± 0.047 | 0.863 ± 0.051 | 0.851 ± 0.045 |

Nothing in the surrounding prose changes: no rank, no ordering and no comparison is affected.

### C2 — §6.4.1, goalkeepers: the claim that Random Forest leads at every window is false

**Defect.** "Random Forest retained its lead in ROC AUC across all observation windows, reaching
0.944 after five seasons." In the context-adjusted representation at the two-season window,
**XGBoost leads both primary metrics** — ROC AUC 0.711 against Random Forest's 0.709, average
precision 0.536 against 0.528. The 0.944 figure itself is correct.

**Source.** `TABLE_J1_coprimary_matched_cells.csv`; reproduced in Appendix D.1.

**Replacement paragraph:**

> Among goalkeepers the two representations separate most visibly at the shortest window and
> converge as evidence accumulates. Random Forest leads on held-out macro ROC AUC at three of
> the four windows in the context-adjusted representation, rising to 0.944 after five seasons;
> at the two-season window XGBoost leads on both primary metrics instead, by 0.002 on ROC AUC
> and 0.008 on average precision. These margins are smaller than the fold-to-fold dispersion
> reported in Table 6.2 and smaller than the movement a single held-out case produces in a
> cohort with two Superstars, so the leadership ordering within a window should not be read as
> a ranking of algorithms. What survives across windows is the direction of the trend, not the
> identity of the leader.

### C3 — §6.4.3, midfielders: "increased at every transition" is not what the data show

**Defect.** "Both primary evaluation metrics increased at every transition between observation
windows for all four algorithms." This conflates two different statements. The frozen master
records that for midfielders **all 24 contrasts relative to RS1 improve** — the cleanest H1
result in the study — but it also records that monotonicity across *adjacent* transitions holds
in only 13 of the 32 per-position series. For midfielders specifically, macro ROC AUC is
monotone for all four algorithms; macro average precision is not: Random Forest and XGBoost dip
from the two-season to the three-season window, and the neural network dips from the
three-season to the five-season window.

**Source.** `RAW_EXPERIMENT_ARTICLE_MASTER.md` §14.4 and §14.6; `TABLE_D2` and `TABLE_D`.

**Replacement paragraph:**

> Midfielders produce the cleanest window result in the study. Every one of the 24 contrasts
> against the one-season baseline — four algorithms by two primary metrics by three longer
> windows — is positive, and the largest single gain is Random Forest's increase of 0.2240 in
> macro ROC AUC. Macro ROC AUC rises monotonically across adjacent windows for all four
> algorithms. Macro average precision does not: Random Forest and XGBoost both fall slightly
> from the two-season to the three-season window, and the neural network falls from the
> three-season to the five-season window, before all four recover at the longest window. The
> finding is therefore that more early-career evidence helps midfielders without exception when
> measured against the one-season baseline, not that each additional season helps more than the
> last. Across the study as a whole, strict monotonicity across adjacent windows holds in 13 of
> the 32 per-position series.

### C4 — §6.4.4, forwards: wrong denominator in a superlative

**Defect.** "the highest AP value among the 16 datasets". The value is the highest among the 64
position-specific models of that representation, not among 16 dataset-level figures.

**Fix.** Replace *"the highest AP value among the 16 datasets"* with
*"the highest average-precision value among the 64 position-specific models of the original
representation"*.

### C5 — §6.5, per-class table: two rounding errors

Same cause as C1.

| Cell | Printed | Correct |
|---|---|---|
| DEF, Elite, average precision | 0.361 | **0.360** |
| FWD, Regular, ROC AUC | 0.895 | **0.894** |

**Source.** `04_raw_E11_E18/e18_freeze/results/tables/TABLE_D_test_performance.csv`.

### C6 — §1.6, forward reference to a chapter that does not exist

"Chapters 7 and 8" — the manuscript ends at Chapter 7. Replace with *"Chapter 7"* and adjust the
verb agreement.

---

## 3. Disclosure gaps the frozen masters require

These are not errors in what the article says; they are things the masters require be said that
the article does not yet say. A reviewer who reads the frozen protocol will look for each one.

### D1 — §4.3.1 asserts Claim B, which is refuted

**The problem.** §4.3.1 currently argues from the fact that adding leagues on the *input* side
changed the recovered population (Claim A) to the conclusion that restricting *outcome*
evidence to the top five changes nothing (Claim B). These are separate empirical questions and
the second is false: extending domestic outcome evidence to the Eredivisie and the Primeira
Liga would promote 28 players, four of them to Superstar. The restriction is defensible — but as
a definition, not as a non-event. Verified in
`LEAGUE_SCOPE_VERIFICATION_2026-10-22/LEAGUE_SCOPE_VERIFICATION_REPORT.md` §6.

**Replace §4.3.1 in full with:**

> The eight competitions that supply model inputs and the five that supply domestic
> achievement evidence are not the same set, and the asymmetry is deliberate. On the input
> side, the question is coverage: restricting the universe to Europe's five major leagues
> yields 1,324 eligible players and reaches 73 of the 81 benchmark Superstars and 222 of the
> 294 benchmark Elites. Adding the Eredivisie, the Primeira Liga and the EFL Championship in
> sequence raises the eligible population to 2,101 and the benchmark coverage to 77 Superstars
> (95.1%) and 248 Elites (84.4%). The three additions therefore buy a 59% larger population
> and four otherwise unreachable elite careers, which is why they are included as input
> competitions. Eight further candidate additions were evaluated and rejected; none recovers a
> benchmark Superstar the eight-competition universe misses, and each widens the
> cross-competition comparability band.
>
> On the outcome side, the question is not coverage but meaning. Domestic achievement criteria —
> league titles, domestic cup and league-cup honours, and top-three league finishes — are
> credited only in the five major leagues, while every league-independent criterion, from the
> Ballon d'Or and the Yashin Trophy to FIFPRO World 11 selection, Champions League awards, the
> European Golden Shoe and worldwide market-value standing, is credited wherever it is earned.
> This restriction is not a null operation. Extending domestic outcome evidence to the
> Eredivisie and the Primeira Liga would promote 28 players, four of them to Superstar. The
> restriction is therefore an intentional definition of what the outcome denotes — reaching the
> top of the competitive environments in which the strongest domestic achievement is contested —
> and not a coverage limitation that happens to be inconsequential. A reader who prefers the
> broader definition should expect a modestly larger Superstar class and a correspondingly
> different, though not reconstructed, set of class boundaries.
>
> Two consequences follow for interpretation. First, a player whose entire career is spent
> outside the five major leagues can still reach Superstar or Elite status, but only through
> league-independent evidence. Second, because 66.8% of the population has its first observed
> qualifying season in one of the five major leagues and 33.2% in one of the three added
> competitions, the input side of the design is materially broader than the outcome side, and
> the model is asked to predict top-five-weighted outcomes from partly non-top-five inputs.
> This is the intended prediction problem, not an artefact.

### D2 — the L4 reference-leakage limitation is quantified in the master but not in the article

The context-adjusted representation's reference distributions are not fold-specific:
approximately 5–6% of the reference season-row mass comes from players who are in the held-out
set. The direction is one-way — it can only flatter the context-adjusted arm, never the
original one — which matters, because the paired comparison found no consistent advantage for
the context-adjusted arm *despite* this asymmetry.

**Add to §5.2.2 (after the description of how reference distributions are built):**

> One property of this construction must be stated explicitly. The reference distributions are
> computed once per season and positional group on the full season-row corpus, and are not
> recomputed inside each cross-validation fold. Approximately 5 to 6% of the reference row mass
> therefore originates from players who are in the held-out set. The consequence is asymmetric
> by construction: it can only act in favour of the context-adjusted representation, because
> the original representation uses no reference distribution at all. Fold-specific reference
> construction was considered and deliberately not adopted, because it would have made the
> feature values of a player depend on which fold they fell in and would have broken the
> identity of the two arms' shared inputs, which the protocol requires. The limitation is
> therefore carried rather than removed, and it is the reason the paired comparison in §6.11 is
> read as it is: the context-adjusted representation did not produce a consistent advantage even
> with this asymmetry in its favour.

**Add to §7.4, as its own numbered limitation:**

> **Non-fold-specific reference distributions.** The context-adjusted representation's reference
> distributions draw roughly 5 to 6% of their mass from held-out players. This can only inflate
> the context-adjusted arm's apparent performance, never the original arm's. It does not
> threaten the study's main conclusions, because the comparison did not favour the
> context-adjusted arm; it does mean that any future finding of a small context-adjusted
> advantage would have to be re-established under fold-specific reference construction before
> it could be believed.

### D3 — the outcome-window confounder is described but not quantified

§4.9 and §7.4.3 note that the realized outcome window varies in length. The master quantifies
it, and the quantity is large enough that a reviewer will want it in the body.

**Add to §4.9:**

> The length of the realized outcome window varies across the population, because a player's
> observed qualifying seasons end when the data end. Of the 2,101 eligible players, 585 have one
> observed outcome season, 485 have two, 360 have three, 293 have four and 378 have five. The
> class rates differ sharply along this axis: the Superstar rate rises from 0.34% among players
> with one observed outcome season to 11.90% among those with five, a 35.0-fold difference, and
> the Elite rate from 5.30% to 38.36%, a 7.24-fold difference. The progression is monotonically
> non-decreasing. This is the steepest confounder in the design and it is not corrected for;
> the full distribution is given in Appendix A.4. Because the population, the labels and the
> train/test split are identical in both representations, it cannot account for any difference
> between them, but it does constrain how every absolute performance figure in this study should
> be read.

**Add to §7.4.3:**

> The practical consequence is that the absolute performance levels reported here are not
> estimates of how well a career can be predicted in general. They are estimates of how well
> this target can be predicted in a population whose outcome evidence is unevenly observed, and
> in which the players with the most outcome evidence are also the most likely to be classified
> Superstar or Elite. A study with a uniform five-season outcome window would be a different and
> more interpretable study, and would also be considerably smaller.

### D4 — the two arms ran in different software environments, which is nowhere disclosed

The protocol explicitly excluded the computing environment from the properties required to be
identical across the two representations, and the two arms were executed by two researchers on
two machines: Python 3.11.9 against 3.10.11, scikit-learn 1.8.0 against 1.7.2, SHAP 0.51.0
against 0.49.1, among others. This is legitimate under the protocol and is exactly the kind of
thing a methods reviewer will find in the appendix and ask about. Disclose it first.

**Add to §5.12 or §5.13 (wherever the reproducibility apparatus is described):**

> The two representations were executed independently, by two researchers, on two separate
> computing environments. The study protocol excluded the computing environment from the set of
> properties required to be identical across the arms; agreement between them is established
> instead by digest equality on the shared inputs — an identical cohort of 2,101 players,
> identical labels, an identical split manifest, identical outer folds and inner splits, an
> identical tuning plan and feature package, and 16 of 16 identical dataset fingerprints. The
> two environments differ in the Python interpreter version and in several library versions,
> most relevantly scikit-learn (1.8.0 against 1.7.2) and SHAP (0.51.0 against 0.49.1); both are
> CPU-only and both fix every seed at 42. The complete specification of both environments is
> given in Appendix I.2. A small part of any observed difference between the two arms is
> therefore attributable to the execution environment rather than to the data representation,
> and this cannot be separated from the representation effect after the fact. It is one more
> reason the paired comparison is reported as mixed evidence rather than as an estimate of a
> representation effect.

**Add the last sentence of that paragraph to the §7.4 limitations list as well**, so it is not
only in the methods.

### D5 — §6.10's error totals need a one-line provenance note

§6.10 reports 342 extreme-error cases while the frozen tables report 380. **Both are correct.**
The article presents the three overlapping frozen shapes as a disjoint decomposition — A, then
C minus A, then B — and every row of the article's table sums correctly (18+26+59 = 103;
11+37+48 = 96; 3+38+43 = 84; 6+29+24 = 59; column totals 38 + 130 + 174 = 342). The frozen 380
is the sum of the three overlapping exports, in which shape C contains shape A by construction.
A reader comparing the article to the appendix will see a discrepancy unless it is named.

**Add as a footnote to the §6.10 table:**

> The three error shapes exported by the pipeline overlap: shape C, a true Superstar predicted
> to be anything other than Superstar, contains shape A, a true Superstar predicted Regular. The
> exports were deliberately not de-duplicated, and the three frozen counts (38, 174 and 168,
> totalling 380 case rows) must never be summed. The table above presents the equivalent
> disjoint decomposition — shape A, then shape C excluding shape A, then shape B — which totals
> 342 distinct misclassification events. Appendix F gives both forms.

---

## 4. Organization and readability

The chapter structure works and should not be rearranged. Four local suggestions, in descending
order of value:

1. **§6.11 arrives before the reader knows the comparison exists as a result rather than a
   check.** Open §6.11 with one sentence stating the verdict — "the pre-registered interpretation
   label for this comparison is mixed or partial evidence" — and then present the evidence. At
   present the verdict emerges at the end, and a reader skimming the results chapter can come
   away thinking the context-adjusted representation won.

2. **The distinction between the H2 development *component* (16 features) and the
   DEVELOPMENT_TREND *family* (13 features) is explained in a note, after both numbers have
   already appeared.** §6.8.2 reports 0.4303 and §6.9 reports 0.4527 for what a quick reader
   takes to be the same thing. Move the explanatory note to the first occurrence and state the
   membership there: the component is the 13-member family plus `mv_recent_change_horizon`,
   `mv_vs_prior_peak_horizon` and `tier_direction_horizon`. Both values are correct as printed.

3. **Chapter 5 is long and its reproducibility material is split.** Consider a short §5.0
   roadmap listing the five things the chapter establishes, so the reader knows the pipeline,
   the tuning protocol, the metric routes, the explainability procedure and the reproducibility
   apparatus are all coming.

4. **Three terms are each used in two forms.** Fix globally: "observation window" (not
   "horizon") in all body prose, keeping `RS1`, `RS1-2`, `RS1-3`, `RS1-5` as the labels;
   "held-out set" (not "test set") everywhere after its definition; and either "neural network"
   or "multilayer perceptron" throughout, not both.

One further point of substance rather than style: the manuscript twice uses "RS1" in prose in a
way that could be read as "the player's first professional season". It is the first *observed
qualifying* season inside the eight-competition universe, and because the corpus begins in
2015/16 it is frequently not a debut. Note 4 in `BACK_MATTER.md` states this; make sure the
first use of RS1 in Chapter 4 states it too.

---

## 5. Abstract and keywords (drafts)

The reference article's abstract is a single paragraph of roughly 230 words with no headings.
Matching that:

> Early-career data are routinely used to project how far a footballer will go, but the
> empirical basis for doing so is thin, and the influence of how performance statistics are
> expressed is largely unexamined. This study predicts long-run career status — Regular, Elite
> or Superstar — for 2,101 players who completed at least six qualifying senior seasons in one
> of eight European competitions between 2015/16 and 2025/26, using only data observable in
> their first one, two, three or five seasons. Sixty-five candidate features spanning
> traditional output, advanced performance, developmental trend, competitive context, market
> valuation and physical attributes were screened within each training fold, and four
> algorithms — logistic regression, random forest, XGBoost and a multilayer perceptron — were
> tuned over a 2,000-configuration grid for each of sixteen position-by-window datasets, then
> evaluated once on 421 held-out players. The entire experiment was executed twice: once on
> original statistics and once on statistics expressed relative to season-and-position
> reference distributions, with identical cohorts, labels, splits, folds and tuning rules, and
> the two arms were compared paired. Longer observation windows improved prediction
> consistently: averaged over the four algorithms, aggregate macro ROC AUC rose from 0.729 to
> 0.854 and aggregate macro average precision from 0.467 to 0.601 between the one-season and
> five-season windows. Feature-family standing varied by position rather than following a
> single ordering. Context adjustment produced no consistent advantage: the two
> representations agreed closely on which features mattered and disagreed unsystematically on
> how well models scored.

**Keywords:** football analytics; career trajectory prediction; machine learning;
multiclass classification; explainable artificial intelligence; SHAP; class imbalance; player
development; data representation

---

## 6. What was produced for you

In `research/academic_research/MANUSCRIPT_BACK_MATTER_2026-10-23/`:

| File | Contents |
|---|---|
| `APPENDIX.md` | Appendices A–I, 2,597 lines, every table generated from the frozen CSVs. |
| `BACK_MATTER.md` | Acknowledgements, ORCID iDs, ethics, author contributions, funding, conflicting interests, data availability, seven notes, 42 references. |
| `ARTICLE_REVIEW_AND_CORRECTIONS.md` | This document. |
| `build_appendix.py`, `build_appendix2.py` | The generators, for re-running if a frozen table is ever amended. |

### Appendix contents

| | |
|---|---|
| **A** | Competition universe and research-season definitions; the sequential U0→U3 construction with benchmark coverage; the four unrecovered benchmark Superstars; class distribution overall and by position; realized outcome-window length against class rates; the full 65-feature dictionary with family, development-component membership, positional availability and first window; construction of every engineered feature; observed missingness; the sixteen datasets; the final selected feature set of all sixteen datasets in both arms with shared and arm-only members; all thirteen correlation-pruning decisions with the deciding F statistics. |
| **B** | The complete hyperparameter search space of all four algorithms with combination counts; the cross-validation plan with the goalkeeper fold reduction and its reason; all 64 selected configurations in each arm with inner scores, tie counts and tie-breaks. |
| **C** | Cross-validated macro ROC AUC, average precision, F1, precision, recall and accuracy for all 64 cells of each arm, plus per-class ROC AUC and F1 for all 128. |
| **D** | All 64 matched held-out cells of both primary metrics with differences; aggregate performance by window and algorithm in both arms with the mandatory average-precision prevalence baseline; cross-algorithm means; and the full per-class held-out table of each arm (192 rows each). |
| **E** | Family standing pooled and by position; the advanced-against-traditional contrast at every aggregation level including all 48 cells; all sixteen development-component members; all five market features with the single-member concentration quantified; the top five features of every explained model in both arms; and within-model agreement between the arms. |
| **F** | The three error shapes and the warning against summing them; case rows by shape, dataset and algorithm in both arms; aggregates by algorithm, position and window with the disjoint decomposition; the representation-invariant hard cases; and what the case files contain, including the `SHAP = N/A` rows. |
| **G** | All 32 Friedman tests of each arm with raw and Holm-adjusted p-values, and the single post-hoc test in the study. |
| **H** | Difference summaries by grouping; agreement of the two primary metrics; direction consistency across algorithms; cross-validation differences against held-out differences; per-class differences; feature-set overlap with Jaccard; and a can/cannot-claim table. |
| **I** | Freeze manifests and digests of all three result sets; both software environments side by side; all seeds and determinism controls; how the held-out evaluation was sealed; and the principal artefact inventory. |

### Before you send

1. Apply C1–C6 and D1–D5 above.
2. Write Chapter 3 and merge its references into the list in `BACK_MATTER.md`.
3. Insert the abstract and keywords.
4. Fill the eleven bracketed placeholders in `BACK_MATTER.md`: institution, supervisor, the
   three ORCID lines, author initials throughout the contributions section, the funding
   sentence, the two data-source URLs, the Keras access date, and the archive or DOI for the
   derived artefacts.
5. Number the tables and figures continuously by chapter (Table 4.1, Table 6.1, …) and the
   appendix tables by appendix letter (Table A.1, Table D.4, …), then check every in-text
   reference resolves. The appendix as generated uses section numbers rather than table
   numbers; add the numbers when you know the journal's convention.
6. Re-read §6.11 and §7.3 once more against the can/cannot-claim table in Appendix H.7. Those
   two sections carry the study's most easily over-read result.
