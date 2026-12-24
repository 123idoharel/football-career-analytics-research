---

## G — Comparative results and research findings

> **The constraint that governs this whole section.** Feature retention, statistical relevance and
> LLM-assessed usefulness are **not** evidence of predictive superiority. **No downstream model has
> been trained in this stage**, so nothing here ranks the three approaches by accuracy. What the
> section establishes is *how each method behaves* — what it keeps, what it discards, and where the
> methods disagree. Every claim below is of that kind.

### G.1 Counting units, and why only one is comparable across all three arms

Before any table: **the three arms do not deliver the same kind of object**, and comparing the wrong
quantity would produce a spurious result.

| arm | delivers | categorical handling |
|---|---|---|
| classical | selected variables **and** one-hot encoded model-ready columns | encoded after selection |
| hybrid | selected variables **and** one-hot encoded model-ready columns | encoded after selection |
| LLM SELECT | selected variables only | **24 categorical variables left unencoded** |

Verified by dtype across all 32 units: LLM SELECT's matrices carry **2,246 feature columns for 2,246
selected variables**, because the arm was run as a *selection* exercise rather than as dataset
preparation. The classical and hybrid arms' column counts exceed their variable counts.

> **Selected variables is therefore the only counting unit comparable across all three arms, and it
> is used for every cross-arm comparison in this section.** Encoded column counts are reported only
> within an arm.

### G.2 Candidate pools and final vectors — the headline table

| | classical | **innovative (LLM SELECT)** | **hybrid** |
|---|---|---|---|
| candidate pool | hand-engineered classical pool | Configuration B originals + MALMAS generated | **the same pool as LLM SELECT** |
| selection | statistical (per objective) | LLM-Score / LLM-Rank | **the same statistics as classical** |

| objective | classical cand → sel | retention | LLM SELECT pool → sel | retention | hybrid pool → sel | retention |
|---|---:|---:|---:|---:|---:|---:|
| classification_A | 846 → **386** | 45.6% | 948 → **540** | 57.0% | 948 → **444** | 46.8% |
| classification_B | 846 → **410** | 48.5% | 933 → **588** | 63.0% | 933 → **482** | 51.7% |
| market_value | 878 → **452** | 51.5% | 1,009 → **491** | 48.7% | 1,009 → **441** | 43.7% |
| destination_performance | 998 → **791** | 79.3% | 967 → **627** | 64.8% | 967 → **726** | 75.1% |
| **total** | **3,568 → 2,039** | **57.1%** | **3,857 → 2,246** | **58.2%** | **3,857 → 2,093** | **54.3%** |

Encoded columns, within-arm only: classical **2,165**, hybrid **2,294**, LLM SELECT **2,246**
(unencoded).

**Pool composition.** Originals **2,368** + generated **1,489** = **3,857** for the two innovative-pool
arms, after removing 404 verified duplicates from 4,261 combined (D.5.3). The classical pool of 3,568
is a different design, not a subset (F.4).

**First observation, and it is a negative one that matters.** The three arms land within a few
percentage points of each other on *overall* retention — 54.3%, 57.1%, 58.2%. **Aggregate retention
does not distinguish the methods.** Everything informative is in the composition, not the count.

### G.3 Retention by position and history setting

From [`tables/T05_retention_by_cell.csv`](tables/T05_retention_by_cell.csv):

| position | setting | pool | LLM SELECT | hybrid | classical cand → sel |
|---|---|---:|---:|---:|---:|
| GK | single | 248 | **65.3%** | 53.6% | 158 → 112 (70.9%) |
| GK | multi | 317 | **70.0%** | 60.6% | 292 → 188 (64.4%) |
| DEF | single | 505 | 49.9% | 40.8% | 400 → 201 (50.2%) |
| DEF | multi | 604 | 53.0% | 53.6% | 642 → 336 (52.3%) |
| MID | single | 474 | **62.4%** | 47.0% | 403 → 216 (53.6%) |
| MID | multi | 612 | 61.4% | 58.3% | 649 → 368 (56.7%) |
| FWD | single | 538 | 54.1% | 53.7% | 395 → 252 (63.8%) |
| FWD | multi | 559 | 58.5% | **66.0%** | 629 → 366 (58.2%) |

**Goalkeepers retain highest in every arm.** This is the position with the smallest populations
(110–330 rows for classification), and section F.8 establishes why that is a warning rather than a
result: under permuted labels **40.5% of goalkeeper candidates still pass the relevance screen,
against 6.6% for outfield**, with an observed-to-null ratio of **1.87 for goalkeepers against 17.41
for outfield**. *High goalkeeper retention is substantially a small-sample artefact and must be
reported as such.*

**Multi-season retains higher than single-season for both selectors on the shared pool** — 59.5%
against 56.7% for LLM SELECT, and 59.4% against 48.2% for the hybrid. The hybrid gap is much the larger
and has a mechanical component: the multi pools are bigger, so more features clear a fixed threshold
in absolute terms, while the redundancy rule removes proportionally fewer because the generated
historical constructions are less mutually correlated than slot-wise repetitions of one metric would
be.

### G.4 Professional, contextual and economic content

Both selectors acted on the **identical pool**, and the definition-based taxonomy (F.5) covers all
3,857 candidates, so this comparison is strictly like-for-like: **same features, same category
definitions, same counting unit.**
[`tables/T08_nature_origin_retention.csv`](tables/T08_nature_origin_retention.csv).

| nature | pool | LLM SELECT | hybrid |
|---|---:|---:|---:|
| contextual | 783 | **70.9%** | 61.2% |
| professional | 3,073 | **55.0%** | 52.5% |

**Both selectors retain contextual features more readily than professional ones** — the LLM by 15.9
percentage points, the statistics by 8.7. This is the study's most robust compositional finding
because it survives a change of selection method entirely, on a fixed pool.

Per objective ([`tables/T10_objective_nature_retention.csv`](tables/T10_objective_nature_retention.csv)):

| objective | contextual: LLM / hybrid | professional: LLM / hybrid |
|---|---:|---:|
| classification_A | 70.5% / 56.3% | 53.7% / 44.6% |
| classification_B | 72.0% / 66.1% | 60.8% / 48.0% |
| market_value | **82.5% / 63.1%** | **39.4% / 38.4%** |
| destination_performance | 57.2% / 58.8% | **66.8% / 79.1%** |

**Destination performance reverses the pattern under both selectors.** It is the only objective where
professional content is retained more than contextual, and it does so for the LLM (66.8% vs 57.2%)
and for the statistics (79.1% vs 58.8%) alike. The interpretation offered in F.7.1 holds: destination
performance predicts next-season *football performance*, for which a player's own professional metrics
are directly on-target, whereas career class and market value are partly determined by career stage,
league and club context.

**Market value is the mirror image**: professional content retained at under 40% by both selectors,
contextual at 63%–83%. For a valuation target this is professionally coherent rather than surprising
— and it is precisely the evidence that motivates a separate professional-level index (supplementary
document 4.1).

#### G.4.1 Retention within individual professional categories

[`tables/T09_category_retention.csv`](tables/T09_category_retention.csv). Sorted by the size of the
disagreement between the two selectors:

| nature | category | pool | LLM SELECT | hybrid | gap (pp) |
|---|---|---:|---:|---:|---:|
| contextual | **position and identity** | 24 | **0.0%** | 54.2% | **−54.2** |
| contextual | **playing time and availability** | 104 | **98.1%** | 51.0% | **+47.1** |
| contextual | **competition and club context** | 117 | **100.0%** | 64.1% | **+35.9** |
| contextual | **physical and anthropometric** | 64 | **10.9%** | 46.9% | **−36.0** |
| professional | **Discipline and fouls** | 95 | **18.9%** | 50.5% | **−31.6** |
| professional | **Dribbling** | 84 | 66.7% | 36.9% | **+29.8** |
| contextual | contextual (composite) | 122 | 82.0% | 56.6% | +25.4 |
| contextual | age and career stage | 45 | 97.8% | 75.6% | +22.2 |
| professional | Progression | 203 | 84.7% | 67.5% | +17.2 |
| contextual | transfer history | 104 | 52.9% | 68.3% | −15.4 |
| professional | Crossing | 284 | 23.2% | 37.7% | −14.5 |
| professional | professional (composite) | 339 | 62.2% | 49.3% | +12.9 |
| professional | Aerial play | 65 | 30.8% | 43.1% | −12.3 |
| professional | Defensive actions | 194 | 55.7% | 44.8% | +10.9 |
| professional | Goalkeeping | 133 | 64.7% | 57.1% | +7.6 |
| contextual | injury and availability | 113 | 38.1% | 45.1% | −7.0 |
| professional | Duels | 260 | 56.9% | 51.5% | +5.4 |
| contextual | market valuation | 90 | 96.7% | 92.2% | +4.5 |
| professional | Finishing and shot volume | 369 | 55.0% | 57.5% | −2.5 |
| professional | Passing volume, accuracy and range | 640 | 54.7% | 53.3% | +1.4 |
| professional | Chance creation | 363 | 60.9% | 60.3% | +0.6 |

**This table is the richest comparative result in the study, and the pattern in it is systematic
rather than noisy.**

**Where the LLM is far more permissive, the category is "obviously relevant to a career" on
professional reasoning:** playing time 98.1%, competition and club context **100.0% — every single
one of 117 candidates**, age and career stage 97.8%, market valuation 96.7%. These are exactly the
variables a human analyst would name first if asked what determines a player's trajectory. **The
statistics admit about half to two-thirds of them.**

**Where the LLM is far more restrictive, the category reads as a weak or indirect signal in
isolation:** position and identity **0.0% — it rejected all 24**, physical and anthropometric 10.9%,
discipline and fouls 18.9%, crossing 23.2%. The statistics retain roughly half of each.

**And where both agree closely, the category is a core professional metric family:** passing (+1.4),
chance creation (+0.6), finishing (−2.5), duels (+5.4). *The two methods converge on the heart of the
professional vocabulary and diverge on its periphery and on context.*

Two of these deserve separate comment because they were anticipated by the methodological record:

- **`position and identity` at 0.0%.** LLM-Score reads each feature in isolation and asks whether it
  is professionally useful; a position label is not *useful* so much as *structural*. The statistics
  measure association and find it, because position is strongly associated with almost every
  football outcome. **Neither verdict is wrong — they answer different questions**, which is the
  cleanest illustration in the study of what a data-free selector does and does not do.
- **`Crossing` at 23.2% LLM / 37.7% hybrid, with 155 of 284 rejected by both.** Crossing is the
  largest category both selectors largely reject. It is position-conditional — valuable for a
  full-back or winger, close to irrelevant for a centre-back or goalkeeper — and the units are
  position-specific, so most crossing candidates sit in units where they do not belong.

### G.5 Representation and contribution of MALMAS-generated features

| origin | pool | LLM SELECT | hybrid |
|---|---:|---:|---:|
| original (Configuration B) | 2,368 | 1,275 (**53.8%**) | 1,326 (**56.0%**) |
| MALMAS-generated | 1,489 | 971 (**65.2%**) | 767 (**51.5%**) |

**This is a clean and striking result: the two selectors disagree about machine-generated features in
opposite directions.**

- **LLM SELECT prefers the generated features** — 65.2% against 53.8% for the originals, a gap of
  **+11.4 points**.
- **The statistical selector prefers the originals** — 56.0% against 51.5%, a gap of **−4.5 points**.

Broken down by nature, the effect is concentrated in one cell
([`tables/T08_nature_origin_retention.csv`](tables/T08_nature_origin_retention.csv)):

| nature | origin | pool | LLM SELECT | hybrid | gap (pp) |
|---|---|---:|---:|---:|---:|
| contextual | **generated** | 263 | **85.9%** | 59.3% | **+26.6** |
| contextual | original | 520 | 63.3% | 62.1% | +1.2 |
| professional | **generated** | 1,225 | **60.8%** | 49.8% | **+11.0** |
| professional | original | 1,848 | 51.2% | **54.3%** | −3.1 |

**On original features the two selectors nearly agree** (+1.2 and −3.1 points). **On generated
features they diverge sharply** (+26.6 and +11.0). The whole origin effect is an effect on the
*generated* layer.

**A candid interpretation is required here, and it cuts against the generated arm.** LLM-Score judges
a feature from its **description**, and a MALMAS-generated feature's description is *its own authored
`interpretation` and `formula`* — written by an LLM, for an LLM, in explicit, purposeful language
("the share of a player's duels that are won in the defensive third"). An approved original predictor
arrives as a vendor label (`PAdj Interceptions`) with a dictionary gloss. **A selector that reads
descriptions may be rewarding description quality, not feature quality.** This is a limitation of the
innovative arm's selection stage that the comparison exposes, and it should be stated in the paper
rather than left for a reviewer to find. It is recorded as limitation 11 in H.3.3.

The complementary reading is also available and is not excluded by this evidence: MALMAS generated
its features *against a measured gain criterion*, so the generated layer is pre-filtered for
association in a way the original layer is not — which would explain the statistical selector
retaining them at a rate close to the originals despite their being far more numerous. **The two
readings cannot be separated without downstream evaluation.**

Within the hybrid arm the originals and generated features behave almost identically once nature is
held fixed, which is why the record's own summary is that *"the headline parity is not a composition
artefact."*

### G.6 Where the two selectors disagree — the cleanest comparison in the study

This comparison rests on a **verified identical pool** (F.2), identical counting unit (G.1) and two
genuinely independent decisions — LLM SELECT's scores and rankings were never read by the hybrid arm.
It is therefore the one place where a difference is attributable to the **selection method alone**.
[`tables/T06_selector_overlap.csv`](tables/T06_selector_overlap.csv).

| | count | share of pool |
|---|---:|---:|
| selected by **both** | **1,344** | 34.8% |
| selected by **LLM SELECT only** | **902** | 23.4% |
| selected by **hybrid only** | **749** | 19.4% |
| selected by **neither** | **862** | 22.4% |
| **pool** | **3,857** | 100% |

| | value |
|---|---:|
| **raw agreement** (both + neither) | **57.2%** |
| **Jaccard** (both / union of the two selections) | **0.449** |

> **Two methods applied to the identical candidate pool agree on barely more than half of all
> decisions, and the features they both choose are only about a third of the pool.**

Per objective:

| objective | pool | both | LLM only | hybrid only | neither | Jaccard | agreement |
|---|---:|---:|---:|---:|---:|---:|---:|
| classification_A | 948 | 278 | 262 | 166 | 242 | 0.394 | 54.9% |
| classification_B | 933 | 332 | 256 | 150 | 195 | 0.450 | 56.5% |
| market_value | 1,009 | 271 | 220 | 170 | 348 | 0.410 | **61.4%** |
| destination_performance | 967 | **463** | 164 | 263 | 77 | **0.520** | 55.8% |

The two objectives at the extremes are instructive. **Market value has the highest raw agreement
(61.4%) because both selectors reject a great deal** — 348 features chosen by neither, the largest
such block. **Destination performance has the highest Jaccard (0.520) because both selectors retain a
great deal** — only 77 features rejected by both. *Agreement and Jaccard move in opposite directions
here, which is why both are reported: a single agreement figure would misdescribe either objective.*

The categories the selectors disagree about most in absolute terms
([`tables/T11_disagreement_by_nature.csv`](tables/T11_disagreement_by_nature.csv)) are the largest
ones — passing (301 of 640 decisions disputed, 47.0%), finishing (179 of 369, 48.5%), professional
composites (152 of 339, 44.8%) — with **defensive actions the most contested relative to its size
(52.1%)** and `transfer history` close behind (51.9%).

### G.7 Single-season against multi-season

| | classical | LLM SELECT | hybrid |
|---|---:|---:|---:|
| single-season units, candidates → selected | 1,356 → **781** (57.6%) | 1,765 → **1,001** (56.7%) | 1,765 → **851** (48.2%) |
| multi-season units, candidates → selected | 2,212 → **1,258** (56.9%) | 2,092 → **1,245** (59.5%) | 2,092 → **1,242** (59.4%) |

**The classical arm's retention barely moves between the two representations** (57.6% against 56.9%),
and the innovative selector's moves only a little (56.7% to 59.5%). **The hybrid statistical selector
is the one that separates them sharply — 48.2% single against 59.4% multi, a gap of 11.2 points.**

The asymmetry is informative. The LLM judges each feature on its professional meaning, which does not
change when the unit has more history available, so its retention is close to representation-invariant.
The statistical selector measures association on the unit's own rows, and the multi-season units carry
both more candidates and more rows per candidate, so more features clear a fixed threshold. What
changes between representations is therefore mostly *what the statistics can detect*, not what the
domain reasoning considers relevant.

What is retained also changes, and the classical arm has the sharpest evidence for this because its
pool is explicitly organised by historical block (G.8).

The study's representation decision — one consistent vector across differently sized histories, with
adaptive reduction over observed slots rather than a fixed depth — means a multi-season unit does not
simply hold five copies of each single-season metric. In the innovative pool the point is stronger
still: **the generated features already consume the history** (D.2.4), so a multi-season generated
candidate is a single column that reduces over the observed slots.

### G.8 The classical arm's structural retention — a result the shared pool cannot show

Because the classical pool is organised by block, it supports a comparison the other two arms cannot:
**how differently the selector treats hand-engineered historical constructions across objectives.**
[`tables/T12_classical_block_retention.csv`](tables/T12_classical_block_retention.csv).

| objective | block | candidates | selected | retention |
|---|---|---:|---:|---:|
| **classification_A** | raw professional | 462 | 223 | 48.3% |
| | **professional development** | 156 | **24** | **15.4%** |
| | other current context | 86 | 41 | 47.7% |
| | engineered current | 78 | 58 | 74.4% |
| | economic development | 24 | 22 | 91.7% |
| | **other historical** | 24 | **2** | **8.3%** |
| | **economic information** | 16 | **16** | **100.0%** |
| **classification_B** | raw professional | 462 | 250 | 54.1% |
| | **professional development** | 156 | **11** | **7.1%** |
| | other current context | 86 | 44 | 51.2% |
| | engineered current | 78 | 63 | 80.8% |
| | economic development | 24 | 21 | 87.5% |
| | other historical | 24 | 5 | 20.8% |
| | **economic information** | 16 | **16** | **100.0%** |
| **market_value** | raw input | 564 | 217 | 38.5% |
| | **B professional development** | 146 | **123** | **84.2%** |
| | single-season engineered | 116 | 63 | 54.3% |
| | A economic development | 20 | 19 | 95.0% |
| | E playing-time development | 20 | 19 | 95.0% |
| | C league-level development | 12 | 11 | 91.7% |
| **destination_performance** | raw | 580 | 459 | 79.1% |
| | historical | 250 | 195 | 78.0% |
| | engineered | 168 | 137 | 81.5% |

**The strongest single finding available from the classical arm is a reversal.** The *same family* of
hand-engineered historical professional constructions — performance against peak, against previous
season, against prior mean, and slope — is retained at:

| objective | professional development retention |
|---|---:|
| classification_B | **7.1%** |
| classification_A | **15.4%** |
| destination performance | 78.0% |
| **market value** | **84.2%** |

> **Historical professional trajectories barely associate with career class, and strongly associate
> with market value.**

This is professionally coherent and is a genuinely publishable observation: a market valuation
responds to *form and direction of travel*, whereas the career-class label is defined substantially by
terminal achievement, which a trajectory measured before the cutoff does not anticipate. The
engineered-current block behaves oppositely — 74.4% and 80.8% for classification, 54.3% for market
value — so the two objectives are not simply "easy" and "hard": **they want different kinds of
feature.**

**Economic information is retained at 100% in both classification objectives** (16 of 16, twice), and
economic development at 87.5%–91.7%. Economic variables are the most reliably retained block anywhere
in the classical arm.

**Destination performance is uniformly permissive** — 78%–82% across all three blocks — which is a
property of its threshold and target structure (ten targets, `any` rule) rather than of its features;
see C.5 and the compounding-permissiveness argument.

### G.9 The strongest defensible findings

Ordered by how well the preserved evidence supports them.

1. **Two selection methods on an identical pool agree on 57.2% of decisions (Jaccard 0.449).**
   Verified identical pools, independent decisions, same counting unit. *The strongest and cleanest
   result in the study.* (G.6)
2. **Aggregate retention does not distinguish the three approaches** — 54.3%, 57.1%, 58.2%. Any
   comparison must be compositional. (G.2)
3. **Both selectors retain contextual features over professional ones** (70.9%/61.2% against
   55.0%/52.5%), and **destination performance is the sole objective that reverses it** under both.
   (G.4)
4. **Hand-engineered historical professional trajectories are retained at 7.1%–15.4% for career class
   and 84.2% for market value** — the same construction family, a twelve-fold difference. (G.8)
5. **The two selectors disagree about machine-generated features in opposite directions** — the LLM
   prefers them (+11.4 points), the statistics prefer the originals (−4.5) — and the effect is
   confined to the generated layer. (G.5)
6. **The disagreement is systematic, not random**: the LLM is permissive on career-context categories
   (playing time 98.1%, competition and club context 100%, age 97.8%) and restrictive on structural
   and peripheral ones (position and identity 0%, physical 10.9%, discipline 18.9%), while the two
   converge on the core professional families (passing, chance creation, finishing, duels all within
   6 points). (G.4.1)
7. **MALMAS's duplication is 97.8% internal** (395 of 404 removals generated-against-generated, 0
   original-against-original) — a direct measure of redundancy within multi-agent generation, and an
   independent confirmation that the classical construction carried no near-duplicates. (D.5.3)
8. **Neither the classical nor the hybrid pool contains the other in any of the 32 units**
   (Jaccard 0.428), so classical-versus-hybrid is a comparison of designs, not of a superset against
   a subset. (F.4)
9. **Goalkeeper retention is highest in every arm and is substantially a small-sample artefact** —
   40.5% of goalkeeper candidates pass the relevance screen under permuted labels, against 6.6% for
   outfield. (G.3, F.8)
10. **MALMAS acceptance does not rise monotonically with target count** — the completed grid gives a
    0.188–0.767 range within destination performance alone, correcting a claim made at 25 of 32
    cells. (D.5.1)

### G.10 What can be learned about each method's behaviour

**Classical feature engineering** produces a pool whose blocks the selector treats very differently
per objective (G.8). Its chief virtue in this comparison is *legibility*: because every candidate has
an authored block, group and formula, a retention result can be read as a professional statement. Its
chief cost is that the historical layer is large and, for two of four objectives, almost entirely
discarded.

**MALMAS** generates at a near-constant volume and cost per objective (1,073–1,156 candidates,
$1.19–$1.24) and differs between objectives only in how much survives. Its output is heavily weighted
toward band-style discretisations and composites, it duplicates itself far more than it duplicates
human work, and its acceptance rule — `gain > 0` with no noise rejection — admits features on margins
as thin as +0.00027. **Its features are retained by the statistical selector at a rate close to the
approved originals' (51.5% against 56.0%), which is a real and non-trivial outcome for a mechanism
that cost under five dollars.**

**LLM SELECT** is self-consistent (within-feature SD 0.035 across five repetitions; Score agrees with
itself at 0.946) but its ranking component is not (0.637, degrading with candidate count), which is
why Rank is used only as a bounded promotion signal. It judges professional plausibility from
descriptions, and the category pattern in G.4.1 shows it does so coherently: it keeps what a scout
would name and drops what reads as structural. **It also appears to reward well-written descriptions,
which the generated layer supplies and the vendor-labelled originals do not** (G.5).

**The hybrid arm** is the pivot that makes any of this attributable, and it is also the arm with the
best-evidenced validation — the only one able to re-run its complete approved procedure inside every
permutation rather than approximating it (F.6.2), and the one whose measurements reproduce the
classical arm's **bit-identically** on 1,668 and 5,520 shared rows (F.6.1).

### G.11 What this section does not establish

- **No predictive comparison.** No model has been trained; retention is not accuracy, and a feature
  rejected by both selectors is not thereby shown to be useless.
- **No claim that one pool is better.** The classical and innovative pools are not nested (F.4).
- **No claim that agreement would be higher or lower under a different threshold.** The LLM rule was
  approved at 0.35 against a recommendation of 0.40 (E.5.3); a stricter LLM rule would mechanically
  reduce `llm_only` and raise agreement. The 57.2% figure is specific to the approved configurations
  of both arms.
- **No resolution of the description-quality confound** in G.5.
- **Nothing about Test performance.** The innovative and hybrid arms are **Development-only**; 74,445
  Test rows of 372,761 carry no generated-feature value (section A.7 and H.3.4).
