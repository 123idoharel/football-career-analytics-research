# Pilot run 1 — what the live model actually did, and what it exposed

**Run:** `runs/p1/cA_MID_s`, stage P1 (`classification_A/MID/single`), 2026-12-20.
**Ended:** `KeyboardInterrupt` at 10.6 minutes, during round 1 of 4. **You stopped it; it did not fail.**
**No run has been restarted. No paid call has been made since.**

---

## 1. The ledger, as recorded

| | measured |
|---|---|
| wall clock | 634.2 s (10.6 min) |
| API calls | **49** of a 100-call stage cap (60 recorded in the log, incl. 7 rejected and 4 after the manifest snapshot) |
| spend | **$0.1725** of a $0.60 stage cap and a $2.00 pilot ceiling |
| input tokens | 520,082 |
| output tokens | 241,071 |
| candidates evaluated | **30** |
| accepted (`gain > 0`) | **25** |
| definitions written | 18 |
| repair attempts | 13 |
| failed calls | 7, all `BadRequestError` |
| model | `claude-haiku-5-5`, no `temperature` sent (option A), effort `medium` |

The recovery path did its job on its first real test: a partial `manifest.json` marked
`status: "FAILED"`, the candidate table, every definition, and the exact spend all survived the
interrupt. Nothing had to be reconstructed.

### What the agents actually produced

The features are **professionally meaningful**, which is the one thing no offline test could establish:

```
minutes_tier_zscore                 0.0133     mean_injury_spell_days        0.0166
minutes_tier_pct_rank               0.0106     competitive_level_rank        0.0094
def_duels_won_tier_zscore           0.0095     minutes_per_age_year          0.0091
attacking_actions_club_tier_pct_rank 0.0093    progressive_pass_share        0.0077
xa_per90_club_tier_zscore           0.0087     successful_penalty_area_passes_per_90  0.0076
```

Two findings worth recording independently of the defects:

1. **`reads_retrospective_input` = 30/30.** Every single candidate read `tier` or `club_tier`. The
   Club Tier resource is not an optional input to these agents; it is the axis they reach for first.
2. **Cross-row primitives appear unprompted** — `_tier_zscore`, `_tier_pct_rank`,
   `_tier_deviation_ratio`, `age_minus_tier_median` are all population-relative. That is the direct
   evidence pilot question **7b** was waiting for, and it says the record/replay shim of plan §10.4
   **is** required. It is still unbuilt, and it is now a real dependency rather than a hypothetical.

Gains are small (0.001–0.017) and must be read against the §13.3.1 caveat: on this 553-row cell a
planted pure-noise candidate scored +0.029. **Nothing here clears that bar.** The acceptance rule is
preserved as published; the pilot's job is to measure it, not to pass it.

---

## 2. Root cause: one defect explains most of the noise

The error categories in the console look like four unrelated problems. Three of them are one problem.

**`max_tokens` is shared between thinking and text, and 8,000 was not enough for both.**

Measured across the 53 successful calls:

| | |
|---|---|
| output tokens that were **thinking**, not text | **78%** (≈210,600 of 268,900) |
| cost of that thinking | **$0.105 of $0.193** |
| generation calls truncated at `max_tokens` | **22 of 24 — the median generation call was cut off** |
| responses that returned **zero characters of text** | **8** — the whole budget spent before any text was emitted |

That single fact produces three of the four symptoms:

- **`JSON 解析失败: Expecting ',' delimiter`** — the response was cut mid-object. The previews in the
  console all show well-formed JSON that simply stops. The parser is fine; the input was truncated.
- **`400 messages.0: user messages must have non-empty content`** — downstream of the 8 empty
  responses. An empty generation response means no feature list, so upstream called the code agent
  with nothing to act on, and the adapter forwarded an empty user message. All 7 of these were
  `localpattern`/`localtransform` code calls, and all 7 were billable round-trips that could not
  have succeeded.
- **the sheer volume** — 268,936 output tokens against a projection of 68,400.

**This was not predictable from the offline battery.** Mocked responses have no thinking budget, so
no offline test could have surfaced it. It is exactly the class of finding the pilot exists to produce.

### The fourth symptom is a separate, and worse, defect — ours

**`_missing_cols() missing 1 required positional argument`**, `_get_series() missing 1 required
positional argument`, `non_dataframe_output: list`.

`sandbox.analyse()` chose the **first** top-level `def` as the entry point. Upstream's own code prompt
tells the model to *"check for existence of all required base_columns before computation"*, and the
model satisfies that by writing helpers — `_missing_cols`, `_get_series`, `_to_numeric`,
`_safe_ratio` — **above** the entry point. So the helper was called with the DataFrame as its only
argument.

Measured against the 18 definitions the run actually wrote: **6 resolved to a private helper rather
than the entry point.** Not a model failure. A wrong assumption in our code, and the one defect here
that would have corrupted results rather than merely wasting money — a candidate that *should* have
been evaluated was instead discarded as broken, and the yield numbers would have been wrong.

### Normal candidate failure, not an integration defect

Two things in the console are the mechanism working:

- **`disallowed_import: warnings`** (6 occurrences, 4 agents). The sandbox correctly refused. But the
  model was never *told* the rule — upstream's code prompt says nothing about imports — so it kept
  rediscovering it by trial. Correct rejection, avoidable waste.
- **`derive_features(df, field_definitions)`** (1 occurrence). The model wrote an entry point wanting
  an argument upstream never passes. A genuine candidate failure. It must be *rejected*, which it now
  is — previously it silently fell through to a helper.

---

## 3. The corrections, and what each is validated against

Four changes. **The sandbox restrictions, the acceptance rule, the gain formula and the evaluation
design are untouched**, and all existing pilot artefacts are preserved.

| # | correction | validated by |
|---|---|---|
| 12 | **Entry-point selection.** The entry point is the last *public* one-argument function; a private helper is accepted only if it is the last function defined. A candidate with no conforming entry point is **rejected with an actionable message** instead of silently calling a helper | replayed against **all 18 real definitions**: the 6 misfires now resolve correctly, the 1 non-conformant candidate is rejected, and **no definition resolves to a private helper** |
| 13 | **Empty user message refused locally.** `EmptyPromptRefused` before the request is built — no billable call that cannot succeed | asserted: refusal raised, **0 calls made** |
| 14 | **Empty response named where it happens.** `EmptyResponse` instead of returning `''` and letting the emptiness surface as a 400 on the *next* call. Counted toward the consecutive-failure escalation, so an all-empty agent-round stops instead of looping | asserted on both the live and mock paths, including escalation to `PersistentApiFailure` |
| 15 | **The execution contract is stated to the model.** Appended to upstream's code prompt only: no imports, `pd`/`np`/`math` already available, entry point last, exactly one argument, leave NaN alone | asserted that it **relaxes nothing** — the import whitelist is unchanged and `import warnings` is still rejected; that only `codegeneration.txt` changed; and that the digest file records upstream-as-published **and** as-sent separately |

Plus `max_tokens` **8,000 → 24,000**, and two gaps closed that this investigation ran into:

- **The prompts were never recorded.** `write_prompt` existed and was called from nowhere, so the
  brief's "inspect the actual prompts" could only be answered indirectly. Every exchange now appends
  to `logs/exchanges.jsonl`.
- **`prompt_digests.json`** now records both the upstream bytes and the bytes actually sent, so the
  one appended block is auditable rather than invisible.

---

## 4. The economics have changed, and this needs your decision

Thinking tokens are billed as output at $0.50/MTok, and they were 78% of output. The pre-pilot
projection did not account for them.

| | projected before | measured | revised |
|---|---|---|---|
| cost per call | $0.00096 | **$0.00352** | ~$0.0035 |
| **pilot** (156 calls) | $0.14 | — | **~$0.55** |
| **32 production runs** (2,432 calls) | $2.33 | — | **~$8.60** |

Two honest uncertainties in that revision:

1. **Raising `max_tokens` may raise cost, not lower it.** The 22 truncated calls were cut off
   *mid-thinking*. Their natural length is unknown — it could be 9,000 tokens or 30,000. Against
   that: those truncated calls mostly produced nothing usable, so their spend was pure waste, and
   the 13 repair attempts they caused were waste too.
2. **Effort is the lever, and it is yours.** `effort='medium'` is what produced 3,000–8,000 thinking
   tokens per generation call. `'low'` would bound it and cut cost materially — but it changes what
   the agents write, which makes it a research-relevant setting rather than a defect fix. **I have
   not changed it.**

**The $2.00 ceiling is unchanged and still sufficient for the pilot**, and the per-stage caps
($0.60/$0.60/$0.20) are hard stops, so there is no runaway path. The figure you should carry into
the production decision is **~$8.60, not $2.33**.

---

## 5. The second correction round (approved 2026-12-20)

### 5.1 Plan §10.4 is now implemented — the leakage the pilot revealed

Run 1 answered pilot question 7b: **12 of 30 candidates computed a statistic over other rows**. That
made the fit/apply split a requirement rather than a hypothetical, and it is now built in
`malmas_adapter/population.py`.

**Scope, from the measurement rather than from imagination.** The entire observed vocabulary is three
calls: `groupby(...).transform("mean"|"median"|"std"|"count")`, `groupby(...).rank(pct=True)` and
`Series.rank(pct=True)`. No `qcut`, no `quantile`, no `rolling`. Those three are covered; anything
else is **recorded as uncovered in the manifest and never silently replayed**.

**Why it patches pandas rather than wrapping the frame.** The obvious design — hand generated code a
Series subclass that overrides `.groupby()` — fails on a real pilot definition:

```python
tmp = pd.DataFrame({"x": x, **keys}).dropna()
grp = tmp.groupby(list(keys.keys()))["x"]
```

`pd.DataFrame({...})` is a plain DataFrame, so a subclass-based proxy never sees that call. A leakage
mechanism that silently misses a case is worse than none. §10.4 anticipated this: *"the generated code
is never rewritten or parsed — only the library beneath it changes."*

**One mechanism, both uses.** A fit mask names the only rows a statistic may be computed from.
Evaluation passes the fold's training rows; materialisation passes the development rows against a
development+test frame. Nothing is persisted, keyed by call site or versioned.

| claim | measured |
|---|---|
| no fit mask changes nothing | **bit-identical** to unpatched pandas; single-row candidates record no population use and are untouched |
| held-out rows cannot leak | all **6** population-dependent definitions from run 1 are invariant when every held-out row's measured quantities are **multiplied by 1000**, on the real 553-row frame |
| the test is not vacuous | the same perturbation **does** move fitted rows when the split is off — the contrast is asserted |
| §10.4's cost claim | **133 ms per cross-row candidate** for all five refits — **4% of one model fit**, and no additional model fits |
| a group with no fitted rows | yields **NaN**, never an invented value |

### 5.2 Three more defects, found by building it

| | defect | consequence |
|---|---|---|
| 16 | **`exec` used separate globals and locals**, so a candidate's entry point could not see its own helper functions or module constants — `NameError: name '_missing_cols' is not defined` | **Latent behind defect 12.** While the *first* function was being called, a helper rarely needed siblings. Correcting the entry point exposed it on **7 of 18** real definitions. Fixed with one namespace, as module semantics require |
| 17 | **A truncated response was passed to the next agent.** `stop_reason == 'max_tokens'` was not checked at all | an INCOMPLETE answer was handed on as if malformed, and the repair prompt ("your last code has an error") never told the model the problem was length. Now raised as `TruncatedResponse` and counted toward the escalation |
| 18 | **The sandbox never enforced the builtins it claimed.** `exec` always supplied the FULL builtins, so the import whitelist stopped `import os` but not `__import__("os")`, `open`, `eval`, `exec`, `compile` or `globals` | A real gap in T3, **pre-existing and not introduced here**, but I had just written an execution contract telling the model those were forbidden. Closed rather than un-claimed: an allow-list at execution plus static rejection, including `__globals__`/`__class__` introspection |

Defect 18's fix was validated against cost: **17 of the 18 real definitions execute cleanly under the
restriction** (the 18th is the non-conformant one correctly rejected), and `__import__` is kept in the
runtime namespace because the `IMPORT_NAME` opcode needs it even for an allowed `import math` —
withholding it broke all 18.

### 5.2b Two more, found by wiring §10.4 through the end-to-end test

| | defect | how it surfaced |
|---|---|---|
| 19 | **The refit executed the whole candidate function once per COLUMN per fold.** A function returning k columns ran 5k times where 5 produce every column of every fold | t02's three-feature mock made the run visibly slower. Memoised per (candidate, fit mask): **5 executions instead of 15**, measured |
| 20 | **The refit handed candidates a column upstream drops.** `pipeline.py` drops the target column before calling the function; the refit executed against `generation_frame` with the designated placeholder still in it | the placeholder is a constant `0.0` carrying **no real target values**, so nothing leaked — but it broke the stated invariant that generated code never sees a target column. The refit now drops it, matching upstream exactly |

**Defect 20 was hidden by a vacuous assertion of my own.** t02's check read
`"ok " if X not in offered else "ok "` — *both* branches printed `ok`, so it could never fail. It now
asserts for real, across the generation **and** the refit paths.

**One property worth stating, because it is deliberate:** population-dependence is a property of the
generated **function**, not of an individual column. A function computing one group statistic and two
row-local ratios has all three columns refitted. That is conservative and costs accuracy nothing — a
row-local column computes identically with or without a fit mask, since only the patched statistic
calls behave differently — and t11 asserts exactly that rather than assuming it.

### 5.3 What was deliberately NOT done

- **The acceptance rule is untouched.** `gain > 0`, as published. No noise threshold, no noise-based
  rejection. The §13.3.1 caveat remains a caveat to *read against*, not a filter.
- **Reasoning effort stays at `medium`.** Cost and runtime projections are rebuilt from measurement by
  `analyse_pilot.py` after the corrected run, not guessed now.
- **Run 1's artefacts are untouched.** The corrected pilot uses new tags — **`p1b`, `p2b`, `p3b`** —
  so `runs/p1/cA_MID_s` stays exactly as the interrupt left it.

## 5.4 Pilot run 2 (2026-12-20) — failed on its first call, $0.0000 billed

The corrected pilot was launched and **died before a single request left the process**:

```
ValueError: Streaming is required for operations that may take longer than 10 minutes.
```

**This one is mine, and it is a direct consequence of the fix for the truncation.** The SDK refuses a
**non-streaming** request whose `max_tokens` implies more than ten minutes of generation
(`_base_client.py:_calculate_nonstreaming_timeout`):

```python
expected_time = 3600 * max_tokens / 128_000
if expected_time > 600:          # ten minutes
    raise ValueError('Streaming is required ...')
```

so the non-streaming ceiling is **`max_tokens = 21,333`**, and raising it to 24,000 crossed it. The
check is client-side, which is why **$0.0000 over 0 calls** was billed and why the escalation fired
after exactly 3 consecutive failures per agent-round, as designed.

**Fixed by streaming**, not by backing `max_tokens` down to 21,333. `client.messages.stream(...)` with
`get_final_message()` returns the same assembled `Message`, so usage, `stop_reason` and content
handling are unchanged — and it removes both the ceiling and the risk of a request timing out
mid-flight on a run meant to proceed unattended for hours.

### The structural blind spot this exposed, and how it is now closed

**133 passing assertions could not catch a one-line configuration error**, because every offline test
drives the adapter through `mock_responder`, which never constructs the Anthropic client. The live
request shape was the one thing the battery had no opinion about.

`t12_request_shape.py` closes that. It builds the **real** `anthropic.Anthropic` client with a dummy
key and an `httpx2` transport that **raises instead of connecting**, so every client-side path —
parameter validation, the streaming decision, serialisation — runs exactly as in production and
nothing leaves the process. It asserts that our actual request reaches the wire, that it is a
streaming request, that it carries `max_tokens=24000` and `output_config.effort`, that **no
`temperature`** is sent, that the user message is non-empty, and that **the key appears in a header
and nowhere in the body**. No key is requested and no call is made.

It also asserts the ceiling arithmetic directly, so if a future SDK moves the threshold the test says
so rather than the pilot discovering it.

### Two smaller repairs from the same run

| | defect | note |
|---|---|---|
| 22 | **Six `FileNotFoundError` tracebacks buried the real error.** Upstream's `AgentMemory.__del__` calls `save_memory()`, which opens the RELATIVE path `mem/<n>_<agent>_memory.json`; the agents were collected after the cwd had been restored | harmless — Python ignores exceptions in `__del__` — but it printed a wall of noise over the one line that mattered. `gc.collect()` now runs **inside** the run directory before the cwd is restored |
| 23 | **A failed stage blocked its own retry.** `run_directory_empty` is right to exist, but run 2 left a directory behind having spent nothing | `prepare_run_dir.py` **archives** a FAILED run that cost $0.00 (moves, never deletes) and **REFUSES** one that completed or that spent money. Verified: `p1b` archivable, `p1` refused — *"holds a FAILED run that still SPENT MONEY ($0.1725 over 49 calls); that record is evidence"* |

## 5.5 The 09:03 relaunch — blocked by my own fix, $0.0000

The relaunch got no further than the readiness block:

```
  P1  classification_A/MID/single
       a previous FAILED run is here and it cost nothing ($0.0000, 0 calls)
       (report only; pass --apply to move it)
     startup assertions: 11 checks, 1 failed
        FAILED run_directory_empty
     aborting: startup assertions must pass before any call.
  P1 is NOT ready (exit 2). Nothing was spent and no key was requested.
```

**Defect 24 — the fix for 23 was wired in the wrong order.** The readiness pass ran
`prepare_run_dir.py` *without* `--apply`, so it reported the stale `p1b` directory and then the dry
run aborted on the very directory the paid path was about to archive. Nothing was spent, but the
launch could not proceed at all.

The repair is a **separate throwaway tag for the dry run**. It creates a run directory, stages
prompts, asserts and deletes it again, and its assertions are tag-independent — so it proves what it
needs to prove without ever consulting the real directory. `prepare_run_dir.py --apply` now runs
*only* on the paid path, immediately before the stage, and report-only mode is genuinely side-effect
free.

**Defect 25 — the first form of that repair broke MAX_PATH.** Tag `<tag>_dry` added four characters
and took the longest upstream write to exactly 260:

```
FAILED upstream_relative_paths_within_max_path: longest upstream write is 260 characters
```

The dry tag is now **`dry`** — the same length as `p1b`, so the path budget is unchanged. Verified:
all three stages report `startup assertions: 11 checks, 0 failed` and `DRY RUN: the run is ready`,
with `p1b`'s stale directory still in place and merely reported.

This is the third time the project's 174-character depth has decided an implementation detail, and
the first time a *fix* caused it. It is also why `prepare_run_dir.py` now prints `runs/p1b/cA_MID_s`
rather than an absolute path: piped through PowerShell, the Hebrew directory name came back as
console line-noise.

`t13_run_dir_reuse.py` (**22 assertions**) pins the decision rule, since this tooling is the only
thing in the project that moves a directory and it now gates every paid stage. It builds each case in
a temporary tree — nothing under the real `runs/` is touched — and asserts that **five** situations
are refused with the directory left exactly where it is (a completed run; a FAILED run that spent
money; a FAILED run with $0 but calls recorded; a non-empty directory with no manifest; an unparseable
manifest), that the **one** archivable case is *moved and still holds its manifest*, and that
report-only mode changes nothing.

**Defect 26 — the archives would have been read as results.** `analyse_pilot.py` loads any directory
under a tag that carries a `manifest.json`, and an archived `<cell>__failed_<timestamp>` keeps its
manifest. A cell would have appeared **twice** in the pilot's findings: once as its real run and once
as a $0 failure. The loader now skips `__failed_` directories and says so. Demonstrated rather than
asserted — `p1b` was temporarily renamed to the archive form, the analyser reported
`[archive] ignoring p1b/cA_MID_s__failed_TESTONLY` and counted only `p1`, and it was renamed back.

This one would not have broken a run. It would have broken the **analysis the runs exist to produce**,
which is worse: a wrong number that looks like a result.

## 6. What has not been done

- **No paid call has been made by me**, before this investigation or during it.
- **The pilot has not been restarted.** P1 is incomplete (round 1 of 4); P2 and P3 never started.
- **The 32 production runs and downstream feature selection remain out of scope**, per the brief.
- `runs/p1/cA_MID_s` is preserved exactly as the interrupt left it. The corrections apply to the next
  run; they do not rewrite this one.

A re-run of the pilot starts from the beginning — there is no resumption, by design. At the revised
rate that is roughly **$0.55 and 1.5–2 hours** for all three stages.
