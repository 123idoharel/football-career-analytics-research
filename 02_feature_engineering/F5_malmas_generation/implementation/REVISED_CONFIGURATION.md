# MALMAS v3.2 — the revised configuration

---

# v3.6 — the efficient configuration (APPROVED and IMPLEMENTED 2026-12-21)

Approved after the measured investigation in
`EFFICIENT_CONFIGURATION_PROPOSAL.md`. Implemented in full; validated offline; **no
paid call made**.

## What changed

| setting | was | now | authority |
|---|---|---|---|
| rounds | 4 | **3** | `RunConfig.n_rounds` |
| candidates per agent per round | unbounded | **10, no minimum** | `RunConfig.max_candidates_per_agent_round` |
| internal evaluation sample | 20,000 | **10,000** | `RunConfig.evaluation_sample_rows` |
| P3 agents | 1 (`unaryfeature`) | **6** | launcher |
| P3 rounds | 1 (benchmark) | **3** (a real run) | launcher |
| agent prompts | per-field mandate removed from 3 | **+ feature budget and prioritisation on all 6** | `prompt_edits.AGENT_PRIORITISATION` |

## What deliberately did NOT change

200 estimators, 5 player-grouped folds, low effort, 24,000 max tokens,
streaming, the compacted schema, **`gain > 0` as the sole acceptance rule**,
plan 10.4's fit/apply split and full reference-population statistics, the
test-row exclusion, the sandbox, credential handling, interruption and budget
safeguards, and the uniqueness and provenance machinery.

**Generated-feature dependencies were NOT introduced.** Agents still may not
be told to build on earlier generated features. It remains the largest
unexploited opportunity and a genuine leakage risk — a population-dependent
feature consumed by another needs its fold-specific value, and plan 10.4's
refit would have to follow the dependency. Separate decision, not this one.

## How the cap is enforced

Applied to the agent's candidate frame **immediately before evaluation**, in
`MalmasIntegration._apply_candidate_cap`:

- keeps the agent's **own first ten, in its own order** — never reordered by
  gain, because gain is unknown until the evaluation the cap exists to avoid;
- records the overflow as a `candidate_overflow` event **naming every feature
  set aside**, so nothing disappears silently;
- does nothing at all when an agent returns ten or fewer. There is no minimum.

The prompt carries the real mechanism; truncation is only the backstop for an
agent that ignores it. The instruction asks each agent to **order by promise**,
names the qualities wanted (professionally meaningful, diverse, not already in
the baseline) and the ones to avoid (mechanical variations, near-duplicates,
padding a covered family).

**Why ordering had to be asked for explicitly.** In P1, where no agent was
ever asked to prioritise, 14 of the 45 locatable persisted features came after
position 10 and their median gain (+0.01015) **exceeded** the median of all
persisted features (+0.00606). Agents did not put their best first. Whether
asking changes that is **unmeasured** — P2 is the test, and its overflow
records plus per-agent gain ranks are the evidence to read before P3.

## Post-pilot verdict (2026-12-21): the configuration is unchanged

The pilot ran and the configuration is kept. Measured, not assumed:

- **Three rounds stay.** Persisted per round: p2d 11/5/6, p3d 24/21/21. The
  decay is not monotone -- p2d round 1 is nearly worthless (best +0.00003) and
  round 2 recovers (+0.00086) -- and round 3 still supplies 27% of p2d's pool
  and 32% of p3d's. Two rounds would save a third of the runtime and cost a
  third of the features.
- **The ten-candidate cap stays, as a VOLUME control.** Agents self-limit to
  9-11 per agent-round against P1's 16, and the cap bound only 4 times across
  both runs. It is not a quality ordering: Spearman(position, gain) is +0.067
  (p2d) and -0.110 (p3d), so agents do not reliably put their best first.
  Truncation is a backstop and behaves like one.
- **The sampling policy stays as it is.** Extending it to every cell over
  10,000 rows saves 0.60 h of 13.85 h -- **4%**. The measured row coefficient
  is 4.0e-4 s/row/candidate; the target coefficient is 1.399 s, so
  `destination_performance`'s 10 targets cost 14 s per candidate before a row
  is read. Sampling is not the lever.
- **The sample constrains discovery, not materialisation.** P3's 66 features
  were found against a 13,194-row sample and rebuild cleanly on all 61,241
  development rows (88/88 across both runs, 0 degenerate).

Full evidence: `../POST_PILOT_FINDINGS.md`.

## The uncapped-agent gate

An agent prompt without the budget is an **uncapped live agent**, so startup
verifies the **staged bytes**, not the module's intention:

```
prompt_edits.staged_without_budget(run_root / 'prompt_files')
```

It reads all six staged prompts and returns any that lack `BUDGET_MARKER` --
the same constant the block itself writes, so the check and the text cannot
drift apart. `startup_assertions` then fails
`every staged agent prompt carries the candidate budget`.

That check is **not in `run_malmas.py`'s `overridable` set**, so
`--allow-nonapproved` cannot wave it through. Only
`effective_configuration_is_approved` is overridable; this one aborts
unconditionally with exit 2, before any call.

Why the earlier check was insufficient: it consulted
`prompt_edits.describe()`, which reports what the module *intends*. The
failure mode is exactly a staged file that does not match that intention --
upstream's text changed and the edit refused, or the staged copy was altered.
`describe()` would have reported `True` while one agent ran uncapped.

Related: a prompt whose per-field mandate check **fails** is now left wholly
alone, budget included. Appending to a file we no longer recognise would be
editing on a guess. Such a prompt therefore fails the staged check, which is
the correct outcome -- the run stops rather than proceeding with one uncapped
agent.

`n_rounds` is deliberately **not** in `APPROVED`: it is a per-stage parameter,
set by the launcher (three for both remaining stages, pinned by `t13`) and
legitimately set to 1 or 2 by offline tests. It is still recorded in the
manifest, just not compared.

## Effective configuration, verified

Both remaining stages report **20 startup checks, 0 failed**, measured off the
live RunConfig, the bound SDK request and a real estimator:

```
destination_performance/GK/multi   eval rows 3,461   rounds 3  cap 10  agents 6  prioritise True
market_value/DEF/multi             eval rows 9,992   rounds 3  cap 10  agents 6  prioritise True
```

## One scope limit, stated plainly

`Cell.is_sampled_at` restricts sampling to **`market_value/*/multi`** cells.
That is the pre-existing approved scope and this change does not widen it. It
matters for the grid: the most expensive cells in the study are
`destination_performance/*/multi` (21,763 rows × **ten** targets) and they are
**not sampled**, so the −60% grid figure in the proposal assumed a cap that is
not in force for them. Widening that scope is a separate decision.



> **v3.3, 2026-12-20 — read this first.** The v3.2 pilot (`p1c`) was billed
> $0.1619 for 50 calls **at effort=medium**, because `run_malmas.py`'s argparse
> default silently overrode the approved `RunConfig.effort='low'`. Three things
> changed as a result, and they are the reason this document still stands:
>
> 1. **`RunConfig` is now the single authority.** Six flags that carried their
>    own defaults now default to `None`. `config.APPROVED` is compared against
>    the **bound SDK request** and a **real estimator instance** at startup, and
>    a live run that differs is refused. See §8.
> 2. **The sandbox had four open escape routes**, found by measurement, not by
>    reading: arbitrary filesystem reads, pickle deserialisation, and `object`
>    reachable through computed dunders. All closed; see
>    `SANDBOX_AND_ISOLATION.md`, which also states plainly what is **not**
>    protected.
> 3. **The estimates were rebuilt on live data.** The 32-cell grid is
>    **~30.6 h, not 8.8 h**. See `PILOT_ESTIMATES.md`.
>
> Run tags are now `p1d` / `p2d` / `p3d`. `p1c` is preserved as the
> medium-effort evidence: **0 of 17 generation calls truncated**, which is the
> mandate-removal result measured under the harder setting.

**Status: BUILT and offline-validated. No paid call has been made under it.**
Approved 2026-12-20. Supersedes the configuration that produced paid runs 1 and 2.

The package exists because two paid runs cost **$0.2962** and showed the planned configuration was not
affordable across 32 cells. The dominant finding was not slowness but waste: **26 of 32 generation calls
were truncated**, and **63% of all money spent** went to responses that were discarded unread.

Everything below is labelled by how it is known:
**[MEASURED]** — observed on this machine or in a paid run.
**[PROJECTED]** — arithmetic on measured inputs, with the assumption stated.
**[OPEN]** — cannot be answered without a live run, and is not claimed.

---

## 1. Before and after — the complete configuration

| | before (runs 1–2) | after (v3.2) | kind |
|---|---|---|---|
| **LLM generation** | | | |
| model | `claude-haiku-5-5` | `claude-haiku-5-5` | unchanged |
| thinking effort | `medium` | **`low`** | methodological |
| `max_tokens` | 24,000 | **24,000** | unchanged *by instruction* — measure consumption first |
| streaming | yes | yes | unchanged |
| per-field feature mandate | in 3 of 6 agents | **removed from all 3** | methodological |
| feature-count cap | none | **none** | unchanged — explicitly ruled out |
| field dictionary | `indent=2`, nested stats | **compacted** (−22% on the enriched payload) | technical |
| distribution statistics | `localpattern` only | **all six agents** | expansion |
| agents | 6 | **6** | unchanged |
| retry after truncation | yes, full price | **refused for free** | technical |
| **Evaluation** | | | |
| XGBoost trees | 500 | **200** | methodological |
| learning rate / depth | 0.02 / 6 | 0.02 / 6 | unchanged |
| folds | 5, player-grouped | **5, player-grouped** | unchanged — 3 was tested and rejected |
| fold fitting | serial on the event loop | **5 concurrent, `n_jobs=2` each** | technical, bit-identical |
| acceptance rule | `gain > 0` | **`gain > 0`** | unchanged |
| baseline fits | cached per cell | cached per cell | unchanged |
| sampling policy / Configuration B / targets / dev–test split | — | **all unchanged** | unchanged |
| **Accounting** | | | |
| spend of a failed run | read from the manifest | **manifest *and* call log, larger wins** | technical |
| budget ceiling | $2.00 / 200 calls | $2.00 / 200 calls | unchanged |

**Nothing was removed.** No agent is skipped, no candidate count is capped, no leakage safeguard is
relaxed, no raw dataset is touched, and the retrospective limitation of Club Tier is preserved with no
independent club ranking introduced.

---

## 2. What each change buys, and what it costs

### 2.1 `effort=low` — a cost lever, NOT the truncation fix

**[MEASURED]** Thinking consumed 38–61% of output tokens in paid run 2, and output bills at 5× input
($0.50 vs $0.10 per MTok), so thinking alone was roughly a quarter of the bill.

**[MEASURED, and this is the important one]** `effort=low` *cannot* fix truncation. `localpattern`'s
final call produced approximately **16,079 tokens of text** and was still incomplete. Even at zero
thinking, the features it was asked for do not fit in 24,000 tokens. Any document that credits
`effort=low` with resolving truncation is wrong.

**[OPEN]** What lower effort does to feature quality. There is no offline proxy for this, and it is the
revised pilot's primary scientific question.

### 2.2 Removing the per-field mandate — the actual root cause

**[MEASURED]** Three prompts instructed the model to produce 1–2 features *for every field*. With 85
fields that is 85–170 JSON objects in one response:

| agent | instruction | returned in run 2 |
|---|---|---|
| `unaryfeature` | per **field** | 82 groups / **164 features**, 19,501 output tokens — survived, barely |
| `localpattern` | per **field** | **truncated at 24,000, twice** |
| `localtransform` | per **field** | **truncated at 24,000, twice** |
| `crosscompositional` | per **group** | 14 groups / 17 features |
| `aggregationconstruct` | per **group** | 14 groups / 18 features |
| `temporalfeature` | per **group** | 20 groups / 26 features |

The three group-based agents never came close to the ceiling. The division is exact, and it is the
instruction, not the agent, that predicts failure.

The replacement sets **no number at all** — neither a floor nor a cap. It asks for features that are
professionally meaningful and says explicitly that there is no required or maximum count. Applied to the
*staged* copy of each prompt, so upstream stays pristine and `prompt_digests.json` records both the
upstream and the as-sent bytes. A prompt whose upstream text has changed is **reported, not edited on a
guess**, and the run refuses to start.

**[OPEN]** Whether responses now fit. The cause is identified and the fix addresses it, but output
volume is set by what the model returns. **Not resolved until a live run says so.**

### 2.3 Compaction and distribution for all six — richer input, same price

**[MEASURED]** Upstream serialises the field dictionary with `json.dumps(des, ensure_ascii=False,
indent=2)` at `pipeline.py:203`, and upstream is read-only — so compact separators are unavailable and
the saving must come from structure. Three lossless moves: drop `columns` where it repeats the entry's
own key; merge `statistics` and `distribution` up into the entry (two fewer indent levels each); round
floats to four significant figures.

| payload | chars | tokens |
|---|---|---|
| what five agents used to receive (no distribution) | 38,518 | 16,461 |
| what `localpattern` used to receive | 49,675 | 21,229 |
| **what all six now receive, WITH distribution** | **38,634** | **16,510** |

So the enriched payload falls **−22%**, and every agent gains the distribution block for **+0.3%** on
what the others used to pay. Nothing was dropped: all 85 entries keep meaning, category, availability
(`season_slots`), missing ratio, type and every distribution statistic.

**A correction to the proposal.** I projected −37% for compaction and the approved brief asked for −45%.
Under upstream's fixed `indent=2` the achievable figure is **−22%**, and across a whole round the input
saving is only about **−4%** — because five of the six payloads were already the smaller kind. The
proposal's figure assumed separators we do not control. *The money is in output, not input.*

### 2.4 Never paying twice for the same truncation

**[MEASURED]** Run 2 truncated `localpattern`, retried the identical request, and truncated again at
exactly 24,000 output tokens. **Four of four retried truncations failed identically**, each at full
price. The adapter now digests every request and refuses an identical re-send **before the client is
touched**: no call, no tokens, no charge.

**[MEASURED, t15]** Eight repeat attempts after a real truncation cost **$0.000000** and escalate to
`PersistentApiFailure` rather than looping. A changed prompt — a repair carrying `userprompt2`, or a
later round — has a different digest and is sent normally.

### 2.5 Two hundred trees — a stated research position

This is the one change that alters which features the mechanism accepts, and it is recorded as a
position rather than as a tuning.

**[MEASURED]** Replaying 30 real candidates from paid run 1 at 500 against 200 trees:

| | |
|---|---|
| accept/reject decisions preserved | **25 of 30 (83%)** |
| decisions flipped | **5** |
| gain correlation | **0.776** |
| mean gain | +0.00450 → −0.00015 |
| per-candidate speed-up | **1.8×–2.5×** across four real cells |

**The plan originally argued against exactly this** (§11: *"reducing `n_estimators` … is not proposed,
because it changes the scoring model and therefore which candidates are accepted"*). That reasoning was
correct and is preserved verbatim in the plan as a superseded passage. The difference now is that the
consequence it predicted has been **measured** rather than assumed: 83% concordance, bought for roughly
2.2×. The research position is that this trade is worth making. It is a judgement, openly recorded, and
a reader is entitled to disagree with it.

**Three folds was tested and rejected.** Gain correlation **−0.744** — the signal *inverts* on 553 rows.
`n_splits` stays at 5. The original caution was vindicated there, and five player-grouped folds remain.

### 2.6 Parallel fold fitting — the saving that was not requested

Two facts make it available. All-core XGBoost scales only about 2.5× on 12 cores (**21% efficiency** —
the frames are small and thread overhead dominates), and upstream calls `evaluate_func`
*synchronously* inside the gathered coroutine (`pipeline.py:261`), so evaluations serialise on the event
loop while only the LLM calls use `asyncio.to_thread`. The per-fold fits are independent, so running
them concurrently changes only *when* each fit happens.

**Isolation is structural, and it is tested rather than argued (t14, 11/11).** `population.install()`
patches three pandas methods, and those patches are inert unless a recorder is set on
`population._local` — a `threading.local`. The recorder is set only inside `population_scope(...)`,
which the adapter enters **on the calling thread** while materialising each fold's column, strictly
before any fit begins. A fit worker therefore never executes candidate code and never holds a recorder.

t14 asserts this with a **tripwire** rather than trusting the argument: it spies from inside the model
factory while five fits are in flight and fails if any worker is found holding a recorder — so a future
change that moves candidate execution into a worker breaks the test rather than the science. It also
proves the agreement is not vacuous: swapping two folds' per-fold frames **does** change the result, so
the columns demonstrably reach the model.

| check | result |
|---|---|
| worker threads holding a population recorder | **0 of 5** |
| calling thread's recorder sees any fit activity | **no calls, no uncovered primitives** |
| a scope on one thread visible to another | **no** |
| parallel vs sequential predictions | **bit-identical, `atol=0`** |
| same, with plan 10.4 per-fold columns | **bit-identical** |
| swapping two folds' frames | **changes the result** (the contrast holds) |

### 2.7 Memory — measured at the process level, not with `tracemalloc`

The earlier 2–115 MB figures came from `tracemalloc`, which cannot see XGBoost's native C++ working set;
they were floors, not ceilings, and were labelled as such. These are real process working-set readings.

**[MEASURED]** (and the instrument itself was checked — without `argtypes`, ctypes mis-marshals the
64-bit fields and every reading comes back 0 MB, which the first attempt duly reported)

| cell | rows | fits | serial Δ | 5 workers Δ | peak RSS |
|---|---|---|---|---|---|
| `classification_A/MID/single` | 553 | 5 | +34 MB | +73 MB | 478 MB |
| `market_value/DEF/multi` | 19,997 | 15 | +143 MB | +227 MB | 982 MB |
| `destination_performance/DEF/multi` | 21,763 | 50 | +105 MB | +323 MB | 661 MB |

**Peak process working set over the whole benchmark: 994 MB.** Parallelism costs 2–3× the memory delta
of serial execution, which is why the worker count is **bounded at 5 rather than left at the core
count** — each worker holds its own design matrix. This machine was at 88% memory load earlier the same
day while running an unrelated EDA job, so the bound is not theoretical caution.

---

## 3. Every documented defect and its verification status

Thirty-one defects are recorded across the two paid runs and the offline work. The brief asked for each
to be checked against the revised implementation, and for offline verification to be distinguished from
what needs a live response. **Eleven of the thirty-one are mine**, introduced while fixing others.

| # | defect | status | verified by |
|---|---|---|---|
| 1 | call scope was a shared mutable attribute | fixed | t01, t02 |
| 2 | memory calls consumed the generation budget | fixed | t05 |
| 3 | binding verification compared bound methods by identity | fixed | t01 |
| 4 | `run_directory_empty` ran after the directory existed | fixed | t01 |
| 5 | baseline refit on every evaluator call | fixed | t04 |
| 6 | zero spend ceiling blocked mocked runs | fixed | t05 |
| 7 | Windows MAX_PATH at 174 characters deep | fixed | t01 |
| 8 | epsilon guard could never fire, then divided by zero | fixed | t04 |
| 9 | per-agent-round cap applied to the global summary | fixed | t05 |
| 10 | a persistent API failure made the run spin | fixed | t05, **t15** |
| 11 | concurrent appends tore a log record | fixed | t02 |
| 12 | entry point taken to be the first top-level function | fixed | t03 |
| 13 | an empty user message was forwarded to the API | fixed | t10 |
| 14 | an empty response was returned as `''` | fixed | t10 |
| 15 | sandbox restrictions were never stated to the model | fixed | t03 |
| 16 | `exec` split globals and locals, hiding helpers | fixed | t03 |
| 17 | a truncated response was passed to the next agent | fixed | t10, **t15** |
| 18 | sandbox never enforced the described builtins | fixed | t03 |
| 19 | per-fold refit ran the candidate once per column | fixed | t11 |
| 20 | the refit handed candidates a column upstream drops | fixed | t11 |
| 21 | `max_tokens` exceeded the non-streaming ceiling | fixed | t12 |
| 22 | `AgentMemory.__del__` raised after the cwd was restored | fixed | t02, t06 |
| 23 | a free failure blocked its own retry | fixed | t13 |
| 24 | *(mine)* the fix for 23 was wired without `--apply` | fixed | t13 |
| 25 | *(mine)* tag `<tag>_dry` hit MAX_PATH exactly | fixed | t01 |
| 26 | *(mine)* archives would have been read as results | fixed | t13, demonstrated |
| 27 | *(mine)* compression capped at −22%, not −37% | corrected in place | §2.3 |
| 28 | *(mine)* `population_refits` declared twice | fixed | import check |
| 29 | *(mine)* t14's contrast case passed vacuously | fixed | **t14** |
| 30 | *(mine)* `GetProcessMemoryInfo` returned 0 MB | fixed | §2.7 |
| 31 | **the manifest under-reports spend** | fixed | **t13** |

### The defects the brief singled out

| requirement | status |
|---|---|
| systematic truncation | **cause identified and addressed; NOT verified.** Requires a live run (§2.1–2.2) |
| excessive thinking-token consumption | `effort=low` set; **actual consumption is what the pilot measures** |
| empty responses / invalid JSON reaching the next agent | **verified offline** — t10, t14 |
| streaming compatibility with the real SDK | **verified offline** — t12 builds the request against the installed SDK |
| generated code validation, helper resolution, sandbox | **verified offline** — t03 |
| leakage-safe population-dependent features | **verified offline** — t11, and t14 under concurrency |
| concurrent logging, cost accounting, budget enforcement | **verified offline** — t02, t05, and t13 for defect 31 |
| bounded retries; no repeat payment for the same request | **verified offline** — t15, $0.000000 over 8 repeats |
| memory and computational bottlenecks | **measured** — §2.6, §2.7 |
| run-directory archival, startup assertions, launcher control flow | **verified offline** — t01, t13, launcher parses clean |
| safe API-key handling, interruption, partial results | **verified offline** — t05, t06; no key requested at any point |
| `AgentMemory` persistence and clean shutdown | **verified offline** — t02, t06 (defect 22) |

**Defect 31 deserves its own line**, because it was found while writing this document rather than by a
test. `prepare_run_dir.py` decided whether a failed run had cost anything **from the manifest**, and the
manifest is a snapshot: `p1`'s says 49 calls / $0.172544 while its own call log holds **53 calls /
$0.192608**. Four calls and $0.0201 were billed after the final snapshot. A run interrupted before its
*first* snapshot would have read as free and been archived — the precise outcome that module exists to
prevent. It now reads both records and takes the larger, and names its source in the refusal.

---

## 4. Revised cost and runtime estimates

### 4.1 Tokens and money per call

**[MEASURED]** across both paid runs — 68 billed calls, **$0.296179**:

| | value |
|---|---|
| generation calls | 32, of which **26 truncated** |
| mean input / output per generation call | 18,982 / 10,152 tokens |
| mean cost per generation call | **$0.006974** |
| spend on truncated responses | **$0.186189 — 63% of all money spent** |
| mean cost of a *healthy* generation call (6 of 32) | $0.004515–$0.006988 |

**[PROJECTED]** under the revised configuration. Assumption: input is the measured compacted payload
(16,510) plus ~1,200 for the task description and memory sections = **17,710 tokens**, and output is
the stated range. Output volume is the thing nobody can know offline, so it is given as a band:

| scenario | output | $/call | vs measured | 32 runs @48 calls | @96 calls |
|---|---|---|---|---|---|
| optimistic | 3,500 | $0.003521 | −50% | **$5.41** | $10.82 |
| central | 6,000 | $0.004771 | −32% | **$7.33** | $14.66 |
| pessimistic | 9,000 | $0.006271 | −10% | **$9.63** | $19.26 |

**Read this table honestly.** The per-call saving is 10–50%, *not* the large factor the headline changes
might suggest, because **input now dominates** a healthy call and input barely moved (−4% per round).
The real saving is in **calls that no longer happen**: 26 of 32 generation calls in the paid runs were
truncated, and each truncation also triggered a repair call and a retry. If the per-field fix works,
most of those calls disappear — but the call count per cell is exactly the **[OPEN]** quantity, which is
why every figure above spans a factor of two between the 48- and 96-call columns.

### 4.2 Evaluation runtime across the grid

**[MEASURED]** per candidate, 200 trees, baseline cached, measured back-to-back today:

| cell | rows | fits | sequential | 5 workers | gain |
|---|---|---|---|---|---|
| `classification_A/MID/single` | 553 | 5 | 8.7 s | 4.8 s | **1.81×** |
| `market_value/DEF/multi` | 19,997 | 15 | 33.8 s | 22.5 s | **1.50×** |
| `destination_performance/DEF/multi` | 21,763 | 50 | 225.2 s | 87.4 s | **2.58×** |

The third cell is the grid's most expensive, and it returns the **best** parallel gain of the three.

**[PROJECTED]** scaling per-fit cost as `rows^0.50` over all 32 cells, 30 candidates each:

| | hours |
|---|---|
| sequential, 200 trees | **16.8 h** |
| **5-worker parallel, 200 trees** | **8.8 h** (1.90×) |
| worst cell, `destination_performance/DEF/multi` | 2.5 h → **1.3 h** |
| if candidates are 12 rather than 30 | **3.5 h** |

**Two corrections to figures I gave earlier.**

*First, the combined speed-up is about **4.2×**, not the 5.43× I quoted.* That figure multiplied 2.18×
(trees) by 2.49× (parallelism), and the 2.49× came from a six-target cell measured in isolation.
Measured per candidate on real cells, parallelism delivers **1.50×–2.58×**. Like for like, 200 trees
plus parallelism is roughly **2.2 × 1.90 ≈ 4.2×**.

*I also withdraw an explanation I offered on two data points.* With only the 553-row and 19,997-row
cells measured, the gain fell as rows rose, and I attributed that to all-core XGBoost already using the
cores well on large frames. The third cell refutes it: at 21,763 rows it is the **largest** cell and
returns the **best** gain, 2.58×. Across the three the gain does not track row count at all — it tracks
how expensive an individual fit is (4.505 s per fit sequential here, against 2.253 s and 1.740 s), which
is what one would expect if fixed per-fit overhead sets the ceiling on parallel efficiency. That reading
fits three points rather than two, and it is offered as the better explanation, not a settled one.

*Second, absolute times are load-dependent by a factor of about two.* The same cells measured on
2026-12-20 morning, while an unrelated EDA job held 12 cores at 88% memory load, were about twice as
slow (`market_value/DEF/multi`: 57.0 s then, 33.8 s now — both sequential, both 200 trees). The earlier
"112 h grid" figure was anchored on those loaded timings at 500 trees and is consistent with today's
numbers once both differences are accounted for. **The ratios, measured back-to-back within one run,
are reliable; the absolute hours assume an otherwise-idle machine.**

### 4.3 Memory

Bounded and measured — see §2.7. Peak process working set **994 MB** at 5 workers on the largest cells;
`fit_workers` is capped at 5 for that reason rather than raised to the core count.

---

## 5. The revised pilot protocol

Unchanged in shape from the approved pilot: **three stages covering all three research objectives**,
with the agent set and round count narrowing as the cells get larger, so that the expensive cell is a
bounded benchmark rather than a full run.

| stage | tag | cell | rounds / agents | calls | cap | ~time |
|---|---|---|---|---|---|---|
| **P1** | `p1d` | `classification_A/MID/single` | 4 / all six | ≤100 | $0.60 | ~26 min |
| **P2** | `p2d` | `destination_performance/GK/multi` | 4 / all six | ≤100 | $0.60 | ~53 min |
| **P3** | `p3d` | `market_value/DEF/multi` | 1 / `unaryfeature` only | ≤20 | $0.20 | ~5 min |

* **P1** is *"the closest thing in the study to an unmodified MALMAS run"* — 553 rows, 1 target, 5 fits,
  the cheapest cell in the grid, and the only cell either paid run has entered, so it is the one with a
  baseline to compare against.
* **P2** *"exercises every adaptation at once"* — 6 targets on the GK input set, the historical
  objective, and the position with the smallest population.
* **P3** is a *"bounded runtime benchmark on the largest cell; features discarded"* — one round and one
  agent on 19,997 rows. It exists to measure runtime on a large cell, not to produce features.

Total cap **$1.40**, against a hard ceiling of **$2.00 / 200 calls** enforced in the adapter. These
three cells, their caps and their agent sets are **hard-coded in `run_pilot.ps1`**; editing that list
is a methodological change, which is why this table is transcribed from the script rather than the
other way round.

> **Corrected 2026-12-20.** An earlier draft of this table named the wrong cells for P2 and P3 and the
> wrong caps ($0.40/$0.50/$0.50), having been written from the original pilot proposal rather than from
> the script. The launcher was always correct; the table was not. Transcribing from the code is the
> only safe direction.

**Fresh run directories.** The v3.2 pilot writes to `p1d` / `p2d` / `p3d`. `prepare_run_dir.py` refused
to reuse `runs/p1b`, correctly: it holds a failed run that spent $0.1036, and such a record is evidence
that is never moved automatically. **Every earlier attempt stays exactly where it is** — `runs/p1` and
`runs/p1b` (the two paid runs, $0.1926 and $0.1036) and `runs/p2`, `runs/p3`, `runs/p2b`, `runs/p3b`.
Each tag is three characters, as `p1b` was, so the MAX_PATH budget is unchanged.

**What the pilot must answer.** These are the open questions, not a wish list:

1. **Does truncation stop?** The single question the package exists to settle. Measured as
   `stop_reason == 'max_tokens'` over all generation calls. *Any* truncation means the per-field
   mandate was not the whole cause.
2. **How many features does each agent now return, and are they meaningful?** The mandate was removed to
   stop mechanical enumeration; if the agents instead return very little, that is the opposite failure
   and is equally visible.
3. **What does a call actually consume?** Input, output, and the thinking share at `effort=low`. This is
   what decides whether `max_tokens` can be narrowed from 24,000, which is why it was held wide.
4. **How many calls does a complete cell take?** Neither paid run finished one. **Every cost figure in
   this document spans a factor of two for this reason alone**, and only a completed cell closes it.
5. **Does feature quality hold at `effort=low` and 200 trees?** Judged on the accepted features
   themselves, against the 29 accepted in run 2 at `medium` and 500 trees.
6. Plus the standing pilot questions: cross-row dependence per candidate (plan §7b), candidate counts
   per agent-round (D14), and the acceptance-rate distribution.

---

## 6. Readiness criteria for the 32 production runs

The pilot is **not** an approval gate that passes by default. These are the conditions, and the first
three are the ones that have never yet been met.

**Must hold, or the production runs do not start:**

| # | criterion | why |
|---|---|---|
| 1 | **At least one cell runs to completion** | No cell ever has. Without it the call count per cell — and therefore every cost and runtime figure — remains a factor-of-two guess |
| 2 | **Zero `max_tokens` truncations across all three stages** | The package's central claim. A single truncation refutes it |
| 3 | **All three stages complete within the $1.40 cap** | The cost model is projection until a run confirms it |
| 4 | Every agent returns parseable JSON in every round | Six agents, no silent omission |
| 5 | No agent returns an empty response | Distinct failure from truncation, and run 1 had 8 of them |
| 6 | Accepted features are professionally defensible on inspection | Not an automated check. Mechanical enumeration or degenerate transforms fail it |
| 7 | The full offline battery is green **whole**, under contention | A partial run is not evidence about the whole |
| 8 | Peak process memory stays within the measured envelope | ~1 GB at 5 workers; the production grid runs larger cells |

**Explicitly NOT criteria.** Feature *gain* is not a readiness criterion — low gain is a finding about
the data, not a defect in the mechanism, and `gain > 0` is the approved rule precisely so that no
threshold is smuggled in. Nor is agreement with run 2's accepted set: 200 trees is *expected* to flip
about 17% of decisions, and that was approved with the number in hand.

**If a criterion fails**, the correct response is to report it and stop — not to widen a budget or
relax a check. Both paid runs ended because a check did its job.

---

## 7. Launching the revised pilot

**Nothing below has been run.** The pilot is not started automatically and no paid call has been made.

### 7.1 Prove readiness first — asks for no key, spends nothing

```powershell
cd "C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data\research\academic_research\full_research\feature_engineering\stage_03_advanced\implementation"
powershell -NoProfile -ExecutionPolicy Bypass -File .\run_pilot.ps1 -DryRunOnly
```

This runs all three stages against the mock responder under the throwaway tag `dry`, checks the startup
assertions for each cell, prints the live configuration read from `RunConfig` — so the banner cannot
drift from the code — and stops. **It requests no key and cannot spend anything.**

### 7.2 The pilot itself — one command

```powershell
cd "C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data\research\academic_research\full_research\feature_engineering\stage_03_advanced\implementation"
powershell -NoProfile -ExecutionPolicy Bypass -File .\run_pilot.ps1
```

The script asks for the key **once**, hidden, via `Read-Host -AsSecureString`. It is held only in this
process as `MALMAS_ANTHROPIC_API_KEY`, deleted from the environment by the adapter the moment it is
read, never written to disk, and cleared again in a `finally` when the script ends. Only
`sha256(key)[:8]` is recorded in each run manifest. **`ANTHROPIC_API_KEY` is never read or set, so
Claude Code's own authentication and billing are untouched.** A value that does not begin with `sk-` is
rejected before anything is sent.

Stages run in order, each with its own cap, stopping on the first failure and **never restarting
automatically**. Interrupting with Ctrl-C leaves the partial results and the manifest in place.

| control | value |
|---|---|
| per-stage caps | $0.40 / $0.50 / $0.50 |
| hard ceiling in the adapter | **$2.00 and 200 calls** |
| per-agent-round call cap | 12 |
| consecutive API failures before stopping | 5 |

### 7.3 Afterwards

```powershell
python -X utf8 -I analyse_pilot.py --tags p1d p2d p3d
```

Archived `__failed_` directories are ignored by the analyser (defect 26), so a retried stage cannot be
counted twice.

### 7.4 If a stage has to be retried

```powershell
python -X utf8 -I prepare_run_dir.py --cell "<cell>" --tag "<tag>"
```

Reports only; add `--apply` to archive. It refuses to touch a completed run, or a failed run that spent
anything — judged from **both** the manifest and `logs/api_calls.jsonl`, taking the larger, because the
manifest can be stale (defect 31). Nothing is ever deleted; a free failure is **moved** to
`<cell>__failed_<timestamp>` with its manifest intact.

---

## 8. The effective configuration (v3.3)

The approved values are no longer *believed*; they are *measured* on the
objects that do the work, before any call is possible.

| approved parameter | value | where it is MEASURED |
|---|---|---|
| model | `claude-haiku-5-5` | the kwargs bound for `messages.stream` |
| effort | **`low`** | `output_config.effort` in those kwargs |
| max_tokens | 24,000 | the same kwargs |
| streaming | yes | the call site; `t16` asserts `messages.create` is absent |
| XGBoost trees | **200** | `model_factory().get_params()['n_estimators']` |
| folds | 5, **player-grouped** | the fold assignment: 0 players span two folds |
| parallelism | 5 fold workers x `n_jobs=2` | the evaluation context |
| per-field mandate | removed from all 3 agents | the staged prompt files |
| schema payload | compacted, 49,675 -> 38,634 chars | the serialisation, `indent=2` |
| acceptance | gain > 0 | the evaluator epsilon guard (`t04`) |

`startup_assertions` builds this set and calls `config.approved_mismatches`.
A key that was never measured is reported as a **failure**, not skipped --
because an assertion that silently passes what it cannot see is the defect this
whole mechanism exists to prevent.

**Verified on all three stages: 17 checks, 0 failed, from both the project root
and the implementation directory.**

Overriding it requires typing `--allow-nonapproved`, and only the
approved-configuration check can be overridden that way; every other assertion
remains unconditional.

---

## Update 2026-12-21 — refitted cost model and the sample-size correction

P3's evaluation population is **9,992 rows, not 13,194**. `_sample_strata`
composes strata from whatever columns the frame carries; the run's frame is
`development(needed)` with 446 columns, giving 7 strata and a draw within 0.1%
of the approved 10,000 target. The 13,194 figure came from calling the sampler
on the full 894-column frame, which yields 4,595 strata and lets the
per-stratum minimum dominate. A startup guard now refuses a draw that exceeds
the target by more than half.

Refitted on the three measured points (553,1)=5.17s, (3461,6)=13.33s and
(9992,3)=13.04s:

    seconds per candidate = 3.554 + 5.566e-4 x rows + 1.308 x targets

Projection for all 32 production runs, at the retained configuration
(3 rounds, 6 agents, cap 10, 200 trees, 5 player-grouped folds, low effort):

| | central | range |
|---|---|---|
| candidates evaluated | 4,640 | 4,000–5,280 |
| billed LLM calls | 2,112 | 1,600–2,624 |
| model fits | 81,200 | — |
| evaluation time | 14.2 h | 12.3–16.2 h |
| API wall time | 8.6 h | — |
| **total wall clock** | **22.9 h** | 18.8–26.9 h |
| **API spend** | **$5.25** | $3.98–$6.52 |

By objective: destination_performance 8.8 h / $1.32, market_value 6.7 h /
$1.31, classification_A 3.9 h / $1.31, classification_B 3.9 h / $1.31.

Pilot actual, for comparison: 658 candidates, 209 calls, $0.5833, 2.41 h.

Proposal A raises input tokens 23–26% on multi-season cells. Input bills at
one fifth of output, so the effect on the total above is under $1 and is
inside the stated range.
