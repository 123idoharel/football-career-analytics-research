> **SUPERSEDED 2026-12-20 by `REVISED_CONFIGURATION.md`.** This document is the proposal as it was put
> for approval; it is kept because the reasoning is the record of what was decided and why. **Three of
> its numbers were refuted by the implementation measurements and must not be quoted from here:**
>
> | this document says | measured afterwards |
> |---|---|
> | compaction saves −37% | **−22%** (upstream's `indent=2` is read-only; across a round, only ~−4%) |
> | parallelism gives 2.49×–2.63× | **1.50×–1.81×** per candidate on real cells, *less* on large ones |
> | combined speed-up 5.43×, grid 112 h → 21 h | **~3.9×**, grid **18.8 h → 10.7 h** on an idle machine |
>
> Its recommendation of `max_tokens = 16,000` was also **not** adopted: 24,000 is retained by
> instruction so that consumption under the revised prompts is measured first.

# MALMAS optimisation — investigation and recommendation

**2026-12-20. Investigation only. Nothing implemented, no paid call made, no authoritative
document altered.** Awaiting explicit approval.

Each proposed change was treated as a hypothesis and tested against the implementation, the upstream
mechanism and the artifacts of both paid runs. Two of the hypotheses are confirmed, one is confirmed
but credited with the wrong effect, one needs narrowing, and the investigation found a **large saving
the brief did not ask for**.

Throughout: **MEASURED** means taken from a real artifact or an offline replay of one.
**PROJECTED** means arithmetic on top of measurements. **UNKNOWABLE OFFLINE** means only a live call
can settle it.

---

## 0. Summary of the verdict on each proposal

| # | proposal | verdict | basis |
|---|---|---|---|
| 1 | `effort=low` | **Supported as a cost lever. Must NOT be credited with fixing truncation.** | MEASURED |
| 2 | Remove the per-field mandate | **Strongly supported — this is the root-cause fix for truncation** | MEASURED |
| 3 | Preserve six agents, specialisations, full raw access | **Compatible, and cheaper than today** | MEASURED |
| 4 | Compress the JSON | **Supported. Take 37%, not 45%** | MEASURED |
| 5 | Justified output budget | **16,000, not 24,000** — reasoning below | MEASURED + PROJECTED |
| 6 | 200 trees | **Works, but it is a methodological change and it changes which features are accepted** | MEASURED |
| 7 | Retain 5 player-grouped folds | **Correct, and the evidence is emphatic** | MEASURED |
| — | **Parallelise the independent fits** (not in the brief) | **The largest free saving available: 2.5×, bit-identical** | MEASURED |

**Combined effect on evaluation runtime: 112 h → 21 h across the 32 runs (5.43×)**, of which 2.18×
is the tree reduction (methodological) and 2.49× is parallelism (technical, semantics untouched).

---

## 1. LLM generation

### 1.1 What each agent receives, and why it is 17,000–23,000 tokens — MEASURED

Every generation call carries a JSON dictionary of **85 field entries** (name, meaning, category,
columns, availability, statistics) plus a 1,144-character task tail. Measured at **2.34 characters per
input token** over the 15 real calls of run 2.

| | chars | tokens |
|---|---|---|
| five agents, as sent | 38,518 | 16,478 |
| `localpattern`, as sent | 49,675 | 21,265 |

`localpattern` is larger because it alone receives a `distribution` block (p05, p25, p75, p95,
skewness) on 82 of the 85 fields.

**18–21% of what is sent is indentation whitespace** — 7,005 characters per call.

### 1.2 Why `localpattern` and `localtransform` exhaust the budget — MEASURED

Not the model. Their prompts say:

> **"For each field, recommend 1–2 transformed features."**

With 85 fields that instructs **85–170 JSON objects in one response**. The four healthy agents are
phrased per *group*, so the model chooses the grouping.

| agent | groups | features | outcome |
|---|---|---|---|
| aggregationconstruct | 14 | 17 | completed |
| temporalfeature | 14 | 18 | completed |
| crosscompositional | 20 | 26 | completed |
| **unaryfeature** | **82** | **164** | completed at 19,501 output tokens |
| **localpattern** | — | — | **truncated twice at 24,000** |
| **localtransform** | — | — | **truncated twice at 24,000** |

**The number that settles proposal 1 versus proposal 2.** At ~3.0 characters per output token,
`localpattern`'s final call produced **~16,079 tokens of text and was still incomplete**, with ~7,921
tokens of thinking. **Even at zero thinking, 170 features do not fit in 24,000 tokens.**

> `effort=low` therefore **cannot** fix truncation. It reduces the thinking share; the text
> requirement alone exceeds the budget. Only removing the per-field mandate (proposal 2) addresses
> the cause. The two are complements, not substitutes, and the revised documentation must not
> attribute the truncation fix to the effort change.

### 1.3 How much thinking actually costs — MEASURED (with a stated assumption)

Thinking is the gap between output tokens billed and text returned. The estimate depends on
characters-per-output-token, so here is the band rather than a single number:

| chars/token | text tokens | thinking | share | thinking cost |
|---|---|---|---|---|
| 2.5 | 104,280 | 63,464 | 38% | $0.0317 |
| **3.0** | **86,977** | **80,767** | **48%** | **$0.0404** |
| 3.5 | 74,551 | 93,193 | 56% | $0.0466 |
| 4.0 | 65,232 | 102,512 | 61% | $0.0513 |

**On any reasonable assumption, thinking is a third to three-fifths of all output tokens**, and output
is **81% of spend**. So `effort=low` is a real lever — it is simply not the truncation lever.

The `code` calls are the most thinking-heavy of all (64–71% by the 3.0 estimate), which is worth
noting because they are also the calls whose output is machine-consumed.

### 1.4 Compression — MEASURED, and better than the brief assumes

Applied to the richest payload (85 entries **with** distribution), nothing dropped:

| step | chars | tokens | saving |
|---|---|---|---|
| as sent (indented) | 49,760 | 21,265 | — |
| compact separators | 36,183 | 15,463 | −27% |
| **+ drop the `columns` field that merely repeats the key** | **31,077** | **13,281** | **−37%** |
| + abbreviated key names (`meaning`→`m`) | 27,143 | 11,600 | −45% |

**Recommendation: stop at −37%.** Every meaning, category, denominator, availability flag and
distribution statistic survives; only whitespace and a field that repeats its own key are removed.
The further 1,681 tokens come from renaming keys the model has to read, and **nothing in the evidence
says that is safe**. It trades comprehension for 4% of a cost category that is only 19% of the bill.

**Proposal 3 is cheaper than the status quo, not dearer.** Giving *every* agent the full distribution
block:

| | tokens |
|---|---|
| five agents today, no distribution | 16,497 |
| **every agent, compressed, WITH distribution** | **14,282** |

**13% fewer input tokens than the distribution-less agents send today — richer input, cheaper call.**
Per round across six generation calls: 103,750 → 85,692 tokens (−17%).

### 1.5 A justified output-token budget — MEASURED basis

`max_tokens` is shared between thinking and text, so the budget must cover both.

| | measured |
|---|---|
| largest completed text (unaryfeature, 164 features) | 36,699 chars ≈ 12,233 tokens |
| group-based agents (17–26 features) | 9,301–14,083 chars ≈ 3,100–4,694 tokens |
| largest thinking burst observed | ~12,670 tokens |

With the per-field mandate removed, expected text is **5,000–8,000 tokens**; thinking at `effort=low`
should fall below the medium-effort bursts.

**Recommendation: `max_tokens = 16,000`**, with streaming retained.

Three reasons, all evidential. It gives roughly 2× headroom over expected text plus a medium-effort
thinking burst. It **caps the loss per truncation at 16,000 tokens instead of 24,000** — a third less
waste on each failure that still occurs. And it stays far from the SDK's 21,333 non-streaming ceiling
(defect 21), so the configuration is safe even if streaming were ever disabled.

**No feature-count ceiling is proposed.** The brief forbids arbitrary caps, and the evidence supports
that: the fix is removing a mandate to enumerate, not imposing a limit.

### 1.6 Projected token and cost consumption

Per-call, with the basis for each row marked:

| scenario | input/call | output/call | $/call | basis |
|---|---|---|---|---|
| current | 17,276 | 12,080 | $0.00777 | **MEASURED** |
| compression only | 14,282 | 12,080 | $0.00747 | projected |
| + no per-field mandate | 14,282 | 10,460 | $0.00666 | projected |
| + `effort=low`, thinking −50% | 14,282 | 7,950 | $0.00540 | projected |
| + `effort=low`, thinking −70% | 14,282 | 6,940 | $0.00490 | projected |

Across 32 runs — **and the call count, not the per-call cost, dominates**:

| scenario | 107 calls/cell | 212 calls/cell |
|---|---|---|
| current | $26.60 | $52.70 |
| compression only | $25.57 | $50.66 |
| + no per-field mandate | $22.80 | $45.17 |
| + `effort=low` (−50%) | **$18.50** | **$36.66** |
| + `effort=low` (−70%) | $16.77 | $33.23 |

**The honest headline: the per-call optimisations buy about 30–37%, while the unmeasured call count
spans a factor of two.** Round 0 alone consumed **53 real calls** against the plan's 76 for all four
rounds. Closing that uncertainty is worth more than any further per-call tuning, and only a completed
cell can close it.

---

## 2. Candidate evaluation

### 2.1 Per-candidate cost on four cells — MEASURED

The brief was right that the classification pilot must not be the basis. It is the **cheapest cell in
the grid**.

| cell | rows | cols | targets | fits/cand | 500t | 200t | ratio |
|---|---|---|---|---|---|---|---|
| classification_A/MID/single | 553 | 84 | 1 | **5** | 33.4 s | 18.2 s | 1.84× |
| destination_performance/GK/multi | 3,461 | 41 | 6 | **30** | 104.8 s | 42.4 s | 2.47× |
| market_value/DEF/multi | 19,997 | 90 | 3 | **15** | 124.5 s | 57.0 s | 2.18× |
| **destination_performance/DEF/multi** | **21,763** | **92** | **10** | **50** | **435.0 s** | **196.9 s** | **2.21×** |

**Correction to an earlier figure of mine.** I previously quoted 3.32× for the tree reduction, from a
30-candidate classification sample. Measured per candidate on real cells it is **1.84–2.47×**. The
planning figure is **~2.2×, not 3.3×**.

Across the whole grid: **560 fits per candidate**, mean 17.5 per cell against the pilot's 5.
`destination_performance` DEF/MID/FWD carry **10 targets = 50 fits**.

Per-fit cost scales as **rows^0.50** — strongly sub-linear, which is what `tree_method='hist'` buys.
**Target count, not row count, is what drives cost.**

### 2.2 What is already efficient — MEASURED, no change needed

**Baseline caching works.** `baseline_fits_saved` returned exactly 5, 30 and 15 on the three cells;
the second `evaluate_candidates` call skips baseline fitting entirely. Defect 5 is genuinely closed.

**`n_jobs` should stay unset.** Constraining it is *slower*: 15.58 s default vs 22.34 s (`n_jobs=4`),
29.00 s (`n_jobs=2`), 38.73 s (`n_jobs=1`), AUC identical to five decimals.

**The per-fold refit for population-dependent features is memoised** (defect 19) — 5 executions, not
5 per column.

### 2.3 The saving the brief did not ask for — MEASURED, and the largest free one

Two facts combine. All-core XGBoost achieves only ~2.5× over single-core on 12 cores (**21% scaling
efficiency** — these frames are small and thread overhead dominates). And upstream calls
`evaluate_func` **synchronously inside the gathered coroutine** (`pipeline.py:261`); only the LLM calls
go through `to_thread`, so **evaluations serialise on the event loop**.

So the machine is substantially idle during long serial runs of small fits. The per-target and
per-fold fits are completely independent — different `y` or different training rows, same model, same
data — so they can run concurrently.

| | serial | parallel | speed-up | identical results |
|---|---|---|---|---|
| across **targets** (destination GK, 6 targets) | 38.1 s | **15.3 s** (6×`n_jobs=2`) | **2.49×** | **verified True** |
| across **folds** (classification MID, 1 target) | 15.26 s | **5.81 s** (5×`n_jobs=2`) | **2.63×** | **verified True** |

Both shapes benefit, so the general form is to parallelise over **(target, fold) pairs** — 5 of them
for a classification cell, 50 for destination DEF.

**This is a technical optimisation in the strict sense: it changes only *when* each fit runs, never
what it computes, and the benchmarks assert bit-identical output.** It lives entirely in our
`evaluation.py`, which is already the approved substitution point, so upstream stays untouched.

### 2.4 Whole-grid runtime — PROJECTED from the four measured anchors

At the measured 30 candidates per round, 4 rounds:

| configuration | 32 runs | |
|---|---|---|
| 500 trees, serial (current) | **112 h** | 4.7 days |
| 200 trees, serial | 52 h | 2.18× |
| **200 trees + parallel** | **21 h** | **5.43×** |

By objective at 200 trees + parallel: destination_performance 11.4 h, market_value 4.9 h,
classification_B 2.3 h, classification_A 2.1 h.

Worst single cell, `destination_performance/DEF/multi`: **14.5 h → 2.6 h.**

If removing the per-field mandate cuts candidates from 30 to ~12 per round, everything scales by
0.40: **112 h → 8 h**. That compounding — fewer candidates *and* faster evaluation of each — is the
brief's "combined savings", and it is the difference between 4.7 days and under a working day.

### 2.5 Memory — MEASURED, with a caveat that matters

Python peak was 2.0 MB (classification), 5.0 MB (destination GK) and 115.5 MB (market value).

**But `tracemalloc` sees only Python allocations. XGBoost's native C++ memory is invisible to it**, so
these are floors, not ceilings. **I am not willing to call memory safe on a measurement that cannot
see most of it.** If a memory bound is wanted, process RSS should be sampled during a real run; that
has not been done.

One real consideration: parallelism multiplies peak memory by the worker count, because each holds its
own design matrix. On market value that is 115 MB × 6 ≈ 700 MB of Python-visible memory plus native
allocations. On a machine that was at 88% memory load earlier today, **worker count should be
configurable and conservative**.

---

## 3. Do these changes prevent the previous failures?

### 3.1 Honest offline/live split

| failure | addressed by | verifiable offline? |
|---|---|---|
| **Systematic truncation** | removing the per-field mandate (§1.2) | **NO — live only.** The text volume is set by what the model returns. Offline tests can prove truncation is *detected and handled*; they cannot prove it stops happening. |
| **Excessive thinking** | `effort=low` | **NO — live only.** |
| Empty/invalid JSON reaching the next agent | defects 13, 14, 17 | **Yes** — t10 replays them |
| Streaming/SDK compatibility | defect 21 | **Yes** — t12 drives the real client against a refusing transport |
| Generated-code validation, helper resolution, sandbox | defects 12, 16, 18 | **Yes** — t03, t10 against all 18 real definitions |
| Leakage-safe population features | §10.4 | **Yes** — t11, 17 assertions incl. the contrast case |
| Concurrent logging, cost accounting, budgets | defects 1, 2, 9, 11 | **Yes** — t05, t06 |
| Bounded retries, not paying twice | defect 10 | **Partly.** Bounded retry is tested (t06). **Not paying twice for the same truncation is not**, and the current design *does* pay again. |
| Memory and compute bottlenecks | §2 | **Partly** — timings measured, native memory not |
| Run-directory archival, assertions, launcher | defects 4, 7, 23, 24, 25, 26 | **Yes** — t13, 22 assertions |
| API-key handling, interruption, partial results | Brief 4 §3 | **Yes** — demonstrated: run 2 was interrupted and kept its manifest, candidates and logs |
| AgentMemory persistence, clean shutdown | defect 22 | **Yes** — `gc.collect()` inside the run root |

> **I will not state that truncation is resolved.** It can only be shown by a live run. What can be
> stated now is that its *cause* is identified by measurement, that the proposed change addresses that
> cause, and that the failure mode is detected and bounded if it recurs.

### 3.2 A gap the brief's list exposes, which nothing yet fixes

**"Prevention of repeatedly paying for the same unsuccessful request" is not satisfied.** Run 2 shows
`localpattern` truncating, being retried, and truncating again — **two full 24,000-token charges for
the same request**, because the retry is identical to the attempt that failed.

A bounded retry limits how many times this happens; it does not stop the second charge being wasted.
Options, none yet implemented:

* **do not retry a `max_tokens` truncation at all** — the same prompt at the same budget will
  truncate again; treat it as a candidate failure and move on. Simplest, and consistent with the
  evidence (4 of 4 retried truncations failed identically);
* retry *once* with a reduced requested scope.

**Recommendation: do not retry a truncation.** On the measured evidence the retry has never once
succeeded, and each costs full price.

---

## 4. Before / after configuration

| | current | proposed | class of change |
|---|---|---|---|
| model | `claude-haiku-5-5` | unchanged | — |
| effort | `medium` | **`low`** | methodological |
| `max_tokens` | 24,000 | **16,000** | technical |
| streaming | on | unchanged | — |
| field dictionary | indented, 38,518 ch | **compact, −37%** | technical |
| distribution block | `localpattern` only | **all six agents** | methodological (richer, and cheaper) |
| per-field mandate | `unaryfeature`, `localpattern`, `localtransform` | **removed** | methodological |
| feature-count cap | none | **none** | — |
| agents | six | **six, unchanged specialisations** | — |
| trees | 500 | **200** | **methodological — changes acceptances** |
| folds | 5, player-grouped | **5, unchanged** | — |
| `n_jobs` | unset | **unset** | — |
| fit scheduling | serial | **parallel over (target, fold)** | **technical, bit-identical** |
| truncation retry | retried | **not retried** | technical |
| acceptance | `gain > 0` | **unchanged** | — |
| Configuration B, sampling, dev/test split | — | **unchanged** | — |

---

## 5. Risks and remaining uncertainties

**The 200-tree change alters results, and this must be stated in the methodology, not buried.** On 30
real candidates, 5 of 30 accept/reject decisions flip (83% preserved, gain correlation 0.776).
Features move from `+0.00450` to `−0.00015`. The research justification is that a 2.2× runtime
reduction is worth an 83%-concordant decision rule — that is a defensible position, but it is a
position, not a free optimisation.

**`effort=low` is unmeasured for quality.** It reduces thinking, which is a third to three-fifths of
output tokens. Whether it degrades feature quality or diversity is **unknowable offline**. It should
be treated as the pilot's primary open question.

**Removing the per-field mandate reduces candidate volume by an unknown amount.** Fewer candidates is
most of the projected saving, but also means fewer features. Whether the survivors are *better* — the
brief's "meaningful rather than mechanical" — cannot be known until a live run.

**Parallel memory.** Worker count must be conservative and configurable; see §2.5.

**The call count per cell remains the largest single unknown**, spanning a factor of two in every cost
projection, and no offline work can resolve it.

---

## 6. Implementation and validation plan

Nothing below has been done.

**Step 1 — technical changes only** (`evaluation.py`, `llm.py`, prompt assembly): compact JSON,
distribution for all agents, `max_tokens` 16,000, no truncation retry, parallel (target, fold)
scheduling with a configurable worker count. New offline tests: bit-identical parallel results on all
four measured cells; a payload test asserting every meaning/denominator/availability/distribution
value survives compression; a test that a `max_tokens` response is not retried.

**Step 2 — methodological changes, only on approval:** `effort=low`, 200 trees, per-field mandate
removed. The mandate removal is a prompt edit in our own prompt-assembly layer, not upstream.

**Step 3 — full battery whole, under contention.** Currently 11 scripts / 167 assertions; the
battery has **not** been run whole since `t13` was added, because the host killed one attempt for
memory pressure and another ran 30× slow against a competing job. This must be green before any paid
call.

**Step 4 — revised pilot, one cell per objective**, same three cells and separate tags. Success
criteria, stated in advance:

1. zero truncated responses — **the one thing only a live run can establish**;
2. all six agents return parseable JSON in round 0;
3. **at least one cell completes all four rounds** — never yet achieved, and the precondition for
   every cost projection;
4. measured cost per cell within 25% of the projection above;
5. no new defect class in the logs.

**Step 5 — only then** update the plan, methodology and technical documentation with measured
numbers rather than projections, and propose the 32 production runs.

**Readiness criteria for the 32 runs:** criteria 1–5 met on all three pilot cells, a completed
four-round cell with a measured call count, and a total projected spend the user has approved against
a measured figure rather than this document's estimates.
