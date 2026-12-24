---

## C — Classical statistical feature selection

### C.1 Why the three objectives do not share one selection method

The three objectives have **different target types**, and a relevance measure has to be admissible
against the target it is screened on. This is the whole reason the methods differ:

| | career classification | market value | destination performance |
|---|---|---|---|
| target | **3-class ordinal** (Regular < Elite < Superstar) | **continuous**, `y_H` | **continuous**, a vector of 6–10 distinct outcomes |
| targets per unit | 1 | 3 (one quantity at three lags) | 6 or 10 (different professional outcomes) |
| relevance measures | **three** effect sizes, pass **2 of 3** | **two** measures, pass **either** | **two** measures, pass **either** |
| aggregation over targets | not applicable | best over the three horizons | best over the target vector (`any`) |
| threshold | η² ≥ 0.0085 · \|ρ\| ≥ 0.085 · max\|δ\| ≥ 0.12495 (15% relaxation) | **0.050** on the correlation scale | **0.100** on the correlation scale |
| redundancy | Pearson \|r\| ≥ 0.90, five-step resolution | identical | identical |
| categorical screening | ω² at the variable level | correlation ratio alone, after level pooling | identical to market value |
| one-hot encoding | **no dropped reference level** | drop-first | drop-first |
| permutation null | **yes** — restricted player-block, 50 per dataset | no, by review instruction | no |

What is **shared** is as important as what differs: the same Pearson redundancy rule at the same
threshold with the same five-step resolution, the same development-only discipline, the same
principle that screening is univariate and precedes modelling, and the same refusal to use
significance tests or model-based importance as admission criteria.

The two continuous objectives share a selector implementation (`gsel.py`) and differ only in their
threshold; the classification objective has its own (`clsfs.py`) because an ordinal three-class
target admits measures that a continuous target does not.

### C.2 The statistical measures

#### C.2.1 Eta squared — the correlation ratio

**Definition.** For a feature grouped into *k* groups with the target as the response:

```
    eta^2 = SS_between / SS_total
```

In the classification objective the layout is the other way around and this must be stated
carefully, because it is the commonest misreading: **η² there is a decomposition of the feature, not
of the target.** The feature is the response in the one-way layout and the class is the grouping
factor, so η² answers *"how much of the spread in this metric lies between classes rather than within
them."* It is **not** the share of class-membership variance explained by the feature, and it is not
a measure of how well the feature would predict the class.

In the two continuous objectives the direction is reversed: it is the **feature** that is grouped
(into deciles, or into its own levels where it has few distinct values) and the **target** whose
variance is decomposed. This is the opposite of discretising the response, and it is precisely what
makes the measure admissible under the constraint that a continuous target must not be turned into
classes.

**The bias correction, and why it is necessary rather than cosmetic.** The uncorrected η² is
upward-biased by roughly `(k−1)/n` purely from grouping; with ten groups it reports a non-zero value
for independent data. The continuous objectives therefore use the Kelley (1935) correction:

```
    eps^2 = ( SS_between - (k-1) * MS_within ) / SS_total
    eta   = sqrt( max(eps^2, 0) )
```

reported on the correlation scale. Without the correction the measure would admit variables on the
strength of its own bias.

**Interpretation.** η = 0.100 means 1% of the relevant variance lies between groups. **Strengths:**
it detects non-monotone structure — U-shapes and thresholds — because it only asks whether the target
*differs* across feature groups, not whether it moves in a consistent direction; and it handles
unordered categoricals natively, since a categorical *is* a grouping. **Limitations:** it is built
from group means and a total sum of squares, so it is scale-dependent, sensitive to outliers, and not
invariant to monotone transformation of the feature; it is undefined where a feature cannot be
grouped at all; and it is positively biased in small populations, which is worst exactly where
samples are smallest (section H).

**A calibration check was run rather than assumed.** On a synthetic linear relation the two measures
agree (|ρ| 0.29, η 0.25). On a pure U-shape, where |ρ| = 0.0067, **η = 0.6791**. On independent
series both return approximately zero. The measure behaves as the theory says it should.

#### C.2.2 Spearman's rank correlation

**Definition.** Pearson's product-moment correlation computed on the ranks of the two variables. In
the classification objective it is taken between the feature and the **class rank**, which is the only
criterion in that objective that uses the order Regular < Elite < Superstar.

**Why it is appropriate.** It is rank-based, so it is invariant to the monotone transformations that
are endemic to football data — per-90 rates, percentage shares, logged monetary quantities — and
insensitive to the heavy right tails that market values and event counts both carry. It is directly
interpretable on the correlation scale, which is what makes a published effect-size convention
applicable to it at all.

**Limitations.** It measures **monotone** association only. A feature whose relationship with the
target is U-shaped, threshold-like or otherwise non-monotone can have a Spearman correlation near
zero while being strongly informative. And **it is undefined for an unordered categorical**: `foot`
and `pos_primary` have no ranking, so no rank correlation exists.

#### C.2.3 Cliff's delta (classification only)

**Definition.** For two classes, δ is the difference between the probability that a randomly drawn
member of one class exceeds a randomly drawn member of the other and the reverse probability — a
measure of **stochastic dominance**. The criterion used is `max|δ|` over the three class contrasts
(Regular→Elite, Elite→Superstar, Regular→Superstar).

**Why it is in the set.** It is **the only criterion that can fire on a single class boundary.** A
feature that separates Superstars from everyone else while leaving Regular and Elite
indistinguishable has ρ near zero and may have modest η², but a large δ on one contrast.

**The complementarity is measured, not asserted.** Across the 1,652 screened feature-cells there are
**216 cells where the Elite→Superstar contrast separates (|δ| ≥ 0.147) while Regular→Elite does not
(< 0.10)** — exactly the class-specific case a purely monotone criterion cannot see. Of the 80 of
those that are selected, **53 fail Spearman entirely** and qualify on η² and Cliff. The clearest
instances are two goalkeeper features with ρ = −0.003 and ρ = +0.004 — no monotone trend whatever —
carrying Cliff deltas of 0.230 and 0.259.

#### C.2.4 Pearson's correlation (redundancy only)

Used for redundancy and **deliberately not** for relevance. The redundancy question concerns
near-linear duplication, which is what destabilises coefficient estimates in linear and regularised
models and what makes an attribution to any one of a duplicate set arbitrary. Pearson measures exactly
that. Spearman-based detection was assessed as an addition and does not change the picture: the pairs
it finds and Pearson does not are *monotone-but-nonlinear* pairs, which are not redundant in the sense
that matters here — they carry different information about the shape of the relationship.

#### C.2.5 Why two measures are the minimum, not belt-and-braces

For the continuous objectives this was tested three ways, and the third argument is the strongest and
most easily overlooked.

**(a) They largely agree, as they should.** Across all 2,634 measured (dataset, variable, horizon)
cells in the market-value pool the two statistics have a rank correlation of **0.8655** — most real
associations are monotone.

**(b) The curvature test — the decisive one.** For every variable the correlation ratio admits and
Spearman does not, the extra variance a quadratic in `rank(x)` explains over a linear term was
measured against a reference sample:

| group | variables | median curvature | share above 0.001 |
|---|---:|---:|---:|
| admitted by the correlation ratio alone | 83 | **0.00296** | **73.5%** |
| reference sample | 160 | 0.00025 | 20.0% |

The variables the correlation ratio admits alone carry **11.9 times** the median curvature of the
reference group. The extra admissions are not noise squeaking past a second test; they are variables
whose relationship with the target is genuinely non-monotone.

**(c) Coverage — each measure reaches variables the other cannot measure at all.** Spearman is
undefined for an unordered categorical, so **14 variable-dataset pairs** in the market-value pool can
only be screened by the correlation ratio; under a Spearman-only rule their fate would be decided by
the encoding rather than by evidence. Conversely the correlation ratio is undefined where a feature
cannot be grouped — which surfaced during implementation as a **defect rather than a property**:
deciles were applied to every numeric feature, so a binary feature (`HC1`) and a feature with 92%
zeros (`Back passes received as GK per 90`) collapsed to a single bin and were reported as undefined.
The grouping was corrected to use the distinct values of a feature that has few of them. **The
correction is documented because it changed one retention verdict** (see C.6).

**In destination performance the case is stronger still.** At the adopted threshold the correlation
ratio admits **99 historical features that Spearman rejects**, against 3 the other way:

| threshold | Spearman only | correlation ratio only | both | neither |
|---:|---:|---:|---:|---:|
| 0.100 | 3 | **99** | 96 | 52 |
| 0.085 | 1 | 97 | 120 | 32 |
| 0.070 | 2 | 96 | 132 | 20 |
| 0.050 | 2 | 71 | 168 | 9 |

The reason is structural: three of the four approved historical operators are **change** forms, and a
change form carries near-zero *monotone* association with a level target by construction while
retaining genuine non-monotone structure — a player who declined sharply and one who improved sharply
are both unlike a player who did neither. **Without the second measure the historical representation
would not survive this threshold at all.**

### C.3 Thresholds and decision rules, exactly as approved

#### C.3.1 The literature reference point, and its honest status

| quantity | small | medium | large | source |
|---|---:|---:|---:|---|
| correlation `r` (and by extension ρ) | **0.10** | 0.30 | 0.50 | Cohen (1988), *Statistical Power Analysis for the Behavioral Sciences*, ch. 3 |
| variance explained η² / R² | **0.01** | 0.06 | 0.14 | Cohen (1988), ch. 8–9, via f = 0.10 / 0.25 / 0.40 |
| η = sqrt(η²), on the correlation scale | **0.100** | 0.245 | 0.374 | derived from the row above |
| Cliff's δ | **0.147** | 0.33 | 0.474 | Romano et al. (2006), calibrated to Cohen's d = 0.20 |
| Pearson \|r\| for near-collinearity | **0.90** | | | Hall (1999); also the preliminary study's own threshold |

The two conventions **coincide at the small-effect floor** — `sqrt(0.01) = 0.100`, Cohen's small `r`
to three decimal places. This is not a coincidence to be exploited but an algebraic necessity: a
correlation of `r` corresponds to `r²` of variance explained, so once the variance-based convention
is square-rooted the two scales must agree. It is what licenses **a single threshold value applied to
both measures** rather than two separately-tuned numbers.

**The record is explicit that these are conventions for describing an effect, not thresholds validated
for feature selection.** Cohen's benchmarks were proposed to help researchers interpret the magnitude
of a reported effect in behavioural research; they were never derived, and have never been validated,
as decision boundaries for admitting a predictor to a model. Romano et al. calibrate δ to Cohen's d
and inherit the same status. *Nothing in that literature licenses the claim that a feature at
η² = 0.011 belongs in a model and one at η² = 0.009 does not.* Cohen's own caution — that these are
conventions for use when no better basis exists in the substantive area — is reproduced in the
methodology rather than dropped.

They were adopted as a **starting point** for three stated reasons: they are external to this data, so
the initial reference point is not chosen from the thing being measured; they are citable, so the
methodology is reproducible by a reader without the data; and they are on the natural scale of each
statistic, so one threshold vector applies without a rescaling step.

One further point of statistical hygiene is recorded. η² is computed as `F(k−1) / (F(k−1) + (n−k))`,
algebraically identical to `SS_between / SS_total`. **As a description of the sample that ratio is
exact and assumes nothing about the feature's distribution** — it is a sum-of-squares decomposition,
not a test. The normality and equal-variance assumptions of ANOVA govern the *inferential* reading of
F: its p-value and confidence interval. **No p-value is taken from the F statistic anywhere in this
study.** An earlier draft stated that η² "inherits the ANOVA assumptions", conflating the two; that
claim was withdrawn and replaced by the narrower one, and the consequences of assumption violation
are confined to estimation quality (a heavy-tailed feature gives a noisier η², a small population a
positively biased one) rather than to validity.

#### C.3.2 Career classification — three criteria, pass 2 of 3

A candidate is **relevant** when it passes at least **two** of:

```
    eta^2        >= 0.00850
    |rho|        >= 0.08500
    max |delta|  >= 0.12495
```

**Why 2 of 3 and not 1 or 3.** The three measure different things and fail in different places;
requiring all three is too strict and any one too lax. The rule was compared against alternatives
rather than assumed.

**The threshold ladder** is uniform — every threshold relaxed by the same proportion, so
configurations differ in one parameter — and all four rungs keep 2-of-3, the categorical procedure
and the redundancy procedure unchanged:

| relaxation | η² | \|ρ\| | max\|δ\| | relevant | removed | **final** | final % |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0% (the literature benchmarks) | 0.01000 | 0.1000 | 0.14700 | 829 | 122 | 707 | 41.8% |
| **15% — ADOPTED** | **0.00850** | **0.0850** | **0.12495** | **925** | **129** | **796** | **47.0%** |
| 30% | 0.00700 | 0.0700 | 0.10290 | 1,022 | 141 | 881 | 52.1% |
| 50% | 0.00500 | 0.0500 | 0.07350 | 1,183 | 161 | 1,022 | 60.4% |

**The two removal counts are different quantities and are reported separately.** At the adopted
configuration redundancy makes **133 encoded-column removals**, of which 4 are `foot` indicator
columns; it therefore removes **129 candidate variables**. Dropping one indicator does not remove the
categorical variable it came from — the variable's other levels remain encoded and the variable stays
selected — so 133 − 4 = 129 reconciles the two units exactly, and the same arithmetic holds at every
rung (126−4=122, 145−4=141, 165−4=161) because the same four indicators are pruned in every
configuration.

#### C.3.3 Market value — two measures, either, at 0.050

A candidate is retained when **|Spearman| ≥ 0.050 OR bias-corrected η ≥ 0.050 at any of the three
horizons**, then survives Pearson redundancy at |r| ≥ 0.90. This retains **452 of 878** candidate
variables (51.5%), becoming 470 model-ready columns.

**The relaxation from 0.100 to 0.050 is entirely this study's decision** and is presented as such: no
literature supports 0.050 as an effect-size benchmark; it is half the published small-effect floor.
Three adaptations beyond the citation are disclosed:

| adaptation | status |
|---|---|
| using a **hypothesis-level** effect-size convention as a **feature-screening** threshold | study-specific. Cohen's conventions describe whether a single estimated effect is worth discussing, not whether a predictor is worth offering to a model alongside hundreds of others |
| **relaxing** the floor from 0.100 to 0.050 | entirely this study's decision, justified by measured consequences on this data |
| applying the relaxation **on the correlation scale** for both measures | study-specific. The companion classification study relaxed the *variance* quantity (η² ≥ 0.0085 = η ≥ 0.0922); applying it to η directly is marginally more permissive. **Disclosed rather than reconciled**, because the correlation scale is what makes one threshold vector coherent across both measures |

That last row is a genuine, documented inconsistency between two of this project's own objectives,
and the record states it plainly instead of harmonising it after the fact.

#### C.3.4 Destination performance — two measures, either, at 0.100

The same rule with the same measures and the same redundancy procedure, aggregated over the target
vector by the `any` rule, at **0.100** — the published benchmark, *not* relaxed. This retains **791 of
998** (79.3%).

**Why `any`.** This objective's targets are not one quantity at three lags; they are **different
professional outcomes** — passing accuracy, aerial duels, interceptions, progressive runs, shot
volume. A feature may be informative for one and silent on the others, and that is the ordinary case
rather than a defect. A rule that averaged across the target vector would ask whether a feature is
associated with the outcomes *as a group*, which rewards generalism and penalises specialisation: *a
centre-back's aerial history would be removed precisely because it says nothing about passing
accuracy.*

**Why 0.100 was retained where market value relaxed to 0.050** — this is the most interesting
methodological decision in the selection stage:

> **The `any` rule is mechanically more permissive the more targets there are.** The best of ten
> statistics clears a fixed floor more easily than the best of three. Applying the market-value
> relaxation *and* a target vector three times as wide would compound two sources of permissiveness.
> Retaining the published benchmark offsets the wider target vector, so **the two objectives apply
> screens of comparable stringency despite the different number of targets.**

The threshold here therefore needs no study-specific justification of its own: it is the literature
value. The two objectives differ in their threshold precisely so that they do *not* differ in their
stringency.

The measured cost is recorded rather than avoided. At 0.100 the league-level block retains 2 of 12
features and playing-time development 3 of 12, against 9 and 10 at 0.050. **The decision is that a
threshold with a published basis is preferable to a study-specific relaxation adopted to protect two
specific blocks, particularly when the relevance rule is already the permissive one.**

### C.4 Multiple prediction targets

Both continuous objectives share one representation and one selected feature list per cell while
computing **screening statistics per target**. The reasons are structural rather than stylistic:

- In market value the three horizons are **not nested** — a row can carry +2y without +1y — so the
  shared representation serves three overlapping but distinct row sets.
- In destination performance the targets are different outcomes rather than lags.

The aggregation rule was chosen by measurement. Five rules were evaluated over the dp target vector,
each at four thresholds, each followed by the identical redundancy step:

| rule | aggregation | selected at t = 0.100 | retention |
|---|---|---:|---:|
| **`any`** | max over the target vector ≥ t | **791** | **79.3%** |
| `top2` | mean of the two largest ≥ t | 758 | 76.0% |
| `k2` | at least two targets individually ≥ t | 726 | 72.7% |
| `mean` | mean over the target vector ≥ t | 547 | 54.8% |
| `median` | median over the target vector ≥ t | 508 | 50.9% |

And the rules can only disagree about a minority of the pool:

| | t=0.100 | t=0.085 | t=0.070 | t=0.050 |
|---|---:|---:|---:|---:|
| relevant on at least one target | 870 | 920 | 954 | 984 |
| of those, informative for **exactly one** | **65** (7.5%) | 66 (7.2%) | 44 (4.6%) | 29 (2.9%) |

**At the adopted threshold only 65 of 870 relevant features — 7.5% — are informative for exactly one
target**; the typical feature clears most of its target vector. The aggregation rules can therefore
only disagree about that minority, and `any` is the rule that retains them, which is the professional
requirement stated above. The median share of its own target vector that a feature clears is 70% for
raw features, 60% for engineered and **33% for historical** — the historical block being the one the
aggregation rule most affects.

### C.5 Numerical, ordinal and unordered categorical features

| feature kind | relevance screening | encoding |
|---|---|---|
| **numerical** | all measures, on raw values | none |
| **ordinal** (`tier`, `club_tier`) | **treated as numeric and kept ordinal** — one-hot encoding would discard the order and multiply the candidate count | none |
| **unordered categorical** (`foot`, `pos_primary`, MALMAS band constructions) | **correlation ratio only** — Spearman is undefined without a ranking | one-hot after selection |

**The categorical procedure in the continuous objectives:** levels held by fewer than **10 distinct
players** are pooled before encoding, the variable is screened by the correlation ratio alone as a
grouping, and the surviving variable is one-hot encoded **after** selection with a dropped first
level. A categorical variable counts as **one candidate however many levels it has.**

**The classification objective differs in one respect that is a deliberate interpretive choice.**
Categoricals are decided at the variable level using ω², and then one-hot encoded **with no dropped
reference level**, because dropping one would make the retained indicators mean "difference from an
arbitrary baseline" rather than "this level". This is why the classification arm reports 51 indicator
columns against 28 categorical variables and why its column and variable arithmetic needs the
reconciliation given in C.3.2.

### C.6 Missing values, support requirements and repeated players

**Nothing is imputed at any point in the selection stage.** Every statistic is computed on the rows
where the quantities involved are observed, and the number of such rows is recorded.

| concern | how it is handled |
|---|---|
| **missing values** | pairwise-complete computation; no imputation. `x / 0` is undefined, never zero — a ratio with no denominator is not a zero ratio, and conflating them fabricates a measurement |
| **coverage gate** | a classification candidate below 50% coverage is **parked at the validity gate before any statistic is computed**, not screened and rejected. 12 candidates were parked |
| **minimum group size** | a categorical level with fewer than 10 distinct players is pooled; a decile group needs at least 10 observations |
| **minimum rows for a rank correlation** | destination performance returns an undefined Spearman below 30 usable rows rather than a noisy number |
| **minimum rows per horizon** | market value requires at least 200 rows for a horizon to be measured at all |
| **minimum class members** | a classification contrast is evaluated only where both classes have at least 10 distinct players; otherwise that Cliff delta is undefined and the 2-of-3 rule is evaluated on what exists |
| **repeated players** | the split is **player-grouped** in every objective, so no player appears in both development and test. Within development, repeated observations are handled by the permutation design (below) and by resolving redundancy on each pair's **common rows** |
| **redundancy on partial overlap** | each correlated pair is resolved on the rows where **both** features are observed, not on full rows — because removing one of a near-identical pair is a representation decision and must be taken on the evidence that exists for both |

### C.7 The redundancy procedure

Relevance screening is univariate and therefore blind to duplication: two near-identical
constructions both pass and both would enter the dataset. The redundancy step asks a different
question — not *is this feature associated with the target* but *does this feature carry information
another retained feature does not*.

**Why 0.90.** At |r| ≥ 0.90 a pair shares at least 81% of its variance. **This is a near-duplication
threshold, not a decorrelation threshold.** A lower cut such as 0.80 would begin removing features
that are genuinely related but distinct — a metric and its own historical operator, for instance —
which would undo the representation the feature-engineering stage approved. *The procedure is
intended to remove duplicates, not to orthogonalise the feature space.*

**The five-step resolution rule.** Pairs are processed in descending |r| and each is resolved on the
pair's common rows by a fixed ordering:

1. the number of relevance criteria passed;
2. the correlation ratio, where the margin is **material** (η² difference ≥ 0.005);
3. coverage — the number of rows on which the feature is observed;
4. the correlation ratio, where the margin is immaterial;
5. lexicographic order, as a deterministic tie-break.

The ordering is deliberate: a variable that passes both criteria is preferred to one that passes one;
among equals, the one that explains more target variance; among those, the one observed on more rows.
Step 5 exists so that the procedure is **reproducible**, not so that names matter.

**An empirical observation worth reporting.** In destination performance the redundancy step removes
a nearly constant **72–91 features whatever the rule and threshold**. It is structural — a property of
the representation rather than of the screen — and it indicates that the approved representation is
largely free of near-duplicates at |r| ≥ 0.90.

### C.8 Permutation analysis (career classification)

The classification objective is the one that quantifies its own **rate of chance passage**, which is
the question "which candidates show measured association at a *stated and quantified* rate of chance
passage?"

**The null is a restricted player-block permutation**, not a row shuffle. Shuffling rows would break
the repeated-player structure and understate chance passage. Instead **each player's whole label
block is permuted among players with the same number of rows**, which preserves the class multiset,
the within-player label pattern and the cluster sizes. 50 permutations per dataset.

| relaxation | null, relevance | null, complete | observed, relevance | observed, complete | **gap** | **ratio** | estimated FDP |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0% | 6.0% | 5.4% | 49.6% | 42.3% | 36.8 pts | **7.81** | 7.8% |
| **15%** | **9.1%** | **8.2%** | **55.4%** | **47.6%** | **39.5 pts** | **5.84** | **9.8%** |
| 30% | 14.2% | 12.5% | 61.3% | 52.8% | 40.3 pts | 4.21 | 12.8% |
| 50% | 26.9% | 23.5% | 71.1% | 61.3% | 37.8 pts | 2.60 | 19.4% |

**What the gap column is and is not.** It is the arithmetic difference between two measured pass
rates. It is **not** a count or proportion of genuine predictive signal, and it must not be read as
"39.5% of candidates are real". A univariate filter cannot identify *which* individual features are
informative, and the permutation null describes the behaviour of the **rule**, not the status of any
feature. It is used for one narrow purpose — comparing configurations of the same rule on the same
data.

**One approximation is disclosed, and it is confined to the "complete" null columns.** Every
*observed* figure uses the approved five-step rule, which recomputes both features on each correlated
pair's common rows. The *null* figures in the "complete" columns apply the same walk order and the
same |r| ≥ 0.90 criterion but resolve retention ties on **full-row** statistics, because recomputing
common-row statistics inside 50 permutations x 16 datasets x 4 configurations is not affordable. The
two rules can differ only where a correlated pair has incomplete overlap — **10 of the 133 decisions**
at the adopted configuration; for the other 123 the common rows *are* the full rows and the rules
coincide by construction. **The relevance-stage null columns are exact.** No selected feature set
depends on the approximation.

### C.9 Why 15% and why 0.050 — the rationale, not just the number

#### Career classification

**The marginal return on relaxation turns after 15%.** The gap widens by **+2.7 points** from 0% to
15%, by a further **+0.8 points** from 15% to 30%, and then **narrows by 2.5 points** from 30% to 50%:
past the middle of the ladder the null pass rate grows faster than the observed one. The ratio falls
monotonically throughout, so **there is no configuration at which relaxation is free** — the 15% rung
is where the trade stops paying, not a point of no cost.

#### Market value

The decision was taken after the sensitivity analysis with the measurements in hand, and the record
describes it as a judgment about **where the burden of proof should sit** rather than a result the
measurements settle. Four arguments, each with a measurement behind it:

1. **The stricter settings remove professionally meaningful information at a rate the evidence does
   not justify.** At the published floor the raw professional catalogue retains **7.4%**, the
   `vs_prev` operator retains **0 of 35** constructions and the league-level block retains **1 of
   12**. *A screening rule that eliminates a whole construction class is making a
   feature-engineering decision under a selection label.* From 0.070 downward nothing approved is
   eliminated wholesale.
2. **The associations admitted at 0.050 are resolvable on this data** — between **3.2 standard
   errors** (single-season GK, n = 3,993) and **12.4** (multi-season DEF, n = 61,241) from zero. The
   common objections were tested: there is no pile-up at the boundary (the bands [0.050,0.070),
   [0.070,0.085) and [0.085,0.100) have the same internal shape, with 20–21% in their lowest fifth),
   and no dimensionality pressure (the tightest feature-to-observation ratio is 1:166).
3. **Selection precedes modelling and should not pre-empt it.** A marginal feature retained here can
   still be discarded by a regularised model or a tree ensemble, which weigh it jointly with
   everything else; a feature removed here cannot be recovered by any of them. **The asymmetry of
   those two errors is the core of the argument.**
4. **It still performs real reduction** — 48.5% of candidates are removed; 426 of 878 variables fail.

The threshold's effect on the categories is the basis of the decision and deserves to be seen:

| category | candidates | 0.100 | 0.085 | 0.070 | 0.050 |
|---|---:|---:|---:|---:|---:|
| raw professional | 462 | 34 (7.4%) | 54 (11.7%) | 90 (19.5%) | 155 (33.5%) |
| raw non-professional | 102 | 37 (36.3%) | 44 (43.1%) | 51 (50.0%) | 62 (60.8%) |
| single-season engineered | 116 | 45 (38.8%) | 49 (42.2%) | 55 (47.4%) | 63 (54.3%) |
| historical economic (A) | 20 | 19 (95.0%) | 19 (95.0%) | 19 (95.0%) | 19 (95.0%) |
| historical professional (B) | 146 | 63 (43.2%) | 80 (54.8%) | 94 (64.4%) | 123 (84.2%) |
| historical league-level (C) | 12 | 1 (8.3%) | 4 (33.3%) | 9 (75.0%) | 11 (91.7%) |
| historical playing-time (E) | 20 | 11 (55.0%) | 12 (60.0%) | 15 (75.0%) | 19 (95.0%) |

**The headline number conceals a split that matters.** At the published floor the *inherited* raw
professional catalogue retains 7.4% while the *designed* historical professional block retains 43.2%.
**The part of the representation this study contributed holds up substantially better than the part
it inherited, and the two should not be argued as one quantity.**

By historical operator the pattern is sharper still, and it is a structural finding about the
operators rather than about the threshold:

| operator | constructions | 0.100 | 0.085 | 0.070 | 0.050 |
|---|---:|---:|---:|---:|---:|
| `vs_prev` | 35 | **0 (0.0%)** | 2 (5.7%) | 5 (14.3%) | 13 (37.1%) |
| `vs_mean_prior` | 35 | 2 (5.7%) | 4 (11.4%) | 14 (40.0%) | 34 (97.1%) |
| `vs_peak` | 41 | 26 (63.4%) | 39 (95.1%) | 40 (97.6%) | 41 (100.0%) |
| `slope` | 35 | **35 (100.0%)** | 35 (100.0%) | 35 (100.0%) | 35 (100.0%) |

The honest cost side is stated too: the last step from 0.070 to 0.050 is the least favourable of the
three, adding 121 features of which **54.5% are raw professional metrics** inherited with the data
rather than motivated by this study.

### C.10 Alternatives considered and declined

Every entry was investigated and declined on evidence. This register is one of the more useful
artefacts for a paper, because it shows the method was chosen rather than defaulted to.

| rejected | in favour of | the measurement that decided it |
|---|---|---|
| **F-statistic / p-value screening** | three effect sizes, 2-of-3 | **71.3% of pure noise passes `F > 0.4`** — a ratio of 1.25 observed to null. It does not discriminate |
| Kruskal–Wallis ε² in place of η² | η² | rank correlation 0.9351, 92.1% agreement — but **61 selections (3.69%) move**, so adopting it would change the answer without a reason to prefer it |
| **mutual information** | the three effect sizes | rank correlation only **0.6808** — it ranks features differently. **Recorded as a limitation**: the features it would favour are never examined |
| Somers' D / Stuart τ-c for the ordinal class | Spearman ρ | D(Y\|X) rank correlation with \|ρ\| is 0.9707; the simpler, already-computed statistic loses nothing measurable |
| ω² in place of η² for numerics | η², with the bias recorded | the gap is approximately 2/n and so largest where n is smallest — median **0.0182** in `clsA_GK_single`, more than twice the adopted threshold. Substituting it would move 35 of 1,652 selections |
| **distance correlation** | the two measures | its **seed-to-seed spread** (median 0.0105, 90th percentile 0.0209, max 0.0337) is of the same order as the thresholds being evaluated. *A criterion whose value moves by a third of the threshold when the random seed changes is not a defensible screening rule* |
| **partial Spearman** (controlling age and current value) | plain Spearman | rank correlation with plain Spearman only **0.1889** and median *lower* by 0.0101 — it answers a different question (incremental association), and using it to exclude would remove features whose association is real but shared with age |
| a bootstrap-stability requirement | none | would have required refitting hundreds of times **with no stated decision rule attached to the result** |
| a 500-observation floor | keeping all 16 classification cells | five cells fall below it; excluding them would have deleted the goalkeeper evidence entirely. They are retained and declared under-powered |
| a feature budget or per-position quota | no budget anywhere | **a budget makes retention a function of the budget, not of the data.** Measured retention ranges 22–82 columns and that range is itself a finding |
| permutation floors and model-based importance as *inclusion* criteria | effect sizes | excluded by review instruction. The consequence is stated plainly: an earlier round judged the `vs_peak` operator weak against a permutation floor, and under the adopted effect-size framing it is the **strongest** operator in the historical block. *The two framings answer different questions, and the adopted one is stated rather than silently substituted* |

### C.11 The classical selection result

| objective | candidates | relevant | selected variables | encoded columns | retention |
|---|---:|---:|---:|---:|---:|
| classification A | 846 | 445 | **386** | 400 | 45.6% |
| classification B | 846 | 480 | **410** | 438 | 48.5% |
| market value | 878 | 517 | **452** | 470 | 51.5% |
| destination performance | 998 | 870 | **791** | 857 | 79.3% |
| **total** | **3,568** | **2,312** | **2,039** | **2,165** | **57.1%** |

Validation: classification **79 checks** on the frozen selection (plus 172 on the methodology
investigation), market value **SELECTION_VALIDATION.txt**, destination performance **127 checks** —
all passing.

The retention spread across objectives (45.6% to 79.3%) is **not** evidence that destination
performance has better features. It is a consequence of three things working together: that
objective's `any` rule over a 6–10 wide target vector, the dominance of same-metric persistence in
its targets, and a candidate pool in which most features are source-side versions of the very
quantities being predicted. Section G returns to this.
