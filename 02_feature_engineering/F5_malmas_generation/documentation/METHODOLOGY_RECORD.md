# MALMAS: configuration selection and pilot record

**A research-ready methodology record.** Written 2026-12-22, while the final
seven production cells were still running. Its purpose is to let the
methodology section of the paper be *justified*, not merely *stated*: every
adopted parameter below is accompanied by the experiment that chose it, the
alternatives that were measured and rejected, and the evidence for each.

## 0. Three distinctions this record maintains throughout

These are kept separate because conflating them would misrepresent the work.

**Technical correction vs. methodological decision.** A technical correction
repairs a defect so the mechanism does what it was already specified to do; it
does not change what the method *is*, and it needed no approval. A
methodological decision changes which features the method accepts, and every
one of them was put to the supervisor for approval before use. Parallelising
independent model fits is a technical correction (bit-identical results).
Reducing the tree count is a methodological decision (it changes which
candidates are accepted). §6 is the technical register; §4 is the
methodological record. **No technical correction in §6 is offered as evidence
for any methodological choice in §4.**

**Measured vs. estimated.** Every table below is marked MEASURED or
PROJECTED. Projections are recorded with the model that produced them so they
can be checked against the production actuals in §5 — including the two that
were wrong (§7).

**Pilot vs. production.** The pilots (§3) were single cells run to settle
specific questions. They are not the study. The production grid (§5) is 32
cells under one frozen configuration (§8).

## 1. What was being configured

MALMAS is a multi-agent LLM feature-engineering mechanism. Six specialised
agents each propose candidate features as executable code; each candidate is
compiled in a sandbox, materialised on a development population, and scored by
the **incremental gain** it adds to an XGBoost baseline under player-grouped
cross-validation. Candidates with `gain > 0` are accepted; a bounded number
per agent-round is persisted into the shared baseline, so later rounds build
on earlier ones.

The configuration space that had to be settled empirically:

| parameter | candidates considered |
|---|---|
| cross-validation folds | 3, 5 |
| XGBoost trees | 100, 200, 500 |
| MALMAS rounds | 2, 3, 4 |
| candidates per agent-round | uncapped, 10 |
| evaluation sampling | none, 22,180, 10,000, 5,000 rows |
| LLM effort | low, medium |
| agents | 6 (fixed by design) |

`gain` is the **mean across targets** for multi-target cells. Acceptance is
`gain > 0` with no noise-based rejection — a deliberate standing constraint,
revisited and upheld (§4.9).

## 2. Cost structure — why the levers are where they are

MEASURED on pilot P1. Output tokens are **81% of spend**; of those, thinking
(the gap between billed output tokens and returned text) is **a third to
three-fifths**, depending on the characters-per-token assumption:

| chars/token | text tokens | thinking tokens | thinking share |
|---|---|---|---|
| 2.5 | 104,280 | 63,464 | 38% |
| **3.0** | **86,977** | **80,767** | **48%** |
| 3.5 | 74,551 | 93,193 | 56% |
| 4.0 | 65,232 | 102,512 | 61% |

Two consequences shaped every later decision. First, **generation cost is
driven by output, so effort is the LLM-side lever** (§4.6). Second, and less
obvious: **evaluation cost is substantially row-independent.** Fitting
`s = a + b·rows + c·targets` across five measured sample sizes gave

    s/candidate = 6.894 + 0.00085·rows + 2.231·targets     (residuals ±3.6 s)

At market_value/DEF/multi's scale the row-independent part is **42% of
per-candidate cost** — five folds times the targets of model construction,
encoding, baseline preparation and scoring, none of which shrinks when the
sample does. **This is why the candidate cap returns far more than sampling**
(§4.4 vs §4.5), and it was the single most useful measurement in the whole
configuration exercise.

## 3. The pilot programme — MEASURED

Three paid pilots, each chosen to answer a question the others could not. All
used `claude-haiku-5-5`, `effort=low`, no temperature sent, 5 player-grouped
folds.

| pilot | cell | rows | targets | rounds | calls | input tok | output tok | spend | wall |
|---|---|---|---|---|---|---|---|---|---|
| **P1** | classification_A/MID/single | 553 | 1 | 4 | 78 | 892,226 | 229,648 | $0.2040 | 0.81 h |
| **P2** | destination_performance/GK/multi | 3,461 | 6 | 3 | 51 | 374,732 | 166,721 | $0.1208 | 0.71 h |
| **P3** | market_value/DEF/multi | 61,241→9,992 | 3 | 3 | 80 | 1,181,147 | 280,772 | $0.2585 | 0.89 h |

The three were deliberately spread across the cost drivers: P1 the smallest
population with one target and the most rounds; P2 a mid-sized population with
six targets; P3 the largest population, sampled, with three targets. P1
generated 373 candidates, P2 135, P3 150.

**P1 required four attempts** (p1, p1b, p1c, p1d) before producing a complete
round ledger. The earlier three are retained unmodified. Their failures were
all technical (§6), and the paid work was recovered rather than repurchased:
P1's fourth attempt completed four rounds and then failed at parquet export on
cross-agent duplicate feature names, after which **81 of 81 persisted features
were recovered offline** from the run's own logs and definitions — no API call
was paid for twice.

## 4. The methodological decisions, with their evidence

### 4.1 Cross-validation folds — ADOPTED 5, REJECTED 3

The decisive experiment replayed P1's 18 real feature definitions, scored 30
candidate columns, and compared the **sign of `gain`**, because `gain > 0` is
the acceptance rule and the sign is the only thing acceptance depends on.

MEASURED, reference 500 trees / 5 folds (17 of 30 accepted):

| configuration | time | speed-up | decisions preserved | sign flips | gain correlation |
|---|---|---|---|---|---|
| 500 trees / 5 folds (then-configured) | 1,262 s | — | — | — | — |
| 200 trees / 5 folds | 380 s | 3.32× | 25/30 (83%) | 5 | +0.776 |
| 100 trees / 5 folds | 224 s | 5.62× | 20/30 (67%) | 10 | +0.324 |
| **500 trees / 3 folds** | 455 s | 2.77× | 16/30 (53%) | 14 | **−0.744** |

**Three folds was rejected emphatically.** The gain correlation is *negative*:
with 553 development rows, dropping to three folds removes enough training data
per fold that the gain signal does not merely get noisier, it **inverts**
relative to the five-fold reference. Preserving only 53% of acceptance
decisions while anti-correlating with the reference makes it the worst
available trade in the entire configuration space. It was not reconsidered.

### 4.2 XGBoost trees — ADOPTED 200, REJECTED 500 and 100

From the same experiment. 200 trees preserves 83% of acceptance decisions at
+0.776 gain correlation for a 3.32× speed-up; 100 trees preserves only 67% at
+0.324 and was rejected.

**This is recorded as a methodological decision, not an optimisation**, and the
distinction is load-bearing: at 200 trees, five of thirty candidates change
acceptance status. The flips are not rounding — features move from `+0.00450`
to `−0.00015`, `+0.00241` to `−0.00144`, `+0.00057` to `−0.00243`. The paper
should state that the tree count was reduced for tractability and that this
changes which features are accepted, rather than presenting 200 as neutral.

A related observation, recorded as a property of the acceptance rule and *not*
as an argument for changing it: two flipped candidates were accepted at 500
trees on a gain of `+0.00027`. **Some acceptances rest on very thin margins.**
Noise-based rejection was considered and ruled out (§4.9), so this is
documented as a known characteristic of the pool, not a defect.

### 4.3 MALMAS rounds — ADOPTED 3, REJECTED 4 and 2

**This decision began with a correction of my own reporting, which the record
should preserve.** Mid-run I reported that rounds 1–2 were persisting features
~0.95-correlated with the baseline and argued against four rounds. That was
wrong. The round ledger's `max_abs_corr_with_prior_baseline` compares each new
feature against *all* baseline columns **including the 84 raw inputs**, so a
simple transform scores ~0.95 against its own input by construction. It
measures derivation, not redundancy. The correct comparison is against
previously persisted **generated** features.

MEASURED on P1's recovered frame:

| round | persisted | median max abs corr vs earlier generated | >0.95 | >0.99 |
|---|---|---|---|---|
| r0 | 22 | — | — | — |
| r1 | 19 | 0.528 | 1/19 | 0/19 |
| r2 | 21 | 0.677 | 2/21 | 0/21 |
| r3 | 19 | 0.695 | 1/19 | 0/19 |

Cumulative features with no near-twin (abs corr ≤ 0.95):

| through | persisted | distinct | added |
|---|---|---|---|
| r0 | 22 | 18 | +18 |
| r1 | 41 | 35 | +17 |
| r2 | 62 | 49 | +14 |
| r3 | 81 | **60** | **+11** |

**Two rounds was rejected**: 35 of 60 distinct features, 58% of the pool.
**Three rounds yields 49 of 60, 82%.** Round 4 contributes a further 11
distinct features — diminishing but real, and demonstrably not duplicates.

So why was four rejected? Cost against yield, MEASURED on P1:

| round | wall | evaluation | cost | persisted | distinct added |
|---|---|---|---|---|---|
| r0 | 854 s¹ | ~530 s¹ | $0.0533 | 22 | +18 |
| r1 | 384 s | 226 s | $0.0381 | 19 | +17 |
| r2 | 768 s | 519 s | $0.0543 | 21 | +14 |
| r3 | 921 s | 694 s | $0.0555 | 19 | +11 |

¹ reconstructed from call timestamps. The ledger recorded
`round_wall_seconds=0.06` for round 0 because `_round_wall_t0` was never
initialised and the fallback `or time.time()` made the difference zero by
construction. Rounds 1–3 are correct. **The defect was in the evidence, not in
the run**, and is listed in §6.

On P1 alone, round 4's 24% share of evaluation cost against its 18% share of
yield makes **four rounds defensible**. The decision turned on a finding P1
could not have produced by itself: **the economics invert with cell size.** The
number of candidates a round produces does not grow with the population — P1
generated 82 candidates in round 4 whether the cell had 553 rows or 22,000 —
while the cost of evaluating them grows steeply. Round 4 therefore buys roughly
the same ~11 distinct features everywhere, at **3.1× the price on P2 and 6.0×
on P3**.

Honest limitation, recorded as such: the better configuration is almost
certainly **not a single global number** — four rounds on small cells, three on
the large ones, dominates either uniform choice. A uniform three was adopted
for the grid because it is simpler to describe, uniform across cells, and
defensible everywhere; the non-uniform alternative was not pursued. The paper
should say this, because it is a known concession and not an oversight.

### 4.4 Candidates per agent-round — ADOPTED "at most 10, no minimum", REJECTED uncapped and REJECTED cap-by-truncation

The cap is the **largest cost lever in the configuration space** (−56% of grid
evaluation cost, against −10% for sampling), for the reason established in §2:
per-candidate cost is substantially row-independent, so removing candidates
removes whole units of cost everywhere.

**But the evidence against a naive cap was strong, and the record should keep
it.** Reconstructing the order in which each agent *wrote* its features, from
the assignment sequence in its own saved code, of P1's 81 persisted features:

- 31 were within the agent's first 10
- **14 came after position 10** — a truncating cap would have discarded them
- 36 could not be located by name in the source (the extraction covers 191 of
  373 assignments, so this is a **56% sample, not the whole run**)

And the 14 were not stragglers: **their median gain is +0.01015 against
+0.00606 for all 81 persisted.** `temporalfeature` wrote its three best at
positions 13, 15 and 17 of 17. **Agents do not write their strongest ideas
first.**

The resolution was to change the ordering problem rather than accept it:

| | |
|---|---|
| **In the prompt** | "Produce **at most 10** features. There is no minimum. Choose the strongest ideas in your specialisation — do not add transformations to fill the allowance. If you have three good ideas, return three." |
| **Enforcement** | If an agent returns more than 10, keep **its own first 10 in its own declared order** and record the overflow in the round ledger. Never reorder by gain: gain is unknown before evaluation, and reordering would require paying for the evaluation the cap exists to avoid. |

The agent is *asked to select*, which is a different task from the one the
measurement above describes — those agents were never told to prioritise.
Truncation is the backstop, not the mechanism. **"No minimum" is part of the
decision**, to avoid agents padding with weak transformations to fill an
allowance.

Two things the pilots could not settle, recorded as residual risk: whether
agents self-prioritise well when asked (P2 was instrumented to record, per
agent-round, how many were produced, whether the limit was respected, and each
candidate's gain rank within its agent-round), and whether scarce professional
families survive. Simulating a 10-cap on P1 by measured gain — an upper bound,
not an expectation — retained **all nine families**, but the scarce ones
remained thin (temporal 4, efficiency 2, economic 1), so the prompt names
under-represented families rather than relying on the cap to protect them.

### 4.5 Evaluation sampling — ADOPTED 10,000 rows scoped to `market_value/*/multi`, REJECTED 5,000 and REJECTED a global cap

MEASURED on market_value/DEF/multi by setting the sampler's target and
rebuilding the run, so the **real player-grouped stratified sampler** produced
each population rather than a hand-rolled subset:

| sampler target | realised rows | players (of 18,390) | s/candidate | saving |
|---|---|---|---|---|
| 22,180 (then-approved) | 22,116 | 6,661 | 30.90 | — |
| **10,000** | **9,992** | **3,004** | **24.59** | **−20%** |
| 5,000 | 5,024 | 1,501 | 21.50 | −30% |

**Halving the sample does not halve the cost** — the row-independent 42% of §2
is why. 5,000 rows was rejected: it buys only ten percentage points more while
halving the players represented. Reliability supports 10,000: median
`abs(gain)/SE` projects to 3.28 at 10,000 against 4.89 at 22,116.

**The scope restriction is the part most likely to be misread, so it is stated
explicitly: sampling applies only to `market_value/*/multi`.** In production
only **4 of 25 completed cells were sampled**. The most expensive cells in the
study — `destination_performance/*/multi`, at 21,763 rows × **ten** targets —
are **not** sampled and were evaluated on their complete development
populations. Any grid projection that assumed a global cap therefore
*understates* runtime, which is exactly what happened in §7.

Five constraints hold unchanged under sampling: whole players are drawn within
strata; the population is built **once per run** and used unchanged for every
candidate in that cell; population-dependent statistics remain on the complete
permitted fold-training reference population; **test rows are never touched**;
and nothing here reaches feature materialisation — the exported matrices carry
every row of the complete development population, not the sample.

Sampling is a **methodological decision** because it changes the population on
which gains are measured and hence which features are accepted. It was approved
on the stated basis that these models serve internal candidate evaluation, not
final prediction, so a representative evaluation sample is acceptable where the
signal remains reliable.

### 4.6 LLM effort — ADOPTED low, REJECTED medium

`effort=low` is supported as a **cost lever** on the §2 evidence: output is 81%
of spend and thinking is 38–61% of output. Measured override cost at
`effort=medium` on a comparable cell was **$0.1619**.

**One claim was explicitly withheld**, and the record should preserve the
distinction: `effort=low` must **not** be credited with fixing response
truncation. The root-cause fix for truncation was removing the per-field
mandate from the agent prompts — a separate change, verified separately. Had
the two been conflated, a later truncation regression would have been
misattributed to effort.

### 4.7 Agents and payload — six agents, all with distribution statistics

Six specialised agents (`unaryfeature`, `crosscompositional`,
`aggregationconstruct`, `temporalfeature`, `localtransform`, `localpattern`)
were fixed by design, not tuned.

The payload was compressed. MEASURED on the richest payload (85 entries with
distribution statistics), nothing dropped:

| step | chars | tokens | saving |
|---|---|---|---|
| as sent (indented) | 49,760 | 21,265 | — |
| compact separators | 36,183 | 15,463 | −27% |
| **+ drop the `columns` field that merely repeats the key** | **31,077** | **13,281** | **−37%** |
| + abbreviated key names (`meaning`→`m`) | 27,143 | 11,600 | −45% |

**Compression stops at −37%, rejecting the further −8%.** Every meaning,
category, denominator, availability flag and distribution statistic survives;
only whitespace and a field repeating its own key are removed. The remaining
1,681 tokens would come from renaming keys the model must read, and nothing in
the evidence establishes that as safe — it trades comprehension for 4% of a
cost category that is only 19% of the bill.

A consequence worth recording: giving **every** agent the full distribution
block costs **14,282 tokens against 16,497** for the five distribution-less
agents previously — **13% fewer input tokens for richer input.**

### 4.8 Parallel fitting — a TECHNICAL correction, recorded here only to keep it out of §4

Independent per-fold model fits were parallelised (`fit_workers=5`,
`fit_n_jobs=2`, 10 threads on 12 logical cores), measured at **2.5×** and
**bit-identical**. It is listed here so the reader does not mistake it for a
methodological change: it alters no result. It is the only runtime lever in the
study that is free in this sense.

### 4.9 Standing constraints upheld, not re-decided

Recorded because a reader may wonder whether they were considered:

- **No noise-based candidate rejection.** Considered when §4.2 revealed thin
  acceptance margins; upheld unchanged.
- **No generated-feature dependencies** — candidates read raw permitted inputs,
  never other generated features.
- **Club Tier remains a documented retrospective limitation**; no independent
  club-ranking methodology was introduced.
- **Shared raw datasets were never modified.**

## 5. Production actuals — MEASURED

25 of 32 cells at the time of writing, under the frozen configuration of §8.
These are the numbers the paper should report; §4's pilot figures are the
evidence for the configuration, not results of the study.

| | |
|---|---|
| candidates generated | 3,516 |
| accepted (`gain > 0`) | 1,557 (**44.3%**) |
| materialised features | 1,508 |
| API calls | 1,518 |
| input / output tokens | 18,908,377 / 3,869,112 (**83% input**) |
| spend | **$3.8254** |
| wall clock | 17.9 h |
| mean per cell | $0.1530, 0.72 h |
| max per cell | $0.2556 (cap $0.40), 7.00 h |
| mean cost per call | $0.0025 |

By objective:

| objective | cells | generated | accepted | acceptance | features | spend | wall |
|---|---|---|---|---|---|---|---|
| classification_A | 8 | 1,128 | 442 | 39.2% | 427 | $1.1903 | 2.92 h |
| classification_B | 8 | 1,073 | 445 | 41.5% | 432 | $1.2277 | 2.25 h |
| market_value | 8 | 1,156 | 548 | 47.4% | 530 | $1.2189 | 5.77 h |
| destination_performance | 1 of 8 | 159 | 122 | **76.7%** | 119 | $0.1885 | 7.00 h |

**Two findings here deserve to reach the paper.**

First, **acceptance rate rises sharply with target count** — 39.2% at one
target, 47.4% at three, 76.7% at ten. Because `gain` is the **mean across
targets**, a candidate helping any subset of ten targets can clear `gain > 0`
while a single-target candidate must help that one target. This is a property
of the acceptance rule, and it means feature counts are **not comparable across
objectives** without noting it. `destination_performance/DEF/multi` produced 119
features, the richest cell in the study, against 9 for
`classification_A/GK/single`.

Second, **runtime is dominated by the unsampled ten-target cells**: one
`destination_performance` cell consumed 7.00 h against 0.72 h for the mean. This
is the direct, predictable consequence of the §4.5 scope restriction.

### Cost-quality trade-off, as finally measured

The configuration cost **$0.0025 per call and about $0.15 per cell** to produce
roughly 60 features per cell. Against the then-configured starting point (500
trees, 4 rounds, uncapped candidates, no sampling), the adopted configuration
is roughly **4× cheaper in evaluation runtime**. The components were measured
separately as 2.18× from the tree reduction (methodological, 83% of acceptance
decisions preserved) and 2.49× from parallelism (technical, bit-identical).
**Their product, 5.43×, was the originally projected combined figure and it did
not hold**: re-measurement gave ~4.2×, because the two levers overlap — fewer
trees shortens exactly the fits that parallelism was already overlapping. The
candidate cap contributes the largest share of the remaining saving. This is
recorded rather than smoothed over, because multiplying independently measured
speed-ups is a mistake the paper should not repeat. **The quality price paid is explicit and
quantified: 17% of acceptance decisions change at 200 trees, and 18% of the
distinct-feature pool is forgone by stopping at three rounds.**

## 6. Technical corrections register — NOT methodology

Defects repaired so the mechanism did what it was already specified to do.
**None changes the method; none is evidence for any §4 decision.** Listed
because reproducibility requires knowing what was broken when.

| # | defect | consequence had it stood |
|---|---|---|
| 1 | Parquet export failed on cross-agent duplicate feature names | P1 lost its export after four paid rounds; 81/81 recovered offline |
| 2 | `round_wall_seconds=0.06` for round 0 (`_round_wall_t0` never initialised; `or time.time()` zeroed the difference) | Round-0 timing absent from the evidence — reconstructed from call timestamps |
| 3 | Population-dependent operations were not fold-masked (46 columns leaking) | Leakage into gain estimates; corrected, then **proven not to change pilot conclusions** three ways: 19/74 modules use a newly-covered op, all 88 persisted features rebuild bit-identical, and under a real fold mask 0 refused / 0 leaked |
| 4 | `top_k=5` was dead code; the real persistence limit is `long_memory_feature_num=4` | Documentation would have misstated the persistence rule |
| 5 | Four sandbox escapes | Candidate code could reach outside its boundary |
| 6 | Rejections were raised, printed upstream and never logged | A grep of all production runs for `input_boundary_violation` returned 0 files while rejections were in fact occurring; now recorded as `candidate_rejected` events |
| 7 | Join key resolved from a frame that never contained `obs_id`, plus an unconditional "pid always travels" line that turned *no key found* into *the key is pid* | `cA/DEF_m` was refused its completion marker (pid repeated across 1,296 of 1,981 rows); fixed, all 32 cells swept, cell repaired offline |
| 8 | Completion marker digested a stale manifest | `is_complete` could never pass; manifest now finalised before the marker is digested |
| 9 | Agents were given sanitised rather than literal column names | Features built on non-existent columns return NaN for every row and are rejected ("Proposal A": per-concept `exact_columns`) |
| 10 | Provenance covered only features that logged a `persisted` event — **1,005 of 1,389** | 384 materialised features would have shipped with no meaning, formula or gain. Provenance is now derived from each matrix's own columns |
| 11 | MAX_PATH (260) breached by the export layout at 263 characters | Export failed halfway; short codes adopted and the limit now asserted before copying |

Verification: **20 offline test scripts, 536 assertions, 0 failed** (791 s), the
final clean run before production. Checkpoint integrity was additionally tested
against seven deliberate corruption scenarios on copies of a real completed
cell, including a same-size rewrite (caught by digest) and a torn spend line.

## 7. Estimates that proved wrong — recorded deliberately

A methodology section that reports only the estimates that held would
misrepresent how the configuration was chosen.

**Grid runtime was revised three times: 8.8 h → 30.6 h → 68.5 h.** The early
figures assumed a global evaluation sample cap. As §4.5 records, sampling is
scoped to `market_value/*/multi`, so the ten-target `destination_performance`
cells — the most expensive in the study — are unsampled. The projection was not
merely imprecise; **its premise was wrong**, and the error was discovered only
when the cells were actually run.

**A cost-model refit on 24 completed cells was discarded as unusable.** It
produced a *negative* coefficient on `rows × targets` and predicted 0.0 h for a
cell already 90 minutes into execution. It was replaced with measurement-based
scaling from the nearest completed cell.

**A within-cell extrapolation was wrong by ~4×.** From the first 8 candidates of
round 2 of `destination_performance/DEF/multi` I projected 1,161 s/candidate and
15+ further hours. The round completed at ~310 s/candidate and the cell closed
in 7.00 h against a 6.7 h estimate. **Early-round-fragment extrapolation is
unreliable** and should not appear in the paper as a method.

**One substantive claim of mine was wrong and was corrected.** I reported that
zero candidates were affected by the population-leakage fix, from the coarse
`cross_row_primitives` column — which cannot see the `pct` flag or a callable.
Source scanning showed **19 of 74 modules** use a newly-covered operation. The
gap was real; the conclusion (no change to pilot findings) survived, but only
after being re-established on sound evidence.

## 8. The final production configuration

Frozen before production and unchanged throughout.

| parameter | value | status |
|---|---|---|
| rounds | 3 | methodological (§4.3) |
| agents | 6 | by design |
| candidates per agent-round | ≤ 10, no minimum | methodological (§4.4) |
| XGBoost trees | 200 | methodological (§4.2) |
| cross-validation | 5 player-grouped folds | methodological (§4.1) |
| evaluation sample | 10,000 rows, `market_value/*/multi` only | methodological (§4.5) |
| model | `claude-haiku-5-5` | — |
| effort | low | methodological (§4.6) |
| temperature | not sent | — |
| max output tokens | 24,000 | — |
| persistence per agent-round | 4 (`long_memory_feature_num`) | — |
| parallel fits | 5 workers × 2 threads | technical (§4.8) |
| acceptance | `gain > 0`, no noise-based rejection | standing constraint |
| grid | 32 cells (4 objectives × 4 positions × 2 history settings) | — |

Spend controls: $0.40 per cell, $8.00 total, 120 calls per cell, halt after 2
consecutive failures. Measured peak was $0.2556 against the $0.40 cap.

## 9. Reproducibility

Each cell is a fresh process writing a self-contained run directory:
configuration, effective request shape, per-round checkpoints, append-only
`api_calls.jsonl`, every candidate (accepted or not), the executable module for
each feature, and `COMPLETE.json` carrying a per-artefact SHA-256. Completion is
**digest-verified**: a cell is marked complete only after presence, manifest
status, line-by-line spend-log parse, provenance-vs-matrix agreement, and join
key uniqueness all pass. Resume is per-cell, so an interrupted grid repeats no
completed work and no paid call.

All pilot artefacts (p1, p1b, p1c, p1d, p2, p2b, p2d, p3, p3b, p3d) are
retained unmodified, including the failed attempts.

**Source documents** for the evidence summarised here:
`COST_INVESTIGATION.md` (fold and tree experiment),
`P2_P3_RECOMMENDATION.md` (round value, sample size),
`EFFICIENT_CONFIGURATION_PROPOSAL.md` (candidate cap, sampling measurement),
`OPTIMISATION_PROPOSAL.md` (token economics, compression, parallelism),
`POST_PILOT_FINDINGS.md`, `P1_RECOVERY.md`, `PILOT_RUN_01_DIAGNOSIS.md`,
`VALIDATION_REPORT.md`, `CHECKPOINTING.md`, `IMPLEMENTATION_NOTES.md`.
