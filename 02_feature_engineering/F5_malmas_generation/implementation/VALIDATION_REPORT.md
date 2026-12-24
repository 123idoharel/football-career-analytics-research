# Technical validation — what was tested, what broke, what remains

**Offline battery. Reproduce with:**

```
python -X utf8 -I implementation/tests/run_all.py
```

**RESULT — 16 scripts, 386 assertions, 0 failed, 478 s, RUN WHOLE.** (2026-12-21, v3.6 — three
rounds, six agents, a ten-candidate budget and a 10,000-row internal sample. Continuing from `p2d`;
P1/`p1d` completed and is preserved.)

v3.6 adds 65: **`t18` (55, new)** — the approved settings, the prioritisation instruction on every
agent prompt, the cap applied before evaluation in the agent's own order, the overflow record naming
every feature set aside, pass-through with no minimum, and **section F: live startup refuses a staged
prompt that lacks the budget**, verified by stripping it from each of two prompts in turn and by
deleting one, with the gate proven absent from the overridable set. **`t13` +4** pins the launcher's
per-stage values (three rounds and all six agents on every remaining stage). `t15`, `t10` and `t16`
were corrected for the new prompt reality rather than extended.

**RESULT — 15 scripts, 321 assertions, 0 failed, 602 s.** (2026-12-21, v3.5.)

v3.5 adds 28: **`t17` (26, new)** reproduces P1's parquet failure and holds the identifier repair to
three promises — nothing distinct dropped, order-independent identifiers, consolidation recorded —
across agents and rounds; **`t13` +2**, rewritten because `p1d` now exists *on purpose*: it asserts
every existing stage tag belongs to a completed PAID run rather than scratch, that a tag is still
free, and that the launcher can skip what is done.

**RESULT — 14 scripts, 293 assertions, 0 failed, 618 s.** (2026-12-20, v3.4 configuration.)

v3.4 adds 10: **`t03` +5** for the isolated subprocess path, which used to run generated code with the
full builtins and now shares one namespace builder with the in-process path; **`t04` +5** for the
pilot evidence columns, which must exist, be finite, separate signal from noise, and leave the
approved `gain > 0` rule untouched.

Growth from 229: **`t16` (new, 38)** drives the effective configuration from the command line to the
bound SDK request and a real estimator; **`t03` (+10)** adds the sandbox escape routes that were found
open by measurement. Both exist because of defects that 229 passing assertions could not see.

This is the first whole-battery pass since `t13` was added, and it covers every change in the approved
optimisation package: the compacted payload across all 32 cells (`t08`), the edited prompts through a
real `stage_prompts()` call (`t10`), parallel fitting against the population instrumentation (`t14`),
the truncation economics (`t15`), and the whole loop against unmodified upstream under the new
configuration (`t02`, 489 s).

| script | assertions | s | script | assertions | s |
|---|---|---|---|---|---|
| `t01_bindings` | 14 | 19 | `t12_request_shape` | 12 | 15 |
| `t03_sandbox_battery` | 12 | 16 | `t11_population_split` | 17 | 20 |
| `t04_evaluator` | 7 | 112 | **`t14_parallel_population_safety`** | **11** | 40 |
| `t05_test_stub_and_budget` | 7 | 41 | **`t15_truncation_economics`** | **31** | 11 |
| `t08_schema_and_split` | 3 | 23 | `t10_live_integration_defects` | 31 | 10 |
| `t06_recovery` | 21 | 52 | `t02_offline_end_to_end` | 24 | 916 |
| **`t13_run_dir_reuse`** | **39** | 3 | | | |

**The run before this one failed, and the failure was the useful kind.** `t10` asserted that *"the
seven unchanged prompts have identical digests"* — true until the approved package legitimately changed
three more. The assertion was **tightened rather than relaxed**: it now names the four prompts this run
is entitled to change (`codegeneration.txt` plus the three per-field agents), requires the other four to
be byte-identical to upstream, and additionally checks that the run records *which* agents lost the
mandate and that `feature_count_cap` is null. A prompt changing for any other reason still fails.

**`t16` exists because the battery was structurally blind** (defects 34-35). A paid run executed at
`effort=medium` while `RunConfig`, the adapter default and the launcher banner all said `low`: an
argparse default in `run_malmas.py` overrode the approved value, and **not one of the 229 assertions
ever executed `main(argv)`**. Every test built its object directly, with the right value, so none
could discover that production built it with a different one. `t16` therefore asserts the general
rule -- *no argparse default may shadow a RunConfig field* -- and it immediately caught four more
flags doing it. It also reads the approved parameters off the **bound request** and a **real
estimator instance**, never off a default.

**`t03` grew by 10 for the sandbox** (defects 36-38). Each payload is one that was measured REACHING
through the restricted path before the fix: `pd.read_csv`, `pd.read_pickle`, `df.to_csv`, `np.load`,
a computed `"__cla"+"ss__"` walk that found `Popen`, the re-imported-pandas route and
`from pandas import read_csv`. Two assertions guard the other direction -- `dtype=object` runs again,
and ordinary feature code is untouched.

**`t13` grew to 39 assertions for the launcher's readiness block** (defect 32). Eleven of them are
source-level checks on `run_pilot.ps1`: that each exit code is captured into its own variable before
anything can overwrite it, that a refused run directory is recorded rather than printed and forgotten,
that the ready verdict is guarded by both an empty problem list *and* a stage count, and that the three
tags are distinct, three characters long, and do not reuse an existing run directory. Source-level is
the right strength: the battery is Python and cannot drive PowerShell, but this is the one block that
decides whether any money is spent, and it must not regress unnoticed.

**One coverage gap, stated plainly.** `analyse_pilot.py` is not exercised by the battery. It was run
directly against both paid runs instead: it ignores the `__failed_` archive, reports the truncation
count, and now reads the authoritative `$0.2962` rather than the manifests' stale `$0.2761`.

<details>
<summary>The earlier partial runs, and why the whole-battery rule exists</summary>

**10 scripts, 145 assertions, 0 failed, ~762 s** (2026-12-20, after pilot runs 1 and 2), then
**10 of 11 scripts, 143 assertions, 0 failed, 612 s** (`--skip t02`, 12:22), with
`t02_offline_end_to_end.py` NOT run.

The machine would not carry it. Two attempts at the whole battery failed for the same environmental
reason, not a test one: the first was killed by the host for system memory pressure, and the second
was still in round 1 of `t02` after 28 minutes -- 5.5 minutes per generated definition against 11
seconds in the morning's run, a **30x** slowdown, at **88% memory load with 1.53 GB free of 13.55
GB**. The ten that did run took 612 s against a ~102 s baseline, so the degradation was general and
not specific to `t02`. That gap is now closed by the 841 s run above.

`run_all.py` grew `--skip` / `--only` at that point. A selected run prints `[PARTIAL SELECTION]`, names
what it left out, and writes to `offline_validation_summary_partial.csv` and
`offline_validation_transcript_partial.txt` -- separate files, so a partial run can never overwrite
the record of the last whole battery, which is the number this report cites.

</details>

Machine-readable in `reports/offline_validation_summary.csv`; full output in
`reports/offline_validation_transcript.txt`.

---

## 1. The battery against the brief's nine requirements

| brief §4 requires | test | verdict |
|---|---|---|
| correct use of the original MALMAS components and the approved adapters | `t01`, `t02` | **8 of 8 bindings** resolve to our objects in all 32 cells; 21 upstream files byte-identical to the recorded manifest; a 2-round run completes **against unmodified upstream** |
| correct loading of all 32 datasets and their input permissions | `t01`, `t08` | 32 cells × 11 startup assertions, **0 failures**; across all 32 cells the input boundary **reproduces `predictive_inputs` exactly** — 0 prohibited, 0 target, 0 identity column readable |
| complete exclusion of test information during generation and evaluation | `t02`, `t05`, `t08` | **12 of 12** test-frame calls short-circuited, generated code **never executed against test data**; the instrumented reader confirms **every payload statistic came from development rows** (age mean 26.865379 on development vs 26.863527 on all rows); no forbidden column name appears in any of the 32 payloads, as a key or in free text |
| correct multi-target evaluation with differing availability | `t04` | per-target row sets are **not** intersected (N=1200 / 1200 / 656 on the three synthetic horizons); the aggregate is the equal-weight mean of the per-target vector; a planted hidden driver scores 0.407, its half-defined version 0.197, a redundant interaction 0.0015, pure noise −0.010 |
| historical-depth and missingness handling | `t03` | a 5-slot adaptive reduction is admitted with `min_slots_required = 1`; NaN is preserved, never filled |
| reproducible materialization | `t02` | 12 definitions written with full provenance; the manifest records dataset digests, prompt digests, fold seed, sample seed and the complete configuration |
| secure execution and credential isolation | `t01`, `t03` | `openai` is a tripwire that **raises on contact** — the proof no OpenAI client is ever constructed; the sandbox refuses `os`, `sys`, `subprocess`, file and network access; a non-terminating candidate is killed at 10.0 s in an isolated process |
| correct recording of definitions, gains, prompts, dependencies and provenance | `t02` | every candidate record carries its per-target gains and row counts, logic, transform, base columns, **the columns it actually read at runtime**, `min_slots_required`, cross-row primitives, `reads_retrospective_input`, agent scope, round and configuration |
| reliable termination and recovery | `t05`, `t06` | a budget of 1 call per agent-round abandons the agent-rounds **cleanly** and the run still completes and writes its manifest. A run **killed mid-flight** still writes a partial manifest marked `status: "FAILED"`, its candidates and its full provenance, and **re-raises** so it is never reported as a success. A **persistent** API failure stops the run after 3 consecutive failures per agent-round instead of spinning forever |

## 2. The leakage argument, stated plainly

Three independent mechanisms, each verified:

1. **The test rows are never loaded.** `Cell.development()` is the only reader, and it filters
   `split == 'development'` inside the read. Test 8 instruments `pandas.read_parquet` itself and
   confirms no other path exists.
2. **The target is never offered to generated code.** Upstream's contract requires a target column, so
   a designated placeholder is passed and upstream drops it before the frame reaches the agent. Test 2
   measured the 96 columns actually offered across 12 generation calls: **the real target is not among
   them, and neither is the placeholder.**
3. **The test frame carries the schema and no observation.** Generated code is short-circuited against
   it rather than executed, so a candidate's gain cannot depend on anything in the test split. Test 5
   demonstrates this with a candidate that *would* have raised on a degenerate frame.

## 3. Defects found, and what each would have cost

Nine, written up in `IMPLEMENTATION_NOTES.md` §6. **Four would not have failed cleanly in a paid run:**

| | defect | consequence had it reached the pilot |
|---|---|---|
| 1 | the call scope was a shared mutable attribute across six concurrent coroutines | every per-agent measurement silently wrong — **pilot question 6 would have reported garbage** |
| 2 | memory calls consumed the generation budget | premature budget exhaustion, misread as a model problem |
| 8 | the ε-guard could never fire, then divided by zero | **an opaque crash mid-run** on any fold where a target is constant |
| 9 | the per-agent-round cap was applied to the global summary, outside W1's reach | **the whole run dies at exactly the moment a cap is reached** |

## 3b. Two more defects, found after the first report was written — [BOTH FIXED]

| | defect | consequence had it reached the pilot |
|---|---|---|
| 10 | **A persistent API failure made the run spin instead of failing.** Upstream's `while True: except Exception: continue` swallows an ordinary exception from a generation call, and the adapter raised one | **An unattended run would hang indefinitely** on a rejected key, an unresolvable model or an exhausted quota, reporting nothing. No money is lost — a rejected request is not billed — but the night is |
| 11 | **Concurrent appends tore a log record.** Six agent coroutines append the JSONL logs from different threads via `asyncio.to_thread`; `open(..., 'a')` then `write()` is not atomic as a unit | **The spend record itself becomes unreadable.** Line 8 of `api_calls.jsonl` was a bare `false}` — the tail of a split record, 32 lines where 31 belonged. That file is the one artefact meant to survive any failure |

**10** is fixed by counting **consecutive** failures per agent-round and escalating after three to
`PersistentApiFailure`, a `BaseException` subclass upstream cannot catch. **Any success clears the
counter**, so transient 429s and 500s still get upstream's retry. The total cost of a persistent failure
is bounded at `agents × 3` = **18 rejected requests**, measured.

**11** is fixed by routing all three JSONL writers through one `append_jsonl()` guarded by a
process-wide `threading.Lock`, which serialises and flushes each append.

Both are worth stating plainly, because of *how* they were found.

**10 was found because the test was written to hang**, not because the code was read. The earlier
analysis had flagged the same upstream loop as a hazard for a `temperature` 400 and closed that specific
route; it had not generalised the finding to *every* ordinary exception on the generation path.

**11 was found only under load.** Its test passed twice when run alone, and tore only when the full
battery had five other Python processes competing for CPU. Together with defect 1 — the shared mutable
call scope — that makes **two of eleven defects that a single-test run would have reported clean**. The
battery is therefore always run whole, under contention, and both `t02` and `t06_recovery` now assert
that every line of every log parses as one complete JSON object.


## 3c. Four more defects, found by the FIRST PAID RUN — [ALL FIXED]

Pilot run 1 (`runs/p1/cA_MID_s`, 2026-12-20) was stopped by the user at 10.6 minutes having spent
$0.1725 and evaluated 30 candidates. Full analysis in `PILOT_RUN_01_DIAGNOSIS.md`. It exposed four
defects that **no offline test could have found**, because mocked responses have no thinking budget
and never write unexpected code shapes.

| | defect | consequence |
|---|---|---|
| 12 | **The entry point was taken to be the FIRST top-level function.** The model writes helpers (`_missing_cols`, `_get_series`) above it, so the helper was called with the DataFrame | **6 of 18 real definitions resolved to a private helper.** Sound candidates discarded as broken, and the yield figures would have been wrong — the only one of these four that corrupts results rather than wasting money |
| 13 | An empty user message was forwarded to the API | 7 billable round-trips that could not succeed |
| 14 | An empty response was returned as `''` | the emptiness surfaced as a 400 on the *next* call, hiding the real cause |
| 15 | The sandbox's restrictions were never stated to the model | `import warnings` rejected 6 times across 4 agents — correct refusals, avoidable waste |

**12** is fixed by taking the last *public* one-argument function, accepting a private one only if it
is the last defined, and **rejecting** a candidate with no conforming entry point instead of falling
through to a helper. Validated by replay against all 18 real definitions.

**15** is fixed by appending an execution contract to upstream's code prompt. It **relaxes nothing**:
the import whitelist is unchanged, `import warnings` is still rejected, only `codegeneration.txt` is
touched, and `prompt_digests.json` now records upstream-as-published and as-sent separately.

**The root cause of most of the console noise was none of these.** `max_tokens` is shared between
thinking and text; at 8,000, adaptive thinking at `effort=medium` took **78% of the output budget**,
truncating 22 of 24 generation calls mid-JSON and leaving 8 with no text at all. Raised to 24,000.

## 3d. Plan §10.4 implemented, and three further defects — [2026-12-20, round 2]

Run 1 answered pilot question 7b (12 of 30 candidates computed a statistic over other rows), which
made the fit/apply split a requirement. `malmas_adapter/population.py` implements it for the three
primitives actually observed and refuses to guess about any other.

| property | how it was verified |
|---|---|
| **no fit mask changes nothing** | output **bit-identical** to unpatched pandas; a single-row candidate records no population use and is unaffected even when a mask is passed |
| **a held-out row cannot leak** | all **6** population-dependent definitions from run 1, on the real 553-row frame, are invariant when every held-out row's measured quantities are **multiplied by 1000** |
| **the test is not vacuous** | the same perturbation **does** move fitted rows when the split is off — asserted as a contrast, not assumed |
| **an unseen group is not invented** | a group with no fitted rows yields **NaN** |
| **an uncovered primitive is not guessed at** | `qcut` and an ungrouped `rank()` without `pct` are recorded in `population_uncovered`, still flagged population-dependent, and **not** refitted |
| **§10.4's cost claim** | **133 ms per cross-row candidate** for all five refits — **4% of one model fit**; no additional model fits |

Three defects surfaced while building it:

| | defect | note |
|---|---|---|
| 16 | **`exec` used separate globals and locals**, so an entry point could not see its own helpers or module constants | **Latent behind defect 12.** While the *first* function was being called, a helper rarely needed siblings; correcting the entry point exposed it on **7 of 18** real definitions |
| 17 | a truncated response (`stop_reason == 'max_tokens'`) was passed to the next agent | an INCOMPLETE answer is not a malformed one, and upstream's repair prompt never says so. Now `TruncatedResponse` |
| 18 | **the sandbox never enforced the builtins T3 described** — `exec` always supplied the full builtins, so the import whitelist stopped `import os` but not `__import__('os')`, `open`, `eval`, `compile` or `globals` | **Pre-existing, not introduced.** Found by checking whether the execution contract I had just written was true. Closed rather than un-claimed; **17 of 18** real definitions run unchanged under the restriction |

## 3e. Pilot run 2, and the blind spot it exposed — [2026-12-20]

Run 2 died on its **first call** for **$0.0000 over 0 calls**:
`ValueError: Streaming is required for operations that may take longer than 10 minutes`. The SDK
refuses a non-streaming request above `max_tokens = 21,333`
(`expected_time = 3600 * max_tokens / 128_000 > 600 s`), and the fix for run 1's truncation had raised
it to 24,000. Fixed by **streaming** rather than by lowering `max_tokens`: it removes the ceiling and
the mid-flight timeout risk on a multi-hour unattended run.

**The finding that outlasts the bug: 133 passing assertions could not catch a one-line configuration
error.** Every other offline test drives the adapter through `mock_responder`, which never constructs
the Anthropic client, so the live request shape was the one thing the battery had no opinion about.

`t12_request_shape.py` closes it, and stays free and offline: the **real** `anthropic.Anthropic`
client, a dummy key, and an **`httpx2`** transport that raises instead of connecting — so every
client-side path runs exactly as in production and nothing leaves the process.

| it asserts | |
|---|---|
| the arithmetic | the non-streaming ceiling is 21,333 and our `max_tokens` exceeds it, so a future SDK change is reported rather than discovered by a paid run |
| `messages.create` is refused at this size | and **nothing is sent** when it is |
| our actual request **reaches the wire** | via `WireReached`, raised by the transport |
| it is a **streaming** request | `"stream":true` in the body |
| the parameters | `max_tokens=24000`, `output_config.effort`, **no `budget_tokens`**, **no `temperature`** (§12.8.1 option A) |
| the user message is non-empty | defect 13 |
| **the key is a header and appears nowhere in the body** | |

Two smaller repairs from the same run: **22** — `gc.collect()` now runs inside the run directory
before the cwd is restored, so upstream's `AgentMemory.__del__` no longer prints six ignored
`FileNotFoundError` tracebacks over the real error. **23** — `prepare_run_dir.py` archives a FAILED
run that cost $0.00 (moves, never deletes) and **refuses** one that completed or spent money, so a
free failure no longer blocks its own retry while a paid record is never disturbed.

## 3f. The v3.2 optimisation package, and five more defects — [2026-12-20, round 3]

Two new scripts were written for the approved package, both answering a question the brief put directly.

**`t14_parallel_population_safety.py` — 11 assertions.** *"Prove that concurrent evaluations cannot
contaminate each other's reference populations."* The proof is structural: `population.install()`'s
pandas patches are inert unless a recorder is set on `population._local`, a `threading.local`, and that
recorder is set only inside `population_scope(...)`, which the adapter enters **on the calling thread**
while materialising each fold's column — strictly before any fit begins. A fit worker therefore never
executes candidate code and never holds a recorder.

The file does not rest on that argument. It installs a **tripwire inside the model factory**, so it
reports what the workers actually held while five fits were in flight: **0 of 5** had a recorder, the
calling thread's own recorder logged **no calls and no uncovered primitives**, a sibling thread saw
nothing, and parallel matched sequential **bit-identically at `atol=0`** both with and without plan 10.4
per-fold columns. A future change that moves candidate execution into a worker fails this test.

It also proves the agreement is not vacuous. Swapping two folds' per-fold frames **does** change the
result, so the columns demonstrably reach the model — see defect 29 for why that assertion is there.

**`t15_truncation_economics.py` — 31 assertions.** *"Prevention of repeatedly paying for the same
unsuccessful request."* A real truncation is produced through the streaming path, so the digest that
suppresses the repeat is recorded by the **live** code rather than seeded by the test. The truncating
call is billed once — unavoidable — and then **eight identical repeats cost $0.000000** and escalate to
`PersistentApiFailure` instead of looping. A changed prompt still goes through. The same file asserts
that the per-field mandate is gone from exactly three prompts, that the other five are **byte-identical
to upstream**, that the replacement imposes no feature count, and that a prompt whose upstream text has
changed is reported rather than edited on a guess.

`t13` grew from 22 to **28 assertions** for defect 31.

**Five further defects, all mine** (27–31 in the implementation notes): the compaction figure was −22%
and not the −37% I had projected; `population_refits` was declared twice; t14's contrast case first
passed vacuously because a fold-constant column is ignored by XGBoost; `GetProcessMemoryInfo` returned
0 MB for every reading without `argtypes`; and **the manifest under-reports spend, which
`prepare_run_dir.py` was trusting** — `p1`'s manifest says 49 calls / $0.172544 while its own call log
holds 53 / $0.192608, so a run interrupted before its first snapshot would have been archived as free.

**What these tests do NOT establish.** Nothing here shows that truncation has stopped. The cause is
identified by measurement and the fix addresses that cause, but the volume of text a model returns
cannot be asserted offline. Likewise the effect of `effort=low` on feature quality. Both are the
revised pilot's work, and are listed as open in `REVISED_CONFIGURATION.md` §5.

## 4. Two upstream behaviours that combine into a hang — [FLAG]

Upstream's generation loop is `while True:` with `except Exception: continue` and no retry ceiling.
Separately, `claude-haiku-5-5` **rejects a non-default `temperature` with HTTP 400**. A 400 on every
code-generation call would therefore be swallowed and the run would **hang rather than fail**.

Both ends are now closed: our adapter omits `temperature` by default, and the per-agent-round cap
raises a `BaseException` subclass that passes upstream's three `except Exception` handlers. But the
model-parameter decision itself is yours — plan §12.8.1, options A and B.

## 5. Limitations that remain

1. **The live model has now been exercised once, for 10.6 minutes.** It immediately produced four
   defects the mocked battery could not reach (§3c) — which is the clearest available evidence that
   offline validation, however green, does not substitute for a paid pilot. The corrected code has
   **not** been exercised against the live model.
2. **The record/replay shim (plan §10.4) is not implemented, and is now KNOWN to be needed.** Pilot
   question 7b is answered: real candidates reach for population-relative statistics unprompted
   (`_tier_zscore`, `_tier_pct_rank`, `age_minus_tier_median`). This is no longer a hypothetical
   requirement and must be built before production.
3. **The runtime projection rests on one cell.** The end-to-end overhead was measured on two complete
   runs of the same 553-row cell (1.96× and 2.03×; the lower is used). The P3 benchmark exists to re-measure it at 20,000 rows; the 82.6-hour
   figure should be treated as an estimate with a stated basis until then.
4. **Timing noise is material.** Two identical Configuration-A/B fits on a `single` cell (where the two
   configurations are the same columns by construction) differed 1.63 s vs 2.59 s, so individual fit
   timings carry roughly ±50%. The A-vs-B ratios (4.2×, 6.1×) are large enough to survive that; the
   per-cell hour figures are not precise.
5. **Acceptance is permissive on small cells.** A planted pure-noise candidate scored a positive gain on
   the 553-row P1 cell and would have been accepted under `gain > 0`. That is the published rule, and it
   is preserved — but the pilot must read its acceptance rate against that fact. See plan §13.3.1.

---

## Final battery — 2026-12-21, after proposal A

    19 test scripts, 494 assertions passed, 0 failed    (860s)

| script | assertions | covers |
|---|---|---|
| t01_bindings | 14 | the eight bindings, upstream digests, 32-cell startup |
| t02_offline_end_to_end | 34 | the whole loop against unmodified upstream, mocked |
| t03_sandbox_battery | 27 | imports, boundary, validity, depth, timeout |
| t04_evaluator | 12 | gain evaluators, epsilon guard, folds in all 32 cells |
| t05_test_stub_and_budget | 7 | the test short-circuit and bounded termination |
| t06_recovery | 21 | a run that dies mid-flight still writes its record |
| t08_schema_and_split | 3 | the payload for all 32 cells; test rows never read |
| t10_live_integration_defects | 32 | the four defects the first PAID run exposed |
| t11_population_split | 19 | the fit/apply split; refusal over pooling |
| t12_request_shape | 12 | the request, against the real SDK, no call |
| t13_run_dir_reuse | 46 | what the launcher archives and what it refuses |
| t14_parallel_population_safety | 11 | parallel fits cannot contaminate a fold reference |
| t15_truncation_economics | 32 | no identical request paid for twice; prompt policy |
| t16_effective_config | 38 | the effective configuration, launcher to SDK |
| t17_duplicate_names | 26 | duplicate feature names across agents and rounds |
| t18_candidate_budget | 55 | the 10-candidate budget, order, overflow record |
| t19_analysis_script | 30 | analyse_pilot.py itself |
| t20_population_sandbox_provenance | 41 | leakage-free population ops, blocklist, provenance |
| t21_column_names_and_keys | 34 | proposal A, per-feature inputs, join keys |

Two assertions were corrected rather than the code, because each encoded
behaviour that was deliberately changed:

* `t11` asserted that a bare `.rank()` is *recorded as uncovered* — the
  leaking behaviour the test was meant to catch. It now asserts the rank is
  replayed against the fit rows, and that a non-average tie rule refuses.
* `t13` asserted "at least one stage tag is still free to run", which encoded
  a pilot in progress. All three tags now exist and all three were paid for.

### End-to-end, beyond the battery

| check | result |
|---|---|
| features rebuilt on the complete development populations | **88 / 88** |
| degenerate (all-null or constant) after rebuild | **0** |
| rebuild identical to the pilot's own parquet | **88 / 88** |
| persisted features refused under a real fold mask | **0** |
| persisted features whose fold values were leaked | **0** |
| matrices carrying a verified unique join key | **2 / 2** |
| `exact_columns` equals the permitted input set | **32 / 32 cells** |

No paid API call was made in this round.

---

## Battery after checkpointing — 2026-12-21

    20 test scripts, 536 assertions passed, 0 failed    (791s)

Added since the previous run:

| script | assertions | covers |
|---|---|---|
| t22_checkpoint_and_resume | 38 | per-cell and per-round checkpoints, integrity, resume, the launcher |
| t02_offline_end_to_end | 38 (was 34) | +4: the round checkpoint firing at the REAL round boundary, and the completion marker verifying |

Two defects in the checkpointing itself, found by those assertions rather
than by inspection:

* `mark_complete` digested `manifest.json` and the manifest was then
  rewritten, leaving a stale digest so `is_complete` could never pass on a
  run it had just completed. The manifest is now finalised first.
* the feature-selection-ready matrix existed only in a standalone script
  hard-coded to the two pilot runs. Each cell now exports its own, with the
  join keys inside the parquet and named in the manifest as identity columns
  to exclude.

### Production readiness, measured

| check | result |
|---|---|
| cells enumerated by `production_plan.py` | **32** |
| cells complete / paid for so far | **0 / $0.0000** |
| longest projected upstream path | **229 of 260 characters** |
| launcher hard-codes a cell | **no** — it reads `--remaining` |
| launcher runs the battery before asking for a key | **yes** |
| launcher touches `ANTHROPIC_API_KEY` | **no** |
