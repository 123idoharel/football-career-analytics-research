---

## D — Innovative feature generation — MALMAS

### D.1 The published method

#### D.1.1 Bibliographic reference and publication status

> Fengxian Dong, Zhi Zheng, Xiao Han, Wei Chen, Jingqing Ruan, Tong Xu, Yong Chen and Enhong Chen.
> **"Memory-Augmented LLM-based Multi-Agent System for Automated Feature Generation on Tabular
> Data."** *Proceedings of the 64th Annual Meeting of the Association for Computational Linguistics
> (Volume 1: Long Papers)*, ACL 2026. ACL Anthology ID **2026.acl-long.503**. Preprint
> **arXiv:2604.20261** (submitted 22 April 2026).
> Affiliations: University of Science and Technology of China; Zhejiang University of Technology;
> Meituan.

**Publication status — and a correction to this project's own earlier record.** When the method was
reviewed for this study (2026-12-19) the artefact available was an **anonymous ACL 2026 submission**
on OpenReview, forum ID `GQmJkf1fVl`, with a contact address at USTC, and the project's technical
review records it as such. **It has since been accepted and published** in the ACL 2026 proceedings
with the named authors above. The paper should cite the published version, not the anonymous
submission. This is recorded in section H.1 as correction C1.

#### D.1.2 The implementation that was read

| field | value |
|---|---|
| remote | `https://github.com/MINE-USTC/MALMAS.git` (the ACL Anthology entry also lists `github.com/fxdong24/MALMAS`) |
| commit inspected | **`241c40578e659a3cc9100ec733e750db45dfc2ed`** |
| commit date | 2026-04-23 |
| inspected on | 2026-12-19 |
| clone location | session scratchpad, **outside the project tree**, read-only, never executed from there |
| licence at repository root | **none** |

Twenty-one files were read in full and recorded with their SHA-256 digests in
`stage_03_advanced/reference/MALMAS_SOURCE_MANIFEST.md`, so every claim about upstream behaviour can
be checked against the exact bytes read. The repository holds 93 Python modules, 8 prompt templates,
21 bundled datasets and 13 commits.

**Two facts about the upstream artefact are recorded because they bear on reproducibility:**

1. **The repository carries no explicit licence** — no `LICENSE`, `COPYING` or `NOTICE` at the root,
   no licence statement in the README, no licence field in packaging metadata. The only licence in
   the tree is `baselines/LLMFE_demo/LICENSE` (MIT, Copyright (c) 2025 Nikhil Abhyankar), which
   belongs to a vendored third-party *baseline* and does not apply to MALMAS. The study's position,
   recorded once: the absence is not treated as a blocker, the use is strictly academic and
   non-commercial, the method is attributed to its authors wherever used, the paper and the exact
   commit are cited, every adaptation is documented, and **no part of the `baselines/` tree is
   carried**.
2. **`main_demo/ablations.py` is documented but absent.** The README lists it in the project
   structure and the bundled notebooks import
   `MALMAS_random_experiments_without_memory_async` from it. The file is not in the repository, so
   **the memory-ablation path described in the paper cannot be reproduced from the code as
   published.**

#### D.1.3 Theoretical motivation and architecture

The method addresses automated feature generation on tabular data. Its premise is that a single LLM
prompted to invent features explores a large, poorly structured space inefficiently, whereas
**partitioning the search among specialised agents and accumulating memory across rounds** makes the
search both broader and cumulative. The agents split the search along three declared axes —
transformation complexity, data scope, and data-type dependency — and a **Router Agent** coordinates
them. A **multi-level memory** carries credit assignment and strategy updates between rounds, so
later rounds are informed by what earlier rounds learned rather than restarting.

The six specialised agents, as named in the upstream prompt templates:

| agent | specialisation |
|---|---|
| `unaryfeature` | single-column transformations |
| `crosscompositional` | combinations across columns |
| `aggregationconstruct` | aggregation-based constructions |
| `temporalfeature` | time-structured constructions |
| `localtransform` | locally scoped transformations |
| `localpattern` | local pattern extraction |

with `router.txt` for coordination and `codegeneration.txt` for emitting executable code.

Each candidate is proposed **as executable code**, compiled, materialised, and scored by the
incremental gain it adds to a baseline model. Candidates that improve the baseline are accepted and
a bounded number per agent-round is **persisted into the shared baseline**, so later rounds build on
earlier ones. In the authors' own experiments the configuration is fixed at **R = 4 rounds** with the
**DeepSeek-V3 API** as the LLM backbone, and they report the best average rank (1.37) against both
classical baselines (DFS, AutoFeat, OpenFE) and other LLM-based methods (CAAFE, OCTree, LLMFE).

### D.2 The implementation in this research

#### D.2.1 Approach: fidelity rather than reimplementation

> *"The objective is methodological fidelity to MALMAS, not a framework inspired by it."*

The authors' implementation at the pinned commit is the technical foundation and **runs
unmodified**. The study supplies an **adapter** — six substituted functions across eight bindings
plus one wrapper — rather than a reimplementation, and keeps the upstream tree out of the project,
read-only and digest-verified. Everything not explicitly substituted runs exactly as the authors
wrote it. The `baselines/` tree, which vendors DFS, AutoFeat, OpenFE, CAAFE, OCTree and LLMFE under
separate upstream licences, is not carried: the design has exactly three methodologies and no
additional methodological baseline.

#### D.2.2 The frozen production configuration

Frozen before production and unchanged throughout all 32 cells:

| parameter | value | status |
|---|---|---|
| rounds | **3** | methodological (D.4.3) |
| agents | **6** | by design, not tuned |
| candidates per agent-round | **at most 10, no minimum** | methodological (D.4.4) |
| XGBoost trees | **200** | methodological (D.4.2) |
| cross-validation | **5 player-grouped folds** | methodological (D.4.1) |
| evaluation sample | **10,000 rows, `market_value/*/multi` only** | methodological (D.4.5) |
| model | **`claude-haiku-5-5`** | — |
| effort | **low** | methodological (D.4.6) |
| temperature | **not sent** on any call | — |
| max output tokens | 24,000 | — |
| persistence per agent-round | **4** (`long_memory_feature_num`) | — |
| parallel fits | 5 workers x 2 threads | technical, bit-identical |
| acceptance | **`gain > 0`**, no noise-based rejection | standing constraint |
| grid | 32 cells (4 objective-arms x 4 positions x 2 settings) | — |

Spend controls: **$0.40 per cell, $8.00 total, 120 calls per cell**, halt after 2 consecutive
failures. The measured peak was **$0.2556** against the $0.40 cap.

`gain` is the **mean across targets** for multi-target cells, computed per target on that target's
own valid rows and equal-weighted. Acceptance is `gain > 0` with **no noise-based rejection** — a
standing constraint that was revisited when thin margins came to light and deliberately upheld.

#### D.2.3 The evaluation baseline — Configuration B

This is the single most consequential implementation decision and it needs stating precisely.

A candidate's gain is measured against a **baseline model**, and the baseline's input set had to be
chosen. Two options were defined:

| | baseline input set |
|---|---|
| **Configuration A** | the whole input frame — every predictive input, including all historical slots |
| **Configuration B** (adopted) | **static columns plus slot 1 only** — the player constants and the cutoff season |

**Why B.** At depth 5 the Configuration B baseline is **20.4%–21.7% of Configuration A** in input
count. Measured on real cells, Configuration A costs **4.2x–6.1x more per model fit**; projected over
the grid, the same runs would have taken approximately **481 hours against 82.6**. The decision was
originally approved on an arithmetic argument about input counts and was later supported by direct
measurement of what the alternative would cost. It is the difference between a feasible and an
infeasible study.

The concrete effect on the candidate pool is large and is the reason the generated arm's pool looks
the way it does. For destination performance the shared layer offers up to 444 predictive inputs at
depth 5, of which the **evaluation baseline is 92**:

| unit | specification inputs | **Configuration B originals** |
|---|---:|---:|
| GK/single | 35 | **35** |
| GK/multi | 189 | **41** |
| DEF/single | 86 | **86** |
| DEF/multi | 444 | **92** |
| MID/single | 86 | **86** |
| MID/multi | 444 | **92** |
| FWD/single | 83 | **83** |
| FWD/multi | 429 | **89** |

#### D.2.4 Why the pool keeps latest-season originals rather than every historical slot

This follows directly from Configuration B, and it is the answer to a question a reader will
reasonably ask about the comparison in section G.

The candidate pool entering selection is **Configuration B originals plus the materialised
MALMAS-generated features**. The raw `_s2`–`_s5` slot columns are **not** candidates. The reason is
not convenience:

- They were **source material for generation** — the agents could read them and build from them — but
  they were **never part of MALMAS's own evaluation baseline**. Every generated feature's `gain` was
  measured against static columns plus slot 1, so admitting the raw historical slots to the pool
  afterwards would mean selecting over inputs against which nothing was ever evaluated.
- **The generated features already consume the history.** A temporal construction that reduces over
  the observed slots *is* the historical information, expressed as one column. Carrying both it and
  its five source slots would double-count the same information and inflate the pool with columns the
  generation mechanism had already summarised.
- The classical arm makes the opposite and equally defensible choice — it carries approved operators
  at every slot — which is precisely why the two pools are **not nested**. Section F.4 states what
  that permits and forbids in the comparison.

#### D.2.5 Information available to the agents, and information withheld

The agents received, per cell: the **task description** (including the historical objective, where
the slot axis is this study's structure and not upstream's), the **literal column names**, each
column's **meaning, category, denominator and availability flag**, and **distribution statistics**.
The payload was compressed by 37% — compact separators plus dropping a field that merely repeated its
own key — with *nothing informational dropped*; a further 8% was available by abbreviating key names
and was **rejected**, because it would trade the model's comprehension for 4% of a cost category that
is only 19% of the bill.

A deliberate and slightly counter-intuitive result: giving **every** agent the full distribution
block costs **14,282 input tokens against 16,497** for the previous five distribution-less agents —
**13% fewer input tokens for richer input**, because the compression paid for the enrichment.

**Withheld, to prevent leakage:**

| withheld | mechanism |
|---|---|
| **the test split** | never touched at any point; evaluation is development-only |
| **target-conditioned group means** | upstream's `enrich_field_info_for_local_pattern` injects a target-conditioned group mean (`target_bin_avg`) into the agent namespace — **target leakage by construction.** Satisfied structurally: the study builds its own `enrich_description` and upstream's enricher is **never called** |
| **prohibited columns** | the shared layer's class-2 and class-3 columns are readable-for-construction but not model inputs; six class-3 columns are withheld by name |
| **other generated features** | candidates read raw permitted inputs only, never other generated features — a standing constraint |
| **future-period columns** | the five-class information model asserts no prohibited column is reachable |

Three guards enforce this at runtime: an **input-boundary guard**, a **season-provenance guard** and
a **dependency guard**. Upstream has none of them.

#### D.2.6 Differences from the published method

The adaptations are registered individually. The **M-series** are methodological — they change what
the mechanism does — and the **T-series** are technical.

| # | this study | upstream | why |
|---|---|---|---|
| **M1** | NaN **preserved** and routed natively by XGBoost | `preprocess_X` fills every numeric NaN with **0** | 0 is a meaningful value for a per-90 metric and a structural season absence is not a zero; filling destroys both distinctions at once |
| **M2** | `StratifiedGroupKFold(5)` on `pid`, fixed once per cell | `KFold(5, shuffle=True)` — ungrouped, unstratified | the multi cells carry 1.62–3.33 rows per player; ungrouped folds leak a player across the split |
| **M3** | per-target gains on each target's own valid rows, equal-weight mean | a single `target_column` | 112 target evaluations over 32 cells; market value's `y_3` is valid on 53.9%–63.0% of rows |
| **M4** | pooled **relative** RMSE improvement, epsilon-guarded | `nrmse = RMSE / mean(y)` | the targets are log ratios centred near zero whose mean **changes sign between settings**; a mean is not a scale for them |
| **M5** | the generation JSON joined back onto the gain frame | upstream reads `row.get('logic')` from a frame that never carries it | without it **every** persisted description reads "No description available" |
| **M6** | `target_bin_avg` never enters the agent namespace | upstream injects a target-conditioned group mean | **target leakage by construction** |
| **M7** | input-boundary, season-provenance and dependency guards | none | the shared layer's classes 2 and 3 are readable-for-construction but not model inputs |
| **M8** | `min_slots_required` inferred from **semantics**, not reach | none | a feature that reads all five slots but reduces over the observed ones requires **one**; judging by reach would reject exactly the adaptive features the method wants |
| **M9** | the historical objective stated in the task description | none | the slot axis is this study's structure; no formula is supplied and nothing is discouraged |
| **M10** | **Configuration B** as the evaluation baseline | baseline = the whole input frame | feasibility (D.2.3) |
| **T1** | upstream out of tree, read-only, digest-verified | — | fidelity; no modified source is produced or redistributed |
| **T2** | Claude client with a full per-call record | upstream targets an OpenAI-compatible endpoint and records nothing | reproducibility |
| **T3** | allow-listed namespace (`pd`, `np`, `math` only); any other import is a **rejection**; out-of-process execution with a wall clock | upstream `exec`s model output **in the host process** and dynamically imports whatever the model asked for | safety |
| **T4** | hard, terminating call and spend budgets | upstream's retry loop is **unbounded** | cost control |
| **T5** | every prompt, response, candidate, gain, dependency and disposition written | upstream discards nearly all of it | evidence |

The LLM backbone also differs — **Claude Haiku 5.5** here against DeepSeek-V3 upstream — and the round
count is **3 against the authors' 4**, for the reasons in D.4.3.

### D.3 The pilot programme

Three paid pilots, each chosen to answer a question the others could not, all on `claude-haiku-5-5`,
`effort=low`, no temperature, 5 player-grouped folds:

| pilot | cell | rows | targets | rounds | calls | input tok | output tok | spend | wall |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **P1** | classification_A/MID/single | 553 | 1 | 4 | 78 | 892,226 | 229,648 | $0.2040 | 0.81 h |
| **P2** | destination_performance/GK/multi | 3,461 | 6 | 3 | 51 | 374,732 | 166,721 | $0.1208 | 0.71 h |
| **P3** | market_value/DEF/multi | 61,241 → 9,992 | 3 | 3 | 80 | 1,181,147 | 280,772 | $0.2585 | 0.89 h |

The three were deliberately spread across the cost drivers: P1 the smallest population with one
target and the most rounds, P2 mid-sized with six targets, P3 the largest, sampled, with three. They
generated 373, 135 and 150 candidates respectively.

**P1 required four attempts** before producing a complete round ledger; the earlier three are
retained unmodified. Their failures were all technical, and the paid work was recovered rather than
repurchased: P1's fourth attempt completed four rounds and then failed at parquet export on
cross-agent duplicate feature names, after which **81 of 81 persisted features were recovered
offline** from the run's own logs and definitions. **No API call was paid for twice.**

#### D.3.1 The cost structure that determined where the levers are

Output tokens are **81% of spend**; of those, *thinking* — the gap between billed output tokens and
returned text — is 38%–61% depending on the characters-per-token assumption. Two consequences shaped
every later decision.

First, **generation cost is driven by output**, so LLM effort is the generation-side lever.

Second, and far less obvious: **evaluation cost is substantially row-independent.** Fitting
`s = a + b·rows + c·targets` across five measured sample sizes gave

```
    s/candidate = 6.894 + 0.00085 * rows + 2.231 * targets      (residuals +/- 3.6 s)
```

At `market_value/DEF/multi`'s scale the row-independent part is **42% of per-candidate cost** — five
folds times the targets of model construction, encoding, baseline preparation and scoring, none of
which shrinks when the sample does. **This is why the candidate cap returns far more than sampling**
(−56% against −10% of grid evaluation cost), and the record calls it the single most useful
measurement in the whole configuration exercise.

### D.4 The configuration decisions, with their evidence

The record maintains a distinction that this document preserves: **a technical correction repairs a
defect so the mechanism does what it was already specified to do; a methodological decision changes
which features the method accepts.** Every methodological decision was approved before use, and **no
technical correction is offered as evidence for any methodological choice.**

#### D.4.1 Cross-validation folds — adopted 5, rejected 3

The decisive experiment replayed P1's 18 real feature definitions, scored 30 candidate columns and
compared **the sign of `gain`**, because `gain > 0` is the acceptance rule and the sign is the only
thing acceptance depends on.

| configuration | time | speed-up | decisions preserved | sign flips | gain correlation |
|---|---:|---:|---:|---:|---:|
| 500 trees / 5 folds (reference) | 1,262 s | — | — | — | — |
| 200 trees / 5 folds | 380 s | 3.32x | **25/30 (83%)** | 5 | **+0.776** |
| 100 trees / 5 folds | 224 s | 5.62x | 20/30 (67%) | 10 | +0.324 |
| 500 trees / **3 folds** | 455 s | 2.77x | 16/30 (53%) | 14 | **−0.744** |

**Three folds was rejected emphatically.** The gain correlation is *negative*: with 553 development
rows, dropping to three folds removes enough training data per fold that the gain signal does not
merely get noisier, **it inverts** relative to the five-fold reference. Preserving 53% of acceptance
decisions while anti-correlating with the reference makes it the worst available trade in the entire
configuration space.

#### D.4.2 XGBoost trees — adopted 200, rejected 500 and 100

From the same experiment: 200 trees preserves 83% of acceptance decisions at +0.776 gain correlation
for a 3.32x speed-up; 100 trees preserves only 67% at +0.324.

**This is recorded as a methodological decision, not an optimisation, and the distinction is
load-bearing.** At 200 trees, five of thirty candidates change acceptance status, and the flips are
not rounding — features move from `+0.00450` to `−0.00015`, `+0.00241` to `−0.00144`, `+0.00057` to
`−0.00243`. *The paper should state that the tree count was reduced for tractability and that this
changes which features are accepted, rather than presenting 200 as neutral.*

A related observation, recorded as a property of the acceptance rule and explicitly **not** as an
argument for changing it: two flipped candidates were accepted at 500 trees on a gain of `+0.00027`.
**Some acceptances rest on very thin margins.**

#### D.4.3 Rounds — adopted 3, rejected 4 and 2

**This decision began with a correction of the study's own reporting, which the record preserves.**
Mid-run it was reported that rounds 1–2 were persisting features about 0.95-correlated with the
baseline, and four rounds were argued against on that basis. That was wrong: the ledger's
`max_abs_corr_with_prior_baseline` compares each new feature against *all* baseline columns including
the raw inputs, so a simple transform scores about 0.95 against its own input by construction. **It
measures derivation, not redundancy.** The correct comparison is against previously persisted
*generated* features:

| round | persisted | median max abs corr vs earlier generated | > 0.95 | > 0.99 |
|---|---:|---:|---:|---:|
| r0 | 22 | — | — | — |
| r1 | 19 | 0.528 | 1/19 | 0/19 |
| r2 | 21 | 0.677 | 2/21 | 0/21 |
| r3 | 19 | 0.695 | 1/19 | 0/19 |

Cumulative features with no near-twin (abs corr ≤ 0.95): r0 18, r1 35, r2 **49**, r3 **60**.

**Two rounds was rejected** — 35 of 60 distinct features, 58% of the pool. **Three rounds yields 49 of
60, 82%.** Round 4 contributes a further 11 distinct features, diminishing but real and demonstrably
not duplicates.

So why was four rejected? On P1 alone, round 4's 24% share of evaluation cost against its 18% share
of yield makes four rounds defensible. **The decision turned on a finding P1 could not have produced
by itself: the economics invert with cell size.** The number of candidates a round produces does not
grow with the population — P1 generated 82 candidates in round 4 whether the cell had 553 rows or
22,000 — while the cost of evaluating them grows steeply. Round 4 therefore buys roughly the same 11
distinct features everywhere, at **3.1x the price on P2 and 6.0x on P3**.

**An honest limitation, recorded as such:** the better configuration is almost certainly *not a
single global number* — four rounds on small cells and three on large ones dominates either uniform
choice. A uniform three was adopted because it is simpler to describe and defensible everywhere; the
non-uniform alternative was not pursued. *This is a known concession, not an oversight.*

#### D.4.4 Candidates per agent-round — adopted "at most 10, no minimum"

The cap is the **largest cost lever in the configuration space**, for the row-independence reason
established in D.3.1. **But the evidence against a naive cap was strong, and the record keeps it.**

Reconstructing the order in which each agent *wrote* its features, from the assignment sequence in
its own saved code, of P1's 81 persisted features: 31 were within the agent's first 10, and **14 came
after position 10** — a truncating cap would have discarded them. (36 could not be located by name;
the extraction covers 191 of 373 assignments, so this is a **56% sample, not the whole run**.)

And the 14 were not stragglers: **their median gain is +0.01015 against +0.00606 for all 81
persisted.** `temporalfeature` wrote its three best at positions 13, 15 and 17 of 17. **Agents do not
write their strongest ideas first.**

The resolution was to **change the ordering problem rather than accept it**:

- *In the prompt:* "Produce **at most 10** features. There is no minimum. Choose the strongest ideas
  in your specialisation — do not add transformations to fill the allowance. If you have three good
  ideas, return three."
- *Enforcement:* if an agent returns more than 10, keep **its own first 10 in its own declared
  order** and record the overflow. **Never reorder by gain** — gain is unknown before evaluation, and
  reordering would require paying for the evaluation the cap exists to avoid.

The agent is *asked to select*, which is a different task from the one the measurement describes —
those agents were never told to prioritise. **Truncation is the backstop, not the mechanism**, and
"no minimum" is part of the decision, to stop agents padding with weak transformations.

Two residual risks are recorded: whether agents self-prioritise well when asked, and whether scarce
professional families survive. Simulating a 10-cap on P1 by measured gain — an upper bound, not an
expectation — retained **all nine families**, but the scarce ones remained thin (temporal 4,
efficiency 2, economic 1), so the prompt names under-represented families rather than relying on the
cap to protect them.

#### D.4.5 Evaluation sampling — adopted 10,000 rows, scoped to `market_value/*/multi`

Measured by setting the sampler's target and rebuilding the run, so the **real player-grouped
stratified sampler** produced each population:

| sampler target | realised rows | players (of 18,390) | s/candidate | saving |
|---:|---:|---:|---:|---:|
| 22,180 (then-approved) | 22,116 | 6,661 | 30.90 | — |
| **10,000** | **9,992** | **3,004** | **24.59** | **−20%** |
| 5,000 | 5,024 | 1,501 | 21.50 | −30% |

**Halving the sample does not halve the cost.** 5,000 was rejected: it buys ten more percentage
points while halving the players represented. Reliability supports 10,000 — median `abs(gain)/SE`
projects to 3.28 at 10,000 against 4.89 at 22,116.

**The scope restriction is the part most likely to be misread and is stated explicitly: sampling
applies only to `market_value/*/multi`** — 4 of 32 cells. The most expensive cells in the study,
`destination_performance/*/multi` at up to 21,763 rows x **ten** targets, are **not** sampled and were
evaluated on their complete development populations.

Five constraints hold unchanged under sampling: whole players are drawn within strata; the population
is built **once per cell** and used unchanged for every candidate in it; population-dependent
statistics remain on the complete permitted fold-training reference population; **test rows are never
touched**; and **nothing here reaches feature materialisation** — the exported matrices carry every
row of the complete development population, not the sample.

Sampling is classed as a **methodological decision** because it changes the population on which gains
are measured and hence which features are accepted.

#### D.4.6 LLM effort — adopted low

Supported as a cost lever on the D.3.1 evidence. Measured override cost at `effort=medium` on a
comparable cell was $0.1619.

**One claim was explicitly withheld**, and the distinction matters: `effort=low` must **not** be
credited with fixing response truncation. The root-cause fix for truncation was removing the
per-field mandate from the agent prompts — a separate change, verified separately. *Had the two been
conflated, a later truncation regression would have been misattributed to effort.*

### D.5 Production results — all 32 cells

Re-derived for this document from the preserved run artefacts (`outputs/REGISTRY.csv` and each
cell's `candidates.csv`, `provenance.csv` and `manifest.json`) by
[`scripts/a02_malmas.py`](scripts/a02_malmas.py); full table in
[`tables/T02_malmas_production.csv`](tables/T02_malmas_production.csv).

| | |
|---|---|
| candidates generated and evaluated | **4,491** |
| accepted (`gain > 0`) | **1,953** (43.5%) |
| **materialised features** | **1,893** |
| distinct executable modules | 751 |
| API calls | 1,947 |
| total spend | **$4.8727** |
| mean cost per call | $0.0025 |

| objective | cells | candidates | accepted | acceptance | features | spend |
|---|---:|---:|---:|---:|---:|---:|
| classification_A | 8 | 1,128 | 442 | **39.2%** | 427 | $1.1903 |
| classification_B | 8 | 1,073 | 445 | **41.5%** | 432 | $1.2277 |
| market_value | 8 | 1,156 | 548 | **47.4%** | 530 | $1.2189 |
| destination_performance | 8 | 1,134 | 518 | **45.7%** | 504 | $1.2359 |

**Generation is strikingly uniform in cost and volume across objectives** — 1,073 to 1,156 candidates
and $1.19 to $1.24 per objective — which is the direct consequence of the candidate cap and the fixed
agent and round counts. *What differs between objectives is not how much was generated but how much
survived.*

#### D.5.1 A correction: acceptance does not rise monotonically with target count

The project's methodology record, written while seven cells were still running, reports that
"acceptance rate rises sharply with target count — 39.2% at one target, 47.4% at three, 76.7% at
ten." **That claim rested on a single destination-performance cell, and the completed grid does not
support it.** The dp figure of 76.7% was `destination_performance/DEF/multi`, which turns out to be
**the maximum of the eight**:

| dp cell | targets | candidates | accepted | acceptance |
|---|---:|---:|---:|---:|
| DEF/multi | 10 | 159 | 122 | **0.767** |
| MID/multi | 10 | 156 | 106 | 0.679 |
| FWD/multi | 10 | 147 | 82 | 0.558 |
| GK/single | 6 | 126 | 66 | 0.524 |
| FWD/single | 10 | 135 | 52 | 0.385 |
| DEF/single | 10 | 134 | 37 | 0.276 |
| MID/single | 10 | 149 | 29 | 0.195 |
| GK/multi | 6 | 128 | 24 | **0.188** |

Within one objective and one target count the rate ranges from **0.188 to 0.767**, and it is not
ordered by target count: GK/single with **6** targets (0.524) exceeds MID/single with **10** (0.195).
At objective level the completed rates are **39.2% (1 target), 41.5% (1), 47.4% (3) and 45.7%
(6–10)** — destination performance sits *below* market value despite carrying two to three times as
many targets.

**The underlying mechanism is still real and still worth reporting:** because `gain` is the mean
across targets, a candidate helping any subset of ten targets can clear `gain > 0` while a
single-target candidate must help that one target. What the completed grid shows is that this
mechanism is **dominated by cell-level factors** — population size, history depth and how much of the
target is already explained by same-metric persistence — rather than producing a clean monotone
relationship. The correction is registered as **C2** in section H.1.

What *does* survive unchanged is the warning attached to it: **feature counts are not comparable
across objectives without noting the acceptance rule.** The richest cell in the study,
`destination_performance/DEF/multi`, produced **119** features against **9** for
`classification_A/GK/single` — a 13-fold range.

#### D.5.2 Feature types and examples

The generated features span nine professional families. Characteristic constructions include
band-style discretisations of continuous quantities (`age_band_at_cutoff`,
`shot_stopping_over_expectation_band`, `playing_time_reliability_band`), cross-column composites
(`position_by_destination_tier`), stability and concentration measures
(`injury_concentration_ratio`, `passes_volume_discontinuity_flag`) and transformed rates
(`log1p_short_pass_failure`). Section G.5 reports which families the two selectors retain.

Two observations about the generated vocabulary that matter for interpretation:

- **Band constructions are prominent**, and they are categorical. This is why the hybrid arm had to
  apply the approved categorical procedure to 27 non-numeric candidates in destination performance
  where the classical pool held only two (section F.3).
- **Provenance is not always reliable.** One generated feature, `log1p_short_pass_failure`, records
  `source_columns: age` in its MALMAS provenance while its own definition computes it from "Accurate
  short / medium passes, %". The taxonomy in section G therefore resolves categories from feature
  *definitions* in preference to recorded provenance.

#### D.5.3 Duplicate generation and the verified equivalence-removal procedure

Generated features are **not** guaranteed distinct — different agents, and the same agent in different
rounds, can arrive at the same construction.

**The test is affine equivalence, not correlation**, and the distinction was learned by getting it
wrong first. Correlation narrows the search: candidates are grouped into connected components at
**|r| > 0.999**. Within a component a feature is removed only when it is an **exact rescaling** of a
feature that is kept — the residual of `a ~ alpha*b + beta` below **1e-6** of `a`'s standard
deviation. Across the 263 removals in the 24 classification and market-value units the **largest
residual is 8.6e-07**, so every removal is a genuine numerical equivalent.

**High correlation alone is never sufficient.** An earlier pass kept one feature per |r| > 0.999
component, which discarded **22 professionally distinct features** — within-tier z-scores, "completed
passes" volumes, tier-relative rates — that merely correlated with a raw metric. Those are retained:
`interceptions_z_within_tier` answers *"is this player above their tier's norm?"*, which is not the
question `Interceptions per 90` answers, and it carries 1.7% independent residual variance. Keeper
preference within an equivalence class is an **original** over a generated feature, then the lowest
missingness, then the name.

Of the 263 removals in those 24 units, **134 are bit-identical** and 129 are exact rescalings. The
eight original-versus-generated removals there are all at r = 1.0000: six volume-gated percentages
(`through_pass_accuracy_gated` equals `Accurate through passes, %` where defined, but is 75.0%
missing against 6.6% — strictly dominated), `height_plausible_cm` against `height`, and
`back_pass_error_share`, which is 100 minus `Accurate back passes, %`.

Measured across all 32 cells:

| | count |
|---|---:|
| original predictors entering | 2,368 |
| generated features entering | 1,893 |
| combined before removal | 4,261 |
| **removed as duplicates** | **404** |
| → original vs original (`d_oo`) | **0** |
| → generated vs generated (`d_gg`) | **395** |
| → original vs generated (`d_og`) | **9** |
| **final candidate pool** | **3,857** |

**Three findings here deserve to reach the paper.**

1. **`d_oo` is exactly 0.** The approved original predictors contain *no* near-duplicate pairs at
   |r| > 0.999 anywhere in the 32 units — an independent confirmation that the classical construction
   and its own redundancy discipline did their job.
2. **97.8% of all duplication (395 of 404) is generated-against-generated.** MALMAS's agents
   rediscover each other's constructions far more often than they rediscover the human ones. This is
   the clearest available measure of redundancy *within* multi-agent generation, and it is a direct
   consequence of partitioning a search space among six agents who cannot see each other's output
   within a round.
3. **Only 9 generated features duplicated an original.** The generated vocabulary is, numerically
   speaking, almost entirely *new* relative to the approved predictors — whatever its value.

#### D.5.4 Computational cost and runtime

| | |
|---|---|
| total API spend | **$4.8727** across 1,947 calls |
| mean per cell | about $0.15 |
| token split | approximately 83% input / 17% output by volume; **81% of *spend* is output** |
| budget headroom | peak cell $0.2556 against a $0.40 cap; $8.00 total cap |

Against the originally configured starting point (500 trees, 4 rounds, uncapped candidates, no
sampling), the adopted configuration is roughly **4x cheaper in evaluation runtime**. The components
were measured separately as **2.18x** from the tree reduction (methodological) and **2.49x** from
parallelism (technical, bit-identical). **Their product, 5.43x, was the originally projected combined
figure and it did not hold**: re-measurement gave about **4.2x**, because the two levers overlap —
fewer trees shortens exactly the fits that parallelism was already overlapping. *This is recorded
rather than smoothed over, because multiplying independently measured speed-ups is a mistake the
paper should not repeat.*

**The quality price is explicit and quantified: 17% of acceptance decisions change at 200 trees, and
18% of the distinct-feature pool is forgone by stopping at three rounds.**

### D.6 Limitations and observed failure modes

#### D.6.1 Estimates that proved wrong, recorded deliberately

> *"A methodology section that reports only the estimates that held would misrepresent how the
> configuration was chosen."*

- **Grid runtime was revised three times: 8.8 h → 30.6 h → 68.5 h.** The early figures assumed a
  *global* evaluation sample cap. Sampling is scoped to `market_value/*/multi`, so the ten-target
  destination-performance cells are unsampled. **The projection was not merely imprecise; its premise
  was wrong**, and the error was discovered only when the cells were actually run.
- **A cost-model refit on 24 completed cells was discarded as unusable.** It produced a *negative*
  coefficient on `rows x targets` and predicted 0.0 h for a cell already 90 minutes into execution.
- **A within-cell extrapolation was wrong by about 4x.** From the first 8 candidates of round 2 of
  `destination_performance/DEF/multi`, 1,161 s/candidate and 15+ further hours were projected; the
  round completed at about 310 s/candidate. **Early-round-fragment extrapolation is unreliable and
  should not appear in the paper as a method.**
- **One substantive claim was wrong and was corrected.** It was reported that zero candidates were
  affected by the population-leakage fix, from a coarse column that cannot see the `pct` flag or a
  callable. Source scanning showed **19 of 74 modules** use a newly-covered operation. The gap was
  real; the conclusion survived, but only after being re-established on sound evidence.

#### D.6.2 Technical defects found and repaired

Eleven defects were found and repaired before and during production. They are registered in full in
the methodology record; the ones with research consequence are:

| defect | consequence had it stood |
|---|---|
| population-dependent operations not fold-masked (46 columns leaking) | **leakage into gain estimates.** Corrected, then proven not to change pilot conclusions three ways: 19/74 modules use a newly-covered op, all 88 persisted features rebuild **bit-identical**, and under a real fold mask 0 refused / 0 leaked |
| agents given sanitised rather than literal column names | features built on non-existent columns return NaN for every row and are rejected |
| provenance covered only features logging a `persisted` event — **1,005 of 1,389** | **384 materialised features would have shipped with no meaning, formula or gain.** Provenance is now derived from each matrix's own columns |
| rejections raised and printed upstream but never logged | a grep of all production runs for `input_boundary_violation` returned 0 files **while rejections were in fact occurring** |
| four sandbox escapes | candidate code could reach outside its boundary |
| `top_k=5` was dead code; the real persistence limit is `long_memory_feature_num=4` | the documentation would have misstated the persistence rule |
| join key resolved from a frame never containing `obs_id`, plus an unconditional "pid always travels" line | turned *no key found* into *the key is pid*; one cell was refused its completion marker |

Verification before production: **20 offline test scripts, 536 assertions, 0 failed.** Checkpoint
integrity was additionally tested against seven deliberate corruption scenarios on copies of a real
completed cell, including a same-size rewrite (caught by digest) and a torn spend line. The build
validation recorded **145 assertions, 0 failed** and **25 defects found and fixed, 12 of which would
have corrupted or killed a paid run rather than failing cleanly**; fourteen were invisible to the
mocked battery and nine of those appeared only against a live model.

#### D.6.3 Standing limitations

1. **Acceptance margins can be very thin.** Some candidates are accepted on a gain of `+0.00027`. No
   noise-based rejection is applied, by standing constraint, so this is a known characteristic of the
   pool rather than a defect.
2. **The round count is a known concession** (D.4.3): a non-uniform schedule would dominate.
3. **The tree reduction changes which features are accepted** (D.4.2) — 17% of decisions.
4. **Sampling changes the evaluation population for 4 of 32 cells** (D.4.5).
5. **Generated features are population-dependent.** They were defined and evaluated on the
   development population of their own cell; a feature whose definition involves a
   population-relative quantity is specific to it.
6. **The memory ablation cannot be reproduced** from the published code (D.1.2).
7. **MALMAS provenance is not always self-consistent** (D.5.2), which is why the taxonomy prefers
   definitions.

#### D.6.4 Reproducibility

Each cell is a fresh process writing a self-contained run directory: configuration, effective
request shape, per-round checkpoints, append-only `api_calls.jsonl`, **every candidate whether
accepted or not**, the executable module for each feature, and `COMPLETE.json` carrying a
per-artefact SHA-256. Completion is **digest-verified**: a cell is marked complete only after
presence, manifest status, a line-by-line spend-log parse, provenance-versus-matrix agreement and
join-key uniqueness all pass. Resume is per-cell, so an interrupted grid repeats no completed work
and no paid call. **All pilot artefacts are retained unmodified, including the failed attempts.**

API credentials were handled under a standing constraint: a dedicated key supplied only through a
named environment variable, never requested in conversation, never hardcoded, never written to
configuration, logs, manifests or artefacts, and never exposed to generated feature code or its
execution environment.
