# Feature engineering and selection — research summary

**Supplementary research document 4.3** · compiled 2026-12-24

A condensed but technically substantial account of the feature-engineering and feature-selection
research, written so that the objectives, methods, configurations, decisions and findings can be
used for a presentation, a supervisor discussion or a paper draft **without reading the full
technical record**. The full record is
[`../02_feature_engineering/F9_final_vectors_and_comparison/documentation/FEATURE_ENGINEERING_RESEARCH.md`](../02_feature_engineering/F9_final_vectors_and_comparison/documentation/FEATURE_ENGINEERING_RESEARCH.md);
section references below point into it.

> **The constraint that governs every number here: no predictive model has been trained in this
> stage. Retention, statistical relevance and LLM-assessed usefulness are not evidence of predictive
> superiority.**

---

## 1. What was built

| | |
|---|---|
| prediction objectives | **3** — career classification, market value, destination performance |
| classification versions | **2** (A and B), kept as separate arms throughout |
| research approaches | **3** — classical, innovative, hybrid |
| experimental units | **32** = 4 objective-arms × 4 positions × 2 history settings |
| approach × unit cells | **96**, every one complete and verified |
| source observations | 372,761 (298,316 development · 74,445 test) |

**The three approaches:**

| approach | candidate pool | selection |
|---|---|---|
| **classical** | hand-engineered, professionally motivated | approved statistical screening |
| **innovative** | MALMAS-generated + original predictors | LLM SELECT (data-free, LLM-judged) |
| **hybrid** | **the same pool as innovative** | **the same statistics as classical** |

**The hybrid arm is the pivot of the design.** Without it, a difference between the classical and
innovative arms could not be attributed to generation rather than to selection:

| comparison | what varies | what is held fixed |
|---|---|---|
| classical vs hybrid | the candidate pool | the selection procedure |
| hybrid vs innovative | the selection procedure | the candidate pool |

---

## 2. Design essentials

- **Position-specific units** (GK, DEF, MID, FWD): the professional metric set is not common across
  positions, and goalkeeping metrics are undefined for outfielders.
- **Two history settings kept separate**: single-season and multi-season are **disjoint row sets**,
  not nested samples.
- **One shared feature vector per unit** across its prediction targets (market value carries three
  horizons, destination performance six to ten outcomes).
- **Differently sized histories share one vector** through **adaptive reduction over observed slots**
  rather than a fixed depth — a feature that reads five slots but reduces over the observed ones
  requires only one.
- **Development/Test separation is strict**: selection used Development exclusively in every arm.

---

## 3. Classical feature engineering

Features were proposed from professional reasoning, evaluated empirically, and approved or rejected
with the evidence preserved. **The rejections are part of the record, not discarded.**

**Single-season.** Position-specific professional metrics from an approved dictionary, plus
contextual, economic and engineered constructions. For classification, 15 engineered definitions
were approved after a five-part exploratory analysis; **two were withdrawn as near-duplicates of
existing inputs on a Kendall's-τ check.** Seven candidate inputs were excluded from the shared raw
base on recorded measurements rather than judgement.

**Multi-season.** The single-season representation was extended with four historical operators —
**`vs_peak`, `vs_prev`, `vs_mean_prior`, `slope`** — organised into blocks (professional development,
economic development, playing-time development, league-level development).

**Two representative empirical decisions:**

- **Four construction families were rejected outright** on negative results.
- For destination performance, the **window mean replaced the cutoff value** in the market-value
  change template — it beat the cutoff on **36 of 36 pairs**, partial correlation **+0.35**. Of 34
  proposed constructions, **17 were approved and 17 excluded**, each with a reason.

---

## 4. Classical statistical selection

### 4.1 Why the three objectives use different methods

The target types differ, so the measures must: **unordered classes** (classification), a
**continuous ratio** (market value), **multi-output performance** (destination performance). Using
one method everywhere would mean using the wrong one somewhere.

| measure | what it captures | used for |
|---|---|---|
| **η² / ε²** (correlation ratio, Kelley 1935 bias correction) | **any** association between a grouping and a numeric variable, monotone or not | all three |
| **Spearman ρ** | monotone rank association | all three |
| **Cliff's δ** | pairwise class separation, distribution-free | classification |
| **Pearson r** | linear redundancy between features | redundancy, all three |

**η and ρ are complementary, not interchangeable, and this was measured rather than assumed.** In
destination performance, the correlation ratio admits **99** features that Spearman rejects, against
**3** in the opposite direction — these are the non-monotone associations a rank correlation cannot
see.

### 4.2 The approved rules

| objective | relevance rule | threshold |
|---|---|---|
| **classification** | **2 of 3**: η² ≥ 0.0085 **or** \|ρ\| ≥ 0.085 **or** max \|δ\| ≥ 0.12495 | a uniform **15% relaxation** of the literature benchmarks (0.010 / 0.100 / 0.147) |
| **market value** | \|ρ\| ≥ 0.050 **or** η ≥ 0.050 at **any** of three horizons | **0.050** |
| **destination performance** | \|ρ\| ≥ 0.100 **or** η ≥ 0.100 at **any** target | **0.100** |

**Redundancy, identical in all three:** pairs at **\|r\| ≥ 0.90**, walked in decreasing \|r\|, resolved
on the pair's **common rows** by five steps — more criteria passed; higher η² at a margin of at least
0.005; higher coverage; higher η² at any margin; then lexicographic. **Step four is an ordering
device and explicitly not a significance claim.**

**Categoricals:** ordinal → integer code (entering the numeric path); unordered → screened as one
variable, levels below 10 distinct players pooled, **one-hot encoded only after surviving.** Support
floors apply throughout (coverage ≥ 50%, ≥ 20 complete cases, ≥ 200 usable rows for market value).

### 4.3 Why these configurations, not just what they are

- **Classification's 15% relaxation** was adopted because the **permutation ratio falls monotonically
  as thresholds relax — 5.35 / 4.23 / 3.33 / 2.23** across four rungs. The adopted rung sits at an
  observed-to-null ratio of **4.23**.
- **Market value's 0.050** was calibrated on the observed association distribution; the curvature test
  is what justifies carrying η alongside ρ.
- **Destination performance's 0.100** was *retained rather than recalibrated*, on a compounding-
  permissiveness argument: with up to ten targets and an `any` rule, a lower threshold compounds into
  near-universal retention.

**Validation:** a **restricted player-block permutation null** preserving the class multiset, the
within-player label pattern and every cluster size. Observed-to-null ratio **4.23** at relevance and
**4.12** after redundancy.

---

## 5. MALMAS — innovative feature generation

### 5.1 The published method

> Dong, Zheng, Han, Chen, Ruan, Xu, Chen and Chen. *"Memory-Augmented LLM-based Multi-Agent System
> for Automated Feature Generation on Tabular Data."* **ACL 2026**, Anthology `2026.acl-long.503`;
> arXiv `2604.20261`. **Published** — an earlier project record describing it as an anonymous
> submission is out of date.

**Six specialised agents** — unary, cross-compositional, aggregation, temporal, local transform, local
pattern — **coordinated by a Router Agent**, splitting the search by transformation complexity, data
scope and data-type dependency, with a **multi-level memory** carrying credit assignment across
rounds. Candidates are proposed as executable code, materialised, and scored by incremental gain
against a baseline model. The authors use R = 4 rounds with DeepSeek-V3.

**The authors' code runs unmodified** at pinned commit `241c405`, reached through an adapter of six
substituted functions. The repository carries **no licence at root**, and `main_demo/ablations.py` is
documented but **absent**, so the paper's memory ablation cannot be reproduced from the published
code.

### 5.2 Our configuration

| parameter | value | why |
|---|---|---|
| rounds | **3** | 3 yields **49 of 60** distinct features; round 4 adds ~11 more at **3.1×–6.0×** the cost on larger cells |
| agents | 6 | by design |
| candidates per agent-round | **≤ 10, no minimum**, in the agent's own order | agents do **not** write their best ideas first |
| XGBoost trees | **200** | preserves **83%** of acceptance decisions at ρ = +0.776, 3.32× faster |
| cross-validation | **5 player-grouped folds** | at 3 folds the gain correlation is **−0.744** — the signal *inverts* |
| evaluation sample | **10,000 rows, `market_value/*/multi` only** | 4 of 32 cells; the ten-target dp cells are **not** sampled |
| model | `claude-haiku-5-5`, effort low | output tokens are 81% of spend |
| acceptance | **`gain > 0`**, no noise-based rejection | standing constraint |

**The evaluation baseline is Configuration B — static columns plus slot 1 only**, not the whole input
frame. Configuration A costs **4.2×–6.1×** per fit; over the grid that is ~481 hours against 82.6. At
depth 5 the baseline is **20.4%–21.7%** of the full frame.

**This is also why the pool keeps latest-season originals rather than every historical slot:** the raw
`_s2`–`_s5` slots were *source material for generation* but were never in the baseline any gain was
measured against, and the generated temporal features already consume the history.

**Information withheld to prevent leakage:** the test split; **target-conditioned group means** —
upstream injects one, which is target leakage by construction, avoided **structurally** by never
calling its enricher; prohibited columns; and other generated features. Three runtime guards enforce
this; upstream has none.

### 5.3 Production results — all 32 cells

| | |
|---|---|
| candidates generated and evaluated | **4,491** |
| accepted (`gain > 0`) | **1,953** (43.5%) |
| **materialised features** | **1,893** |
| API calls | 1,947 |
| **total spend** | **$4.8727** |

| objective | candidates | accepted | rate | features |
|---|---:|---:|---:|---:|
| classification_A | 1,128 | 442 | 39.2% | 427 |
| classification_B | 1,073 | 445 | 41.5% | 432 |
| market_value | 1,156 | 548 | **47.4%** | 530 |
| destination_performance | 1,134 | 518 | 45.7% | 504 |

**Generation is strikingly uniform in volume and cost** (1,073–1,156 candidates, $1.19–$1.24 per
objective) — the consequence of the candidate cap and fixed agent and round counts. **What differs is
how much survives.** Per-cell yield ranges from **9** (`cA/GK/single`) to **119** (`dp/DEF/multi`).

**A correction to the project record:** an earlier claim that acceptance rises monotonically with
target count (39.2% at one, 47.4% at three, 76.7% at ten) was written at 25 of 32 cells. The 76.7%
was the single dp cell then complete and proves to be **the maximum of eight**; the completed eight
span **0.188–0.767** and are **not ordered by target count**. The mechanism — gain is the mean across
targets — is real, but it is dominated by cell-level factors.

### 5.4 Duplicate removal

**The test is affine equivalence, not correlation.** Correlation only narrows the search (components
at \|r\| > 0.999); a feature is removed only when it is an **exact rescaling** of a kept feature
(residual below 1e-6 of its SD; largest observed **8.6e-07**). An earlier correlation-only pass
discarded **22 professionally distinct features** — within-tier z-scores, tier-relative rates — which
are retained.

| | count |
|---|---:|
| originals + generated entering | 2,368 + 1,893 = **4,261** |
| **removed as duplicates** | **404** |
| → original vs original | **0** |
| → generated vs generated | **395** |
| → original vs generated | **9** |
| **final candidate pool** | **3,857** |

**Three findings worth reporting:** `d_oo` is exactly **0** — the approved originals contain no
near-duplicates anywhere, independently confirming the classical redundancy discipline. **97.8% of all
duplication is generated-against-generated** — a direct measure of redundancy *within* multi-agent
generation. And only **9** generated features duplicated a human one.

---

## 6. LLM SELECT — innovative feature selection

### 6.1 The published method

> Jeong, Lipton and Ravikumar. *"LLM-Select: Feature Selection with Large Language Models."*
> **TMLR 2025**; arXiv `2407.02694`. Published, peer-reviewed; the project's citation was accurate.

Three components: **LLM-Score** (one call per feature, score in [0,1] parsed from text), **LLM-Rank**
(one call per unit, complete ordering), **LLM-Seq** (sequential, wrapper-based).

**LLM-Seq was excluded on methodological grounds**: it consumes downstream model performance, which
would make the selector data-dependent and destroy the comparison. **Cost was not the reason** — it
would have run in ~6.8 h for ~$0.81.

### 6.2 Our configuration and adaptations

**5 repetitions each of Score and Rank**, Claude Haiku 5.5, **14,570 calls**, **$1.48**.

| | adaptation | why |
|---|---|---|
| A1 | features **described**, not merely named | the original's names are self-describing; ours are vendor labels (`PAdj Interceptions`) and agent identifiers |
| A2 | rankings returned as **indices** | exact lookup, ~half the output tokens; the largest ordering is 167 items |
| A3 | **no temperature sent** | Haiku 5.5 rejects it with a 400 — the paper's greedy decoding **cannot be reproduced**; the consequence was measured |

**Withheld:** target statistics, MALMAS gains, downstream performance, any correlation with the
outcome. Two guards — structural (the description table may carry no evaluation column; the builder
never reads `gain`) and textual (prompt scanning). **The textual guard is deliberately narrow**: a
first version matched the bare word "accuracy" and rejected **22 of 124 legitimate descriptions**,
because passing accuracy is what the feature *measures*.

**A live failure and its repair.** On the largest unit, LLM-Rank returned **165 of 167** candidates.
Diagnosis: **not truncation** — the model simply dropped two indices while enumerating 167. *The retry
was the real defect*: it re-sent a byte-identical prompt. The fix is three stages — ranking, an
**informed retry** naming the omitted indices, then a **constrained repair** asking where each omitted
feature belongs on merit. **Nothing is ever appended to the bottom.** Acceptance is a permutation
test, and the aggregator refuses Borda points from an incomplete ranking.

**Why five repetitions:** measured within-feature SD across repetitions is **0.0349** (range
0.0304–0.0512) — decoding is not deterministic, but the variation is modest. **Score agrees with
itself at 0.946; Rank agrees with itself at only 0.637**, degrading with candidate count. This
asymmetry determines how they combine.

**The shared vector is intrinsic here**: LLM SELECT scores a feature once per *unit* against the
unit's task, never per target, so no aggregation rule was needed.

### 6.3 The rule, and the gap between recommendation and approval

> **Retain if mean LLM-Score ≥ 0.35, OR top-15 in at least 4 of 5 Rank repetitions.**

**The sensitivity analysis recommended 0.40** on five arguments — it is anchored on the pool mean
(0.389) and median (0.374) rather than chosen for a target count; the score distribution is **smooth
with no elbow** (308 distinct values over 2,890 candidates); it is the last setting before a
professional-content cliff (defender aerial play 42% → 8% at 0.45); and it still removes 55% of the
pool.

**0.35 was approved** — one step more permissive — on the judgement that 0.40 sacrificed too much
diversity. The grid supports that reading: **0.35 raises passing retention 34% → 50%, progression
61% → 87%, defensive actions 31% → 46%**, and keeps market-value vectors at 55% professional content
rather than 43%. **The cost is the sample-size floor: 3.9 observations per feature rather than 4.8,
and 8 units below 10 rather than 6.** Both are recorded; neither is optimal in any established sense.

**The Score threshold does essentially all the work** — the rank clause moves the total by 2 to 56
features across the whole grid (at most 1.9%), while one threshold step moves it by 300 to 400.
**Rank may only promote, never veto**, because as a veto it reproducibly rejects just **9 of 765**.
`m ≥ 4` is **the smallest majority a 3-2 bimodal split cannot pass**, and it is exactly what keeps
eight attacking metrics out of `cA/DEF/single`.

---

## 7. Hybrid

**The approved classical selectors are imported from the classical tree and called — not
reimplemented — and nothing was added, removed, reordered or recalibrated.**

**The pools are verified identical to LLM SELECT's**: 32 of 32 units set-identical, name for name,
**3,857 = 3,857**, zero features on either side. This is what licenses the disagreement analysis.

**Representation work was heavier than classically**, because generated features favour band-style
discretisations: 23 non-numeric candidates and 85 recodings across the 24 classification and
market-value units, and **27 non-numeric candidates in destination performance against the classical
pool's two.** A guard on all-NaN ordinal columns caught a real error: **`height_band` is two unrelated
features sharing one name**, documented against the wrong units.

**The measurement reproduces the classical arm bit-identically** where the pools overlap: η exact on
**1,668** market-value rows and **5,520** destination-performance rows, max absolute difference
**0.00e+00**; \|ρ\| to 1.11e-16.

**The hybrid arm is better evidenced than the classical arm in one respect**: the classical
permutation had to approximate retention ties on full-row statistics, whereas the hybrid re-ran
**the entire approved procedure inside every permutation** in 3.4 minutes.

**Validation:** 360/360 checks with 239 checksums for the 24 units; 141/141 for destination
performance; redundancy binding tightly (max \|r\| among survivors **0.8918–0.8999**, all < 0.90);
Development-only confirmed differentially.

### 7.1 The pools are not nested — the central interpretive caveat

| objective | classical | hybrid | shared | classical-only | hybrid-only | Jaccard |
|---|---:|---:|---:|---:|---:|---:|
| classification_A | 846 | 948 | 540 | 306 | 408 | 0.431 |
| classification_B | 846 | 933 | 540 | 306 | 393 | 0.436 |
| market_value | 878 | 1,009 | 564 | 314 | 445 | 0.426 |
| destination_performance | 998 | 967 | 580 | 418 | 387 | 0.419 |
| **total** | **3,568** | **3,857** | **2,224** | **1,344** | **1,633** | **0.428** |

**In all 32 of 32 units each pool contains features the other does not.** The classical pool holds the
hand-engineered historical layer and the raw slots; the hybrid pool holds every generated feature plus
originals the classical arm did not admit.

**A measurement trap had to be resolved first:** the arms name the cutoff season differently (bare
name plus named constructions, against a `_s1` suffix), so a raw name intersection understates overlap
— **1,426 raw against 2,224 normalised**, with classification's apparent Jaccard rising from 0.001 to
0.351.

> **Permitted:** comparing what each *design* yields under one selection procedure.
> **Forbidden:** reading any difference as one method dominating the other on a common pool. There is
> no common pool.

---

## 8. Comparative findings

**Only one counting unit is comparable across all three arms.** LLM SELECT delivers **2,246 feature
columns for 2,246 selected variables, with 24 categorical variables unencoded** — it was run as a
selection exercise, not dataset preparation. The classical and hybrid arms one-hot encode after
selection. **Selected variables is therefore used throughout.**

| objective | classical | innovative | hybrid |
|---|---|---|---|
| classification_A | 846 → **386** (45.6%) | 948 → **540** (57.0%) | 948 → **444** (46.8%) |
| classification_B | 846 → **410** (48.5%) | 933 → **588** (63.0%) | 933 → **482** (51.7%) |
| market_value | 878 → **452** (51.5%) | 1,009 → **491** (48.7%) | 1,009 → **441** (43.7%) |
| destination_performance | 998 → **791** (79.3%) | 967 → **627** (64.8%) | 967 → **726** (75.1%) |
| **total** | **3,568 → 2,039** (57.1%) | **3,857 → 2,246** (58.2%) | **3,857 → 2,093** (54.3%) |

### 8.1 The ten findings worth presenting

1. **Two selection methods on an identical pool agree on only 57.2% of decisions.** Jaccard **0.449**:
   both **1,344**, LLM only **902**, hybrid only **749**, neither **862**. *The cleanest result in the
   study — verified identical pools, independent decisions, one counting unit.*
2. **Aggregate retention does not distinguish the approaches** — 54.3%, 57.1%, 58.2%. Everything
   informative is compositional.
3. **Both selectors prefer contextual over professional features** — 70.9%/61.2% against 55.0%/52.5%.
   The finding survives a complete change of selection method on a fixed pool.
4. **Destination performance reverses it under both selectors** — professional 66.8%/79.1% against
   contextual 57.2%/58.8%. It is the one objective predicting *football performance* rather than a
   career or economic outcome.
5. **The same historical construction family is retained at 84.2% for market value and 7.1%–15.4% for
   career class** — a twelve-fold difference. Price tracks trajectory; career class does not.
6. **The two selectors disagree about generated features in opposite directions.** The LLM prefers
   them (**65.2%** against 53.8% for originals); the statistics prefer the originals (**56.0%**
   against 51.5%). **The effect is confined to the generated layer** — on originals the two agree to
   within 3 points.
7. **The disagreement is systematic.** The LLM is permissive where a scout would be — playing time
   **98.1%**, competition and club context **100% (all 117)**, age **97.8%**, market valuation 96.7%
   — and restrictive where features read as structural or peripheral — **position and identity 0% (all
   24 rejected)**, physical 10.9%, discipline 18.9%. **The two converge on the core professional
   families**: passing (+1.4), chance creation (+0.6), finishing (−2.5), duels (+5.4).
8. **MALMAS's duplication is 97.8% internal** — 395 of 404 removals generated-against-generated, 0
   original-against-original.
9. **Goalkeeper retention is highest in every arm and is largely a small-sample artefact** — under
   permuted labels **40.5%** of goalkeeper candidates pass the relevance screen against **6.6%** for
   outfield; observed-to-null **1.87 against 17.41**.
10. **Economic information is the most reliably retained classical block** — 100% in both
    classification objectives (16 of 16, twice), 87.5%–95% for economic development.

### 8.2 One confound that must be stated

**The LLM selector may be rewarding description quality.** A generated feature arrives with its own
LLM-authored `interpretation` and `formula` written in explicit, purposeful language; an approved
original arrives as a vendor label with a dictionary gloss. This is consistent with the +11.4-point
generated-feature preference. **The competing reading — that generated features are pre-filtered for
association by MALMAS's own gain criterion — is equally consistent, and the two cannot be separated
without downstream evaluation.**

### 8.3 A taxonomy note that matters for any category claim

The name-matching taxonomy **cannot read a generated feature at all** and dumped **1,165 candidate
rows** into a single `unmatched` bucket. The taxonomy was rebuilt from **definitions**, with
definition text deliberately outranking recorded provenance — because provenance is sometimes wrong
(`log1p_short_pass_failure` records `source_columns: age` while computing from a passing metric). It
agrees with the name-based taxonomy on **all 1,725 rows** where that one applies.

---

## 9. Status and what remains

**Feature definition and selection are complete for all 32 units of all three approaches — 96 of 96
cells**, with final vectors, computed datasets and aligned targets preserved and identifiable.

> **But the innovative and hybrid arms are Development-only in all four objectives. 74,445 Test rows
> of 372,761 carry no generated-feature value.** The classical arm's datasets carry both splits.

**What remains is materialisation, not selection**: running the frozen feature definitions on Test
with **development-fitted transformations**, with population-dependent constructions taking their
statistics from the Development frame. No feature is re-chosen and no threshold re-evaluated. **Until
that runs, the innovative and hybrid arms cannot be evaluated downstream.**

---

## 10. Principal limitations

1. **No predictive claim of any kind** — no model trained; retention is not accuracy.
2. **The classical and hybrid pools are not nested** in any unit.
3. **Goalkeepers**: 40.5% false-discovery rate under permuted labels; populations from 110 rows.
4. **The LLM sample-size floor is tight** — 3.9 observations per selected feature at the approved 0.35,
   8 units below 10.
5. **Greedy decoding is unreproducible** (Haiku rejects temperature); LLM-Rank is unreliable as a
   ranking and can omit indices.
6. **MALMAS accepts on margins as thin as +0.00027**, with no noise-based rejection by standing
   constraint; the tree reduction changes **17%** of acceptance decisions; sampling changes the
   evaluation population for 4 of 32 cells.
7. **`club_tier` is retrospective** — the tier window can contain the predicted season; carried
   unrepaired, and inherited by every feature derived from it.
8. **Repeated observations** — 1.62–3.33 rows per player in multi cells.
9. **A shared vector on an `any`-target rule** means a feature may be carried for a single target:
   relevance to the vector is not relevance to each target.
10. **Generated features are population-dependent** and specific to their own cell's development
    population.
11. **The memory ablation cannot be reproduced** from the published MALMAS code.
12. **The rebuilt taxonomy is a reading of definitions, not a registry.**

---

## 11. Where to find things

| | |
|---|---|
| full record | [`../02_feature_engineering/F9_final_vectors_and_comparison/documentation/FEATURE_ENGINEERING_RESEARCH.md`](../02_feature_engineering/F9_final_vectors_and_comparison/documentation/FEATURE_ENGINEERING_RESEARCH.md) |
| generated tables T01–T12 | [`../02_feature_engineering/F9_final_vectors_and_comparison/outputs/tables/`](../02_feature_engineering/F9_final_vectors_and_comparison/outputs/tables/) |
| selected-feature inventories | [`../02_feature_engineering/F9_final_vectors_and_comparison/outputs/appendices/`](../02_feature_engineering/F9_final_vectors_and_comparison/outputs/appendices/) |
| generator scripts | [`../02_feature_engineering/F9_final_vectors_and_comparison/implementation/`](../02_feature_engineering/F9_final_vectors_and_comparison/implementation/) |
| classical arms | [`../02_feature_engineering/F3_classical_fe/`](../02_feature_engineering/F3_classical_fe/) and [`../02_feature_engineering/F4_classical_selection/`](../02_feature_engineering/F4_classical_selection/) |
| MALMAS | [`../02_feature_engineering/F5_malmas_generation/`](../02_feature_engineering/F5_malmas_generation/) — [`documentation/METHODOLOGY_RECORD.md`](../02_feature_engineering/F5_malmas_generation/documentation/METHODOLOGY_RECORD.md); the pool registry is [`../02_feature_engineering/F6_candidate_pools/evidence/REGISTRY.csv`](../02_feature_engineering/F6_candidate_pools/evidence/REGISTRY.csv) |
| LLM SELECT | [`../02_feature_engineering/F7_llm_select/`](../02_feature_engineering/F7_llm_select/) — `documentation/LLM_SELECT_*.md`, [`outputs/`](../02_feature_engineering/F7_llm_select/outputs/) |
| hybrid | [`../02_feature_engineering/F8_hybrid_selection/`](../02_feature_engineering/F8_hybrid_selection/) — [`documentation/`](../02_feature_engineering/F8_hybrid_selection/documentation/), [`outputs/`](../02_feature_engineering/F8_hybrid_selection/outputs/), [`implementation/`](../02_feature_engineering/F8_hybrid_selection/implementation/) |

**Two standing hazards.** Never import `s04_select.py` — it executes its whole pipeline at import and
would overwrite the classical destination-performance evidence. And `reg/REG_*.csv` in the
classification arm lists the **final dataset's columns**, not the candidate pool; the pool is in
`decide/relevance.csv`.
