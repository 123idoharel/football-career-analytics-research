# Statistical feature selection for market-value prediction — preliminary methodology

**Status: PRELIMINARY, for review. Nothing is implemented.** No model is fitted, no
cross-validation is run, no feature is selected, no threshold is applied to any dataset, and the
test split is never read. Development rows only. The approved datasets, targets, splits and
populations are unmodified.

This document adapts the approved career-classification selection framework
(`career_classification/feature_selection/PROPOSAL.md`, closed) to a continuous target. The
classification framework is read as a closed reference and is not re-opened or modified.

The general principles the review asked to keep are kept: relevance to the target; complementary
association measures; evidence-based thresholds; sensitivity analysis; permutation assessment of
chance association; correlation-based redundancy removal; appropriate categorical handling; and no
predetermined feature count. **What changes is which statistics implement them**, because two of
the classification framework's three relevance criteria require a grouped target and this one has
no groups.

Every number below is measured on this objective's development data by `eda/scripts/m21_selection.py`
and `eda/scripts/m23_rules.py`; evidence in `eda/evidence/m21_*.csv` and `m23_*.csv`.

---

## The proposed specification

| | |
|---|---|
| **Relevance criteria** | \|Spearman ρ\| against the target · \|**partial** Spearman ρ\| conditioning on age and log current valuation |
| **Decision rule** | **pass either** (union of 2), per position, at any horizon |
| **Threshold** | **\|ρ\| ≥ 0.085** on both criteria — the classification framework's adopted value, carried deliberately |
| **Chance gate** | the statistic must also exceed its own cell's permutation p95. Non-binding at 0.085; retained so a later relaxation cannot silently cross it |
| **Categoricals** | pool at 10 distinct players → screen on the **correlation ratio** η = √ω² against the same 0.085 |
| **Ordinals** | `tier` and relatives stay ordinal, screened as numeric |
| **Redundancy** | **max(\|Pearson r\|, \|Spearman ρ\|) ≥ 0.90**, iterative, as the classification framework otherwise specifies |
| **Horizons** | a feature is retained if it passes at **any** horizon; the vector is then shared across all three |
| **Permutation** | single-season: plain row permutation. **Multi-season: restricted player-block permutation, mandatory** |
| **Count** | no fixed count, percentage, quota, budget or per-category rule |

> **Round four (§13).** The review asked whether a regression F-test or another established
> variance-based measure can fill the role ANOVA filled in classification. It was measured.
> **The F-test cannot: it is a strictly increasing function of |Pearson r| at fixed n, and
> ranks features identically to it (1.000000) wherever coverage is equal.** A genuine
> continuous-target analogue does exist — the correlation ratio η over quantile bins of the
> FEATURE, with no target categories invented — and it is put to the review as an OPTIONAL
> third criterion rather than a recommendation, because it agrees with |Spearman ρ| at 0.7815
> and the non-monotone structure it exists to find is present in 7.06% of cells. The partial
> Spearman remains the only measure in the set that is genuinely orthogonal to the others.
> Threshold calibration and sensitivity analysis remain deferred, as asked.

---

## 1. What transfers from the classification framework, and what cannot

The classification framework screens on **η² · \|Spearman ρ\| · max\|Cliff δ\|**, passing 2 of 3.

| criterion | transfers? | why |
|---|---|---|
| **η²** = SS_between-class / SS_total | **no** | It decomposes the feature's variance *between classes*. With a continuous target there are no classes to decompose between. Binning the target to manufacture them would discard information and introduce an arbitrary cut. |
| **max\|Cliff δ\|** over class contrasts | **no** | Cliff's δ is the stochastic dominance of one *group* over another. No groups, no contrasts. |
| **\|Spearman ρ\|** | **yes, unchanged** | It is a correlation between two rankings. The target's ranking is well defined whether it has three levels or thirty thousand, and the published benchmark is a benchmark *for a correlation coefficient*, not for a classification task. |

**Two of the three criteria are lost, so the question is what replaces them — not whether 2-of-3
can be preserved.** A rule cannot require two of three criteria when only one of them exists.

This is also where the classification framework's own reasoning has to be re-run rather than
inherited. It chose three criteria because *they failed in different places*: η² sees level
differences regardless of order, Spearman sees order, Cliff sees a single class boundary. That
argument is about the structure of an ordered three-class target. For a continuous target the
failure modes are different ones, and §2 measures which.

---

## 2. Which measures are complementary here — measured, not assumed

Five measures, every approved numeric candidate input, four positions, three horizons: **825
cells**. (`evidence/m21_measures.csv`, `m21_rank_agreement.csv`, `m21_rate_matched.csv`.)

### 2.1 Rank agreement

|  | \|ρ\| | \|r\| | partial \|ρ\| | dCor | \|τ-b\| |
|---|---:|---:|---:|---:|---:|
| **\|Spearman ρ\|** | 1.0000 | 0.8848 | **0.0345** | 0.7336 | 0.9987 |
| **\|Pearson r\|** | 0.8848 | 1.0000 | 0.1438 | 0.7246 | 0.8770 |
| **partial \|ρ\|** | **0.0345** | 0.1438 | 1.0000 | 0.0506 | 0.0227 |
| **dCor** | 0.7336 | 0.7246 | 0.0506 | 1.0000 | 0.7302 |
| **\|Kendall τ-b\|** | 0.9987 | 0.8770 | 0.0227 | 0.7302 | 1.0000 |

### 2.2 Would they *select* alike?

Ranking alike is not the test; selecting alike is. Each measure is given the threshold that
reproduces Spearman's own pass rate at 0.085, so the comparison is rate-matched and what remains is
real disagreement rather than a difference of scale.

| measure | rate-matched threshold | decisions moved | share |
|---|---:|---:|---:|
| \|Spearman ρ\| | 0.0849 | 0 | — |
| \|Kendall τ-b\| | 0.0620 | 10 | 1.21% |
| dCor | 0.0952 | 42 | 5.09% |
| \|Pearson r\| | 0.0768 | 46 | 5.58% |
| **partial \|Spearman ρ\|** | **0.0723** | **172** | **20.85%** |

**This is the central measurement of the whole methodology.** Kendall, Pearson and distance
correlation are all, on this data, restatements of the marginal Spearman: each moves about one
decision in twenty, and Kendall moves about one in eighty. The partial moves **one decision in
five**, and its rank agreement with the marginal is 0.0345 — statistically indistinguishable from
no relationship at all.

### 2.3 What the partial finds that the marginal does not

86 cells pass on the rate-matched partial and fail on the marginal. **81 of the 86 are professional
performance metrics**; the other 5 are competitive context. The twelve largest:

| cell | metric | marginal | partial |
|---|---|---:|---:|
| DEF +2y | `tier` | 0.0709 | **0.1318** |
| FWD +3y | `Shots per 90` | 0.0303 | **0.1296** |
| FWD +3y | `Successful attacking actions per 90` | 0.0763 | **0.1250** |
| FWD +2y | `Successful attacking actions per 90` | 0.0737 | **0.1164** |
| FWD +2y | `Shots per 90` | 0.0232 | **0.1122** |
| GK +3y | `Forward passes per 90` | 0.0555 | **0.1080** |
| FWD +1y | `Successful attacking actions per 90` | 0.0742 | **0.1064** |
| DEF +3y | `Defensive duels won, %` | 0.0409 | **0.1025** |
| FWD +2y | `tier` | 0.0668 | **0.1016** |
| GK +3y | `Average long pass length, m` | 0.0135 | **0.0995** |
| FWD +1y | `Shots per 90` | 0.0329 | **0.0995** |
| DEF +2y | `Short / medium passes per 90` | 0.0824 | **0.0994** |

This is the selection-stage consequence of round two's headline finding: the partial exceeds the
marginal for **147 of 231** professional metrics. **A relevance criterion computed marginally
systematically under-selects professional performance relative to economic inputs**, because the
professional metrics carry their holders' age and price and the economic inputs are that age and
price. The partial is in the criterion set to correct a measured bias, not to add generic coverage.

### 2.4 Why Pearson is not a relevance criterion — and where it is kept

Pearson's problem here is not its rank agreement but its **stability**. The target carries a point
mass of 20–28% at exactly zero and heavy tails in both directions. Trimming 1% from each tail:

| position | median \|ρ\| | median \|r\| | median shift in \|r\| under a 1% trim | p95 shift | max shift |
|---|---:|---:|---:|---:|---:|
| GK | 0.0387 | 0.0353 | 0.0029 | 0.0201 | 0.0448 |
| DEF | 0.0263 | 0.0276 | 0.0019 | 0.0055 | 0.0465 |
| MID | 0.0257 | 0.0257 | 0.0014 | 0.0078 | 0.0373 |
| FWD | 0.0288 | 0.0246 | 0.0015 | 0.0050 | 0.0496 |

The shift exceeds 0.02 in 18 of 825 cells (2.18%) and 0.05 in none. **All eighteen are economic
inputs**, and the direction is consistent — the trim makes them *larger*:

| cell | input | \|r\| | \|r\| trimmed | \|ρ\| |
|---|---|---:|---:|---:|
| DEF +3y | `mv_season_start_eur` | 0.1098 | 0.1491 | 0.2768 |
| DEF +2y | `mv_season_start_eur` | 0.0853 | 0.1318 | 0.2455 |
| GK +3y | `mv_season_start_eur` | 0.0803 | 0.1243 | 0.2132 |
| FWD +3y | `mv_season_start_eur` | 0.0663 | 0.1159 | 0.2138 |

At a 0.085 threshold, `mv_season_start_eur` on defenders at +2y **fails on Pearson (0.0853, right
at the line, and 0.1318 if four rows in a thousand are trimmed) and passes comfortably on Spearman
(0.2455)**. The number being compared with the threshold is being set by a handful of extreme
valuations. A statistic that moves by half its own value under a 1% trim should not carry a
threshold; a rank statistic cannot move by more than the ranks the trim moves.

**Pearson is kept for redundancy (§7), where the pairwise relationship between two features is
being measured and the same instability is far less consequential, and where keeping it preserves
continuity with the classification framework.**

### 2.5 Why not a third criterion

Adding a third criterion to a union rule makes selection strictly easier, so it has to earn its
place by adding a *kind* of cell, not more cells. Measured against the two-criterion union of §3:

| candidate third criterion | rate-matched threshold | cells added | share of the union |
|---|---:|---:|---:|
| dCor | 0.0952 | 14 | 9.5% |
| \|Pearson r\| | 0.0768 | 15 | 10.2% |
| \|Kendall τ-b\| | 0.0620 | 5 | 3.4% |

**The cells each one adds are boundary cells, not a different kind of relationship.** Every cell
dCor or Pearson would add sits at marginal ρ between 0.058 and 0.083 and partial between 0.006 and
0.085 — just below both existing criteria. `Accelerations per 90` for midfielders appears on both
lists at ρ 0.0825, partial 0.0611. Adopting a third criterion here is a threshold relaxation in
disguise, and if a relaxation is wanted it should be made openly on the threshold.

**Distance correlation deserves its own note**, because it is the measure whose job — catching
relationships a monotone correlation cannot see — is a real job. It has nothing to do here.
`REPORT_EXTENDED.md` §4 measured rank-space curvature against the target for every metric clearing
the partial floor: the largest anywhere in the vocabulary was **0.00449**, on a relationship whose
own ρ is under half the noise floor. There is no non-monotone structure for dCor to find, and the
14 cells it would add are not non-monotone ones.

**Mutual information is not adopted, for the reason the classification framework gave and which is
unchanged by the target type**: there is no value of mutual information that corresponds to a small
effect. Its scale depends on the estimator, the binning or neighbour count and the sample size, and
it is biased upward in small samples — which here are the goalkeeper cells, where a wrong threshold
does the most damage. Adopting it would mean choosing a cut-off from our own data.

**Model-based and budget-based selectors** — mRMR, stepwise, ReliefF, Boruta, embedded importance —
are excluded on design grounds, as before: the first two require a feature budget, which is ruled
out, and the rest require fitting a model, which would make the selection specific to one estimator
and defeat the comparison between classical and MALMAS-generated pools that this selection is built
to serve.

---

## 3. The decision rule: union, not intersection

With two criteria the rule is a choice between **either**, **both**, or **one of them alone**.

### 3.1 What each retains

At \|ρ\| ≥ 0.085, counting distinct inputs that pass at some horizon
(`evidence/m23_rule_by_position.csv`):

| position | inputs | marginal only | partial only | **union** | intersection |
|---|---:|---:|---:|---:|---:|
| GK | 32 | 11 | 7 | **13** | 5 |
| DEF | 82 | 12 | 12 | **19** | 5 |
| MID | 82 | 12 | 10 | **15** | 7 |
| FWD | 79 | 14 | 14 | **19** | 9 |

The intersection keeps 5 to 9 inputs per position. That is not a conservative rule; it is a rule
that discards most of what either criterion found, including everything the partial was added to
rescue.

### 3.2 What the union costs under the null

A union of two criteria cannot be assumed to inherit either one's chance exposure, so it is
measured through the union itself: **the target is permuted once and both statistics are recomputed
from that same permutation**, 6,000 paired draws (`evidence/m23_rule_null.csv`).

| threshold | marginal null | partial null | **union null** | sum of the two rates |
|---:|---:|---:|---:|---:|
| 0.030 | 0.029333 | 0.029667 | **0.033000** | 0.059000 |
| 0.040 | 0.011167 | 0.010333 | **0.012167** | 0.021500 |
| 0.050 | 0.002167 | 0.002667 | **0.002833** | 0.004833 |
| 0.060 | 0.000167 | 0.000333 | **0.000333** | 0.000500 |
| 0.070 and above | 0.000000 | 0.000000 | **0.000000** | 0.000000 |

**The key quantity: the two statistics correlate at 0.0345 on the observed data and at 0.9430 under
the null.** Once the target is permuted there is nothing for the residualisation to remove, so both
criteria measure the same noise and fire on the same draws. The union's null rate is therefore
**0.0330 against the marginal's 0.0293 — a 12.6% increase, not the 101% that independence would
give** (0.059).

That is the argument for the union, and it is a measured one: *the two criteria disagree on real
data and agree under the null*. A union of criteria that are complementary where it matters and
redundant where it would cost is close to free.

### 3.3 What the union adds

36 cells at 0.085, of which **33 are professional performance** and 3 competitive context. The union
is doing exactly the job §2.3 identified.

---

## 4. The threshold, and how it is justified

### 4.1 There is no published benchmark for filter selection against a regression target

A deliberate search found none. The sources that exist set thresholds per study or per tool and say
so: the `mlr3` documentation's correlation filter calls its own ρ > 0.2 cutoff "fairly arbitrary";
the `featR` package scores against a numeric target by absolute Pearson correlation with a
user-chosen threshold and offers no default justification. **This is the same situation the
classification framework reported, and the same honest statement belongs in the paper: the
threshold is a research-design decision, not a validated operating point.**

### 4.2 What *is* published, and why it transfers

Spearman's ρ is a correlation coefficient bounded in [−1, 1], and the effect-size literature for
correlation coefficients applies to it directly — this is the one classification criterion that
transfers without reinterpretation.

| source | benchmark | character |
|---|---|---|
| Cohen (1988) | r = 0.10 / 0.30 / 0.50 as small / medium / large | the long-standing convention; by Cohen's own description a qualitative impression offered "when no others suggest themselves" |
| **Gignac & Szodorai (2016)**, *Personality and Individual Differences* 102, 74–78 | across **708 meta-analytic correlations**, the 25th / 50th / 75th percentiles fall at **r = 0.11 / 0.19 / 0.29**, rounded to 0.10 / 0.20 / 0.30 as relatively small / typical / relatively large | an **empirical distribution** of observed effects, not an impression — and it finds Cohen's 0.50 reached by fewer than 3% of published correlations |

**Gignac & Szodorai is the stronger citation for this purpose** and is the one this methodology
leads with. It arrives at the same 0.10 "small" value as Cohen, by measurement rather than by
judgement, which is a materially better footing for the same number.

Two caveats are stated rather than glossed. First, Cohen's benchmarks are stated for Pearson's r;
their extension to Spearman's ρ is a widely used convention, not something Cohen established, and
it is reasonable because both are bounded correlation coefficients computed the same way on
different inputs. Second, these are conventions for *describing* an effect and were never validated
as decision boundaries for admitting a predictor to a model. Nothing in that literature licenses the
claim that a feature at ρ = 0.086 belongs in a model and one at ρ = 0.084 does not.

### 4.3 Why 0.085 and not another value

**0.085 is the classification framework's adopted value** — a uniform 15% relaxation of the 0.10
literature benchmark, approved on 2026-12-22. Three reasons to carry it unchanged:

1. **Comparability across objectives.** The paper compares feature-engineering approaches across
   three objectives. Two objectives selected at two different relevance thresholds would confound
   that comparison with a methodological difference, and there is no measured reason here to prefer
   a different number.
2. **It is well clear of chance everywhere.** The null pass rate is **0.000000** at 0.070 and above,
   in 6,000 paired draws, for the marginal, the partial and their union alike. 0.085 is not a
   boundary this data makes delicate.
3. **It sits where the retention curve has stopped falling steeply.** Union retention of cells runs
   0.7818 at 0.030, 0.5152 at 0.050, 0.3030 at 0.070, **0.1782 at 0.085**, 0.1188 at 0.100.

### 4.4 The observed-to-null ratio does *not* transfer, and this is worth stating

The classification framework chose its operating point by maximising the ratio of the observed pass
rate to the null pass rate. **That statistic is degenerate on this data.** With 7,675 to 14,460 rows
per cell the permutation floor is 0.017 to 0.040, so no null draw reaches 0.070, the denominator is
exactly zero, and the ratio is undefined for every threshold at or above the one that would be
adopted:

| threshold | union retains | union null | ratio |
|---:|---:|---:|---|
| 0.030 | 0.7818 | 0.033000 | 23.7 |
| 0.040 | 0.6655 | 0.012167 | 54.7 |
| 0.050 | 0.5152 | 0.002833 | 181.8 |
| 0.060 | 0.3976 | 0.000333 | 1192.7 |
| **0.070 and above** | 0.3030 … 0.0836 | **0.000000** | **undefined** |

The reason is sample size, not target type: these cells are three to six times larger than the
classification cells. **A ratio that rises without bound as the threshold rises cannot choose a
threshold**, and reporting a figure like "195,151,515×" — which is what the arithmetic produces at
0.070 — would be reporting a division by a rounding error. The sensitivity evidence is therefore
read off the retention curve and the floor multiple instead, and the ratio is reported only over
the range where its denominator is non-zero.

---

## 5. Differing target availability across horizons

Rows carrying a target fall with the horizon. The permutation p95 — the level an uninformative
feature reaches by chance — rises correspondingly (`evidence/m21_floors.csv`):

| position | +1y n / floor | +2y n / floor | +3y n / floor |
|---|---|---|---|
| GK | 3,311 / 0.0330 | 2,761 / 0.0360 | 2,343 / **0.0397** |
| DEF | 14,460 / **0.0173** | 12,013 / 0.0181 | 10,211 / 0.0199 |
| MID | 12,258 / 0.0177 | 10,165 / 0.0182 | 8,700 / 0.0226 |
| FWD | 10,689 / 0.0192 | 9,067 / 0.0201 | 7,675 / 0.0226 |

**The measured floor is reproduced by the closed-form normal approximation.** The ratio of the
measured p95 to 1.96/√(n−3) has median **1.0047** and runs 0.937 to 1.074 across the twelve cells.
Differing availability is therefore fully explained by n, with no residual structure to model — a
useful result, because it means the floor can be stated analytically and the permutation is a check
on it rather than the only route to it.

The consequence for a fixed threshold is that **0.085 is a different stringency in different cells**
— from 2.14× the floor for goalkeepers at +3y to 4.90× for defenders at +1y, a factor of 2.3. Two
responses were considered:

- **A floor-relative threshold**, ρ ≥ k × floor. It equalises chance exposure, but at k = 4 it gives
  0.069 for defenders and 0.159 for goalkeepers at +3y — it would make the thinnest cell the
  *strictest*, which is backwards, and it abandons the published benchmark entirely.
- **A fixed threshold with the floor as a secondary gate.** Adopted. The statistic must clear 0.085
  *and* exceed its own cell's permutation p95. **The gate is non-binding at 0.085** — the largest
  floor anywhere is 0.0397 — and it is specified anyway so that a later relaxation of the threshold
  cannot cross a chance boundary without the gate firing and being seen.

The varying stringency is **disclosed rather than corrected**. Correcting it would mean choosing the
threshold from our own data in each cell, which is the thing the published benchmark exists to
avoid.

---

## 6. Combining evidence across the three horizons

The final feature vector is shared across +1y, +2y and +3y, so three measurements must produce one
verdict.

### 6.1 How much the horizons agree

Rank agreement of \|ρ\| across the input vocabulary (`evidence/m21_horizon_agreement.csv`):

| position | +1y vs +2y | +1y vs +3y | +2y vs +3y |
|---|---:|---:|---:|
| GK | 0.7386 | **0.6818** | 0.7885 |
| DEF | 0.8745 | 0.7983 | 0.9241 |
| MID | 0.7640 | 0.7378 | 0.9564 |
| FWD | 0.8370 | 0.7562 | 0.9030 |

**Within every position, the two long horizons agree with each other more than either agrees with
+1y** — 0.7885 against 0.7386 and 0.6818 for goalkeepers, 0.9241 against 0.8745 and 0.7983 for
defenders, and so on in all four. (The ranges themselves overlap across positions: defenders'
+1y-vs-+2y agreement of 0.8745 is higher than goalkeepers' +2y-vs-+3y of 0.7885, so the comparison
is only meaningful within a position.) The +1y target is the one with the largest point mass at
exactly zero, and it is the horizon the three disagree about.

### 6.2 What each rule retains

| position | ANY | MAJORITY (2 of 3) | ALL | PRIMARY (+1y only) |
|---|---:|---:|---:|---:|
| GK | 11 | 10 | 8 | 8 |
| DEF | 12 | 9 | 7 | 8 |
| MID | 12 | 8 | 5 | 5 |
| FWD | 14 | 9 | 6 | 6 |

### 6.3 The recommendation: ANY

**A feature that is informative at +3y and not at +1y is informative, and the shared vector has to
carry it or the +3y model loses it.** That is the structural argument, and three measurements
support it:

1. **The horizons genuinely differ**, most of all at +1y (§6.1). MAJORITY and ALL would resolve a
   real disagreement by majority vote in favour of the two horizons that already agree.
2. **The chance cost is nil at the adopted threshold.** ANY is three tests instead of one, so it
   inflates chance exposure — but the null pass rate is 0.000000 at 0.085 for every criterion, so
   three times it is still zero. The three targets are also strongly correlated and the horizons are
   not nested, so the effective number of independent tests is well below three.
3. **PRIMARY would privilege the odd horizon out.** Deciding at +1y alone is attractive because it
   has the most rows, but §6.1 shows +1y is the horizon least representative of the other two.

**This recommendation is conditional on the threshold.** At a relaxed threshold where the null rate
is non-zero — 0.050 or below — ANY over three horizons would need re-measuring before it could be
kept, and the chance gate of §5 is what would catch it.

---

## 7. Redundancy: which correlation removes a near-duplicate

The classification framework prunes iteratively at \|Pearson r\| ≥ 0.90. Both measures were applied
to every pair of approved numeric inputs in every cell (`evidence/m21_redundancy.csv`):

| position | inputs | pairs ≥ 0.90 on Pearson | pairs ≥ 0.90 on Spearman | both | Pearson only | **Spearman only** |
|---|---:|---:|---:|---:|---:|---:|
| GK | 32 | 3 | 5 | 3 | 0 | **2** |
| DEF | 82 | 13 | 16 | 12 | 1 | **4** |
| MID | 82 | 15 | 15 | 13 | 2 | 2 |
| FWD | 79 | 6 | 8 | 6 | 0 | **2** |

**The disagreements are not symmetrical in importance.** The ten pairs Spearman catches and Pearson
misses are substantive; the three Pearson catches and Spearman misses are all at the boundary.

| pair | Pearson | Spearman | caught by |
|---|---:|---:|---|
| `inj_count` ~ `inj_days_out` (GK) | 0.6855 | **0.9964** | Spearman only |
| `inj_count` ~ `inj_max_days` (GK) | 0.6162 | **0.9956** | Spearman only |
| `inj_count` ~ `inj_days_out` (FWD / MID / DEF) | 0.69 / 0.66 / 0.67 | **0.994 / 0.994 / 0.994** | Spearman only |
| `Goal conversion, %` ~ `Non-penalty goals per 90` (DEF) | 0.6965 | **0.9512** | Spearman only |
| `Forward passes per 90` ~ `Progressive passes per 90` (MID) | 0.9077 | 0.8998 | Pearson only |
| `Deep completed crosses per 90` ~ `Passes to penalty area per 90` (DEF) | 0.9027 | 0.8966 | Pearson only |
| `Passes to final third per 90` ~ `Progressive passes per 90` (MID) | 0.9020 | 0.8855 | Pearson only |

**The injury block is the decisive case.** `inj_count` and `inj_days_out` order players almost
identically — Spearman 0.9964, one pair in three hundred disagreeing — while Pearson reads 0.6855
because a handful of players with very long absences dominate the covariance. **A Pearson-only prune
keeps all three injury features in every position**, which is precisely the within-block redundancy
the preliminary study's two market-value development features already demonstrated (|r| 0.972–0.979,
recorded in the classification historical design).

The three pairs Pearson catches alone sit at 0.902–0.908 against 0.886–0.900 on Spearman — they
straddle the boundary rather than disagreeing about it.

**Proposal: prune at max(\|Pearson r\|, \|Spearman ρ\|) ≥ 0.90.** It keeps the classification
framework's threshold and its iterative five-step retention rule unchanged, adds the monotone
duplicates Pearson cannot see, and loses nothing Pearson catches. The cost is that the pruning set
grows slightly; the benefit is that it stops being a function of which features have heavy tails.

---

## 8. Categorical variables

The classification procedure is **pool → assess → select → encode**, assessing on group ω² ≥ 0.010.
Pooling, encoding and the ≥ 10-distinct-players rule transfer unchanged. **The assessment statistic
does not, because the roles of feature and target swap.**

In classification, η² decomposes *the feature's* variance between the three target classes — a
continuous feature grouped by a categorical target. Here the categorical is the *feature* and the
target is continuous, so the same arithmetic decomposes *the target's* variance between the
feature's levels. These are different quantities and **the 0.010 benchmark does not carry across**;
applying it would be a category error of the same kind the classification framework corrected for
Somers' D.

**Proposal: screen on the correlation ratio η = √ω², against the same 0.085.** The correlation ratio
is bounded in [0, 1], reduces to \|r\| for a two-level categorical with a linear relationship, and
is therefore **on the same scale as the numeric criteria and governed by the same published
benchmark** — one threshold for the whole relevance stage rather than two on incomparable scales.
ω² rather than η² because η² is positively biased upward with the number of levels, and
`pos_primary` carries 5 to 11 levels.

### What this measures on our data

Both unordered categoricals, all cells, after pooling at 10 distinct players
(`evidence/m23_categorical.csv`):

| | max ω² | max η = √ω² | threshold | cells passing |
|---|---:|---:|---:|---:|
| `foot` and `pos_primary`, all 21 cells | **0.003746** | **0.0612** | 0.085 | **0** |

**No categorical variable reaches the threshold in any cell**, and none reaches the classification
framework's 0.010 on ω² either — the largest is 0.0037, under 40% of it. 17 of the 21 cells do
exceed their own permutation floor, so the effects are real and very small: footedness and detailed
position are reliably related to subsequent valuation change, and the relationship is worth a
fraction of a percent of the target's variance.

The two strongest cells are `foot` for forwards at +2y (η² 0.0041, ω² 0.0037, **η 0.0612**, floor
on η² 0.0008) and `foot` for goalkeepers at +2y (η² 0.0047, ω² 0.0036, η 0.0596, floor 0.0037 — the
goalkeeper cell clears its own floor only narrowly, on 200 permutation draws, so that one cell
should be read as borderline rather than established).

**The consequence is a selection outcome, not a feature-engineering decision, and it is flagged for
the review rather than acted on:** under this procedure `foot` and `pos_primary` would be dropped
from every cell. They remain approved candidate inputs; the selection stage is where they fall, and
only if the review accepts this criterion.

`tier`, and any ordinal relative of it, stays ordinal and is screened as numeric — unchanged from
the classification framework, and §2.3 shows `tier` is one of the inputs the partial criterion
rescues.

---

## 9. Permutation procedures for the two observation structures

### 9.1 Single-season: a plain row permutation is correct

Rows equal distinct players exactly — 3,993 GK, 16,420 DEF, 13,815 MID, 12,249 FWD rows against the
same number of players. There is no within-player clustering, so a restricted permutation would be
identical to a plain one. This was verified in round one and is unchanged.

### 9.2 Multi-season: the restricted permutation is mandatory, and the effect is large

| position | single rows | multi rows | players | rows per player | max | share repeated |
|---|---:|---:|---:|---:|---:|---:|
| GK | 3,993 | 12,264 | 3,708 | 3.31 | 9 | 0.747 |
| DEF | 16,420 | 61,241 | 18,390 | 3.33 | 9 | 0.721 |
| MID | 13,815 | 49,067 | 17,218 | 2.85 | 9 | 0.644 |
| FWD | 12,249 | 40,442 | 14,758 | 2.74 | 9 | 0.638 |

Naive row permutation against the restricted player-block permutation — each player's whole target
block permuted among players with the same block size (`evidence/m21_perm_structure.csv`):

| position | naive p95 | **block p95** | ratio |
|---|---:|---:|---:|
| GK | 0.0178 | **0.0575** | **3.23×** |
| DEF | 0.0081 | **0.0645** | **7.96×** |
| MID | 0.0093 | **0.0771** | **8.26×** |
| FWD | 0.0099 | **0.0729** | **7.36×** |

**A naive permutation understates the chance level by a factor of 3.2 to 8.3 in the multi-season
setting.** This is much larger than the 2.5× the classification framework measured, and the reason
is structural: there, the career class is constant within a player, so permuting a player's block is
close to permuting a single label. Here the *target varies within a player across seasons* while the
features are strongly persistent, so a naive permutation destroys within-player dependence that the
restricted one preserves.

Note what this does to the chance gate. The multi-season block floors — 0.058 to 0.077 — are **close
to the 0.085 threshold**, where the single-season floors (0.017–0.040) are nowhere near it. The gate
of §5 is non-binding in the single-season setting and **may well bind in the multi-season one**,
which is exactly why it is specified now rather than added later.

Clustering is a property of the sampling, not of the quantity being estimated: no association
measure — Spearman, Pearson, the partial, dCor — accounts for it, and substituting one for another
would leave this entirely unchanged. Effect sizes do not neutralise clustering either; an effect
size does not inflate its point value with n, but its sampling variability shrinks with the amount
of *independent* information rather than with the row count.

---

## 10. The specified procedure

### Stage 0 — validity gate
Coverage ≥ 50% of cell rows · non-constant on its own complete cases · ≥ 20 complete cases.
Failing features are **parked with a recorded reason, not silently dropped**.

### Stage 1 — categorical pooling
Levels with fewer than 10 distinct players pooled into `__other__`. Missing stays missing and never
becomes a level.

### Stage 2 — relevance
| feature type | criteria | rule |
|---|---|---|
| numeric and ordinal | \|Spearman ρ\| ≥ 0.085 · \|partial Spearman ρ\| ≥ 0.085, the partial conditioning on `age` and `log(mv_season_end_eur)` | **pass either** |
| numeric, where the feature **is** a conditioning variable or a direct transform of one | \|Spearman ρ\| ≥ 0.085 only | the partial is not defined against itself |
| unordered categorical | η = √ω² ≥ 0.085 on the pooled variable | pass the single criterion |

Both criteria must additionally exceed the cell's own permutation p95. A feature passes if it
passes in **any** horizon.

**The conditioning exception is not a loophole and is listed explicitly.** `A1` is log market value;
`A5` and `E4` are transforms of it; `age` is itself a conditioner. Residualising any of these on
itself drives the partial to zero by construction, which is not a weaker test but a meaningless one.
They are screened marginally, and the list of features taking that route is declared with the
selection rather than left implicit.

### Stage 3 — encoding
One-hot on the pooled levels, no hand-dropped reference level.

### Stage 4 — redundancy
`max(|Pearson r|, |Spearman ρ|) ≥ 0.90`, iterative, numeric features and indicators in one shared
pass, with the classification framework's five-step retention rule and deterministic tie resolution
unchanged.

### Stage 5 — final representation
The survivors are the selection. **No fixed count, percentage, quota, budget, position-specific
threshold or preferential rule for any feature category.**

### Nesting discipline
In use, the whole procedure — including the partial's residualisation — is refitted **inside each
cross-validation fold on that fold's fitting rows only**. Any figure produced on the full
development population describes the methodology's behaviour and is not an estimate of
out-of-sample performance.

### Per-cell independence
Selection runs independently in each position × history-setting cell, as in the classification
framework. The horizons are *not* independent cells: they share one feature vector, which is what
§6 resolves.

---

## 11. Limitations to acknowledge

1. **The threshold is a research-design decision.** No published benchmark validates a correlation
   cutoff for filter selection against a regression target; §4.1 records the search. The number is
   anchored to the effect-size literature and chosen for cross-objective comparability, and that is
   the whole of its justification.
2. **The observed-to-null ratio cannot choose a threshold here** (§4.4). The classification
   framework's principal quantitative instrument for this decision is unavailable, and the
   replacement — the retention curve and the floor multiple — is weaker.
3. **The partial conditions on two variables chosen from this objective's own structure.** Age and
   current valuation were identified as the dominant confounds by measurement on development data
   (`REPORT_EXTENDED.md` §1). That is a data-derived choice, however well evidenced, and a reader
   should see it as such.
4. **A fixed threshold is 2.14× the floor in one cell and 4.90× in another** (§5). Disclosed, not
   corrected.
5. **No categorical variable survives the proposed criterion** (§8). If the review judges that
   footedness or detailed position must be carried regardless, that is a decision to carry a
   feature below the relevance threshold, and it should be recorded as an override rather than
   accommodated by moving the threshold.
6. **The multi-season floors approach the threshold** (§9.2). The single-season chance gate is
   slack; the multi-season one may bind, and the multi-season selection should not be assumed to
   behave like this one.
7. **Mutual information ranks features differently and is not adopted** (§2.5). As in the
   classification framework, this is a limitation of the chosen criteria rather than a
   demonstration that the features MI ranks differently are uninformative.
8. **Everything here is measured on the approved raw candidate inputs.** The engineered features are
   not built, because their construction is not approved; the thresholds are properties of the
   measures and the target rather than of any feature, so the design does not depend on their
   presence — but the retention counts in §3.1 and §6.2 will change when they are added.

---

## 12. Reusability

The procedure is specified so that one implementation serves both candidate pools the review named.
Nothing in it refers to how a feature was produced: a classical construction and a MALMAS-generated
one are screened by the same two criteria, at the same threshold, against the same floors, in the
same cells. That is the property the comparison between the two approaches depends on, and it is the
reason no step is allowed to require fitting a model or setting a feature budget.

---

## 13. Round four — can the ANOVA slot be filled? Measured

**Status: PRELIMINARY, for review, and deliberately incomplete.** The review asked for preliminary recommendations only while the historical representation is still under review, and for threshold calibration and sensitivity analysis to wait until the complete historical candidate set is approved. This section answers the four questions the review put and stops there. No threshold proposed here is calibrated, no sensitivity analysis is run, and nothing is selected.

The review's preference is to preserve the classification framework's methodological structure where that is scientifically appropriate: an ANOVA-related measure or a suitable continuous-target counterpart, correlation-based relevance, an additional complementary measure if justified, and Pearson-based redundancy removal. §1 of this document established that η² and Cliff's δ cannot transfer. This section asks what, if anything, can take the first of those places.

Five candidates were measured over **825 (position × horizon × input) cells** spanning 92 inputs: the regression F-test, the correlation ratio η over quantile bins of the FEATURE, the same statistic on ranked targets (ε), Chatterjee's rank correlation ξ, and distance correlation. Evidence in `eda/evidence/m28_*.csv`, measured by `eda/scripts/m28_variance_measures.py`.

**No target categories were created anywhere in this section.** The review asked specifically that the classification methodology not be reproduced by inventing groups, and it is not. Where binning appears it is applied to the FEATURE and the TARGET's variance is decomposed across those bins — which is the direction a continuous-target analogue of ANOVA has to run, and the opposite of cutting the target into classes.

### 13.1 The regression F-test is the correlation criterion already in the framework

The regression F-test for a single predictor is

> F = r² (n − 2) / (1 − r²)

which is **strictly increasing in |r| whenever n is held fixed**. It is therefore not an independent criterion: a threshold on F, a threshold on its p-value and a threshold on |r| select the same features in the same order. The only way F can disagree with |r| across a set of features is through n — features with different coverage have different sample sizes — and the size of that disagreement is the only thing F could contribute. That is measured rather than argued:

| pos | horizon | cells | rank_agreement_all | cells_at_modal_n | rank_agreement_at_fixed_n | n_min | n_max |
|---|---|---|---|---|---|---|---|
| DEF | 1 | 82 | 0.999434 | 55 | 1 | 8941 | 14460 |
| DEF | 2 | 82 | 0.999173 | 55 | 1 | 7445 | 12013 |
| DEF | 3 | 82 | 0.999129 | 67 | 1 | 6349 | 10211 |
| FWD | 1 | 79 | 0.998905 | 45 | 1 | 2014 | 10689 |
| FWD | 2 | 79 | 0.990482 | 46 | 1 | 1743 | 9067 |
| FWD | 3 | 79 | 0.994158 | 47 | 1 | 1501 | 7675 |
| GK | 1 | 32 | 1 | 26 | 1 | 2542 | 3311 |
| GK | 2 | 32 | 0.999633 | 27 | 1 | 2132 | 2761 |
| GK | 3 | 32 | 1 | 25 | 1 | 1797 | 2343 |
| MID | 1 | 82 | 0.999608 | 52 | 1 | 8618 | 12258 |
| MID | 2 | 82 | 0.999216 | 52 | 1 | 7236 | 10165 |
| MID | 3 | 82 | 0.999848 | 54 | 1 | 6207 | 8700 |

Pooled over all 825 cells, F ranks features with a Spearman agreement of **0.975107** against |Pearson r|. Restricted to the features in a cell that share the same n, the agreement is **1.000000 in every one of the twelve cells.**

**The disagreement F does produce is a coverage artefact, not information.** F prefers a feature measured on more rows at the same |r|. That is a statement about how confident one can be in the estimate, not about how strongly the feature relates to the target, and this framework already handles confidence separately through the permutation gate. Rate-matched against |Spearman ρ| at a threshold passing the same 111 of 825 cells, F moves **9.70%** of decisions — and every one of those moves is in the direction of higher coverage.

> **Finding 1. The regression F-test cannot fill the ANOVA slot, because it is not a second criterion. It is the correlation criterion the framework already has, on a different scale.** Adopting it would give the appearance of preserving the classification structure while actually screening on one criterion twice.

### 13.2 What a continuous-target ANOVA analogue actually is

ANOVA in the classification framework decomposes the FEATURE's variance between classes of the target. With no classes, the construction that preserves the *statistical content* rather than the *formula* is the **correlation ratio η**, computed with the roles exchanged: bin the FEATURE into quantile bins and decompose the TARGET's variance between those bins.

η = √(SS_between / SS_total), where the groups are quantile bins of the feature.

This is an established measure — Pearson's correlation ratio, which predates the correlation coefficient — and it has the property the slot requires: **it is not a monotone transform of r.** It is free to detect a relationship that rises and then falls, which is exactly the failure mode a correlation criterion cannot see and the one η² was carried for in classification.

It costs a bin count, and η² is inflated by that count by construction: more bins means more between-group degrees of freedom and a larger η² at the same underlying relationship. Both the cost and the inflation are measured:

| q | cells | median_eta | p99_eta | max_eta | median_omega2 | median_excess | max_excess | cells_excess_over_0p005 | median_bins_formed |
|---|---|---|---|---|---|---|---|---|---|
| 5 | 777 | 0.038639 | 0.286411 | 0.403695 | 0.001013 | 0.000469 | 0.059183 | 31 | 5 |
| 10 | 822 | 0.047055 | 0.295148 | 0.421209 | 0.001379 | 0.001070 | 0.061759 | 58 | 10 |
| 20 | 825 | 0.058193 | 0.299764 | 0.428017 | 0.001587 | 0.002184 | 0.064023 | 108 | 20 |

Median η rises from 0.0386 at five bins to 0.0582 at twenty, on the same data and the same relationships. **A threshold must therefore be set on the bias-corrected ω², not on η²**, and the bin count must be fixed in advance rather than chosen. The sweep supports q = 10 as the operating point: it is where every cell forms its full complement of bins (48 of 825 cells at q = 5 fail to, because of tie mass in the feature) without the degrees-of-freedom inflation that q = 20 carries.

The same statistic computed on **ranked** targets (ε) was measured alongside, to check whether the heavy tails of the log-change target drive η. It does not: ε and η agree at **0.9669**, so the choice between them changes nothing and the untransformed version is reported.

### 13.3 Are the measures complementary, or the same relationship rescaled?

The review asked this directly, and it has a precise answer. **Two measures are the same relationship on a different scale exactly when one is a monotone function of the other, cell for cell** — in which case their rank agreement is 1.000 and every threshold on one has an equivalent threshold on the other. Anything below 1.000 is information one carries and the other does not. The full matrix, over all 825 cells:

| measure | abs_rho | abs_pearson | F_reg | eta | eps | xi | dcor | abs_partial |
|---|---|---|---|---|---|---|---|---|
| abs_rho | 1 | +0.8848 | +0.8497 | +0.7815 | +0.8020 | +0.3110 | +0.8381 | +0.1269 |
| abs_pearson | +0.8848 | 1 | +0.9751 | +0.7842 | +0.7556 | +0.2597 | +0.8173 | +0.2095 |
| F_reg | +0.8497 | +0.9751 | 1 | +0.7226 | +0.6880 | +0.2307 | +0.7803 | +0.2131 |
| eta | +0.7815 | +0.7842 | +0.7226 | 1 | +0.9669 | +0.3170 | +0.7999 | +0.1375 |
| eps | +0.8020 | +0.7556 | +0.6880 | +0.9669 | 1 | +0.3159 | +0.7976 | +0.1104 |
| xi | +0.3110 | +0.2597 | +0.2307 | +0.3170 | +0.3159 | 1 | +0.3048 | +0.0395 |
| dcor | +0.8381 | +0.8173 | +0.7803 | +0.7999 | +0.7976 | +0.3048 | 1 | +0.1467 |
| abs_partial | +0.1269 | +0.2095 | +0.2131 | +0.1375 | +0.1104 | +0.0395 | +0.1467 | 1 |

Read across the first row and down the last column. Three groups fall out.

1. **|Pearson r| and F_reg are the correlation criterion.** F agrees with Pearson at 0.9751 and with Spearman at 0.8497. Neither is complementary to a rank-correlation criterion; they are alternative parameterisations of it.
2. **η, ε and distance correlation form a second group that overlaps the first heavily.** η agrees with |ρ| at 0.7815, with |r| at 0.7842 and with dCor at 0.7999. They are not the same statistic, but on this data they largely rank features alike.
3. **The partial Spearman is the only genuinely orthogonal measure in the set.** It agrees with |ρ| at 0.1269, with |r| at 0.2095, with η at 0.1375, with dCor at 0.1467 and with ξ at 0.0395. Every other pair in the matrix agrees far more with each other than any of them agrees with the partial.

Rank agreement is informative but it is not a decision. What matters is how much of the disagreement survives into a retained/not-retained call, so each measure was given the threshold that passes **exactly as many cells** as the proposed |ρ| ≥ 0.085 does, making the comparison one of *which* cells rather than how many:

| measure | threshold | passes | disagreements | share | adds | drops |
|---|---|---|---|---|---|---|
| abs_rho | 0.0849 | 111 | 0 | 0.0000 | 0 | 0 |
| abs_pearson | 0.0768 | 111 | 46 | 0.0558 | 23 | 23 |
| F_reg | 52.9663 | 111 | 80 | 0.0970 | 40 | 40 |
| eta | 0.0933 | 111 | 22 | 0.0267 | 11 | 11 |
| eps | 0.0954 | 111 | 18 | 0.0218 | 9 | 9 |
| xi | 0.0122 | 111 | 106 | 0.1285 | 53 | 53 |
| dcor | 0.0881 | 111 | 24 | 0.0291 | 12 | 12 |
| abs_partial | 0.0723 | 111 | 172 | 0.2085 | 86 | 86 |

> **Finding 2. Of the candidates for a complementary criterion, only the partial Spearman moves a material share of decisions for a reason other than coverage.** It moves **20.85%**, against 2.67% for η, 2.91% for distance correlation and 5.58% for Pearson — and the Pearson and F moves are the coverage artefact of §13.1. ξ moves the most of all (12.85%), for the opposite reason, below.

### 13.4 What filling the slot with η would actually add

Suppose the framework keeps a three-criterion shape — a variance-based measure, a correlation measure and one complementary measure — with η in the first slot, |ρ| in the second and the partial in the third, joined by union. The question is what η contributes **on top of the union of the other two**, which is the only contribution that matters:

| threshold | union | union_rate | eta_passes | eta_adds | eta_adds_share | added_median_rho | added_median_partial | added_median_excess | added_professional |
|---|---|---|---|---|---|---|---|---|---|
| 0.0500 | 425 | 0.5152 | 378 | 102 | 0.2400 | 0.0318 | 0.0223 | 0.0027 | 99 |
| 0.0700 | 250 | 0.3030 | 205 | 47 | 0.1880 | 0.0483 | 0.0315 | 0.0039 | 41 |
| 0.0850 | 147 | 0.1782 | 135 | 20 | 0.1361 | 0.0726 | 0.0392 | 0.0031 | 17 |
| 0.1000 | 98 | 0.1188 | 99 | 12 | 0.1224 | 0.0930 | 0.0266 | 0.0037 | 8 |
| 0.1200 | 69 | 0.0836 | 69 | 4 | 0.0580 | 0.1105 | 0.0192 | 0.0060 | 1 |

At the proposed 0.085, the marginal∪partial union retains **147 of 825 cells** and η adds **20** more, a **13.6%** increase, of which **17** are professional. Those added cells have a median |ρ| of 0.0726 and a median partial of 0.0392 — they sit just below both existing thresholds rather than anywhere unusual — and their median non-linearity excess (η² − r²) is **0.0031**.

The twenty cells η would add at 0.085 are listed in `evidence/m28_eta_additions.csv`. They are a coherent set professionally — goalkeeper shot-stopping at +2y and +3y, defender passing range, midfield accelerations and duel volume, and the two midfield exposure columns — which is an argument in η's favour, not against it.

### 13.5 But how much non-monotone structure is there to find?

η earns its place only if relationships exist that a rank correlation cannot see. The excess η² − r² measures exactly that, and it is small:

Over 822 cells the excess has a median of **0.001070**, a 99th percentile of **0.039682** and a maximum of **0.061759**. It exceeds 0.005 in **58 cells (7.06%)**.

And the cells where it is largest are not a surprise — they are **the economic inputs, in every position and at every horizon**:

| pos | horizon | column | category | n | abs_rho | abs_pearson | eta | nonlinear_excess |
|---|---|---|---|---|---|---|---|---|
| MID | 3 | mv_season_start_eur | economic | 6207 | 0.2816 | 0.1010 | 0.2682 | 0.0618 |
| DEF | 3 | mv_season_start_eur | economic | 7138 | 0.2768 | 0.1098 | 0.2639 | 0.0576 |
| MID | 2 | mv_season_start_eur | economic | 7236 | 0.2588 | 0.0779 | 0.2407 | 0.0518 |
| DEF | 3 | mv_season_end_eur | economic | 10211 | 0.2441 | 0.0611 | 0.2338 | 0.0509 |
| MID | 3 | mv_season_end_eur | economic | 8700 | 0.2284 | 0.0688 | 0.2301 | 0.0482 |
| DEF | 2 | mv_season_start_eur | economic | 8416 | 0.2455 | 0.0853 | 0.2330 | 0.0470 |
| DEF | 2 | mv_season_end_eur | economic | 12013 | 0.2117 | 0.0336 | 0.2172 | 0.0460 |
| GK | 3 | mv_season_end_eur | economic | 2343 | 0.2318 | 0.0596 | 0.2199 | 0.0448 |

`mv_season_start_eur` and `mv_season_end_eur` carry |ρ| of 0.21-0.28 against a |Pearson r| of 0.03-0.11. **That gap is monotone curvature, not a non-monotone relationship** — the valuation enters the target in logs and the raw euro scale is heavy-tailed — and Spearman already captures all of it. η is therefore largely rediscovering, through binning, the monotone structure the rank correlation was adopted to capture.

> **Finding 3. A continuous-target ANOVA analogue exists, is established, and is implementable without inventing target categories — but on this data it is substantially redundant with the rank correlation, and the non-monotone structure it exists to find is scarce (7.06% of cells above a 0.005 excess) and concentrated where Spearman already sees it.**

### 13.6 The other two candidates, and why neither is proposed

**Chatterjee's ξ** (JASA 2021) is a rank correlation that converges to a non-trivial limit under dependence of any form and is zero only under independence, so it is the most natural modern candidate for "sees what a correlation cannot". On this data it fails for a different reason: its values are tiny. Over all cells its median is 0.0034 and its maximum 0.1277, against a median |ρ| of 0.0287. At a rate-matched threshold it moves **12.85%** of decisions — the most of any measure — and the cells it adds have a median |ρ| of 0.0277, which is to say it is promoting the weakest cells in the study. At this signal level ξ is dominated by its own sampling variability, and its agreement with every other measure (0.3110 with |ρ|) reflects noise rather than a different view of the same relationships.

**Distance correlation** was already measured in round one and is re-measured here. It is a well-founded dependence measure, but it agrees with |ρ| at 0.8381 and moves only 2.91% of rate-matched decisions, adding 30 cells to the union at 0.085 with a median |ρ| of 0.0726. It carries the same information as η at a much higher computational cost (O(n²) in memory, requiring subsampling at this sample size, which introduces a seed dependence the rest of the framework does not have).

### 13.7 Preliminary recommendation

Stated as a preliminary recommendation because the review asked for one, and because the historical candidate representation is not yet approved — the measurements above are on the single-season population, and §13.8 records why they cannot simply be carried over.

| slot | classification | recommended here | basis |
|---|---|---|---|
| variance-based | η² between target classes | **η over q = 10 quantile bins of the feature, thresholded on bias-corrected ω²** — proposed as an OPTIONAL third criterion, with its marginal contribution (§13.4) on the record | Findings 2 and 3 |
| correlation | \|Spearman ρ\| | **\|Spearman ρ\|, unchanged** | §1 |
| complementary | max\|Cliff δ\| | **\|partial Spearman ρ\| on (age, log MV)** | Finding 2 — the only orthogonal measure in the set |
| redundancy | \|Pearson r\| ≥ 0.90 | **max(\|Pearson r\|, \|Spearman ρ\|) ≥ 0.90** | §7 |
| rejected | — | regression F-test; artificial target categories; ξ; distance correlation | Findings 1 and 3, §13.6 |

**On whether to adopt η at all, the honest reading of the measurement is that it is a judgement call and not a statistical necessity**, and it is put to the review as one:

- *For*: it restores the structural parallel with the approved classification framework; it is an established statistic; it is the only candidate that can see a non-monotone relationship; and the 20 cells it adds at 0.085 are professionally coherent.
- *Against*: it agrees with |ρ| at 0.7815; the structure it exists to find is present in 7.06% of cells and is mostly monotone curvature Spearman already captures; it introduces a bin count and a bias correction that the rest of the framework does not need; and a third criterion joined by union widens chance exposure, which §3.2 measured for two criteria and would have to be re-measured for three.

**A third criterion is not proposed as a requirement, and under no reading should it become a 2-of-3 rule.** §1 established that 2-of-3 cannot be preserved when only one of the three criteria exists; adding η would make three criteria exist again, but the measured agreement structure (§13.3) means a 2-of-3 rule over {η, |ρ|, partial} would reduce in practice to "η and |ρ|", because those two agree at 0.7815 while the partial agrees with both at under 0.14. That would silently discard the one criterion carrying independent information.

### 13.8 What is deliberately left open until the historical representation is approved

The review asked for the full statistical methodology, threshold calibration and sensitivity analysis to wait. Four specific things are therefore NOT settled here, and each has a measured reason for waiting rather than a procedural one.

1. **The threshold on ω².** Its median over these cells is 0.001379 at q = 10, three orders of magnitude below the 0.010 benchmark the classification framework used for its categoricals — because that benchmark measures a different quantity once the roles of feature and target swap, which §8 already established. Calibrating it needs the full candidate set.
2. **Whether 0.085 survives contact with the historical features at all.** The round-three work measured the multi-season restricted-permutation p95 at 0.058-0.077, close to 0.085 itself. The round-four historical measurement goes further: **the block-permutation floor in the multi-season setting is a property of the FEATURE, not of the cell**, spanning an elevenfold range inside a single cell, because the restricted permutation matches donor players on block size and therefore cannot break an association that runs through window depth. A single scalar threshold over a historical vector is not obviously defensible, and that is the central open question for the next round.
3. **The redundancy structure among the historical features themselves.** The historical proposal measures each construction against the approved cutoff vocabulary; it does not measure the historical features against one another, because the set is not yet approved.
4. **Sensitivity analysis.** Deferred in full, as asked.

**No model has been fitted, no feature has been selected, no threshold has been applied to any dataset, and the test split has not been read.**
