# MALMAS integration — implementation notes

**2026-12-19 · `stage_03_advanced/implementation/` · status: implemented, offline validation in progress, NO paid API call made.**

This is the paper's record of *what was built, why each adaptation was necessary, how it relates to the
original MALMAS, and what was verified*. It is written to be read beside
[`../MALMAS_IMPLEMENTATION_PLAN.md`](../MALMAS_IMPLEMENTATION_PLAN.md), which holds the methodology and
the approved decisions; this file holds the engineering.

> **Scope boundary.** Implementation, offline validation and the pilot only. **The 32 production
> feature-generation runs and all downstream feature selection are out of scope** until the pilot's
> findings are approved.

---

## 1. What exists

```
stage_03_advanced/
  implementation/
    run_malmas.py              the standalone runner (the only entry point)
    malmas_adapter/
      paths.py                 every path resolved once, from this file's location
      roles.py                 the input boundary: rules 1 and 2, from the shared registry
      cells.py                 the 32 cells, populations, folds, the approved sampling
      schema.py                the prompt payload: description / enrich / task description
      evaluation.py            the substituted gain evaluators (M1-M4, M10)
      sandbox.py               safe execution, guards, provenance, the test short-circuit
      llm.py                   the Claude client, credential isolation, budgets (T2, T4)
      adapter.py               the six substitutions across eight bindings, and W1
      persistence.py           definitions, candidates, events, prompts, manifest (T5)
      config.py                one dataclass holding every approved parameter
    tests/                     the offline validation battery
    reports/                   measurements produced by the tests
  runs/<tag>/<short cell>/     one isolated run directory per cell (T6)
```

Upstream MALMAS is **not** in this tree. It is cloned out of tree, read-only, at commit
`241c40578e659a3cc9100ec733e750db45dfc2ed`, and **all 21 files verified byte-identical** to
`../reference/MALMAS_SOURCE_MANIFEST.md` before every run. Default location
`~/malmas_upstream`, overridable with `MALMAS_UPSTREAM`; a checkout inside the project tree is refused.

---

## 2. How this relates to the original MALMAS

### 2.1 Upstream runs unmodified

Not one upstream byte is edited. Six of its functions are **rebound** at import time. Because
`main_func.py` declares no `__all__` and both `pipeline.py` and `memory.py` do
`from .main_func import *`, each name exists as a separate copy in every module that imported it — so
six functions need **eight bindings**. `router.py` re-imports `generate_response` from `.main_func` at
*call* time, so the `main_func` binding covers the Router without one of its own.

| # | substituted function | bound in | carries |
|---:|---|---|---|
| 1 | `generate_response` | `main_func`, `pipeline`, `memory` | T2 Claude client, per-call logging, T4 the budget |
| 2 | `extract_and_execute_function` | `pipeline` | T3 sandbox, M7 guards, M8 depth, provenance, the test short-circuit |
| 3 | `evaluate_new_feature_gain_cv_cls` | `pipeline` | M1, M2, M3, M10 |
| 4 | `evaluate_new_feature_gain_cv` | `pipeline` | M1, M2, M3, M4, M10 |
| 5 | `persist_top_features_and_update_description` | `pipeline` | M5, M6, baseline growth |
| 6 | `get_xgboost_feature_importance` | `pipeline` | M1, M10 |
| W1 | `run_agent_task` — **a wrapper, not a substitution** | `pipeline` | awaits the original; catches exactly one exception class |

Everything else is upstream's and runs as published: the six agent prompts byte-for-byte, the Router and
its capability exclusions, the five memory stores, the feedback-into-prompt mechanism, the round
structure, the accepted-versus-persisted distinction, and — the load-bearing one — the acceptance rule
`is_effective = gain > 0`, with no threshold and no ranking cut.

### 2.2 One deliberate choice of entry point

The run enters at **`memory_aware_pipeline_async`**, upstream's generation loop, *not* at
`MALMAS_random_experiments_async`. The outer wrapper scores the finished representation on `df_test`
with `test_Classifier` (`pipeline.py:139–146`). **This stage produces features, not model results, and
must not touch the test split**, so the wrapper is not used. Everything inside the generation loop is
upstream's, unchanged.

### 2.3 Two upstream dependencies are stubbed, and the stub is the proof

`main_func.py` imports `openai` at module scope; `model_factory.py` imports `tabpfn`. Neither is
installed. Both are replaced by a module whose every attribute **raises on contact**:

- `openai` — substitution 1 routes every call to Claude, so an OpenAI client can never be constructed.
  If one ever were, substitution 1 is not bound and the run dies loudly. This turns "we did not call an
  OpenAI endpoint" from an assertion into a property of the process, and keeps an unused
  non-Anthropic dependency out of the project.
- `tabpfn` — an alternative internal model; `model_name` is `xgboost` throughout.

The internal model itself is **upstream's own `get_model()`**, configured through upstream's own
`set_params`, so the 500-tree, lr-0.02, depth-6 `hist` XGBoost of the paper is what fits every
candidate.

---

## 3. The adaptations, and why each was necessary

### 3.1 Methodological (M-series), all approved in the plan

| | what | the upstream behaviour it replaces | why it was unavoidable |
|---|---|---|---|
| **M1** | NaN preserved and routed natively by XGBoost | `preprocess_X` fills **every** numeric NaN with **0** | 0 is a meaningful value for a per-90 metric, and a structural season absence is not a zero. Filling destroys both distinctions at once |
| **M2** | `StratifiedGroupKFold(5)` on `pid`, fixed once per cell | `KFold(5, shuffle=True)` — ungrouped, unstratified | the multi cells carry 1.62–3.33 rows per player; ungrouped folds leak a player across the split |
| **M3** | per-target gains on each target's own valid rows, equal-weight mean | a single `target_column` | 112 target evaluations over 32 cells; market value's `y_3` is valid on 53.9%–63.0% of rows |
| **M4** | pooled **relative** RMSE improvement, ε-guarded | `nrmse = RMSE / mean(y)` | the targets are log ratios centred near zero whose mean **changes sign between settings**; a mean is not a scale for them |
| **M5** | the generation JSON joined back onto the gain frame | upstream reads `row.get('logic')` from a frame that never carries it | without it **every** persisted description reads `"No description available"` and every type reads `"unknown"` — see §5.3 |
| **M6** | `target_bin_avg` never enters the agent namespace | `enrich_field_info_for_local_pattern` injects a target-conditioned group mean | target leakage by construction. Satisfied structurally: we build `enrich_description` ourselves and upstream's enricher is never called |
| **M7** | input-boundary, season-provenance and dependency guards | none | the shared layer's class 2 and class 3 are readable-for-construction but not model inputs, and D15 withholds six class-3 columns by name |
| **M8** | `min_slots_required` inferred from **semantics**, not reach | none | a feature that reads all five slots but reduces over the observed ones requires **one**; judging by reach would reject exactly the adaptive features the method wants |
| **M9** | the historical objective stated in the task description | none | the slot axis is this study's structure, not upstream's; no formula is supplied and nothing is discouraged |
| **M10** | Configuration B as the evaluation baseline | baseline = the whole input frame | at depth 5 the baseline is 20.4%–21.7% of Configuration A, which is the difference between a feasible and an infeasible study |

### 3.2 Technical (T-series)

| | what | why |
|---|---|---|
| **T1** | upstream out of tree, read-only, digest-verified | fidelity, and no modified source is produced or redistributed |
| **T2** | Claude client with a full per-call record | upstream targets an OpenAI-compatible endpoint and records nothing |
| **T3** | allow-listed namespace (`pd`, `np`, `math` only); any other import is a **rejection**, not a dynamic import; an out-of-process path with a wall clock | upstream `exec`s model output in the host process **and dynamically imports whatever the model asked for** |
| **T4** | hard, terminating call and spend budgets | upstream's retry loop is unbounded — see §5.1 |
| **T5** | every prompt, response, candidate, gain, dependency and disposition written | upstream discards nearly all of it |
| **T6** | one isolated run directory per cell, asserted empty **before** anything is created in it | upstream's memory and CSV caches reload silently from the working directory |

---

## 4. Credential handling

Implemented exactly to the stated constraints. The key is **never** requested in conversation, never
hardcoded, never written to configuration, version control, a log, a manifest or any artefact, and
never printed.

| requirement | mechanism |
|---|---|
| a dedicated key, used only by MALMAS | `MALMAS_ANTHROPIC_API_KEY` — a **different name** from `ANTHROPIC_API_KEY`, which is never read, written or set |
| Claude Code's authentication and billing untouched | no Claude Code configuration is read or modified; a startup assertion fails the run if `ANTHROPIC_API_KEY` is set in the process |
| hidden prompt or process-scoped secret | the environment variable if present, otherwise `getpass` — no echo |
| passed explicitly to the client | `anthropic.Anthropic(api_key=...)`; the SDK's own environment fallback is never relied on |
| never stored or printed | held in a module-private variable; `__repr__` is overridden; the key is **popped from `os.environ` the moment it is read**, so no child process can inherit it |
| not exposed to generated code or its environment | generated code runs with a namespace of `pd`, `np`, `math`; any subprocess is launched with `scrubbed_env()`, which drops every variable whose name contains KEY, TOKEN, SECRET or PASSWORD |
| auditable without being recoverable | only `sha256(key)[:8]` is recorded, so two runs can be shown to have used the same key without the key being derivable |

**Budgets are hard and terminating**, never advisory: total calls, total spend, input tokens, output
tokens, and calls per agent-round. `--live` **refuses to start** without an explicit `--max-calls` and
`--max-spend-usd`.

---

## 5. What implementing this revealed about upstream

Each of these is a property of the published code, verified by reading it and by running it. They are
recorded because they are load-bearing for the paper's fidelity claims.

### 5.1 The unbounded retry loop is a hang, not a crash

`pipeline.py:208` opens `while True`. Inside it, upstream's own `generate_response`
(`main_func.py:306`) catches **every** exception, prints, and returns `None`; `pipeline.py:220` then
raises a plain `Exception`, which `pipeline.py:268` catches — and loops again. **A persistent API error
therefore produces an infinite silent loop, not a failure.** This is why T4's budget exception derives
from `BaseException` rather than `Exception`: it passes all three handlers untouched, exactly as
`KeyboardInterrupt` does, and is caught only by wrapper W1, which scopes the abandonment to a single
agent-round and lets the other five finish.

### 5.2 The test frame is executed during generation

`pipeline.py:239` runs the generated function against `df_test` **inside the same `try` block** as the
training call. A function that happens to fail on the test frame — a `qcut` on too few rows, a
`groupby` with one group — burns the three repair attempts and the candidate is discarded for a reason
that has nothing to do with its merit. Our wrapper hands upstream a **zero-row frame carrying the exact
cell schema** and **short-circuits**: it returns a correctly-named, correctly-indexed empty frame
**without executing the generated code at all**. Strictly stronger than upstream, and the count of
short-circuits is recorded per candidate.

### 5.3 Persisted feature descriptions are always empty upstream

`persist_top_features_and_update_description` reads `row.get("logic")` and `row.get("type")` from the
gain frame. Neither evaluator ever puts those columns in it. So upstream's long-term memory and schema
record **every** generated feature as `"No description available"` / `"unknown"`. M5 joins the
generation JSON back on by feature name and restores `logic`, `type`, `transform` and `base_columns`.

### 5.4 `nrmse` is undefined in practice on this study's targets

`RMSE / mean(y_true)`. Development means of `y_k = log(value at t+k / anchor)` run from +0.3120 to
−0.3089 and **change sign between the single and multi settings of the same position**. M4 replaces it.

### 5.5 `AgentMemory.__del__` writes on garbage collection

`memory.py:31` saves memory from `__del__`. At interpreter shutdown this fires after module globals are
torn down and raises `NameError: name 'open' is not defined`, printed as "Exception ignored". It is
**harmless** — `memory_aware_pipeline_async` has already called `save_memory()` explicitly — but it is
noise in every run log and is documented here so it is not mistaken for a defect of ours.

---

## 6. Defects found in OUR adapter during validation, and their fixes

Written out in full because the brief asks for discovered defects and corrections, and because **six of
the eleven would have corrupted or killed a paid run rather than failing cleanly**: 1, 2, 8, 9, 10 and
11. Each was found by a specific test, named in the third column.

Two of them — **1 and 11** — are concurrency defects that **passed when their own test was run alone**
and appeared only under load. That is the argument for running the whole battery, under contention,
rather than just the test covering the change in hand.

| # | defect | how it showed | fix | would it have been caught at pilot time? |
|---:|---|---|---|---|
| 1 | **The call scope was a shared mutable attribute.** Upstream gathers six agents concurrently and awaits each LLM call through `asyncio.to_thread`, so whichever coroutine ran last overwrote the scope | measured: **19 calls across six agents, 14 attributed to one agent**, which then tripped that agent's per-agent-round cap and aborted the whole run | scope moved to a `contextvars.ContextVar` set **inside** the coroutine; `asyncio.to_thread` copies the context into the worker thread. After the fix each agent shows exactly its own 3 calls | **No — it would have produced wrong numbers.** Pilot question 6 measures per-agent diversity and Router behaviour; every per-agent figure would have been garbage |
| 2 | **Memory calls consumed the generation budget.** The conceptual-summary calls were counted against the agent's generation allowance, and the *global* summary is made outside `run_agent_task` so W1 could not scope its abort | same run as #1 | calls are classified from their system prompt into generation / code / memory / router, and memory calls get their own budget scope | partly — it would have looked like a premature budget exhaustion |
| 3 | **Binding verification compared bound methods by identity.** A bound method is a new object on every attribute access, so `verify_bindings` always reported all three `generate_response` bindings as "not ours" | the first end-to-end run aborted on its own startup assertion | the substitution table is frozen once in `_substitutions()` and both install and verify read it | yes, immediately |
| 4 | **The run-directory-empty assertion ran after the directory was created**, so it could never pass | same | emptiness is captured before anything is created and carried into the assertion | yes |
| 5 | **The baseline was refit on every evaluator call** — upstream calls the evaluator once per agent-round, so 5 of every 15 model fits were recomputing an unchanged baseline | runtime profiling | baseline scores cached on the baseline column tuple, which `persist_top` invalidates automatically when it appends a feature. **Changes no result** | no — it would merely have cost a third more compute |
| 6 | **A zero spend ceiling blocked the mocked offline runs**, which cannot spend anything | the first fixed end-to-end run | `check_before(..., spend_possible=False)` on the mocked path | yes |
| 7 | **Windows MAX_PATH.** The project sits 174 characters deep and `LongPathsEnabled = 0` on this machine. Upstream writes `memory_files/<task>/<task_name>/<seed>/...` **relative** to the working directory, so it cannot use the extended-length form | `FileNotFoundError: [WinError 206]` | run outputs moved to `stage_03_advanced/runs/`, short cell codes (`cA_MID_s`), `cache_dir='mem'`, definition filenames capped; our own absolute writes go through an extended-length helper; **a startup assertion now computes the longest path upstream will write and fails if it reaches 260** | yes, but after wasting a live run |
| 8 | **The epsilon guard could never fire, and then divided by zero.** Plan §8.3 sets `eps = 1e-9 x sd(y_t)` and skips the gain when `RMSE_base < eps`. On a **degenerate** target `sd` is 0, so `eps` is 0, so a strict `<` is never true — and the very next line divides by a baseline RMSE that is also 0 | offline test 4, on a synthetic constant target: `ZeroDivisionError` | the guard now tests `sd <= 0 or RMSE_base <= eps`. The approved rule is unchanged; what was wrong was my encoding of it | **No.** It needs a target that is constant *within the scored rows of a fold* — rare, but `market_value` horizons and `destination_performance` metrics with heavy absence can produce it, and it would have killed the run mid-flight with an opaque traceback || 10 | **A persistent API failure made the run spin instead of failing.** Upstream's `while True: except Exception: continue` swallows an ordinary exception from a generation call, and the adapter raised one | writing offline test 6b: it raised a plain `RuntimeError` and **hung for twenty minutes** | consecutive failures counted per agent-round; after 3, escalate to `PersistentApiFailure`, a `BaseException` subclass. **Any success clears the counter**, so transient 429s and 500s still get upstream's retry | **No.** An unattended run would hang indefinitely on a rejected key or an exhausted quota and report nothing. A rejected request is not billed, so it costs the night, not the money |
| 9 | **The per-agent-round cap was applied to the global conceptual summary**, which upstream makes **outside** `run_agent_task` — so wrapper W1 could not scope the abort and the whole run died | offline test 6, deliberately setting the cap to 1 | the cap now applies only to generation and code calls, which is what it was for: bounding upstream's unbounded repair loop. Memory calls are structurally bounded (one per agent-round, one global per round) and still count against the **global** call and spend ceilings | **No — and this one is nasty.** It only appears when a cap is actually reached, which is exactly the moment you need the run to survive |
| 10 | **A persistent API failure made the run spin instead of failing.** Upstream's `while True: except Exception: continue` swallows an ordinary exception from a generation call, and the adapter raised one | writing offline test 6b: it raised a plain `RuntimeError` and **hung for twenty minutes** | consecutive failures counted per agent-round; after 3, escalate to `PersistentApiFailure`, a `BaseException` subclass. **Any success clears the counter**, so transient 429s and 500s still get upstream's retry | **No.** An unattended run would hang indefinitely on a rejected key or an exhausted quota and report nothing. A rejected request is not billed, so it costs the night, not the money |
| 11 | **Concurrent appends tore a log record.** Upstream gathers six agent coroutines and awaits each call through `asyncio.to_thread`, so the JSONL appenders run on several real threads; `open(..., 'a')` then `write()` is not atomic as a unit | the battery, under load: line 8 of `api_calls.jsonl` was a bare `false}`, the tail of a split record — 32 lines where 31 belonged. **The same test passed twice standalone** and only tore when five other Python processes competed for CPU | all three JSONL writers go through one `append_jsonl()` guarded by a process-wide `threading.Lock`, which serialises and flushes each append | **No — and this is the worst of the eleven.** `api_calls.jsonl` is the spend record. A torn line there corrupts the one artefact that is supposed to survive any failure, and it would have appeared only intermittently |
| 12 | **The entry point was taken to be the FIRST top-level function.** Upstream's own code prompt tells the model to check column existence first, so it writes helpers (`_missing_cols`, `_get_series`, `_to_numeric`) ABOVE the entry point | paid run 1: **6 of 18 accepted definitions** resolved to a private helper, which was then called with the DataFrame | the last PUBLIC one-argument function; a private one only if it is the last defined; otherwise a REJECTION with an actionable message, never a fall-through to a helper | **No — the only one of the live-run defects that corrupts results rather than wasting money.** Sound candidates were discarded as broken, so the yield figures would have been wrong |
| 13 | An empty user message was forwarded to the API | paid run 1: **7 `BadRequestError`s** | `EmptyPromptRefused` before the request is built | No — 7 billable round-trips that could not have succeeded |
| 14 | An empty response was returned as `''` | paid run 1: 8 responses spent the whole output budget on thinking and emitted no text; the emptiness surfaced as a 400 on the NEXT call | `EmptyResponse`, counted toward the consecutive-failure escalation | No — it hid its own cause |
| 15 | The sandbox's restrictions were never STATED to the model | paid run 1: `disallowed_import: warnings` rejected 6 times across 4 agents | an execution contract appended to `codegeneration.txt` only. **It relaxes nothing**; `prompt_digests.json` records upstream-as-published and as-sent separately | Yes — correct refusals, but avoidable waste |
| 16 | **`exec` used separate globals and locals**, so a candidate's entry point could not see its own helpers or module constants | building 10.4: `NameError: name '_missing_cols' is not defined` on **7 of 18** real definitions | one namespace, as module semantics require | **No, and it was latent behind defect 12** — while the FIRST function was being called, a helper rarely needed siblings. Fixing the entry point exposed it |
| 17 | A truncated response (`stop_reason == 'max_tokens'`) was passed to the next agent | paid run 1: **22 of 24 generation calls** truncated; upstream parsed the fragment, failed, and retried | `TruncatedResponse`, raised and counted. An INCOMPLETE answer is not a malformed one, and the repair prompt never said so | No — it produced the `JSON 解析失败` noise that masked the real cause |
| 18 | **The sandbox never enforced the builtins T3 described.** `exec` always supplied the FULL builtins, so the import whitelist stopped `import os` but not `__import__('os')`, `open`, `eval`, `compile` or `globals` | writing the execution contract: I had just told the model those were forbidden, and checked whether that was true | an allow-list at execution plus static rejection, including `__globals__`/`__class__` introspection. `__import__` stays in the runtime namespace because `IMPORT_NAME` needs it even for an allowed `import math` | **Pre-existing, not introduced.** No candidate used any of them, and 17 of 18 real definitions run unchanged under the restriction |
| 19 | **The per-fold refit executed the whole candidate function once per COLUMN.** A function returning k columns ran 5k times where 5 produce every column of every fold | t02's three-feature mock made the run visibly slower | memoised per (candidate, fit mask) -- **5 executions instead of 15**, measured | Yes, but it would have multiplied the §11 budget it was costed against |
| 20 | **The refit handed candidates a column upstream DROPS.** `pipeline.py` drops the target column before calling the function; the refit executed against `generation_frame` with the designated placeholder still in it | a t02 assertion -- once it was repaired. It had read `"ok " if X not in offered else "ok "`: **both branches printed ok**, so it could never fail | the refit now uses `generation_frame` minus the placeholder, matching upstream exactly | The placeholder is a constant `0.0` carrying **no real target values**, so nothing leaked -- but it broke the stated invariant that generated code never sees a target column |
| 21 | **`max_tokens = 24000` exceeds the SDK's non-streaming ceiling of 21,333** (`3600 * max_tokens / 128_000 > 600 s`), so every call raised `ValueError: Streaming is required...` | **paid run 2, on its first call** | the live path streams (`messages.stream` + `get_final_message`), which also removes the mid-flight timeout risk on a multi-hour unattended run | **No, but it cost nothing**: the check is client-side, so $0.0000 over 0 calls. **It was introduced by the fix for defect 17** and was invisible to 133 passing assertions, because every offline test bypasses the Anthropic client. `t12_request_shape.py` now exercises the real client against a transport that refuses to connect |
| 22 | Upstream's `AgentMemory.__del__` opens the RELATIVE path `mem/<n>_<agent>_memory.json`; the agents were collected after the cwd had been restored | paid run 2: six ignored `FileNotFoundError` tracebacks printed over the one line that mattered | `gc.collect()` inside the run directory before `os.chdir(cwd)` | Harmless in itself -- Python ignores exceptions in `__del__` -- but on an unattended run the error message is the product |
| 23 | **A stage that failed for free blocked its own retry.** `run_directory_empty` is right to exist, but run 2 left a directory behind having spent nothing | trying to work out how the operator would re-run it | `prepare_run_dir.py` **archives** a FAILED run that cost $0.00 (moves, never deletes) and **REFUSES** one that completed or spent money | Yes -- but it would have made every free failure need manual cleanup before a retry |
| 24 | **The fix for 23 was wired in the wrong order.** The readiness pass ran `prepare_run_dir.py` WITHOUT `--apply`, so it reported the stale directory and then the dry run tripped over it: `startup assertions: 11 checks, 1 failed -- run_directory_empty`. The launch aborted at P1 before the paid path, where the archive would have happened | **the operator's 09:03 launch**, which got no further than the readiness block | the dry run now uses its OWN throwaway tag, so it never consults the real directory; `prepare_run_dir.py --apply` stays on the paid path only, and report-only mode is genuinely side-effect free | No, and it cost nothing -- but it blocked the relaunch completely, which is as bad for an operator as a failure |
| 25 | **The first form of that fix, tag `<tag>_dry`, broke MAX_PATH.** Four extra characters took the longest upstream write to exactly 260: `FAILED upstream_relative_paths_within_max_path: longest upstream write is 260 characters` | running the dry run offline before handing it back | the dry tag is `dry` -- **the same length as `p1b`**, so the budget is unchanged. The three stages do not collide because each writes under its own cell code | No. But it is the third time this project's 174-character depth has decided an implementation detail, and the first time a *fix* caused it |
| 26 | **The archives defect 23 creates would have been READ AS RESULTS.** `analyse_pilot.py` loads any directory under a tag that has a `manifest.json`, and an archived `<cell>__failed_<timestamp>` keeps its manifest -- so a cell would have appeared twice in the pilot's findings, once as its real run and once as a $0 failure | checking what my own fix touched downstream, before the analysis stage needed it | the loader skips `__failed_` directories and says so (`[archive] ignoring p1b/cA_MID_s__failed_...`). **Demonstrated**, not asserted: `p1b` was temporarily renamed to the archive form, the analyser ignored it, and it was renamed back | Not for a *run* -- but it would have corrupted the pilot ANALYSIS the runs exist to produce, which is worse: a wrong number that looks like a result |
| 27 | **The upstream serialisation caps prompt compression at -22%, not the -45% proposed or the -37% I projected.** Upstream writes the field dictionary with `json.dumps(des, ensure_ascii=False, indent=2)` at `pipeline.py:203`, and upstream is read-only, so compact separators are simply not available to us | measuring the restructurings against upstream's own call rather than against `json.dumps` with my own separators | the saving comes from STRUCTURE instead: drop `columns` where it repeats the entry key, merge `statistics`/`distribution` up into the entry (two fewer indent levels per entry), round floats to 4 significant figures. Measured 49,675 → 38,634 characters on the real payload | No -- but I had quoted -37% to the operator in the proposal, and the figure was wrong. Corrected in `schema.compact_description`'s own docstring so the next reader meets the measurement, not the projection |
| 28 | **`population_refits` was declared twice in `EvaluationContext`.** My insertion added a field the dataclass already had; Python keeps the last and the duplicate was harmless, but a dataclass silently accepting a redefined field is exactly how a default gets lost | the field listing printed two identical lines | removed; the original declaration and its comment are the ones kept | No |
| 29 | **The first version of t14's contrast case passed vacuously.** It gave each fold a column that was CONSTANT within the fold, then asserted that swapping two folds' frames changes the result. XGBoost ignores a zero-variance feature, so the swap changed nothing and the test reported FAIL -- correctly, but for the design's reason, not the code's | the contrast assertion failing while the four real assertions passed | each fold now gets a distinct permutation of a target-correlated vector, which the model demonstrably uses. **The contrast is the point**: without it, "parallel equals sequential" would also hold if the per-fold column never reached the model at all | No -- and it is the useful kind of failure: a test that cannot fail proves nothing, and this one caught itself |
| 30 | **`GetProcessMemoryInfo` returned 0 MB for every reading.** Without `argtypes`, ctypes mis-marshals the 64-bit `c_size_t` fields and the structure comes back zeroed. The first memory benchmark reported "peak 0 MB" for a 21,763-row cell and the run exited 0 | the number being impossible rather than merely low | `argtypes`/`restype` set, and the return value CHECKED -- the helper now raises rather than report a zero. The earlier `tracemalloc` figures were already labelled floors; this one would have been a false ceiling, which is worse | No. But it is the second measurement in this project that would have been quoted as evidence while being an artefact of the instrument |
| 31 | **The manifest under-reports spend, and `prepare_run_dir.py` was trusting it.** `p1`'s manifest records 49 calls / `$0.172544`; the first 49 lines of its own `logs/api_calls.jsonl` sum to `$0.172545` -- but that log holds **53** calls totalling **`$0.192608`**. Four calls and **`$0.020063`** were billed after the last manifest write and appear nowhere in it. `prepare_run_dir.py` decided "this failed run cost nothing" from the manifest alone, so a run that died *after* spending but *before* a manifest write would have been judged free and archived -- the exact outcome that module exists to prevent | reconciling the pilot's total spend against the per-call logs while writing the revised cost estimate. The manifests say `$0.2761`; the logs say **`$0.2962`** | `spend_of()` now reads BOTH and takes the larger, and names its source in the refusal text. The call log is written per call, so it can only be ahead of the manifest, never behind -- taking the maximum can refuse an archive that would have been allowed, and can never allow one that should be refused. An unparseable final line counts as a billed call rather than as free. **The same defect had a second site**: `analyse_pilot.py` also read `llm['budget']`, so the pilot's own cost finding was understated by the same $0.0201 -- the one direction a cost figure must never err in. It now uses the larger of the two and prints which record it took, with a $0.0005 tolerance so that `p1b`'s $0.000002 rounding difference does not cry wolf | **No run was wrongly archived** -- `p1` was refused anyway, because its manifest already showed spend. But the margin was luck: had the interruption landed before the FIRST manifest write, a run that spent $0.19 would have read as free |
| 32 | **The readiness summary could announce "All three stages are ready." while a run directory had been REFUSED.** `prepare_run_dir.py`'s output was piped straight to `Write-Host`, which discards the exit code, and the next pipeline then overwrote `$LASTEXITCODE` — so the refusal was printed, ignored, and contradicted three lines later. P1 could not have started, and the operator was told it could | the operator's launch: all startup assertions passed, yet P1 refused to reuse `runs/p1b` | each exit code is captured into its own variable (`$dirExit`, `$dryExit`) before anything can overwrite it; a refusal records the stage in `$notReady` and `continue`s; the verdict is printed only when `$notReady` is empty **and** the checked count equals the stage count, so an unexplained gap cannot read as ready either. `t13` asserts all of this against the script's source (39 assertions) | **No.** Nothing was spent -- the paid path is gated behind the key prompt, which comes after readiness. But it is the worst kind of reporting defect: a safety check that says "safe" when it has just found a problem |
| 33 | **`REVISED_CONFIGURATION.md` §5 named the wrong cells and caps for P2 and P3.** It said P2 `market_value/DEF/multi` and P3 `destination_performance/GK/multi` at $0.40/$0.50/$0.50; the launcher has run them the other way round at $0.60/$0.60/$0.20, with P3 restricted to one round and `unaryfeature` alone | transcribing the stage table from the script while re-tagging it, rather than trusting the draft | §5 is now transcribed from `run_pilot.ps1` and says so, with the correction recorded in place. **The launcher was always right**; the document was written from the original pilot proposal and never reconciled | No -- the script is what runs, and it was correct. But the document is what a reader would have believed, and it would have mis-described the pilot that was about to be approved |
| 34 | **A PAID RUN EXECUTED AT effort=medium WHILE EVERY CHECK REPORTED low.** `run_malmas.py` declared `ap.add_argument('--effort', default='medium')`. argparse supplies its default whenever the flag is absent; the launcher never passed it; `RunConfig(effort=args.effort)` then overwrote the approved `'low'` before anything else ran. The launcher banner read `RunConfig` and printed 'low'; the request carried 'medium'. 50 calls and $0.1619 were billed at the wrong setting | the operator read `effort=medium` in the live console and asked for the ACTUAL request configuration to be verified, not the message | `RunConfig` is the single authority: `--effort`, `--model`, `--tag`, `--depth`, `--configuration` and `--max-calls-per-agent-round` all default to `None` and are applied only when passed. `config.APPROVED` holds the approved values; `startup_assertions` compares them against the **bound SDK request** and a **real estimator instance**, and a live run that differs is refused (exit 2) unless `--allow-nonapproved` is typed | **Yes -- $0.1619.** The run is preserved at `runs/p1c` as the medium-effort evidence. It is not worthless: 0 of 17 generation calls truncated, which is the mandate-removal result measured under the HARDER setting |
| 35 | **229 assertions could not have caught defect 34**, because every one of them built its object directly: `t12` passed `effort=` explicitly, `t02`/`t10`/`t15` used `RunConfig`'s default. Not one executed `main(argv)`. The defect lived entirely in the layer between the command line and `RunConfig`, and no test had ever run that layer | writing `t16` and asking why the existing battery was blind | `t16` drives the real CLI path and asserts the general rule, not the instance: **no argparse default may shadow a RunConfig field**. It caught four more flags doing exactly that (`--tag` had `'p1'` against RunConfig's `'pilot'`) | No |
| 36 | **`object` was withheld from `SAFE_BUILTINS` as a security measure. It was not one.** Measured on the restricted path: `getattr(getattr((), "__class__"), "__bases__")[0]` reaches `object` and enumerates 792 subclasses **without the builtin**. Withholding it blocked no escape and did break real candidates -- 2 of 14 live definitions used `pd.Series(..., dtype=object)` | the `name 'object' is not defined` errors in the live run | `object` restored, with the measurement recorded beside it. The real boundary is the dunder guard plus the new runtime `getattr` guard | No -- upstream's repair loop fixed both candidates at a cost of 2 extra code calls (~$0.009) and zero lost features |
| 37 | **The sandbox allowed arbitrary filesystem reads and pickle deserialisation.** `pd.read_csv("<any path>")` and `pd.read_pickle(...)` both RAN on the restricted path. Neither is a dunder, a forbidden builtin or an import, so no existing guard saw them. `df.to_csv` and `np.load` the same | probing the sandbox after defect 36, rather than stopping at the `object` question | `FORBIDDEN_ATTRS` rejects every pandas/numpy reader and writer, statically on the AST, dynamically in the guarded `getattr`, and on a module proxy that survives the candidate's own `import pandas as pd` | No -- no live candidate attempted it (checked all 17 definitions) |
| 38 | **A computed dunder defeated the AST guard entirely.** The guard inspects `ast.Attribute` nodes, so `getattr(x, "__cla" + "ss__")` is invisible to it. Measured: the walk ran, reached 811 subclasses, and **found `Popen`** | the user's instruction not to rely solely on blocking literal dunder strings -- which was exactly right | `getattr`, `hasattr` and `setattr` in the restricted namespace are guarded and inspect the string that actually arrives. A literal blocklist could not have done this | No |
| 39 | **The compaction assertion compared dict key counts, not characters.** `len()` on the enriched dictionary counts its 85 fields, and compaction does not change the field count -- so a payload that is 22% smaller reported as "not compacted" | the assertion failed on its own first dry run | measured on the serialisation, with the same `indent=2` upstream uses at `pipeline.py:203`: 49,675 -> 38,634 chars | No -- it failed closed, which is the right direction for a new check to fail |
| 40 | **A second `startup_assertions` call site, inside `_execute`, passed none of the live objects**, so every approved key read NOT MEASURED and the run aborted on its own assertion | `t05`, `t06` and `t02` all failed the moment the check was added | both call sites now pass the adapter, evaluator, folds and prompt state. A caller that supplies none (t01, checking per-cell data for all 32 cells) gets an explicit `effective_configuration_not_evaluated_here`, and `t16` asserts a real run can never take that branch | No |
| 41 | **The launcher could not run from the project root.** The configuration banner ran `python -c "sys.path.insert(0,'.')"` at line 160, but `Set-Location $Impl` was at line 172 -- so from the project root the import failed and the script aborted with 'configuration COULD NOT BE READ' | the instruction to verify readiness from both directories | the working directory is set at the top, before any python call. Verified from both: 3 stages ready, 17 checks 0 failed, exit 0 from each | No |
| 42 | **The 32-cell grid estimate was far too low: 8.8 h, now ~30.6 h.** The old figure came from the parallelism benchmark before any live candidate count existed, and assumed far fewer candidates per cell than `p1c` produced (228 in 2.63 rounds). Evaluation, not the LLM, is 72% of the grid, because the ten-target `destination_performance` cells need 50 fits per candidate | rebuilding the estimates on live data | `PILOT_ESTIMATES.md`, with every figure labelled measured or derived. Cost rises only to ~$7.48 | No, but it would have been discovered at hour 9 of a run believed to take 9 |
| 43 | **`execute_isolated()` ran generated code with the FULL builtins.** It wrote the candidate to a temp file and `import`ed it as an ordinary module in a subprocess, so `open`, `__import__` and the whole introspection surface were available on that path while the in-process path forbade them. Two execution routes, two different rule sets | reading the isolated driver while writing the isolation section of the security document | both paths now build their namespace from **one** function, `build_restricted_namespace()`. The isolated path also runs the static checks first, compiles into the restricted namespace instead of importing a module, and gets a scrubbed environment. `t03` asserts `open()`, `pd.read_csv` and a computed dunder are blocked there, that legitimate code still runs, and that exactly one builder exists and both paths use it | **No, and this is the part worth being precise about: nothing in production ever routed there.** Upstream calls the compiled candidate inside its own control flow, so `CompiledCandidate.__call__` is the only live route; the sole caller of `execute_isolated` is `t03`. The docstring claiming otherwise was stale and is corrected. It was fixed anyway, because a second route with weaker rules is a hole whether or not anything walks through it |
| 44 | **The per-round evidence had nowhere to live.** The four-versus-three-rounds question needs each round's generated, accepted and persisted counts, how redundant the persisted features are against what the baseline already held, and the round's evaluation time, API time and cost. None of that was recorded in a form that could be compared across rounds | the approved request to collect evidence during the pilot without implementing either optimisation | `logs/rounds.jsonl`, one record per round, written at the persist hook -- the only point where a round completes. Redundancy is the largest absolute correlation between each newly persisted feature and any column present **before** that round. Written inside a `try`: a ledger failure records an event and can never fail a paid round | No |
| 45 | **Sample-size evidence could not be collected without re-running the pilot -- unless the dispersion was recorded.** Whether 5,000-10,000 rows suffice is a question about the sampling error of the gain, and only the pooled gain was being stored | the same request | per-fold gains, per-fold row counts, their standard deviation and `gain_se` are recorded per candidate per target, computed from the out-of-fold predictions **already made** -- zero extra fits. Since the error of a mean grows as `sqrt(n_full/n)`, the pilot's standard error gives the error at any smaller sample directly. Verified to discriminate: an informative feature sits at 16.4 standard errors, pure noise at 0.9 | No. Note the finding it exposes: **pure noise still receives a positive gain and would be accepted.** The approved `gain > 0` rule is deliberately unchanged and noise-based rejection stays out of scope; the number is recorded, not acted on |
| 46 | **P1 completed four rounds, 78 paid calls and $0.2040 and then threw the frame away.** `pd.concat([f for f in train_mem], axis=1)` over upstream's per-agent frames produced duplicate columns and parquet refused them. 24 of 341 distinct names were produced by more than one agent, **every one across agents**; 12 carry a different formula | the live P1 run, at its last line that touches disk | `malmas_adapter/identity.py` -- one column per distinct formula, identified `<name>__<agent><round>_<hash8>` over the NORMALISED formula, with the original name, formula, agent and round retained. Wired into `finalise`, which also writes `feature_identity.csv`. `t17`, 26 assertions | **Yes, and worse than the export suggested.** `persist_top_features_and_update_description` skips a name already in `df_train`, so a later agent's genuinely different feature **never entered the baseline at all** -- 4 distinct formulas silently lost before the export was even reached. Evaluation was NOT affected: upstream evaluates one agent per call, so a cross-agent collision cannot reach inside one |
| 47 | **The recovery nearly executed candidate code over the TEST rows.** The first version guessed a split column named `malmas_split` from the manifest, found none, and fell back to `frame.copy()` -- all 681 rows, including the 128 the run never showed any agent | the printed row count read 681 where the run's folds summed to 553 | uses the cell's own `development()` selector, with a permanent assertion that dev is smaller than the frame | No -- caught before any output was used |
| 48 | **Two agents who independently write the same formula must yield ONE column, not one each.** The first `unique_concat` consolidated only against the first digest seen for a name, so three agents agreeing in round 1 produced three columns | `t17` section E, on its first run | consolidation is keyed on `(name, formula digest)`, so one column per distinct formula however many producers it has, each recorded in `duplicate_of` | No -- found by the test before the path was used |
| 49 | **The round ledger's redundancy statistic measured derivation, not redundancy.** `max_abs_corr_with_prior_baseline` compares each new feature against ALL baseline columns including the 84 RAW inputs, so a simple transform scores ~0.95 against its own input by construction. I reported 0.95 to the user mid-run as evidence against a fourth round | measuring novelty properly on the recovered frame: median max abs corr against previously persisted GENERATED features is 0.528 / 0.677 / 0.695 for rounds 1-3, with 1-2 features per round above 0.95 | the correct measure and the corrected conclusion are recorded in `P2_P3_RECOMMENDATION.md` §1; cumulative distinct features are 18/35/49/60, so round 4 adds 11 genuine features | **Not fixed in the ledger** -- the statistic is still written as before, because changing it mid-pilot would make P2 and P3 non-comparable with P1. The reader must know it includes raw columns |
| 50 | **`round_wall_seconds` is ~0 for round 0, so `evaluation_seconds` is 0 too.** `getattr(self, '_round_wall_t0', None) or time.time()` falls back to *now* on the first round, making the difference zero by construction | the live P1 ledger: `r0 wall 0.06s` beside `llm 324.0s` | **deliberately NOT fixed.** The launcher starts each stage as a fresh process, so a fix now would apply to P2 and P3 but not P1, making the three stages non-comparable on the one statistic the round-count decision rests on. Round 0 reconstructs from the call timestamps as 854 s | No -- evidence only |
| 51 | **`grep -c` counts token occurrences, not features.** I reported that 78 features were abandoned as all-NaN because the agents believed a readable column was off-limits. The token also appears in the helper's own definition and in guard branches that fall back to NaN when a column is missing | counting actual `out[name] = _nan_series(idx)` assignments: **2**, not 78. Independently, only 2 of 341 produced columns are degenerate | corrected in `P1_RECOVERY.md` §6. The underlying false premise is real and worth recording -- `club_tier`, `tier`, `tier_best` and `age` are ALL readable and all appear in the prompt -- but it cost two features | No |
| 52 | **Generated features are advertised to the agents and never used by them.** 62 generated features were in the baseline entering round 3; **not one candidate in any of the four rounds read a single earlier generated feature** | counting `columns_read` against the names persisted in earlier rounds: 0 of 373, in every round | **nothing changed.** It is not blocked -- code reading one compiles cleanly -- the prompt simply never says they may be used as inputs. Recorded in `P2_P3_RECOMMENDATION.md` §4 as the largest single inefficiency found, and as a methodological change requiring approval | No. It explains why later rounds re-derive from the same 162 raw columns rather than composing |
| 53 | **The 32-cell grid costs 68.5 h of evaluation, not the 30.6 h previously estimated.** The old figure came from single-candidate benchmarks corrected for batching; the new one from measured per-candidate cost on three real cells (6.90 / 21.44 / 41.08 s), cross-validated against P1's own ledger at 6.8 s | a small offline benchmark of the baseline fit plus a 3-candidate batch per pilot cell | recorded with the levers: 3 rounds 53.5 h, a 10,000-row cap 60.4 h, both together **47.1 h (-31%)**. P3 has 110x P1's rows but costs only 6x per candidate, so fit time is far from linear and cutting the sample saves less than it appears to | No -- nothing is implemented, and the sqrt(rows) interpolation is flagged as +/-25% |
| 54 | **The candidate budget: 10 per agent per round, no minimum (APPROVED 2026-12-21).** P1 measured why it was needed -- upstream persists at most `top_k` per agent-round (observed 4), so `crosscompositional` generated 56 candidates in round 0 and had 52 evaluated at full price and discarded; 63% of the pool was normalisations and per-90 rates and 46% near-duplicated itself at abs corr > 0.95 | the P1 pool analysis, `analyse_p1_pool.py` | `RunConfig.max_candidates_per_agent_round = 10`, applied in `MalmasIntegration._apply_candidate_cap` **immediately before evaluation**. Keeps the agent's OWN first ten in its OWN order; records a `candidate_overflow` event **naming every feature set aside**; does nothing when an agent returns ten or fewer. The prompt carries the real mechanism -- `prompt_edits.AGENT_PRIORITISATION` on all six agent prompts asks each agent to ORDER by promise and names what to avoid. `t18`, 40 assertions | **Yes, and it is the reason the cap is not enforced by gain.** Reconstructing the order agents WROTE their features, 14 of the 45 locatable persisted features in P1 came after position 10 and **their median gain (+0.01015) EXCEEDED the median of all persisted (+0.00606)**. Agents that were never asked to prioritise did not put their best first. Ranking the cap by gain would also cost exactly the evaluation the cap exists to avoid. Whether ASKING changes the ordering is unmeasured -- P2 is the test |
| 55 | **`candidates.jsonl` is written in DESCENDING GAIN order**, in all 24 of P1's agent-rounds -- not generation order | an analysis of "were the persisted features among the first ten generated?" returned a suspiciously perfect 81 of 81 | nothing to fix in the code; the trap is recorded. True generation order comes only from the assignment sequence inside `definitions/*.py`. Using the log instead gives an artefact: it merely restates that the top four by gain are within the top ten by gain | **Yes -- I reported the 81/81 figure before checking, and it was meaningless.** The corrected analysis (31 within the first ten, 14 beyond, 36 unlocatable) is what the cap decision actually rests on |
| 56 | **A 10,000-row internal evaluation sample saves only 20%, not the ~55% a linear model predicts.** Measured on `market_value/DEF/multi`: 22,116 rows 30.90 s/candidate, 9,992 rows 24.59 s, 5,024 rows 21.50 s | timing the real stratified sampler by setting its target and rebuilding the run | fitting `s/cand = 6.894 + 0.00085*rows + 2.231*targets` on five measured points shows the **row-independent part is 42% of the cost at P3 scale** -- five folds x three targets of model construction, encoding, baseline preparation and scoring, none of which shrinks with the sample. Adopted anyway (`evaluation_sample_rows = 10_000`) because it is nearly free, but it is **not** where the saving comes from | **Yes: it inverted the priority.** Of the 60% grid reduction, the candidate cap plus three rounds give 56 points and sampling gives 10. `eval_mask` does restrict the FITS (`rows_for_target` intersects it), so the 20% is real work removed -- just a minority of the work |
| 57 | **`Cell.is_sampled` only ever applied to `market_value/*/multi` cells.** The most expensive cells in the study are `destination_performance/*/multi` -- 21,763 rows x TEN targets -- and they are **not sampled at all** | converting `is_sampled` to take a target and reading the objective/setting guard | scope **deliberately left unchanged**: `is_sampled_at(target)` added for the run to pass its configured value, with the limit documented in place. The approval covered P2 and P3, not a widening of which cells are sampled | **Yes, and it qualifies a headline figure.** The -60% grid projection assumed a 10,000-row cap applied to the large cells generally; for `destination_performance/*/multi` that cap is NOT in force. Widening it is a separate decision |
| 58 | **The prompt-edit check broke when the edited set became a deliberate superset.** `per_field_mandate_removed_from_every_agent` asserted `edited == MANDATES`; the feature budget is appended to all six agent prompts while only three carry a per-field mandate | the first live startup assertion after the change: 2 of 20 checks failed | changed to a SUBSET test (`want <= got`) -- every mandate-carrying prompt must still be edited -- with the budget given its own `prioritisation_instruction_on_every_agent_prompt` check so neither can hide the other | No -- caught by the assertion it was meant to protect, before any run |
| 59 | **The budget check read the module's INTENTION, not the staged bytes.** `prioritisation_instruction_on_every_agent_prompt` consulted `prompt_edits.describe()`, which reports what the module means to do. The failure mode is precisely a staged file that does not match that intention -- upstream text changed and the edit refused, or the staged copy was altered afterwards. An agent prompt without the budget is an **UNCAPPED LIVE AGENT** | raised directly: "live startup must fail if any of the six staged generation prompts does not contain the approved candidate budget" | `prompt_edits.staged_without_budget(prompt_dir)` reads the staged bytes of all six and returns those lacking `BUDGET_MARKER` (the same constant the block writes, so the check and the text cannot drift). `startup_assertions` fails `every staged agent prompt carries the candidate budget`, which is **NOT in `run_malmas.py`'s `overridable` set** -- `--allow-nonapproved` cannot wave it through, unlike `effective_configuration_is_approved`. `t18` section F, 16 assertions: strip the budget from each of two prompts in turn and startup fails naming exactly that prompt; delete a prompt entirely and it is caught, not skipped | **Yes.** `describe()` would have reported `True` for a prompt that the mandate check had refused to touch, so an uncapped agent could have reached a paid call with every assertion green |
| 60 | **A prompt whose mandate check fails must be left WHOLLY alone, budget included.** The first version appended the budget even to a prompt whose per-field mandate edit had refused, because the two edits were independent | `t15`'s tamper case: it corrupts one prompt, then asserts the file is untouched | `apply()` now collects the failed names first and skips the budget for them. If upstream's text has changed under us we do not know what we are looking at, and appending to it is editing on a guess -- the same principle that makes the mandate replacement refuse rather than approximate | No -- the test caught it. It also means a refused prompt now fails the §59 staged check, which is the correct outcome: the run stops rather than proceeding with one uncapped agent |
| 61 | **`n_rounds` did not belong in `APPROVED`.** `APPROVED` holds settings that must be identical on EVERY run; the round count is per-stage -- the launcher sets 3, and offline tests legitimately use 1 or 2 | 19 assertions failed across six scripts. t05/t06/t02 were not broken: every short test run reported an approval violation and aborted with `AssertionError` | removed from `APPROVED`, with the reason recorded beside it. Still written to the manifest as effective configuration, just not compared. The launcher is its authority, pinned by `t13`: every REMAINING stage specifies three rounds (P1's entry keeps 4, because that is what P1 ran -- rewriting it would misrepresent a completed paid run) | **Yes, and it was my design error, not a test problem.** A gate that fires on legitimate configurations is noise, and noise is how real failures get ignored |
| 62 | **`prompt_digests.json` recorded all six edited prompts under the key `per_field_mandate_removed`.** Only three of them carry a per-field mandate | `t10` asserting the recorded list equals `MANDATES` | records `prompts_edited` (the full set) and `per_field_mandate_removed` (the intersection with `MANDATES`) separately | **Yes** -- the manifest would have claimed a mandate was removed from three prompts that never had one |
| 63 | **An uncovered population operation was computed over EVERY row in the frame.** The uncovered branch noted the call and then fell through to pandas; during fold evaluation the frame holds the validation rows, so `transform("size")` (35 executions), `rank(pct=False)` (10) and `transform(<lambda>)` (1) were scored against statistics they should never have seen | the pilot's own `primitives_uncovered` manifest entry, read after the run | all three are replayed on the fit rows only (`size` -> fitted group count, 0 for a group with no fit row; a callable -> only when it REDUCES; `pct=False` -> the undivided average-method rank), and anything still unreplayable raises `PopulationLeakRefused` instead of pooling. `_needs_split()` separates "nothing to split, pandas is safe" from "cannot replay, must refuse" -- the two cases the old helpers both signalled with `None` | **Yes, and it was a real leak.** Re-running the 9 pilot definitions that use these operations: uncovered=0, and **46 columns differ from the pooled run** |
| 64 | **`min_slots_required` was read as a measure of historical depth.** It returns 1 whenever the code calls any of mean/sum/max/min/std/median/count or any NaN helper -- which nearly every feature does -- so a flat 1 across all 658 candidates is the M8 GATE passing, not a finding | the report sentence "all 658 candidates require only one observed season" | depth is measured from `columns_read` (deepest `_s{n}` referenced) and split by setting. **97.9% of multi-season candidates read slot 2 or deeper.** A single-season cell has no slot columns, so pooling P1 with the two multi cells was itself the error | **Yes** -- the conclusion was the exact inverse of the truth |
| 65 | **The persistence limit is 4, not 5.** `persist_top`'s `top_k: int = 5` default is dead code; `runner.py:638` passes `config.long_memory_feature_num = 4` | simulating the acceptance chain: k=4 reproduces 81/22/66 across the three runs EXACTLY, k=5 gives 97/22/78 | the analysis pins `PERSIST_TOP_K = 4` with the evidence beside it. A second filter was also uncounted: `persist_top` silently skips a feature whose NAME is already in the working frame (6 in p1d, 1 in p3d) | **Yes** -- my own earlier note claimed 5, with "observed max 4" sitting in the same sentence as the refutation |
| 66 | **`feature_identity.csv` held a VALUES hash in a column named `logic_digest`.** `_agent_labels()` invented `agent0..agent5` and stamped every feature `n_rounds - 1`; because those labels never matched the real agent keys in `_recorded_formulas()`, EVERY formula lookup missed and `unique_concat` fell back to `hash_pandas_object(series.fillna(0))`. `fillna(0)` also made an all-NaN column hash like an all-zero one, and keying on `(name, digest)` recorded 0 duplicates because every name is distinct | reading the file: 22 rows, all agents `agentN`, all rounds 2 | `malmas_adapter/provenance.py` derives agent and round from the `persisted` events and keeps **source**, **logic** and **values** digests apart, with NaN encoded explicitly. `repair_provenance.py` rebuilt p2d and p3d offline; the old file is kept as `feature_identity.superseded.csv` | **Yes** -- it found **8 exact duplicates** (5 in p2d, 3 in p3d) that the old file reported as zero, all across different agents with different names AND different descriptions |
| 67 | **The all-null cause was two refuted hypotheses before the right one.** Not deep-slot starvation (all-null candidates read SHALLOWER slots, 4.31 vs 4.85) and not the evaluation sample (sample and full population agree: 0%/0%, 21%/23%, 100%/100%) | re-executing the 26 all-null definitions against the full, the sampled and the PERMITTED frames in turn | the mechanism is one thing in two forms: **the agent names a column it cannot read, and its own guard returns NaN instead of raising.** p2d 14/14 -- the spelling does not exist (`Exits_per90_s1` for `Exits per 90_s1`); p3d 8/12 -- the column exists but is outside `predictive_inputs` (442 of 894), healthy on the full frame, 100% NaN on the permitted one | **Diagnosed, not fixed.** The prompt-level repair is a methodological change and awaits approval; it would recover ~10% of candidates in multi cells |
| 68 | **Extending the evaluation sample would be a change for nothing.** Intuition said the three unsampled `destination_performance/*/multi` cells (21,763 rows x 10 targets, the most expensive in the whole run) obviously wanted sampling | projecting the measured cost model over all 32 cells | measured: sampling every cell over 10,000 rows saves **0.60 h of 13.85 h, 4%**. The row coefficient is 4.0e-4 s/row/candidate; the TARGET coefficient is 1.399 s, so 10 targets cost 14 s per candidate before a row is read. Sampling is not the lever and the recommendation is to leave the policy alone | **No change made** -- and that is the finding. Recorded so the question is not reopened on intuition |
| 69 | **My reproduction script destroyed a categorical feature and blamed the pilot.** `pd.to_numeric(..., errors='coerce')` turned `valuation_band_s1` (bins: `<200k`, `200k-1M`, `1M-6M`, `>=6M`) into 100% NaN, which the script then reported as a degenerate feature | the contradiction between `null_share=0.0` as evaluated and 100% NaN as rebuilt | the column is kept as the candidate produced it; degeneracy is judged on the values as they stand. **88/88 persisted features then rebuild cleanly on the complete development populations, 0 degenerate** | **Yes** -- it would have been reported as a pilot defect when it was a defect in the measuring instrument |

---

## 7. Model compatibility — two findings; the decision was taken 2026-12-19 (option A)

### 7.1 `claude-haiku-5-5` rejects a non-default `temperature` with HTTP 400

Plan §1.4 fixes the temperatures at upstream's published values — generation **1.0**, code **0.2**,
Router and conceptual memory **0.6**. On this model, `temperature` must be **1**; any other value is
refused on every request. **Generation is unaffected** (1.0 is the model's own default). **The code
agent's 0.2 and the memory agents' 0.6 cannot be sent.**

Combined with §5.1 this is the sharpest trap in the integration: a 400 on every code call would not
have failed the run, it would have **hung** it. Substitution 1 does not swallow the error, so the
adapter fails loudly — but the configuration still has to be chosen. **The options and the
recommendation are in plan §12.8.1.** The adapter implements option A (send no temperature) and records
`temperature_sent: false` in every manifest, so the choice is visible in the artefact.

### 7.2 Token accounting — priced in, no decision needed

This model counts the same text as **about 30% more tokens** than the previous Haiku, and **adaptive
thinking is on by default**, so a response can carry billed thinking tokens. The client therefore sends
`output_config={"effort": ...}` on every call, and every cost projection inflates measured payload bytes
by 30%. Pricing used throughout: **$0.10 / $0.50 per million tokens**; the largest payload this study
sends is ~14,000 tokens, so the >100K tier is never reached.

---

## 8. Dependencies installed

`anthropic` 2.23.0 and `dill` 0.4.1. Installing `anthropic` upgraded `idna` to 3.22, which `pip`
reports as conflicting with `seleniumbase`'s `idna==3.10` pin. **Checked: `seleniumbase` 4.38.3 and
`requests` 2.32.3 both still import and run**, so the project's Transfermarkt tooling is unaffected.
Flagged here rather than silently accepted.

---

## 8b. Controlled termination and recovery

The brief asks for "controlled termination, recovery, logging and computational budgets". What exists:

**Termination** is budget-driven and happens in three places, all of them before a request is sent:
the global call ceiling, the global spend ceiling (accumulated from each response's own reported token
usage), and the per-agent-round cap on generation and code calls. Exhaustion raises a subclass of
`BaseException`, which is what lets it pass upstream's three `except Exception` handlers instead of
being swallowed into an unbounded retry. Wrapper W1 catches it at the agent-round boundary, records an
`agent_round_abandoned` event, and lets the remaining agents finish. **Verified: a cap of 1 abandons the
agent-rounds and the run still completes and writes its manifest.**

**Recovery** is partial by design, and the design is: *never lose what was paid for.*

| artefact | when written | survives a crash? |
|---|---|---|
| `logs/api_calls.jsonl` | appended per call, before and after each request | **yes** — the spend record is always complete to the moment of failure |
| `logs/events.jsonl` | appended per event | **yes** |
| `definitions/<feature>.py` | written as each feature is accepted | **yes** |
| `candidates.csv` | at the end | **yes, since 2026-12-19** — written by the failure path too |
| `manifest.json` | at the end | **yes, since 2026-12-19** — a partial manifest marked `status: "FAILED"` with the error type and message |

Before that change, a run that died at minute 40 kept its append-only logs but lost the manifest and the
candidate table — the two artefacts that make a run readable. `execute()` now wraps the pipeline, writes
the partial record on any `BaseException`, and **re-raises**, so a failed run is never reported as a
success. Offline test `t06_recovery.py` induces a failure after 8 calls and asserts all of it.

**The hazard this uncovered — [FOUND 2026-12-19, FIXED].** Writing the recovery test exposed something
the earlier analysis had only half-stated. Upstream's `while True: except Exception: continue` swallows
an ordinary exception raised by a generation call, so a **persistent** API failure — a rejected key, a
model id that does not resolve, an exhausted organisation quota, a malformed request — made the run
**spin forever instead of failing**. The first version of the test raised a plain `RuntimeError` and hung
for twenty minutes; that is how it was found.

A rejected request is not billed, so the exposure is **wall clock and silence**, not money. But an
unattended overnight run would never finish and would report nothing — which is exactly the failure mode
the one-command launcher is meant to survive.

The fix is bounded and keeps the transient case intact:

- the adapter counts **consecutive** failures per agent-round, and **any success clears the counter**, so
  a 429 or a 500 still gets upstream's retry, which is the right response to a transient fault;
- after `MAX_CONSECUTIVE_API_FAILURES = 3` in one agent-round it raises **`PersistentApiFailure`**, a
  `BaseException` subclass, which passes upstream's three `except Exception` handlers;
- wrapper W1 records a `persistent_api_failure` event and, unlike a budget abort, **lets it through** —
  a dead API is a property of the run, not of one agent;
- `execute()` then writes the partial record and re-raises.

The same counting wraps the mocked path, so the offline tests exercise the real behaviour rather than a
simplified one. **The total cost of a persistent failure is bounded at `agents × 3` rejected requests**
(18 with six agents), because the six run concurrently and each reaches its own limit before the gather
propagates. Measured: 18 rejected requests, max consecutive count exactly 3, run stopped, record intact.

**What is NOT implemented: resumption.** A failed run is re-run from the start, not continued. Upstream's
round loop holds its state in memory and its memory cache is keyed per run; continuing mid-round would
mean reconstructing that state, which is a larger change than the pilot justifies and would be a
methodological change to the round structure. At pilot scale a restart costs at most ~$0.07 and ~45
minutes, so the cheap option is correct. If the production runs ever need it, the natural unit is the
round, not the agent-round.

## 9. What is NOT implemented, and why

| | status |
|---|---|
| the fit/apply split for population-dependent features (plan §10.4) | **deliberately deferred.** Pilot question 7b measures how many candidates actually compute a cross-row statistic and with which primitives; that measurement decides whether the mechanism is built at all, and for which primitives. Cross-row dependence is **recorded per candidate** from the first run so the measurement exists |
| the downstream pool / statistical selection protocol (plan §6.7) | a coordination point with the classical branch; out of scope here |
| the 32 production runs | out of scope until the pilot is approved |
| `club_level_*` / `level_*` schema descriptions | pending the classical session's clarification of what they mean. They are class 2, not inputs, so nothing is blocked |

## Round 8 — proposal A and the readiness corrections (2026-12-21)

| # | change | why |
|---|---|---|
| 70 | `schema.build_description` carries `exact_columns` per concept: the LITERAL permitted column names | **Proposal A, approved.** The payload sent only the pattern `<base>_s<k>`; agents reconstructed and sanitised it (`Exits_per90_s1` for `Exits per 90_s1`), their own guard returned NaN, and the feature was all-null. Verified in all 32 cells to equal the permitted set exactly. Payload +23–26% on multi cells, under $1 across 32 runs |
| 71 | `schema.COLUMN_NAME_RULE` in `_schema.column_names` for both settings, and the same rule appended to the six staged prompts | the names alone do not stop a model normalising them; the rule shows the correct and the wrong spelling and what a wrong name costs |
| 72 | `t21` asserts every value of `COLUMN_NAME_RULE` is a string | one revision built `if_unsure` with `is not` between two string literals. Python read it as an operator, so the field parsed and imported as the boolean `True` |
| 73 | `sandbox.near_miss_columns` records `unknown_columns` per candidate | a diagnostic only, never a rejection: `{written -> real}` when a literal is not a column but its sanitised form matches exactly one. Names 6 of P2's all-null columns; partial by nature, since an invented concept leaves no literal to match |
| 74 | `runner.py` refuses an evaluation draw exceeding the target by >50%, naming the stratum count | `_sample_strata` composes strata from the frame's columns: 446 columns → 7 strata → 9,992 rows, but 894 columns → 4,595 strata → 13,194, where the per-stratum minimum dominates. The run's frame is correct; the sensitivity is real |
| 75 | `estimate_production.py` refitted on (9,992, 3) → `3.554 + 5.566e-4·rows + 1.308·targets` | the 13,194 figure came from calling the sampler on a frame the run never uses |
| 76 | `provenance.resolve_source_columns` + `source_columns_basis` + `history_depth`; `columns_read` renamed `module_columns_read` | `columns_read` is the MODULE's reads, so attributing all of them to each feature credited a 1-column ratio with 64 inputs. Two passes, basis named: formula 78, sanitised_name 5, unresolved 5 |
| 77 | matching in `columns_in_text` is boundary-anchored | `age` matched inside "Aver**age**", attributing `age_s1..age_s5` to a feature whose text merely began "Average sweeping actions" |
| 78 | `reproduce_features.py` resolves and VERIFIES a unique join key, and raises when none exists | the matrix aligned to the development population by row order alone. The cells disagree: `market_value` is `(pid, season)`; `destination_performance` has no `season` and is `(pid, obs_id)`, with `pid` repeating across 3,461 rows for 2,082 players. `pid` always travels, for the grouped folds |
| 79 | `t11` inverted: a bare `.rank()` is now REPLAYED, and `method='dense'` REFUSES | the old assertion encoded the leaking behaviour it was meant to catch |
| 80 | `t13`: "a stage tag is still free" replaced by "every tag is accounted for" | that assertion encoded a pilot in progress; all three tags now exist and all three were paid for |

## 81. A test battery must be runnable DURING production, not only before it

`t22` section F was headed "the production plan: 32 cells, none of them
started" and asserted `not any(r['done'])` and `sum(paid_calls) == 0`. Both
were true only until the first cell finished. They failed mid-grid, with 28
cells done, and because the launcher runs the battery as the gate before it
will ask for the API key, **a stale test assertion blocked a legitimate resumed
launch.** That is the real cost: the battery matters most exactly when the grid
is part-finished, which is when these assertions guaranteed it would fail.

This is the **second** instance of the class — `t13` previously asserted "at
least one stage tag is still free to run", which encoded a pilot in progress.

The fix in both cases is the same: assert the **invariant**, not the **moment**.
Section F now checks that the plan's accounting is internally consistent —
every cell called done passes a full digest recheck, every completed cell
recorded the calls it paid for, no cell records spend without a directory, and
done/not-done partition the 32 — which holds before, during and after the run,
and is strictly stronger than asserting emptiness. 38 assertions became 40.

**When adding a test that reads live run state, ask what it will assert on the
day the state is no longer empty.**

## 82. A dtype a candidate can produce but parquet cannot store (2026-12-23)

`destination_performance/MID/single` completed **all three rounds** — 153
candidates generated, 79 accepted, 64 features persisted, 66 calls paid,
$0.1461, 3.31 hours — and then died assembling the feature matrix:

```
TypeError: Cannot setitem on a Categorical with a new category (0),
           set the categories first
```

`identity.unique_concat` derives a feature's digest from its VALUES when no
formula was recorded, via `series.fillna(0)`. pandas refuses that on a
Categorical whose categories do not already contain 0 — and a `pd.cut` band
(`discipline_risk_band`, `minutes_workload_band`) is exactly that. Widening to
`object` first fixes it and leaves every non-categorical digest
byte-identical, so features already issued in the 30 completed cells keep
their identifiers. That was verified, not assumed.

**The first fix was not enough, and checking that mattered more than the fix.**
One line later, `out.to_parquet(...)` raises on the same column:

```
ArrowNotImplementedError: Unsupported cast from
  dictionary<values=extension<pandas.interval<ArrowIntervalType>>, ...>
```

Shipping only the `identity.py` fix would have let the cell run another 3.3
hours and die at the write instead. Columns parquet cannot store are now
exported in the **same `OrdinalEncoding` the evaluator scored them through**,
so the gain recorded against a feature still refers to the column exported for
it; identity columns are never encoded, because `obs_id` is a label and must
survive as itself. A recorded backstop catches anything else parquet refuses,
because a cell that has paid for three complete rounds must not be lost at the
write.

**The round checkpoints did not help, and cannot.** `checkpoints/round_0..2.json`
were all present. `checkpoint.write_round` writes them; nothing reads them.
`grep -rln 'save_round\|load_round\|resume_from'` returns nothing. The module
docstring's "checkpoints could have resumed it without paying again" describes
P1's loss, not an implemented capability. Re-running a cell that failed after
its rounds therefore re-pays for generation in full.

**Two lessons.** A dtype the sandbox permits a candidate to produce is not
automatically a dtype the export can store — the permitted set and the
storable set are different sets, and nothing was checking the gap. And when a
failure is found at the end of an expensive run, look at the next step too
before declaring it fixed.
