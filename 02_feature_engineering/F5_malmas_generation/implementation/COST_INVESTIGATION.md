# Why MALMAS is expensive — a measured investigation

**2026-12-20. No paid call was made for this document.** Every number below comes from the artifacts
of paid runs 1 and 2, or from offline replays of their real feature definitions.

The question asked was not "how do we stop the errors" but "why is this so expensive, and what can be
made cheaper without damaging the research". The answer separates cleanly into two halves, and they
point in opposite directions:

* **the LLM half has large, genuine savings available**, because more than half the money bought
  nothing at all;
* **the evaluation half has none that are free.** Every economy tested changes which features MALMAS
  accepts, and one of them inverts the signal.

---

## 1. Where the money actually went

Paid run 2 (`p1b`), 15 real calls, $0.103569, stopped by the operator in round 0.

| | tokens | cost | share |
|---|---|---|---|
| input | 196,967 | $0.0197 | **19%** |
| output | 167,744 | $0.0839 | **81%** |

**Output dominates**, because it is billed at 5× the input rate ($0.50 vs $0.10 per MTok). This is the
single most important fact for prioritising: the enormous prompts are not the expensive part.

### Over half the run bought nothing

| | |
|---|---|
| truncated calls | **4 of 15** |
| their output tokens | **96,000 = 57% of every output token generated** |
| their cost | **$0.0562 = 54% of the run's total spend** |
| their usable output | **none** |

A call that stops on `max_tokens` is billed in full and returns unparseable JSON. This is the largest
single cost item in the pilot, and it is a defect rather than a price.

Per-call cost, measured three ways:

| | |
|---|---|
| as run (`max_tokens` 24,000, waste included) | $0.00690 |
| counting only non-truncated calls | $0.00431 |
| paid run 1 (`max_tokens` 8,000) | $0.00352 |

---

## 2. Why the prompts are 17,000–23,000 input tokens

Every generation call carries a JSON dictionary of **85 field entries** — name, meaning, category,
columns, season slots, and a statistics block — followed by a 1,144-character task tail.

| | chars | ≈ input tokens |
|---|---|---|
| the dictionary as sent (pretty-printed) | 38,518 | 16,478 |
| the same content, compact separators | 29,208 | 12,495 |
| compact, statistics cut to type + missing ratio | 23,430 | 10,023 |
| compact, no statistics at all | 18,848 | 8,063 |

Measured at **2.34 characters per input token** over the 15 real calls.

**18–21% of what is sent is indentation whitespace** — 7,005 characters per call, and 10,285 for
`localpattern`. Five of the six agents receive a byte-identical payload.

`localpattern` receives **49,675** characters rather than 38,518 because it alone is given a
`distribution` block (p05, p25, p75, p95, skewness) on **82 of the 85 fields** — 11,157 extra
characters. That is deliberate: it is the agent whose job is distributional structure.

---

## 3. Why exactly two agents exhaust their budget

Not model flakiness. It is written into the upstream prompts.

`localpattern` and `localtransform` both say:

> **"For each field, recommend 1–2 transformed features."**

With 85 fields that instructs **85 to 170 JSON objects** in one response. The four healthy agents are
phrased per *group* — "Each `base_columns` group may contain one or more fields" — so the model
chooses the grouping and returns far fewer items.

What they actually returned:

| agent | groups | features | outcome |
|---|---|---|---|
| aggregationconstruct | 14 | 17 | fine |
| temporalfeature | 14 | 18 | fine |
| crosscompositional | 20 | 26 | fine |
| **unaryfeature** | **82** | **164** | survived, 19,501 output tokens |
| **localpattern** | — | — | **truncated twice, 24,000 both times** |
| **localtransform** | — | — | **truncated twice, 24,000 both times** |

Three agents enumerate per field. `unaryfeature` fits by a narrow margin; the other two do not, and
`localpattern` is worst-placed because its prompt is also the largest.

**This is why raising `max_tokens` is the wrong instinct.** 8,000 → 24,000 moved the failure from 22
of 53 responses to 4 of 15; it did not remove it, because the cause is a 170-item enumeration, not a
budget that happens to be slightly too small.

---

## 4. The evaluation half: no free economies

One candidate's 5-fold evaluation takes **15.6 s** on a synthetic column and **42 s** on real ones
(1,262 s for 30). The configuration is `XGBClassifier(n_estimators=500, learning_rate=0.02,
max_depth=6, tree_method='hist')`, 5 folds, with the baseline already cached across evaluator calls so
it is not refit per candidate.

**A hypothesis I held and the measurement refuted.** `n_jobs` is unset, so each fit takes all cores
while six agents run through `asyncio.to_thread` — textbook oversubscription. Constraining it makes
things *worse*:

| | time | vs default |
|---|---|---|
| `n_jobs` default (all 12 cores) | 15.58 s | — |
| `n_jobs=4` | 22.34 s | 0.70× |
| `n_jobs=2` | 29.00 s | 0.54× |
| `n_jobs=1` | 38.73 s | 0.40× |

AUC identical to five decimal places in every case. **Leave it alone.**

### Fewer trees and fewer folds change the science

The decisive test. The 18 real definitions from paid run 1 were replayed, 30 candidate columns scored
— the scale run 1 actually recorded — and the **sign of `gain`** compared, because `gain > 0` is the
acceptance rule and the sign is the only thing that matters.

| configuration | time | speed-up | decisions preserved | flips | gain correlation |
|---|---|---|---|---|---|
| **500 trees / 5 folds (as configured)** | 1,262 s | — | — | — | — |
| 200 trees / 5 folds | 380 s | 3.32× | 25/30 (83%) | **5** | +0.776 |
| 100 trees / 5 folds | 224 s | 5.62× | 20/30 (67%) | **10** | +0.324 |
| 500 trees / 3 folds | 455 s | 2.77× | 16/30 (53%) | **14** | **−0.744** |

Reference: 17 of 30 candidates accepted at 500 trees / 5 folds.

The flips are not rounding. At 200 trees, features move from `+0.00450` to `−0.00015`, `+0.00241` to
`−0.00144`, `+0.00057` to `−0.00243`.

**The 3-fold result deserves emphasis: the gain correlation is NEGATIVE (−0.744).** With 553
development rows, dropping to 3 folds removes enough training data per fold that the gain signal does
not merely get noisier — it inverts relative to the 5-fold reference. Fewer folds is the worst
available trade and should not be considered again.

**Conclusion: every evaluation-side economy is a methodological change, not a technical optimisation.**
None can be applied without approval, and on this evidence none should be applied at all.

One observation, offered as a property of the acceptance rule and not as an argument for changing it:
two of the flipped candidates were accepted at 500 trees on a gain of `+0.00027`. Some of the 17
acceptances rest on very thin margins. Noise-based rejection was ruled out and is not reopened here.

---

## 5. What the 32 production runs would cost

**The honest headline: nobody has measured a complete MALMAS round.** Both paid runs died in round 0 —
run 1 on the truncation cascade, run 2 on the operator's interrupt. Every projection below, including
the plan's own, extrapolates from round 0.

Round 0 consumed **53 real calls**. The plan budgets **76 calls for all four rounds** of a cell, so
round 0 alone is **70% of the whole-cell budget**.

| scenario | calls | cost |
|---|---|---|
| plan as written (76/cell at run-1 prices) | 2,432 | **$8.56** |
| router prunes to ~2 agents, truncation fixed | 3,424 | $14.76 |
| router prunes, truncation as it stands | 3,424 | $23.63 |
| no pruning, truncation fixed | 6,784 | $29.24 |
| no pruning, truncation as it stands | 6,784 | **$46.81** |

The spread between $8.56 and $46.81 is not imprecision — it is the cost of never having completed a
round. **Finishing one cell end to end is worth more than any further estimate.**

Compute, from the measured 1,262 s per 30 candidates per round:

| | |
|---|---|
| 1 round per cell, 32 cells | 11.2 h |
| 4 rounds per cell, 32 cells | **44.9 h** (1.9 days sequential) |

The plan's 82.6 h is the right order of magnitude but assumed fewer candidates per round than the 30
run 1 produced.

---

## 6. Recommendation

Ordered by saving per unit of risk. **Nothing here has been implemented.**

### Technical — preserve the mechanism exactly, no approval needed

**T1. Send the field dictionary compactly.** `json.dumps(..., separators=(',', ':'))` removes 7,005
characters (~3,983 input tokens) per generation call without changing one value the model sees.
Saving: ~24% of input tokens, which is ~4% of spend — small in money, but it buys headroom in the
context and shortens every call.

**T2. Stop paying for truncated responses.** A response that stops on `max_tokens` is currently billed
in full and discarded. Detecting the over-long agents *before* the call — they are known by name and
their prompts are deterministic — and splitting the field list across two calls of ~43 fields each
preserves the instruction exactly ("1–2 features for each field", all 85 fields still covered) while
bounding each response. Saving: the $0.0562 that bought nothing, **54% of run 2's spend**, and it
removes the `PersistentApiFailure` risk that ends stages.

**T3. Leave `n_jobs` unset.** Measured; constraining it is 2.5× slower for identical AUC.

### Methodological — require your approval, and I recommend against

**M1. Fewer trees.** 3.32× faster at 200, but 5 of 30 decisions flip. **Not recommended.**
**M2. Fewer folds.** 2.77× faster, 14 of 30 flip, gain correlation −0.744. **Strongly not recommended.**
**M3. Lower reasoning effort.** Untested. It would cut output tokens, which are 81% of spend, so it is
the largest remaining lever — but its effect on feature quality and diversity is unmeasured, and you
instructed that `medium` be retained. If you want it explored, it should be measured the same way M1
was: same definitions, same candidates, sign-of-gain comparison.
**M4. Rewriting `localpattern` / `localtransform` to be group-based** like the healthy agents. This
would solve truncation outright and cut output volume sharply — but it changes what those agents
generate, and the per-field sweep is the reason they exist. **A research decision, not a repair.**

### What I would do first

**T2, then T1, then finish one cell end to end** before spending anything on the other 31. The single
most valuable missing number is what a complete four-round run costs, and no amount of further
extrapolation from round 0 will produce it.
