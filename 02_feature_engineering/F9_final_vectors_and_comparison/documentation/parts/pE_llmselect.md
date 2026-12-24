---

## E — Innovative feature selection — LLM SELECT

### E.1 The published method

> Daniel P. Jeong, Zachary C. Lipton and Pradeep Ravikumar. **"LLM-Select: Feature Selection with
> Large Language Models."** *Transactions on Machine Learning Research* (TMLR), 2025.
> arXiv:**2407.02694** (v1 2 July 2024; v2 17 April 2025). Reference implementation:
> `github.com/taekb/llm-select`.

**Publication status: published**, in a peer-reviewed venue (TMLR 2025), with named authors. Unlike
MALMAS, no correction is needed here — the project's record of this citation is accurate.

The paper's core claim is that an LLM can identify predictive features **from feature names and a
task description alone**, without access to the downstream training data, and that at sufficient
model scale this is often competitive with data-driven methods such as the LASSO. The authors also
report that the scores correlate increasingly well with conventional feature-importance measures,
such as Shapley values, as model size grows.

#### E.1.1 The three components, and which were used

| component | mechanism | used here |
|---|---|---|
| **LLM-Score** | one call per feature; returns `{reasoning, score}` with the score in [0, 1], **parsed from text rather than from logprobs**. Repetitions combined by `nanmean` | **yes, 5 repetitions** |
| **LLM-Rank** | one call per unit; returns a complete ordering of every candidate, instructed to exclude none. Repetitions combined by Borda count **within the method only** | **yes, 5 repetitions** |
| **LLM-Seq** | sequential selection in a dialogue, training a model at each step and feeding the performance back to the selector | **not run** |

**Why LLM-Seq was excluded.** It is a **wrapper**: it consumes downstream model performance, which
would make the selector data-dependent and *destroy the comparison this study is built on* — the
innovative selector is required to be data-free so that the difference from the statistical selector
is a difference in *kind*, not merely in information. The exclusion is methodological, and the record
is explicit that **cost was not the reason**: on the approved pools LLM-Seq would have run at full
depth in about 6.8 hours for roughly $0.81 with prompt caching. It was excluded on the methodological
ground alone, which is worth stating because an exclusion that happens to be cheap invites the
suspicion that it was made for economy.

**No cross-method aggregation, no stopping rule, no fixed k.** Score and Rank are reported side by
side and the selection threshold is decided after the results are reviewed — which is where the
original paper leaves it too.

### E.2 The candidate pool

**The pool is identical to the hybrid arm's**, by construction: Configuration B originals plus the
materialised MALMAS-generated features, read from the same `candidates.parquet` per unit. Section F.2
verifies this rather than asserting it.

| | 24 units (cA, cB, mv) | 8 units (dp) | **total** |
|---|---:|---:|---:|
| original (Configuration B) | 1,764 | 604 | **2,368** |
| MALMAS-generated | 1,126 | 289 | **1,489** |
| **candidates** | **2,890** | **967** | **3,857** |

(The generated column is after duplicate removal; see D.5.3, where the full 1,893 materialised
features and the 404 removals are accounted for.)

The raw `_s2`–`_s5` slot columns are **not** candidates, for the Configuration B reason given in
D.2.4: *the selection pool and the baseline every gain was measured against are the same object by
construction.*

Each unit's delivered data is four files: `candidates.parquet` (identity keys plus fully materialised
values), `targets.parquet` (**a separate file**, so a target cannot be reached from the candidate
matrix), `descriptions.csv` (the description given to the model, with its source) and
`duplicates_removed.csv` (every removal with its affine residual and its r).

**All 32 units verified**: row counts match the registry, identity columns align between candidates
and targets, no target column appears among the candidates, keys are unique, no feature is constant
or all-null, and descriptions cover every candidate with none null. Value fill rate is 97.5%–99.8%. A
smoke test trains a model on a classification unit and a regression unit, so the matrices are known
to be **trainable, not merely well-formed**. The original MALMAS artefacts are untouched: 26 of 26
completed run directories pass the SHA-256 digest recheck after all of this work.

### E.3 What the model was given, and what was withheld

#### E.3.1 The descriptions

The original passes **bare feature names**, which are self-describing in its benchmarks
(`age`, `sex`, `cholesterol`). This study's names are not: they are vendor labels such as
`PAdj Interceptions` and agent-generated identifiers such as `two_way_duel_ratio_s1`. **Features are
therefore described, not merely named** — adaptation A1.

Descriptions come from **authored sources, none invented for this run**:

| source | coverage |
|---|---|
| the metric dictionary built from `METRIC_UNIVERSE_INVENTORY.md` | 81 approved professional metrics |
| the shared raw input specification | 21 contextual columns |
| each generated feature's own `interpretation` and `formula` from its run provenance | the MALMAS features |

Alongside the descriptions each prompt carries the **task and population constants**: what is being
predicted, for which position, over which history setting.

#### E.3.2 What was withheld, and why

**Target statistics, MALMAS gains and downstream performance information were all withheld.** The
reason is the integrity of the comparison: the whole point of the innovative selector is that it
judges a feature from its *professional meaning*, not from its measured association. Supplying any of
the following would have collapsed the distinction between the two selectors:

| withheld | if supplied, the consequence |
|---|---|
| **target values and any statistic of them** | the selector becomes a filter method with an LLM front-end |
| **MALMAS `gain`** | the selector inherits the acceptance decision MALMAS already made, so the arm would measure MALMAS twice |
| **downstream model performance** | the selector becomes a wrapper — the reason LLM-Seq was excluded |
| **any correlation with the outcome** | same as the first row |

**Two independent guards, both of which must pass before a prompt can leave the process:**

1. **Structural.** A prompt is assembled only from the task/population constants plus `feature` and
   `description`. `assert_descriptions_data_free` refuses to proceed if the description table carries
   any column named for an evaluation quantity (`gain`, `auc`, `rmse`, `score`, a target name).
   `build_descriptions.py` **never reads `gain` at all.**
2. **Textual.** `assert_data_free` scans each assembled prompt for target-conditioned patterns —
   target column names, a gain value, a model metric, a correlation with the outcome.

The textual guard is **deliberately narrow, and the record explains why**: a first version matched the
bare word "accuracy" and rejected **22 of 124 legitimate descriptions**, because *passing accuracy is
what the feature measures*. A guard tuned to catch every occurrence of an evaluation word would have
made the professional vocabulary unusable. This is a good illustration of a general problem in
leakage guards for domain data: the leakage vocabulary and the domain vocabulary overlap.

**No observation, target value, gain or correlation reaches any prompt.**

### E.4 Execution

#### E.4.1 Configuration

| | |
|---|---|
| model | **Claude Haiku 5.5** (`claude-haiku-5-5`), no silent fallback |
| LLM-Score | **5 repetitions**, one call per feature per repetition |
| LLM-Rank | **5 repetitions**, one call per unit per repetition |
| LLM-Seq | not run |
| temperature | **not sent** |
| max output tokens | 8,000 for rankings |
| calls | **14,570** for the 24 units (2,890 x 5 + 24 x 5), plus the dp units |

**Adaptations, documented:**

| | adaptation | why |
|---|---|---|
| **A1** | features are **described**, not merely named | the original's names are self-describing; ours are vendor labels and agent identifiers |
| **A2** | the ranking is returned as **indices** into the numbered list, not names | exact lookup instead of fuzzy string matching, and roughly **half the output tokens**; the largest ordering is 167 items |
| **A3** | **no `temperature` is sent** | Claude Haiku 5.5 **rejects any temperature with a 400**, so *the paper's temperature-0 greedy decoding cannot be reproduced*. Whether the five repetitions then differ at all was **measured** rather than assumed |

A3 is a genuine fidelity gap rather than a design choice, and the study treated it as one: the
consequence was measured instead of being argued about.

#### E.4.2 Offline validation before any paid call

The whole pipeline was executed against a mock responder: **14,570 calls, 0 parse failures, every
ranking a complete permutation**, aggregation producing 2,890 rows over 24 units with the variance and
rank-correlation paths exercised, and the pilot gate and pilot-to-full transition both run end to
end.

**Three defects were found this way, none of which would have been visible otherwise:** the
over-broad data-free guard; offline results occupying the filenames a real run writes, which would
have made the full run **skip every unit as already done**; and a mock seeded so that every
repetition returned an identical score, **hiding the aggregation's variance path entirely.**

#### E.4.3 The live pilot: a failure, and the repair procedure it produced

**51 calls, $0.010124, 42 seconds.** LLM-Score passed every check on both units. **LLM-Rank failed on
the largest unit**: `market_value/MID/multi` returned **165 of 167** candidates, omitting
`Third assists per 90_s1` (index 67) and `chance_entry_accuracy_observed_mean` (index 107).

**Diagnosis — not truncation.** The response ended with plausible least-useful features, used about
1,400 of 8,000 permitted output tokens, and the omitted features' neighbours in the input list landed
at ranks 21, 28, 49 and 107 — no positional pattern. **The model simply dropped two indices while
enumerating 167 of them.**

**The retry was the real defect.** It re-sent a byte-identical prompt, so the second attempt was the
same coin tossed again, and it also came back short. *A retry that carries no information about the
failure cannot be expected to correct it.*

**The correction — three stages, and never an append:**

| stage | what it does |
|---|---|
| 1. ranking | the ordering prompt as before |
| 2. **informed retry** | the same task, but stating that the previous attempt was rejected, **naming the omitted indices**, and requiring they be placed "where they genuinely belong on merit, not grouped together and not pushed to the end" |
| 3. **constrained repair** | the model is shown the ranking it produced and asked, for each omitted feature with its description, **which position it should occupy**; the feature is inserted there |

The repair asks for a judgement of the same kind the model made for every other feature. **Nothing is
appended to the bottom and nothing is treated as less important by default.** A feature the model
declines to place is **reported as unplaced, never inserted silently.**

**Acceptance is a permutation test**: `sorted(order) == [1..n]`. A ranking that fails it is recorded
as incomplete and the gate fails on it. The aggregator independently **refuses to award Borda points
from an incomplete ranking**, since the omitted features would otherwise be penalised for an
enumeration slip rather than on merit. The parser now also reports duplicate and out-of-range indices
instead of silently absorbing them.

This was validated offline with a mock that **reproduces the live failure deliberately** — dropping
two indices at stage 1 and one at stage 2 — so a single offline run exercises all three stages and
the permutation test.

#### E.4.4 Why five repetitions are justified

Adaptation A3 removes the original's deterministic decoding, so the first question is whether
repetition does anything at all. Measured on the live pilot: mean within-feature standard deviation
across repetitions **0.0229** and **0.0192** on the two units, with 6 of 12 and 5 of 12 features
returning an *identical* score both times.

**So decoding is not deterministic, but the variation is modest.** Averaging five samples is worth
doing, is what the original prescribes, and is *neither merely averaging noise nor a no-op* — a
conclusion reached by measurement rather than by assumption.

Across the full production run, over all 32 units:

| | mean | min | max |
|---|---:|---:|---:|
| within-feature SD across the 5 Score repetitions | **0.0349** | 0.0304 | 0.0512 |
| Spearman(mean Score, aggregated Rank) | **0.6829** | 0.3871 | 0.8665 |

by objective:

| objective | units | mean SD | mean Spearman(Score, Rank) |
|---|---:|---:|---:|
| classification_A | 8 | 0.0331 | **0.6243** |
| classification_B | 8 | 0.0339 | 0.6848 |
| destination_performance | 8 | 0.0387 | 0.7041 |
| market_value | 8 | 0.0337 | **0.7185** |

Observed score range across the pool: **0.020 to 0.924.**

**Score is far more self-consistent than Rank.** Score agrees with itself across repetitions at
**0.946**; Rank agrees with itself at only **0.637** — barely higher than its agreement with Score
(0.676) — and its reliability *degrades with candidate count* (correlation −0.608 between unit size
and repetition agreement). This asymmetry determines how the two are combined.

#### E.4.5 How a shared vector is obtained for each multi-target objective

This is a structural difference from the statistical selectors worth stating plainly. **LLM SELECT
scores a feature once per *unit*, not once per target.** The prompt carries the unit's task
description — which for market value names the one-, two- and three-year horizons as one prediction
task, and for destination performance names the destination-season outcomes as one task — so the model
is asked about the feature's usefulness *for that task as a whole*.

**The shared vector is therefore intrinsic to the method rather than produced by an aggregation
rule.** The statistical selectors measure each target separately and then aggregate (`any` over the
target vector); the LLM selector never produces per-target quantities to aggregate. The two arms
arrive at one vector per unit by genuinely different routes, and no aggregation rule had to be chosen
for the innovative arm.

### E.5 The selection rule and the sensitivity analysis behind it

#### E.5.1 The rule

> **A candidate is retained in its unit if it satisfies either criterion:**
> **mean LLM-Score ≥ 0.35**, **or** it appears in the **top 15** of at least **4 of the 5** LLM-Rank
> repetitions.

Applied to the 24 classification and market-value units this retains **1,619 of 2,890 features
(56.0%)** — 914 original and 705 generated, with **7 admitted by Rank promotion alone.**

#### E.5.2 The sensitivity grid

Twenty configurations were evaluated — five Score thresholds crossed with four rank clauses — plus the
five Score-only baselines. **The rank clause can only add features; it never removes one.** That
asymmetry was established before the grid was run: used as a veto, Rank reproducibly rejects only
**9 of 765** features, because its own repetition-to-repetition agreement (0.637) is barely higher
than its agreement with Score (0.676), whereas Score agrees with itself at 0.946. *A criterion that
cannot reproduce its own verdicts must not be allowed to remove anything.*

| T | promotion | retained | % | orig | gen | +rank | min obs per feature |
|---:|---|---:|---:|---:|---:|---:|---:|
| 0.30 | score only | 1,937 | 67.0% | 1,087 | 850 | – | 3.5 |
| 0.30 | top-15 ≥4/5 | 1,942 | 67.2% | 1,087 | 855 | 5 | 3.5 |
| **0.35** | score only | 1,612 | 55.8% | 912 | 700 | – | 4.1 |
| **0.35** | **top-15 ≥4/5 — APPROVED** | **1,619** | **56.0%** | **914** | **705** | **7** | **3.9** |
| 0.40 | score only | 1,277 | 44.2% | 712 | 565 | – | 5.2 |
| 0.40 | **top-15 ≥4/5 — RECOMMENDED** | **1,292** | **44.7%** | 720 | 572 | 15 | 4.8 |
| 0.45 | top-15 ≥4/5 | 985 | 34.1% | 538 | 447 | 22 | 6.1 |
| 0.50 | top-15 ≥4/5 | 805 | 27.9% | 427 | 378 | 40 | 6.9 |

**The Score threshold does essentially all of the work.** Across the whole grid the rank clause moves
the total by between 2 and 56 features — at most 1.9% of the selection — while moving T by one step
moves it by 300 to 400. **The rank clause is also only active at the strict end**: it adds 2–11
features at T = 0.30 and 19–56 at T = 0.50, because at a permissive threshold almost everything Rank
likes is already above the line.

#### E.5.3 The recommendation, the approval, and the gap between them

**This is a case where the analysis and the decision differ, and both are preserved in the record.**

The analysis **recommended T = 0.40**, on five arguments:

1. **It is anchored in the data, not chosen for a target count.** The pool mean score is **0.389** and
   the median **0.374**, so T = 0.40 is "at or above the average usefulness the model assigned to this
   pool". The score distribution is unimodal and smooth with **no gap or elbow** (308 distinct values
   over 2,890 candidates), so *no threshold is suggested by its shape* and the pool mean is the most
   defensible available anchor.
2. **It is the last setting before the professional-content cliff**: on the step to 0.45, defender
   aerial play falls 42% → 8%, defender duels and defensive actions 53% → 33%, midfield passing
   50% → 35%, goalkeeping 48% → 35%.
3. **It keeps the market-value vectors recognisably about football** — 43% professional content
   against 33% at 0.45.
4. **It is still a real selection**, removing 55% of the pool, where 0.35 and 0.30 retain 56% and 67%
   — "closer to passing the pool through than selecting from it".
5. **It respects the sample-size floor** at 4.8 observations per feature in the tightest unit.

**T = 0.35 was approved** — one step more permissive. The approving judgement was that 0.40 still
sacrificed too much feature diversity, and the grid supports that reading: **0.35 raises passing
retention from 34% to 50%, progression from 61% to 87% and defensive actions from 31% to 46%, and
keeps the market-value vectors at 55% professional content rather than 43%.** The cost is the
sample-size floor — **a minimum of 3.9 observations per feature rather than 4.8, and 8 units rather
than 6 below 10 observations per feature** — which transfers downstream as a regularisation
requirement.

The record's own formulation is the right one for the paper: *"The analysis recommended 0.40; 0.35 was
approved; both are recorded."* Everything in the sensitivity analysis stands as the evidence base and
is unmodified.

#### E.5.4 Why top-15 and at least 4 of 5

- **`m ≥ 4` is a reproducibility gate, not a preference.** It is **the smallest majority a 3-2 bimodal
  split cannot pass**, and it is exactly what keeps eight attacking metrics out of
  `classification_A/DEF/single`. *Admitting attacking output for defenders at scores of 0.19 to 0.26
  would be visible in the write-up and indefensible.*
- **`K = 15` over `K = 10`** doubles the yield (15 against 7) while adding only coherent features:
  `age` for two development units, goalkeeper `height` and `Shots against per 90`, and two generated
  goalkeeper shot-quality features. Both settings exclude the bimodal artefact; 15 simply recovers
  more of the genuine Score blind spot.
- **The clause is cheap and bounded** — 15 features at the recommended setting, 1.2% of the selection.
  *It is worth including because of which features they are, not how many.*

#### E.5.5 What the rank clause is for

LLM-Score reads each feature **in isolation**, and under-rates two things:

1. **metrics whose value depends on the unit's target** — age matters enormously for a development
   classification and little for a one-season valuation change; and
2. **metrics that read as team outcomes but are position attributes** — goals conceded, for a
   goalkeeper.

LLM-Rank sees all candidates at once and corrects both, **which is the mechanism LLM-Select's authors
claim for it.** It is unreliable *as a ranking*, so it is used only where it is reliable: as a
near-unanimous **promotion** signal, never as a veto. This is a study-specific adaptation of how the
two components relate — the original reports them side by side without combining them.

### E.6 Cost and runtime

| component | calls | input tokens | output tokens | cost |
|---|---:|---:|---:|---:|
| LLM-Score x5 | 14,450 | 5,658,090 | 1,589,500 | **$1.36** |
| LLM-Rank x5 | 120 | 1,011,378 | 46,240 | **$0.12** |
| **total (24 units)** | **14,570** | **6,669,468** | **1,635,740** | **$1.48** |

Rates: Haiku 5.5 at $0.10 / $0.50 per MTok — the rates that reproduce the measured MALMAS spend to the
cent. The largest ranking prompt was `market_value/MID/multi` at 167 candidates, about 13,111 input
tokens, with expected output of about 534 tokens against a `max_tokens` of 8,000.

**Runtime** was projected rather than measured at the time of the record: roughly **1.5 hours
expected** (14,450 score calls at about 2.2 s at 8 concurrent workers, plus about 0.4 h for the 120
rankings with retries and repair), with a conservative bound of about 3.5 h. The pilot's headline
0.86 s/call is throughput over a deliberately rank-heavy mix and is not the right figure to
extrapolate; the re-run records per-method latency so the figure is reported rather than inferred.

Budget ceilings are hard and terminate the run: pilot $0.50 / 400 calls, full $6.00 / 20,000 calls.
Every result file is written per unit per repetition and the runner skips what already exists, so an
interrupted run resumes **without re-billing completed work**.

### E.7 Results

| objective | pool | selected | retention |
|---|---:|---:|---:|
| classification_A | 948 | **540** | 57.0% |
| classification_B | 933 | **588** | 63.0% |
| market_value | 1,009 | **491** | 48.7% |
| destination_performance | 967 | **627** | 64.8% |
| **total** | **3,857** | **2,246** | **58.2%** |

Per-unit results are in [`tables/T04_three_approaches.csv`](tables/T04_three_approaches.csv) and the
complete selected inventory in [`appendices/`](appendices/).

**A delivery difference that matters for the comparison** (and is easy to miss): LLM SELECT's
delivered matrices carry **2,246 feature columns for 2,246 selected variables**, with **24 categorical
variables left in their original unencoded form**. The arm was run as a *selection* exercise, not as
dataset preparation. The classical and hybrid arms one-hot encode after selection, so their column
counts exceed their variable counts. **Selected variables is the only counting unit comparable across
all three arms**, and section G uses it throughout.

### E.8 Limitations

1. **Temperature-0 decoding could not be reproduced** (A3). The consequence was measured — modest but
   non-zero repetition variance — rather than assumed away.
2. **LLM-Rank is unreliable as a ranking.** Repetition agreement 0.637, degrading with candidate
   count. It is used only as a bounded promotion signal, and the study says so.
3. **Rankings can be structurally incomplete.** The model dropped indices while enumerating 167 of
   them. A three-stage repair exists and is validated, but *the underlying behaviour is a property of
   the method at this scale*, not a one-off.
4. **The threshold is a judgement, anchored but not determined by the data.** The score distribution
   has no elbow; 0.40 was anchored on the pool mean and 0.35 was approved above it. Neither is
   optimal in any established sense.
5. **The sample-size floor is tight in small units** — a minimum of 3.9 observations per selected
   feature, with 8 units below 10 — which is a regularisation requirement downstream, not a resolved
   problem.
6. **The selector judges descriptions, not data.** A feature with a poor or misleading description is
   penalised for its description. This is inherent to a data-free selector and is the price of the
   comparison being clean; it also means the **quality of the description layer is part of the
   method**, which the original does not have to contend with because its names are self-describing.
7. **No predictive claim.** A high LLM score is the model's assessment of professional usefulness. It
   is not evidence of predictive contribution, and none has been measured.
