# P2 and P3: what to run next, and why

2026-12-20, from P1's completed four-round run (`p1d`) plus three small offline
measurements. **No methodological change is applied. Nothing here is
implemented.** Awaiting approval.

## The recommendation, first

| | round count | evaluation sample | evaluation | total wall | cost |
|---|---|---|---|---|---|
| **P2** `destination_performance/GK/multi` | **4 — unchanged** | **3,461 — all of it** | 2.22 h | **~2.5 h** | ~$0.21 |
| **P3** `market_value/DEF/multi` | **1 — unchanged** | 22,180 (approved sample) | 0.31 h | **~0.35 h** | ~$0.05 |

**I do not recommend speeding up the remaining pilot stages.** That is not the
answer the brief anticipated, so here is the reasoning plainly: the two
remaining stages cost about **2.9 hours and $0.26 together**, and P2 is the
only run that will ever tell us how rounds behave on a cell with six targets.
Cutting P2 to three rounds saves 0.49 h and $0.055, and costs the grid decision
its second data point — leaving it resting on P1 alone: 553 rows, one target,
classification.

**The thing that genuinely needs speeding up is the grid, and it needs it
badly.** Measured per-candidate costs put the 32 production runs at **68.5
hours** of evaluation, not the 30.6 h I estimated before. Three rounds plus a
10,000-row cap brings that to **47.1 h, a 31% reduction.** That decision is
worth making carefully on two cells' evidence, which is exactly what finishing
P2 as configured buys.

---

## 1. The incremental value of each round

**A correction first.** I reported mid-run that rounds 1–2 were persisting
features ~0.95-correlated with the baseline, and said this pointed away from
four rounds. That was wrong. The round ledger's `max_abs_corr_with_prior_
baseline` compares each new feature against *all* baseline columns **including
the 84 raw inputs**, so a simple transform scores ~0.95 against its own input by
construction. It measures derivation, not redundancy.

Measured against previously persisted **generated** features, on the recovered
frame:

| round | persisted | median max abs corr vs earlier generated | above 0.95 | above 0.99 |
|---|---|---|---|---|
| r0 | 22 | — | — | — |
| r1 | 19 | **0.528** | 1/19 | 0/19 |
| r2 | 21 | **0.677** | 2/21 | 0/21 |
| r3 | 19 | **0.695** | 1/19 | 0/19 |

Cumulative features with no near-twin (abs corr ≤ 0.95):

| through | persisted | distinct | added |
|---|---|---|---|
| r0 | 22 | 18 | +18 |
| r1 | 41 | 35 | +17 |
| r2 | 62 | 49 | +14 |
| r3 | 81 | **60** | **+11** |

Three rounds give **49 of the 60 distinct features, 82% of the pool**. Two give
35, **58%**. Round 4 still contributes 11 distinct features — diminishing, but
real, and not duplicates.

### What round 4 costs against what it returns

| round | wall | evaluation | cost | persisted | distinct added |
|---|---|---|---|---|---|
| r0 | 854 s¹ | ~530 s¹ | $0.0533 | 22 | +18 |
| r1 | 384 s | 226 s | $0.0381 | 19 | +17 |
| r2 | 768 s | 519 s | $0.0543 | 21 | +14 |
| r3 | **921 s** | **694 s** | $0.0555 | 19 | **+11** |

¹ reconstructed. The ledger recorded `round_wall_seconds=0.06` for round 0,
because I never initialised `_round_wall_t0`, so the fallback `or time.time()`
made the difference zero by construction. Rounds 1–3 are correct. Round 0's
true wall comes from the call timestamps: 854 s, of which 324 s was LLM. **The
defect is in the evidence, not the run**, and it is listed as outstanding
below.

On P1 round 4's share of cost (24% of evaluation) roughly matches its share of
yield (18% of the pool). **On P1, four rounds is defensible.**

**But the economics invert with cell size, and that is the real finding.** The
number of candidates a round produces does not grow with the population — P1
generated 82 candidates in round 4 whether the cell had 553 rows or 22,000. The
*cost* of evaluating them grows steeply. So round 4 buys roughly the same ~11
distinct features everywhere, at 3.1× the price on P2 and 6.0× on P3.

**Conclusion: the round count should not be a single global number.** Four
rounds on small cells, three on the ten large ones, is better than either
uniform choice. I am not proposing that for the grid yet — P2 will say whether
the +11 holds when there are six targets.

---

## 2. Evaluation sample size

### Measured, not assumed

Three cells, approved settings, baseline fit plus a three-candidate batch:

| stage | cell | eval rows | targets | **s / candidate** | vs P1 |
|---|---|---|---|---|---|
| P1 | `classification_A/MID/single` | 553 | 1 | **6.90** | — |
| P2 | `destination_performance/GK/multi` | 3,461 | 6 | **21.44** | 3.1× |
| P3 | `market_value/DEF/multi` | 22,180 | 3 | **41.08** | 6.0× |

This validates against P1's own ledger: rounds 1–3 evaluated 211 candidates in
1,439 s = **6.8 s each**, against the bench's 6.90. The benchmark is sound.

Note the shape: P3 has **110×** P1's rows but costs only **6×** per candidate.
Fit time is far from linear in rows at this scale — which is why extrapolating
from P1 by row count would have been badly wrong, and why cutting the sample
saves less than it appears to.

### Would 5,000–10,000 rows still assess reliably?

From P1's recorded standard errors — median abs gain / SE = **0.77** over 316
candidates — scaled by SE(n) = SE(553)·sqrt(553/n):

| population | rows | implied median abs gain / SE |
|---|---|---|
| P1 as run | 553 | 0.77 |
| P2 as configured | 3,461 | 1.93 |
| P3 approved sample | 22,180 | **4.89** |
| P3 capped at 10,000 | 10,000 | **3.28** |
| P3 capped at 5,000 | 5,000 | **2.32** |

A typical feature on P3 sits ~4.9 standard errors from zero; at 10,000 rows
~3.3; at 5,000 ~2.3. **On this evidence a 10,000-row cap would not materially
change which candidates are distinguishable**, and the grid saving is 60.4 h
against 68.5 h at four rounds — **12%**, less than the round reduction gives.

**Where this evidence does not reach**, and I want to be exact about it:

- It is **one cell, classification, one target, 553 rows**. The median was
  computed where the standard error is *widest*. Extrapolating a median
  upward is not the same as measuring it.
- **It says nothing about the regression objectives.** `market_value` and
  `destination_performance` score on different metrics with different
  variance behaviour. P1 cannot speak for them. P3 as configured will give one
  regression data point at one round.
- The sqrt(rows) term in the cost model interpolates **exactly through the
  three measured cells** and is unvalidated between them. Treat the grid hours
  as ±25%, not as a quote.

**Unchanged either way:** this concerns MALMAS's internal candidate evaluation
only. The population for feature materialisation and all downstream training is
untouched, and **population-dependent statistics stay on the complete permitted
fold-training reference population** — plan 10.4, with `t11` and `t14` still
asserting the fit/apply split and the parallel-safety tripwire. Player grouping
and target coverage come from `cell.evaluation_sample`, which draws whole
players within strata and is already how the 22,180 figure arises.

---

## 3. Reusing evaluations for identical candidates

**Yes, and it is small.** Of 373 candidates, **20 are exact repeats** of a
(name, formula) pair already evaluated — 5.4%. A cache keyed on the normalised
formula plus a digest of the baseline it was scored against would skip those
fits. The repeat still gets its own candidate record, its own provenance and
the cached gain, so **no feature is removed and no provenance changes** — the
duplicate becomes a recorded reuse, exactly as `identity.py` already treats
duplicate names.

**A second correction.** I initially counted 55 zero-gain candidates as
avoidable too, which would have made the saving 20%. That was wrong: checking
each against its recovered column, **only 1 of the 55 is degenerate** (all-NaN
or constant), and only 2 of 341 produced columns are degenerate at all. The
other 54 are real, varying columns that a 200-tree model simply never split on.
They are not detectable in advance, and treating a measured zero as waste would
be noise-based rejection, which is out of scope.

So the honest figure is **~5%**, from exact duplicates only.

---

## 4. Other avoidable overhead the run revealed

**Generated features are advertised but never used.** 62 generated features sat
in the baseline entering round 3, and **not one candidate in any round read a
single earlier generated feature.** It is not blocked — reading one compiles
cleanly. The prompt lists them under "Valid features generated" with their
gains, but never says they may be used as inputs.

This is the largest single inefficiency found. Every round after the first
re-derives from the same 162 raw columns, which is why later rounds produce
*moderately* correlated features rather than genuinely compositional ones. It
also bears on the round question: if later rounds could build on earlier
features, round 4's yield would likely rise rather than fall.

**It is a methodological change and I am not making it.** Flagged for your
decision.

**The false-boundary self-censorship** (section 6 of `P1_RECOVERY.md`) cost 2
features, not the 78 I first reported. Minor in P1; it would scale if the
agents' belief persisted.

---

## 5. What is supported by P1, and what is not

**Supported:**
- Rounds 1–4 each add genuinely distinct features; 3 rounds retain 82% of the
  pool, 2 rounds 58%. *(measured on the recovered frame)*
- Per-candidate evaluation cost on all three pilot cells, cross-validated
  against the run's own ledger. *(measured)*
- Round 4's cost share matches its yield share on a 553-row single-target cell.
  *(measured)*
- Exact duplicates are ~5% of candidates and are safely cacheable. *(measured)*
- No candidate ever read a generated feature. *(measured, 0 of 373)*

**Not supported — uncertain for the regression objectives:**
- Whether the +11 distinct features in round 4 holds with 6 targets, or on a
  regression target. P2 will give the first; nothing in the pilot gives the
  second at four rounds.
- Whether the standard-error projection holds for regression metrics. The
  scaling law is arithmetic, but the *median gain magnitude* it is applied to
  comes from one classification cell.
- Whether 200 trees behaves the same on 22,000 rows as on 553 — the fit-time
  curve says the regime is different, and the gain distribution may be too.
- The grid hours carry the interpolation caveat above.

---

## 6. Outstanding defect in the evidence

`_write_round_ledger` reports `round_wall_seconds` ≈ 0 and therefore
`evaluation_seconds` = 0 for **round 0 only**, because `_round_wall_t0` is
never initialised at run start. Rounds 1+ are correct and round 0 is
recoverable from the call log. **I have not fixed it**, because the launcher
starts each stage as a fresh process and a fix now would apply to P2 and P3 but
not P1, making the three stages non-comparable on the one statistic the round
decision depends on. Recommend fixing it after the pilot, with P1's round 0
reconstructed as 854 s.
