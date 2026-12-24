# MALMAS — Technical Investigation and Research Preparation

**Branch:** `feature_engineering/stage_03_advanced/` (advanced feature engineering: MALMAS, LLM-Select,
the hybrid methodology).
**Date:** 2026-12-19.
**Status:** technical investigation only. No adapted pipeline was implemented, no research feature was
generated, no predictive model was trained, no API was called, and no feature selection was begun.

**What was read.** The MALMAS repository at `github.com/MINE-USTC/MALMAS`, commit `241c405`
(2026-04-23), cloned outside the project tree and never executed — every module in `main_demo/`, all
eight prompt templates, a representative dataset loader and its description files, `global_config.py`,
the README and an example notebook. Digests for each file are in
[`reference/MALMAS_SOURCE_MANIFEST.md`](reference/MALMAS_SOURCE_MANIFEST.md). On our side: the frozen
Stage 1 artifacts (`STAGE_01_FINAL_STATUS.md`, `STAGE_01_INPUT_SPECIFICATION.json`,
`STAGE_01_COLUMN_REGISTRY.csv`, the 32 saved datasets) and `FEATURE_ENGINEERING_REVIEW.md` rev 10.

> ### Superseded in three places by `MALMAS_IMPLEMENTATION_PLAN.md`
> 1. **Target counts.** This review treated all 144 columns with Stage 1 role `target` as prediction
>    objectives. That role is a *withholding* classification, not a list of objectives. The correct
>    inventory is **112 target evaluations**: classification A and B have **one** three-class target each
>    (`route` is a 41-value derivation record), and market value has **three** log-growth targets
>    (`mv_t1..t3_eur` are the valuation levels they are built from). Every budget figure in Part 3 is
>    superseded by plan §2.3. — plan §2
> 2. **Availability semantics.** §3.8 here says a False availability flag means "the season was never
>    played". It does not. The representation is three-valued, and metric-level absence with the season
>    present occurs on 0.78% of 96.3 M measured cells. — plan §4.1
> 3. **Adapter inventory.** §7.2.3 here says "five functions"; it is **six functions across eight module
>    bindings**. — plan §9.1
>
>
> ### Revision 2 of the plan supersedes two more things
> 4. **The raw information base is not the frozen Stage 1 column set.** `minutes` and `matches` are
>    present in all 16 single cells and were misclassified as eligibility-only. — plan §3
> 5. **Club and league identity is removed from the model inputs**, not merely omitted from the prompt.
>    — plan §5
>
> ### Revision 3 supersedes three more
> 6. **The raw input specification is the classical branch's, adopted verbatim** — not derived here.
>    Revision 2's independently reasoned amendments are withdrawn where they differed, including its
>    `inj_observed` rule and its reading of the transfer-fee cutoff. — plan §3
> 7. **There is no duplicate-feature rejection mechanism.** M11 and its correlation thresholds are
>    withdrawn in full; acceptance is `gain > 0` and nothing else. — plan §6.6
> 8. **Fit-on-train / apply-to-validation IS implementable** against an opaque generated function, via a
>    record/replay shim on the statistical primitives in the sandboxed namespace. Revision 2's contrary
>    conclusion was wrong. — plan §10.4
>
> ### Revision 6 supersedes three more
> 9. **The raw data is the shared `enriched/` layer for all three objectives**, not the frozen Stage 1
>    column set and not the classification-only layer. 32 datasets, one `INPUT_SPECIFICATION.json`, one
>    `FIELD_ROLE_REGISTRY.csv`, read identically by both branches. Every column name, class and count
>    quoted in this review from `STAGE_01_INPUT_SPECIFICATION.json` or `STAGE_01_COLUMN_REGISTRY.csv` is
>    superseded. — plan §3, §3.7.0
> 10. **Stage 1's 27 destination `known_context_inputs` are not inputs.** 14 of them (the `ctx_*` block
>    plus `tier_best_d`) are **prohibited** — the `ctx_*` competition and tier are wrong on every
>    disagreeing row — and the other 13 are **class-2 raw information to construct features from**. No
>    destination-side column is a direct model input, so the destination candidate counts equal the other
>    objectives' exactly. — plan §3.7.1, §5.1
> 11. **The market-value economic inputs are `mv_season_start_eur` / `mv_season_end_eur`**, and the
>    destination end-of-period input is `mv_pre_transfer_eur`. The older `mv_start_eur`, `mv_end_eur`,
>    `mv_anchor_eur` and `mv_start_eur_anchor` are retained as supporting duplicates and are not
>    candidate inputs. — plan §3.2, §3.7.2
>
> Everything else in this review stands.

**What was written.** Only this directory. Three read-only inspection scripts under `inspection/`
produced every measured figure quoted below; their outputs are in `inspection/out/`. Stage 1, the
approved methodology, the classical branch and the professional-level research were not touched.

**The one thing to read first.** §3.15 — the original per-candidate evaluation rule, applied unchanged
to ten targets on our largest cells, implies on the order of **10⁵ model fits for the destination family
alone**. That is the one adaptation area where arithmetic, not preference, forces a decision, and it is
the only thing in this document that blocks anything.

**On approach,** recorded once and not revisited: we run the authors' implementation, unmodified, as the
technical foundation. The repository carries no explicit licence; the approved position is to proceed,
with attribution, citation of the paper and the repository at the pinned commit, and documentation of
every adaptation (§7.1). §7.2 is that documentation and the architecture that makes it minimal: four of
the largest adaptation areas are **configuration, not code**, and the entire code surface is **five
substituted functions**. No upstream file is copied or modified, so no permission to redistribute
modified source is assumed or needed.

---

# Part 1 — The original MALMAS implementation

## 1.1 The complete execution flow of a run

The entry point is `MALMAS_random_experiments_async` (`main_demo/pipeline.py:33`). One call is a full
*experiment*: it loops over the seeds the dataset class publishes and performs one generation session
per seed.

```
MALMAS_random_experiments_async                         pipeline.py:33
├── for random in read_data_class.get_seed_list()                   :55   [Titanic → 0, 1, 2]
│   ├── set_params(...)                                             :57   writes global_config
│   ├── read_data() → df_train, df_test, target_column,
│   │                 task_description, description,
│   │                 enrich_description                            :60
│   ├── cache check  memory_files/{task}/{name}/{seed}/{N}_train.csv:70-77
│   │       └── if present: SKIP GENERATION ENTIRELY, load the CSVs
│   ├── get_xgboost_feature_importance(df_train, target)            :80
│   ├── memory_aware_pipeline_async(...)                            :83  ─┐
│   ├── process_new_features_list(train_memory / test_memory)       :132  │
│   ├── cache write                                                 :136  │
│   ├── test_Classifier(df_train, df_test)              → baseline  :139  │
│   └── test_Classifier(base ⊕ new features)            → MALMAS    :142  │
└── DataFrame of per-seed baseline vs MALMAS, plus mean and std     :156  │
                                                                          │
memory_aware_pipeline_async                             pipeline.py:305 ◄─┘
├── pick evaluate_func by task                                      :337-344
├── load prompt_files/codegeneration.txt                            :348
├── Router(prompt_path_list, strategy, min/max, warmup, use_llm)    :353
├── AgentMemory(agent) for ALL six agents, selected or not          :369-377
└── for round_idx in range(Nround):                                 :381
    ├── selected = router.select_agents(round_idx, df, descriptions):386
    ├── await asyncio.gather(run_agent_task(p, ...) for p in selected) :394-400
    ├── router.update_performance(agent, mean gain)                 :403-406
    ├── global_summary = generate_global_conceptual_summary(...)    :408
    └── persist_top_features_and_update_description(...)            :409
        └── the top long_memory_feature_num features BY GAIN per agent are
            concatenated into df_train AND df_test and added to the schema,
            so the next round generates on top of them
├── memory.save_memory() for every agent                            :415
├── dill.dump(func_list) → func_list.pkl                            :418
├── json.dump(router.get_summary()) → router_summary.json           :422
└── return the per-agent POSITIVE feature frames only               :427-431
```

Three properties of this flow matter for us.

**The run is single-target throughout.** `target_column` is a single string. Every gain, every memory
entry and the final score are defined against it.

**Rounds are sequential, agents within a round are concurrent.** `asyncio.gather` runs the selected
agents in parallel against the *same* `df_train` snapshot; the frame only changes between rounds, in
`persist_top_features_and_update_description`. Two agents in the same round therefore cannot see each
other's candidates, and can propose duplicates — deduplicated later by name only
(`process_new_features_list`, `main_func.py:26`, keeps the first of each duplicated column name).

**Caching is total and silent.** If `{Nround}_train.csv` exists under the cache directory, generation
is skipped entirely (`pipeline.py:74-77`) and the agent memories are additionally reloaded from disk
(`memory.py:35`). A re-run with the same `(task, task_name, seed, Nround)` is not a fresh run.

## 1.2 The six agents and their generation strategies

The agents are **prompt files, not classes**. `prompt_path_list` in `global_config.py` names six
templates; the agent's identity is the file's basename (`pipeline.py:172`). All six are driven by the
identical `run_agent_task` code path. The only behavioural difference in code is one line:

```python
des = enrich_description if agent_name == "localpattern" else description   # pipeline.py:180
```

| agent | stated strategy (its prompt) | output cardinality it asks for |
|---|---|---|
| `unaryfeature` | derived features from **one** field with mathematical or encoding expressiveness; explicitly *not* preprocessing | 1–2 per processable field |
| `crosscompositional` | cross-composition across **two or more** fields, integrating their semantics and distributions | 1–2 per `base_columns` group, each group ≥ 2 fields |
| `aggregationconstruct` | group-statistical features — local statistics, group effects, frequency stability, distributional difference. **Its prompt is the only one that forbids using the target column** | 1–2 per valid (categorical × numerical) pair |
| `temporalfeature` | ordering, periodicity and trend over temporal fields; may combine temporal with non-temporal fields | 1–2 per group |
| `localtransform` | quantiles, ranking, outlier tagging, nonlinear compression — robustness to scale and extremes | 1–2 per field |
| `localpattern` | distributional structure — inflection points, frequency shifts, multi-modality, anomaly clusters, locally high-response segments. **Receives the enriched description** | 1–2 per field |

Every template demands the same JSON contract:

```json
[{"base_columns": ["col_a","col_b"],
  "derived_features": [{"name": "...", "type": "numerical|categorical",
                        "transform": "the method of feature generation",
                        "logic": "description of the derivation logic"}]}]
```

and every template carries the instruction *"The derived features must not overlap with the known valid
feature list or invalid feature list."*

## 1.3 How the Router selects agents

`Router` (`router.py:29`) holds a static capability table (`router.py:38-70`) and three selection
strategies. `select_agents` (`router.py:387`):

1. **Warmup.** While `round_idx < warmup_rounds` (default 1), *all* agents run — no selection at all.
2. **Dataset profiling, once.** On the first non-warmup round the dataset is profiled
   (`analyze_dataset`, `router.py:130`). The profile is derived **entirely from
   `description[col]["type"]` strings**, not from the data: columns are bucketed into numerical /
   categorical / datetime by their declared type. `pipeline.py:388` passes the frame only when
   `round_idx == router_warmup_rounds`, so the profile is computed once and never refreshed.
3. **Strategy.**
   - `_data_driven_selection` (`:168`) excludes an agent when its `excluded_if` condition fires —
     `temporalfeature` with no datetime columns, `localtransform` with no numerical columns,
     `aggregationconstruct` with no categorical column, `crosscompositional` on a ≤ 2-column dataset.
   - `_performance_driven_selection` (`:215`) ranks agents by mean gain over the last ten rounds
     (`update_performance`, `:444`) and keeps those at or above `performance_threshold` (default **0.0**).
   - `_hybrid_selection` (`:364`), the default, takes the **union** of the two sets.
   - `_llm_based_selection` (`:314`) is available but **`use_llm` defaults to `False`**, and on any
     parse failure it falls back to `_hybrid_selection`.

**The practical consequence, which the paper's framing does not convey.** With the published defaults
(`strategy="hybrid"`, `use_llm=False`, `min_agents=None`, `max_agents=None`) the cap is
`len(agent_names)` = 6 and the floor is 0, so the union of "passes the type rules" and "mean gain ≥ 0"
selects **effectively all six agents in most rounds**. The Router as shipped prunes an agent only when
that agent is both type-excluded and has strictly negative mean gain. It is a soft filter, not the
subset selector `A(r) ⊆ A` that the module docstring quotes from §4.1.1 of the paper. Making it bind
requires explicitly setting `router_max_agents`.

## 1.4 How prompts are constructed, and what the LLM actually receives

Two LLM calls per agent per round form the generation pipeline, plus two more for memory.

**Call 1 — generation** (`pipeline.py:202-218`). *System* = the agent's prompt template, with up to two
appendices: the global conceptual summary (`:185-186`) and, from round index 1 onward, this agent's own
local conceptual summary (`:194-196`). *User* = four concatenated blocks:

```
json.dumps(description or enrich_description, indent=2)   # the whole schema
+ task_description                                        # the dataset's one-paragraph brief
+ "[Valid features generated]"   + ",".join(positive)     # names only, no definitions
+ "[Invalid features generated]" + ",".join(negative)     # names only
+ ("Ranking of feature importance:\n" + importance_str)   # only when round_idx >= (Nround+1)//2
+ prompt_memory_info                                      # top-5 effective features and their gains
```

Three observations. The **entire schema is re-sent on every call** — no incremental or diffed schema
exists. The **feature-importance block is withheld for the first half of the rounds** and introduced in
the second half (`pipeline.py:199`); `importance_str` is computed once at the start of the run from the
*original* frame (`pipeline.py:80`) and never recomputed, so from round 3 of 4 the agents are ranked
against a stale importance table that excludes everything persisted in rounds 1–2. The **`positive` and
`negative` lists are names only** — the LLM is told which of its own features worked without being told
what they were, and must re-derive the definition from the name.

**Call 2 — code** (`pipeline.py:226-235`). *System* = `prompt_files/codegeneration.txt`. *User* = the
**raw text of the generation response**. The code agent therefore re-parses the JSON itself; it is asked
to encapsulate everything in one function returning a DataFrame of only the derived features, to handle
missing values robustly, and to check that base columns exist.

**Calls 3 and 4 — memory** (`memory.py:174`, `memory.py:234`). One local conceptual summary per agent
per round and one global summary per round, both at temperature 0.6.

`generate_response` (`main_func.py:272`) is a thin `openai.OpenAI` chat call. The configured model is
`deepseek-chat`. Token accounting exists but is **off by default** (`compute_tokens=False`).

## 1.5 From feature description to executable transformation

```
LLM JSON  ──► code LLM ──► extract_and_execute_function ──► func(df) ──► new_fea
                                 main_func.py:315
```

`extract_and_execute_function`:
1. extracts the first ```` ```python ```` block, falling back to a bare `def ...` regex (`:317-321`);
2. finds the function name with `re.search(r"def\s+(\w+)\s*\(")` (`:323`);
3. injects `pd`, `np`, `datetime`, `math`, `time`, `re` into a globals dict (`:328-336`);
4. **dynamically imports every `import` / `from ... import` line the LLM emitted** via
   `importlib.import_module`, logging and swallowing failures (`:337-359`);
5. runs `exec(code, injected_globals, local_vars)` (`:367`) — **unsandboxed, in-process**;
6. returns the function object.

The function is then applied to `df_train.drop(target)` **and** `df_test.drop(target)`
(`pipeline.py:238-239`). Because the generated transformations are stateless pure functions of a row's
own columns, this is not fitting on test — but nothing enforces statelessness, and a generated function
that computed, say, a group mean over the frame it was handed would silently produce a train-fitted and
a test-fitted version.

**The repair loop.** If execution or application raises, the error traceback and the previous code are
fed back to the code LLM for up to **three** attempts (`pipeline.py:224-247`). If all three fail, the
`continue` on `:249` returns to an **unbounded `while True`** (`:208`) which regenerates the whole
response. The outer loop also catches evaluation failures (`:268-270`) and retries forever. There is no
attempt ceiling and no abandonment path: a persistently failing agent-round spends API calls
indefinitely.

## 1.6 How candidates are computed and evaluated

After a successful execution, candidates whose names already exist in `positive + negative +
df_train.columns` are dropped; if nothing survives, the agent-round returns having produced nothing
(`pipeline.py:250-256`). The survivors go to the evaluator.

**Classification** — `evaluate_new_feature_gain_cv_cls` (`main_func.py:442`):

```
base_auc_val, base_acc_val      ← train_cv_Classifier(df_train)                   # 5-fold
for each candidate column c:
    new_auc_val, new_acc_val    ← train_cv_Classifier(df_train ⊕ c)               # 5-fold
    gain(c) = (new_auc_val − base_auc_val) + (new_acc_val − base_acc_val)
```

**Regression** — `evaluate_new_feature_gain_cv` (`main_func.py:380`): `gain(c) = base_nrmse_val −
new_nrmse_val`, where `nrmse = RMSE / mean(y_true)` (`main_func.py:606`).

Both are **leave-one-feature-in marginal gains**: each candidate is evaluated alone against the current
base frame, never jointly. The cost is `1 + K` five-fold cross-validations per agent-round for `K`
candidates.

Four details that do not appear in the paper. The classification gain is the **unweighted sum of an AUC
difference and an accuracy difference** — the `metric` configuration parameter (`"auc"` or `"acc"`) does
**not** affect it; it only selects the final reporting metric in `main_func_evaluate_model`
(`main_func.py:646-665`). The classifier CV is `KFold(shuffle=True, random_state=42)` (`:509`) while the
regressor CV is `KFold(shuffle=False, random_state=None)` (`:585`) — **unshuffled and unseeded**, so for
an ordered frame the regression gain is both biased and irreproducible. Every CV call re-runs
`preprocess_X` (`:503`), which **fills every numeric NaN with 0** (`:228`) and label-encodes every
object column. And `get_model()` is re-instantiated per fold with `random_state=42`, 500 estimators,
`learning_rate=0.02`, `max_depth=6` (`model_factory.py:65-77`).

## 1.7 The exact acceptance, ranking and retention mechanisms

This is the mechanism the brief asks to preserve, so it is stated literally.

**Acceptance** (`pipeline.py:275-299`):

```python
is_effective = each_gain > 0
```

A candidate is accepted if and only if its marginal cross-validated gain is **strictly greater than
zero**. There is no threshold, no significance test, no minimum effect size and no quota. Accepted
columns are appended to `agent_features[agent]["train_positive"]` / `["test_positive"]`; rejected ones to
the matching `_negative` frames, which exist **only to populate the "invalid features" list in later
prompts** and are never returned.

**Ranking** has exactly one use (`persist_top_features_and_update_description`, `main_func.py:95`):

```python
top_features = gain_df.sort_values(by="gain", ascending=False).head(top_k)
```

with `top_k = long_memory_feature_num` (4 in the README's example). These top features **per agent per
round** are concatenated into `df_train` and `df_test` and registered in `description`, so later rounds
can compose on them. Ranking does **not** gate acceptance: a feature can be accepted and never
persisted.

**Retention.** The run returns `agent_features[a]["train_positive"]` for every agent
(`pipeline.py:427-428`), concatenated and name-deduplicated by `process_new_features_list`. So:

> **every candidate with gain > 0 is retained; every candidate with gain ≤ 0 is discarded; a
> strict subset of the retained ones (the top `k` per agent-round by gain) additionally becomes part of
> the base frame for subsequent rounds.**

**A defect in the retention step that we must fix.** `persist_top_features_and_update_description`
builds the schema entry for a persisted feature as

```python
description[fname] = {"description": row.get("logic", "No description available"),
                      "type":        row.get("type",  "unknown")}            # main_func.py:106-109
```

but `row` comes from the gain frame, whose columns are only
`feature, base_auc_val, new_auc_val, auc_gain, base_acc_val, new_acc_val, acc_gain, gain`
(`main_func.py:485-493`). **`logic` and `type` are never present.** Every persisted feature therefore
enters the schema as `"No description available"` / `"unknown"`, and the generation agents compose later
rounds on top of features they cannot read. The `logic` strings *are* preserved in procedural memory
(`memory.py:45`), so the information exists — it simply never reaches the schema. This is item 3 of
`FEATURE_ENGINEERING_REVIEW.md` §9, independently confirmed here from source.

## 1.8 The internal predictive model

`get_model` (`model_factory.py:59`) supports `xgboost` (default), `lightgbm`, `catboost`,
`random_forest`, a Torch `MediumMLP`, and TabPFN. The default used throughout evaluation is
`XGBClassifier` / `XGBRegressor` with `n_estimators=500, learning_rate=0.02, max_depth=6,
random_state=42, tree_method="hist"`. It is trained exclusively on `df_train` — the development side —
and the test frame is touched only in the two final `test_Classifier` calls that produce the reported
baseline-versus-MALMAS comparison (`pipeline.py:139-146`). Under our approved design this internal model
is a scoring instrument inside generation and is never reported as a predictive result
(`FEATURE_ENGINEERING_REVIEW.md` §1.2).

## 1.9 The memory system

`AgentMemory` (`memory.py:12`) holds **five** stores, one file per agent per run
(`{cache_dir}/{Nround}_{agent}_memory.json`):

| store | written by | contents | where it is read |
|---|---|---|---|
| `procedural` | `record_procedure` (`:45`), accepted features only | `base_columns, transform, feature_name, type, description(=logic), agent_name, round_idx` | `mechanical_summary_for_conceptual` and `generate_conceptual_summary_llm` — **never injected into a generation prompt** |
| `unused_procedural` | `record_unused_procedure` (`:58`), rejected features | same fields | `get_positive_negative_columns` → the "invalid features" name list |
| `feedback` | `record_feedback` (`:78`), accepted only | `feature_name, metric, value(=gain), effective, round_idx, agent_name, base_columns, type` | `summarize_feedback` → top-5 by gain, into the prompt |
| `conceptual` | `record_conceptual` (`:106`) | the LLM-written rule text, appended each round | surfaced through `conceptual_summary`, appended to the system prompt at `pipeline.py:194-196` |
| `global_summary` | `generate_global_conceptual_summary` (`:234`) | the cross-agent synthesis, copied into every agent's memory | appended to the system prompt at `pipeline.py:185-186` |

**Procedural memory is recorded but not used in generation.** `generate_prompt_section` is called with
`use_procedural=False` (`pipeline.py:190-193`), and the `summarize_procedural` method it would call is
**commented out of the class** (`memory.py:71-75`) — passing `use_procedural=True` would raise
`AttributeError`. The conceptual block inside the same method is also commented out (`memory.py:125-127`)
and is instead appended directly by the pipeline. Procedural memory influences generation only
indirectly, through the transform/field/type frequency counts that
`mechanical_summary_for_conceptual` (`:143`) feeds to the conceptual summariser.

**Conceptual memory is gated.** `generate_conceptual_summary_llm` (`:174`) refuses to call the LLM until
the agent has at least `min_effective` accepted features, setting the literal string
`"Few valid features, no available information at the moment."` instead — which is then appended to the
system prompt as that agent's conceptual memory.

**Memory activates in round 2.** `should_use_memory(round_idx, warmup_round=1)` (`:130`) is
`round_idx >= 1`. Round 1 runs with no feedback and no local conceptual memory, and with
`global_summary = None`.

**Memory persists across runs.** `_load_memory` (`:35`) silently repopulates from the cache file, and
`__del__` (`:31`) writes on garbage collection. Reproducibility requires a clean cache directory.

## 1.10 How information accumulates across rounds

Four channels, in the order they take effect:

1. **The base frame and the schema.** The top-`k`-by-gain features per agent-round are added to
   `df_train`/`df_test` and to `description`; the enriched description is extended for them
   (`main_func.py:114-120`). This is the only channel that changes what the *evaluator* sees — later
   gains are marginal with respect to a frame that already contains earlier winners.
2. **The positive/negative name lists**, union across the agent's whole history.
3. **Feedback memory**, top five accepted features by gain, with their gain values.
4. **Conceptual memory**, local then global, re-written every round.

A fifth, weaker channel: `importance_str`, injected from the midpoint round onward but computed once
before round 1.

## 1.11 What a run returns and saves

| artifact | path | contents |
|---|---|---|
| feature matrices | `{cache_dir}/{Nround}_train.csv`, `_test.csv` | the accepted (gain > 0) features only, name-deduplicated |
| agent memories | `{cache_dir}/{Nround}_{agent}_memory.json` | all five stores, including `unused_procedural` — **the only record of rejected candidates** |
| transformations | `{cache_dir}/func_list.pkl` | a `dill`-pickled flat list alternating `[func, [column names], func, [names], ...]` (`pipeline.py:259`) |
| router summary | `{cache_dir}/router_summary.json` | selection counts, mean performance, strategy, dataset profile |
| the returned table | in memory | per-seed baseline vs MALMAS test score, with mean and std |

**What is *not* saved:** the generation JSON itself, the generated source code as text, per-candidate
gain values outside memory, prompts, token counts, costs, timings, model/temperature/seed provenance, or
any link from a feature back to the exact round and code that produced it. `func_list.pkl` holds
executable closures but no source and no ordering guarantee tied to a named feature.

## 1.12 Paper versus implementation — the gaps that matter

| # | as described | as implemented | consequence for us |
|---|---|---|---|
| 1 | a Router Agent selects `A(r) ⊆ A` | rule-based union of two permissive filters; `use_llm=False`; no cap by default | selection rarely binds — must be configured deliberately, and the configuration recorded |
| 2 | multi-level memory guides generation | **procedural memory never enters a generation prompt**; its summariser is commented out | the "operations attempted" channel the paper describes is inactive |
| 3 | accepted features enrich the schema | `logic`/`type` read from a frame that has neither → `"No description available"` | **blocks Method B**: LLM-Select needs meaningful descriptions (§10.1) |
| 4 | a configurable evaluation metric | classification gain is always `ΔAUC + ΔACC`; `metric` only affects final reporting | the acceptance rule is fixed in form; we must state it as such |
| 5 | cross-validated candidate scoring | classifier CV shuffled and seeded; **regressor CV unshuffled and unseeded** | regression gains are order-dependent and irreproducible as shipped |
| 6 | an ablation path without memory | `main_demo/ablations.py` is referenced by the README and the notebooks but **is absent from the repository** | the published memory ablation cannot be reproduced from this code |
| 7 | — | `fill_values_from_data(description, df)` uses the **full frame**, not the training split (`Titanic.py`), and `enriched_description.json` is cached across splits | category inventories from test rows reach the prompt |
| 8 | — | `enrich_field_info_for_local_pattern` computes `target_bin_avg`, a per-decile **target mean**, into the prompt (`main_func.py:179-190`) | target-conditioned statistics reach the generator — leakage into generation |
| 9 | bounded repair | inner repair bounded at 3; **outer `while True` is unbounded** (`pipeline.py:208`) | an unrecoverable agent-round spends API calls without limit |

Items 3, 5, 8 and 9 correspond to adaptations 3, 5, 4 and 9 of `FEATURE_ENGINEERING_REVIEW.md` §9; this
investigation **confirms all four independently from source**, and adds items 1, 2, 4, 6 and 7, which
were not previously recorded.

---

# Part 2 — Connection to our datasets

## 2.1 What one MALMAS run must be handed

The original contract is a six-tuple from `read_data()`. Mapped onto a frozen Stage 1 cell
`(family, position, setting)`, it becomes:

| the original expects | our source | notes |
|---|---|---|
| `df_train` | the cell's parquet, rows where `split == "development"` | the `split` column inside the dataset is authoritative; it is never re-derived |
| `df_test` | the same file, `split == "test"` | **not read during generation at all** — see §2.4 |
| `target_column` (one string) | 1–10 target columns, from the registry role `target` | the single largest structural difference |
| `task_description` | written per cell | must declare the objective, the position, the setting, the unit of observation, the prediction moment and the full target list |
| `description` | built from `available_to_feature_engineering` + the registry's `justification` and `brief_category` | **not** `in_predictive_allow_list` |
| `enrich_description` | the same, with development-only distributional statistics | `target_bin_avg` removed (§3.13) |
| `get_seed_list()` | a single recorded seed per cell | the published design freezes one generation run per cell (§15.2), not a seed sweep |

## 2.2 The measured input surface, all 32 cells

Produced by `inspection/x01_input_surface.py`; full tables in `inspection/out/x01_cells.csv`,
`x01_blocks.csv`, `x01_targets.csv`.

| family | pos | setting | rows | dev | players | available cols | raw metric cols | context | targets |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| classification_A | DEF | single | 795 | 653 | 795 | 176 | 71 | 24 | 1 |
| classification_A | DEF | multi | 2,417 | 1,981 | 837 | 787 | 355 | 67 | 1 |
| classification_A | FWD | single | 490 | 398 | 490 | 170 | 68 | 24 | 1 |
| classification_A | FWD | multi | 1,504 | 1,227 | 578 | 757 | 340 | 67 | 1 |
| classification_A | GK | single | 135 | 110 | 135 | 76 | 21 | 24 | 1 |
| classification_A | GK | multi | 405 | 330 | 135 | 287 | 105 | 67 | 1 |
| classification_A | MID | single | 681 | 553 | 681 | 176 | 71 | 24 | 1 |
| classification_A | MID | multi | 1,977 | 1,604 | 750 | 787 | 355 | 67 | 1 |
| classification_B | DEF | single | 1,431 | 1,154 | 1,431 | 165 | 71 | 18 | 2 |
| classification_B | DEF | multi | 2,293 | 1,880 | 1,116 | 782 | 355 | 67 | 2 |
| classification_B | FWD | single | 912 | 733 | 912 | 159 | 68 | 18 | 2 |
| classification_B | FWD | multi | 1,444 | 1,172 | 750 | 752 | 340 | 67 | 2 |
| classification_B | GK | single | 255 | 211 | 255 | 65 | 21 | 18 | 2 |
| classification_B | GK | multi | 395 | 319 | 194 | 282 | 105 | 67 | 2 |
| classification_B | MID | single | 1,156 | 938 | 1,156 | 165 | 71 | 18 | 2 |
| classification_B | MID | multi | 1,826 | 1,480 | 925 | 782 | 355 | 67 | 2 |
| market_value | DEF | single | 20,546 | 16,420 | 20,546 | 165 | 71 | 18 | 6 |
| market_value | DEF | multi | 76,634 | 61,241 | 23,029 | 777 | 355 | 62 | 6 |
| market_value | FWD | single | 15,294 | 12,249 | 15,294 | 159 | 68 | 18 | 6 |
| market_value | FWD | multi | 50,426 | 40,442 | 18,394 | 747 | 340 | 62 | 6 |
| market_value | GK | single | 4,978 | 3,993 | 4,978 | 65 | 21 | 18 | 6 |
| market_value | GK | multi | 15,432 | 12,264 | 4,638 | 277 | 105 | 62 | 6 |
| market_value | MID | single | 17,239 | 13,815 | 17,239 | 165 | 71 | 18 | 6 |
| market_value | MID | multi | 61,194 | 49,067 | 21,530 | 777 | 355 | 62 | 6 |
| destination_performance | DEF | single | 7,274 | 5,807 | 7,199 | 198 | 71 | 51 | 10 |
| destination_performance | DEF | multi | 27,337 | 21,763 | 15,464 | 803 | 355 | 88 | 10 |
| destination_performance | FWD | single | 5,671 | 4,507 | 5,604 | 192 | 68 | 51 | 10 |
| destination_performance | FWD | multi | 19,798 | 15,842 | 11,637 | 773 | 340 | 88 | 10 |
| destination_performance | GK | single | 1,416 | 1,150 | 1,391 | 98 | 21 | 51 | 6 |
| destination_performance | GK | multi | 4,364 | 3,461 | 2,616 | 303 | 105 | 88 | 6 |
| destination_performance | MID | single | 5,730 | 4,546 | 5,677 | 198 | 71 | 51 | 10 |
| destination_performance | MID | multi | 21,312 | 17,006 | 13,105 | 803 | 355 | 88 | 10 |

Three facts follow directly.

**The input boundary is the union, not the metric block.** `available_to_feature_engineering` =
`predictive_input` ∪ `known_destination_context` ∪ `history_structure`. Using
`in_predictive_allow_list` instead would hand a destination cell 153 columns where 303 are permitted —
it would discard the entire availability structure and all 27 known-context columns, and would silently
make adaptive historical expressions (§3.9) inexpressible.

**The 27 known destination-context columns are confirmed available as inputs.** Measured from the
registry, identical in all eight destination cells: `club_key_d`, `club_family_d`, `club_level_d`,
`fmt_d`, `tier_d`, `tier_best_d`, `cross_calendar`, `same_club_family`, `same_period`,
`start_gap_days`, `tm_arrival_date_d`, `transfer_cutoff`, `win_start_d`, `win_end_d`, and the thirteen
`ctx_*` columns (`ctx_dst_club`, `ctx_dst_club_level`, `ctx_dst_competition`, `ctx_dst_season_format`,
`ctx_dst_tier`, `ctx_dst_tier_best`, `ctx_src_competition`, `ctx_src_tier`, `ctx_tier_change`,
`ctx_cross_calendar`, `ctx_is_return`, `ctx_same_club_family`, `ctx_within_season`). Several are
near-duplicate pairs (`tier_d` / `ctx_dst_tier`, `cross_calendar` / `ctx_cross_calendar`,
`same_club_family` / `ctx_same_club_family`, `club_level_d` / `ctx_dst_club_level`); the schema we hand
the LLM should describe the **concept** once and name both columns, rather than present them as
independent fields.

**Target availability is independent only in market value.** Measured development coverage:

| horizon | DEF | FWD | GK | MID |
|---|---:|---:|---:|---:|
| `y_1` / `mv_t1_eur` (multi) | 93.6% | 93.8% | 90.4% | 93.9% |
| `y_2` / `mv_t2_eur` (multi) | 72.8% | 73.8% | 70.3% | 73.4% |
| `y_3` / `mv_t3_eur` (multi) | **55.2%** | **56.7%** | **53.9%** | **56.3%** |

All 72 destination target cells and both classification targets are at 99.8–100% coverage: the
900-minute eligibility gate already guarantees the destination outcome exists. **So the "independent
target availability" problem is specific to the market-value family** and does not complicate the other
three. The thinnest cell in the whole study remains market value GK multi `y_3`: 6,606 development
observations against 154 inputs.

## 2.3 What goes to the LLM, and what stays local

> **No row of data is transmitted. The API receives a schema, a task statement and the run's own
> accumulated memory — nothing else.**

| stays entirely local | goes to the API |
|---|---|
| every data row of every cell | column **names** within the available block |
| the parquet files, the `split` column, `pid` | each column's professional meaning and unit |
| all target values | its declared semantic type |
| all candidate computation and materialisation | aggregate statistics: min/max/mean/std/skew/kurtosis, outlier share — **development rows only** |
| all cross-validated gain evaluation | per-slot missingness, and the structural-vs-genuine rule |
| the generated transformation code, once executed | for categoricals: cardinality and the top values with frequencies |
| feature values, feature matrices, the test split | the task statement and the target names with coverage |
| | the accepted/rejected feature **name** lists and the top-5 gains |
| | the local and global conceptual summaries |

Two rules follow from the original implementation's defects (§1.12 items 7 and 8). **Every statistic in
the schema is computed on development rows only** — the original fills categorical inventories from the
full frame and caches the enriched description across splits. **No target-conditioned statistic is
included** — the original's `target_bin_avg` is a per-decile target mean and is removed.

## 2.4 `df_test` during generation

The original applies every accepted transformation to the test frame inside the loop and keeps the
result. For our purposes that is unnecessary: a frozen candidate pool is a list of named, executable
definitions, and the test matrix can be materialised once, after selection, at evaluation time. The
recommended direction is to **withhold the test split from the generation process entirely**, which
removes a whole class of leakage risk at no methodological cost — and, as §7.2.3 shows, at no
implementation cost either, since the only code that touches `df_test` outside the agent loop lives in
the benchmarking wrapper we do not call. Open decision D5 (§7.3).

## 2.5 A concrete input structure, from a real schema

Built by `inspection/x03_prompt_payload.py` from `destination_performance/GK_multi.parquet`, development
rows only. Files in `inspection/out/example_payload/`.

**Schema entry — a raw metric, concept-level, with the slot axis declared once:**

```json
"Save rate, %": {
  "description": "approved GK metric at history slot s1",
  "block": "approved raw predictive information",
  "kind": "raw_metric",
  "type": "numerical",
  "season_slots": [1, 2, 3, 4, 5],
  "statistics_s1": {
    "min": 25.0, "max": 100.0, "mean": 69.662674, "std": 7.252006,
    "skewness": -0.601521, "kurtosis": 2.850399, "outlier_ratio_3sigma": 0.011311 },
  "missing_ratio_by_slot": {"1": 0.0038, "2": 0.0012, "3": 0.282, "4": 0.4915, "5": 0.653}
}
```

**The slot contract, stated once at the head of the schema instead of 5× per metric:**

```json
"_schema": {
  "unit_of_observation": "one arrival: player x source season x destination club",
  "history_representation": {
    "slots": "s1..s5, s1 = the season immediately before the transfer cutoff, s5 the oldest",
    "column_pattern": "<concept>_s<k>",
    "availability_pattern": "avail_<concept>_s<k>  (boolean; False = the season was never played, not a failed measurement)",
    "slot_presence": "slot_s<k>  (null = the player has no k-th prior season at all)",
    "rule": "a null in <concept>_s<k> where avail_<concept>_s<k> is False is STRUCTURAL absence and must not be imputed as a value; where it is True the measurement is genuinely missing"
  }
}
```

**A context column, with its cardinality bounded:**

```json
"ctx_dst_competition": {
  "description": "the destination environment and the transfer's own character, fixed by the agreement and known at the cutoff",
  "block": "known destination context", "kind": "context", "type": "categorical",
  "n_unique": 131,
  "top_values": ["Serie C", "Championship", "League One", "League Two", "Segunda RFEF", "..."],
  "top_frequencies": [140, 72, 70, 67, 62, "..."],
  "truncated": true
}
```

**The task statement:**

```
Objective: destination performance. For a player arriving at a new club, predict the per-90
professional output the player will record in the destination spell.
Position: GK.  Historical representation: multi-season.
Unit of observation: one arrival (player x source season x destination club). Development rows:
3461, drawn from 2082 distinct players; a player appears in exactly one of development and test.

Targets (6, evaluated independently; one shared feature pool serves all of them):
  y_Accurate passes, %           valid on 100.0% of development rows
  y_Conceded goals per 90        valid on  99.8% of development rows
  y_Exits per 90                 valid on  99.8% of development rows
  y_Forward passes per 90        valid on 100.0% of development rows
  y_Passes per 90                valid on 100.0% of development rows
  y_Shots against per 90         valid on  99.8% of development rows

Prediction moment: the transfer cutoff. Every input column is known at or before that moment.
Destination-side outcomes, post-cutoff valuations and eligibility-only columns are withheld and
are not in the schema you are given.
Known destination context: the destination club, its competitive tier and league, the season
window and the arrival date ARE known at the cutoff and ARE available as inputs.
```

## 2.6 Schema size — measured, not estimated

`inspection/x03_payload_sizes.csv`. One entry per **column** versus one entry per **concept**:

| setting | columns per cell | concepts per cell | ratio |
|---|---|---|---|
| single | 65 – 198 | 57 – 194 | 1.02× – 1.21× |
| multi | 277 – 803 | 66 – 203 | **2.94× – 4.74×** |

Over all 32 cells: **12,868 column entries → 4,660 concept entries, 63.8% fewer**. For the worked
example the rendered JSON falls from 78,694 bytes (303 entries) to 44,082 bytes (102 entries), a 44%
byte reduction — smaller than the entry reduction because the concept entries carry per-slot
missingness that the naive form does not.

This confirms the §7.13 compression decision quantitatively, and adds a finding: **compression buys
almost nothing in the sixteen single-season cells** (1.02×–1.21×), because they have no slot axis to
collapse. The §15.2 claim that single-season runs are the cheapest in the set is correct for a different
reason than compression — they simply have fewer columns.

**The complete dataset is never transmitted.** The largest schema payload in the study is roughly
11–20k tokens for one multi-season destination cell, sent once per generation call.

---

# Part 3 — Necessary adaptations

Each area below states what the original does, why that is insufficient here, which components change,
the proposed direction, and what remains open. **MALMAS's candidate evaluation and acceptance
principles are preserved throughout** — the marginal cross-validated gain, the `gain > 0` acceptance
rule, the top-`k`-by-gain persistence, the six agents, the Router, the memory system and the two-stage
JSON → Python pipeline. Where this part proposes a change to evaluation it is to the *scope* of the
computation (which rows, which targets, which folds), never to the rule applied to the result. **No
preprocessing, normalisation or imputation procedure is decided here.**

### 3.1 Parquet loading

*Original:* `pd.read_csv` inside a hand-written per-dataset class, with `train_test_split` on a random
seed and the target taken as the last column (`data_file/Titanic/Titanic.py`).
*Why adapt:* our data are 32 parquet files with a pre-assigned, player-grouped `split` column that must
never be re-derived; the "last column is the target" convention does not hold; several families carry
multiple targets.
*Changes:* **none to upstream.** `read_data_class` is duck-typed (§7.2.2), so one generic loader of
ours satisfies the contract and the 21 bundled dataset classes are simply unused.
*Direction:* a single `Stage1Cell` reader keyed by `(family, position, setting)` that reads the parquet,
partitions on the dataset's own `split` column, takes inputs from
`STAGE_01_INPUT_SPECIFICATION.json → available_to_feature_engineering`, takes targets from the registry
role `target`, and asserts that the column sets it loaded match the specification exactly. `get_seed_list`
returns one recorded seed.
*Open:* none of substance. Note that the two classification versions **share one split group**, so any
cross-version comparison must respect that.

### 3.2 Claude Haiku integration

*Original:* `openai.OpenAI(api_key, base_url)` chat completions against `deepseek-chat`, temperature
from config, with token counting disabled by default (`main_func.py:272`).
*Why adapt:* the approved design uses Claude (`FEATURE_ENGINEERING_REVIEW.md` §16.1), and §4 of this
brief requires token and cost accounting per run, which the original does not record.
*Changes:* `generate_response` only, by substitution on three modules (§7.2.3, item 1); its signature
and every call site are unchanged.
*Direction:* replace the body with a native Anthropic SDK call, keeping the `(system, user,
assistant, error)` message construction identical so the repair protocol is byte-for-byte the same.
Record `input_tokens`, `output_tokens`, cache-read tokens, model id, temperature, stop reason and
latency for **every** call into the run log. Prompt caching across the agents of a round is the natural
lever, since all six receive the same schema block.
*Open:* **D1** — which Claude model. The approved review discusses Haiku; the current Haiku generation is
`claude-haiku-5-5`. Model choice affects code-generation reliability (the repair loop) and therefore
both cost and the candidate pool, so it should be fixed by approval and recorded, not drifted.

### 3.3 Three-class classification

*Original:* `train_cv_Classifier` already handles multiclass — `roc_auc_score(..., multi_class="ovr",
average="macro")` when more than two classes are present (`main_func.py:549-555`), with `accuracy_score`
alongside.
*Why adapt:* mostly it does not need adapting, which is the finding. Two residual issues: the CV is
`KFold`, not stratified, and classification_A GK single has **110 development rows whose class counts
are Regular 75 / Elite 28 / Superstar 7**. Under an unstratified five-fold split the Superstar class
averages 1.4 rows per fold, so a fold with none of them is likely, and the per-class AUC is then
undefined.
*Changes:* CV construction only.
*Direction:* `StratifiedGroupKFold` by player (which §3.12 requires anyway), which resolves stratification
and grouping in one change. The gain formula `ΔAUC + ΔACC` is left exactly as published.
*Open:* **D2** — the fold count for the smallest classification cells. Five folds over 110 rows is
thin; the alternative is to keep five folds and accept the variance, which is the conservative choice
because it leaves the published rule untouched.

### 3.4 Shared feature generation across multiple targets

*Original:* strictly single-target. `target_column` is one string; one gain per candidate; memory,
prompts and the Router's performance signal are all defined on it.
*Why adapt:* the approved architecture is **one shared feature pool per representation cell**
(`FEATURE_ENGINEERING_REVIEW.md` §15.1), with up to ten targets served by it. Separate MALMAS runs per
target are explicitly out of scope.
*Changes:* the evaluator returns a vector instead of a scalar; the acceptance rule consumes an
aggregate of that vector; memory and the Router read the aggregate; the prompts declare the target
family.
*Direction — and this is the point at which the acceptance principle must be preserved carefully:*

```
for each candidate c:
    for each target t with a valid value on this cell:
        gain_t(c)  =  the ORIGINAL marginal CV gain, computed exactly as published
                      (ΔAUC + ΔACC for classification; Δnrmse for regression)
    g(c)           =  equally weighted mean of the per-target gains, each normalised
                      to a relative, unit-free scale
    accept(c)      =  g(c) > 0                     ← the published rule, unchanged in form
```

The per-target vector is retained in full and written to memory and to the candidate log; the aggregate
is what the `> 0` test and the top-`k` ranking consume. This is adaptation 7 of §9 and it is the minimal
generalisation: the rule *"accept if the marginal cross-validated gain is positive"* is applied to
exactly one number, as published; only the definition of that number widens from one target to the mean
over the target family.
*Open:* **D3** — the normalisation that makes per-target gains commensurable. A regression gain in
`Δnrmse` units is not comparable across ten targets with different scales, and an unnormalised mean
would let the noisiest target dominate. §9 specifies "relative, unit-free, equally weighted"; the exact
expression needs approval. Related: whether a candidate positive on one target and negative on nine
should be accepted — under the aggregate rule it is not, which is the published behaviour applied to the
aggregate and is the recommended reading.

### 3.5 Independent target availability across market-value horizons

*Original:* no concept of per-target validity; a row is either in the frame or not.
*Why adapt:* measured above — `y_1` is valid on 90–94% of development rows, `y_2` on 70–74%, `y_3` on
**54–63%**. A single row set cannot serve all three.
*Changes:* the per-target gain loop in the evaluator.
*Direction:* each target's gain is computed on **its own valid subpopulation** — the rows where that
target is non-null — and the valid count is recorded beside the gain. The candidate's inputs are
unchanged; only the evaluation row set differs per target. Nothing is imputed and no row is dropped
from the pool because another horizon is missing.
*Open:* **D4** — whether a per-target gain computed on 54% of the rows should carry the same weight in
the aggregate as one computed on 94%. Equal weighting is what §9 specifies and is the default; the
alternative (weighting by valid count) would make the aggregate a different statistic and should be
decided deliberately, not drifted into. The valid counts must be reported with the gains either way.

### 3.6 Shared representations across destination targets

*Original:* n/a.
*Why adapt:* this is the same mechanism as §3.4, but the destination family is where it bites — ten
targets for outfield positions, six for goalkeepers, all at ~100% coverage, all drawn from the same
71-metric base as the inputs.
*Changes:* none beyond §3.4; the uniform coverage means no per-target subpopulation handling is needed
here.
*Direction:* one pool, ten gains, equally weighted aggregate.
*Open:* the §16.3 pilot question — **does the aggregate collapse onto the easiest target?** With ten
correlated per-90 outcomes, an aggregate can be driven by one or two of them while appearing
multi-target. The per-target vector is retained precisely so this is measurable; the pilot must measure
it (§5.4).

### 3.7 Variable historical depth

*Original:* no concept of depth. Every column is a flat field.
*Why adapt:* multi-season cells carry five season slots at `_s1.._s5` (classification_B uses
`_rs1.._rs5`), and depth varies per row.
*Changes:* schema construction, the generation prompt, and feature materialisation.
*Direction:* declare the slot axis once in the schema header (§2.5), give per-slot statistics and
per-slot missingness per concept, expose `slot_s<k>` as the depth indicator, and enforce
`min_slots_required` at materialisation (adaptation 2 of §9) so a candidate that needs three seasons is
simply undefined for a two-season player rather than silently wrong. The single-season cells carry no
slot axis at all, so no historical candidate is expressible there — which is the separation working as
designed.
*Open:* **D6** — whether `min_slots_required` is declared by the generating agent in its JSON (an extra
field in the contract) or inferred from the columns the generated code touches. Inference is more robust
but may be defeated by code that branches; declaration is checkable but trusts the LLM. The safe answer
is both, with disagreement treated as a rejected candidate.

### 3.8 Structural and genuine missingness

*Original:* `preprocess_X` sets every numeric NaN to **0** (`main_func.py:228`) before every single CV
fit. Categorical NaNs become the literal string `"NA"` and are then label-encoded.
*Why adapt:* measured over the multi-season cells, the share of rows with no season at slot `k`:

| family | s1 | s2 | s3 | s4 | s5 |
|---|---:|---:|---:|---:|---:|
| classification_A | 0.0% | 0.0% | 33.1–33.6% | 66.4–66.9% | 66.4–66.9% |
| classification_B | 0.0% | 0.0% | 46.9–49.1% | 82.3–83.3% | 82.3–83.3% |
| market_value | 0.0% | 0.0% | 22.7–25.6% | 42.2–47.0% | 58.4–63.7% |
| destination_performance | 0.0% | 0.0% | 24.8–28.1% | 45.4–49.0% | 61.4–65.4% |

Filling those with 0 does not impute a value: it asserts that a goalkeeper who had no third prior season
recorded a save rate of 0%, for 28% of the goalkeeper destination population. It would corrupt every
gain the evaluator computes.
*Changes:* `preprocess_X` (adaptation 1 of §9) and the schema.
*Direction:* remove the numeric `fillna(0)` and pass NaN straight to XGBoost, whose sparsity-aware
splitting handles it natively. Carry the `avail_<concept>_s<k>` booleans as first-class inputs so the
distinction is available to both the model and the generating agents, and state the rule explicitly in
the schema header: **`avail` False = the season was never played; `avail` True with a null value = a
genuine measurement gap.** Measured genuine missingness is small (0.03–2.99% of metric cells) and
structural dominates.
*Open:* none at this stage. Imputation is deliberately not decided here, per the brief.

### 3.9 Adaptive historical feature expressions

*Original:* nothing prevents or encourages slot-aware expressions, because the original has no slots.
*Why adapt:* without an instruction, an agent handed `Save rate, %_s1 .. _s5` will tend to write
fixed-slot differences (`_s1 − _s3`), which are undefined for a third of the population, instead of
reductions over the observed slots (mean over available slots, trend over available slots, count of
observed slots), which are defined for everyone.
*Changes:* the generation prompt (adaptation 2b of §9) and the audit.
*Direction:* the prompt states the population share at each depth and requires a reduction over observed
slots wherever a fixed-slot expression would express the same quantity. This is a prompt-level
requirement, not a change to the method — adaptations 3.7 and 3.8 already make adaptive candidates
expressible.
*Open:* **D7** — whether a fixed-slot candidate is *rejected* or merely *recorded with its reduced
computable population*. Rejection changes the acceptance mechanism and is not recommended; recording the
computable share and letting the gain speak preserves MALMAS's rule. The §5 pilot must verify that
agents actually produce slot-indexed expressions rather than defaulting to slot 1.

### 3.10 Categorical and competitive context

*Original:* `LabelEncoder` fit on train, unseen test categories mapped to `−1` (`main_func.py:252-266`).
Category inventories reach the prompt from the **full** frame (`fill_values_from_data`).
*Why adapt:* our categorical context is high-cardinality and semantically meaningful.
`ctx_dst_competition` has **131 distinct values**; `club_key_d` is far higher. Ordinal label encoding
imposes a meaningless order on league names. And the destination cells carry **6 datetime columns**
(`transfer_cutoff`, `win_start_d`, `win_end_d`, `tm_arrival_date_d`, `mv_pre_transfer_date`,
`ctx_mv_pre_transfer_date`) and **14 string columns**; the non-destination cells carry 0 datetime and 3
string columns (`birth_country`, `foot`, `passport_country`).
*Changes:* schema construction and the encoding step inside `preprocess_X`.
*Direction:* in the schema, give cardinality plus the top values with frequencies, truncated and marked
`truncated: true`, computed on development rows only — never the full inventory of 131 league names, and
never any value seen only in test. Keep the ordinal encoding for the internal scoring model as
published (it is a tree model and this is MALMAS's own mechanism, not our downstream pipeline), but fit
it on development and record the mapping. Tier columns (`ctx_dst_tier`, `tier_d`, `ctx_tier_change`) are
already numeric and genuinely ordinal, so they need nothing.
*Note for the Router:* `analyze_dataset` buckets columns by their declared `type` string. The six
datetime columns in the destination cells mean `temporalfeature` is **enabled there and type-excluded in
the other 24 cells** — a real, intended asymmetry that must be recorded in the run manifest rather than
discovered later.
*Open:* **D8** — whether `club_key_d` (thousands of levels, an identifier of a specific club) belongs in
the schema the LLM sees at all, or should be described only as "destination club identity, high
cardinality" without values. It is a legitimate input; the question is only what its schema entry says.

### 3.11 Preserving professional meanings and feature descriptions

*Original:* the dataset's own `description` carries one sentence per column; **persisted generated
features lose theirs** to the `row.get("logic", ...)` defect (§1.7).
*Why adapt:* twice over. Our 81 metric names are professional terms whose meaning the model must not
have to guess (`Progressive passes per 90` is not self-explanatory as a quantity, a unit or a
denominator). And `FEATURE_ENGINEERING_REVIEW.md` §10.1 records the verified finding that **LLM-Select
falls below random on 5 of 7 classification and 6 of 7 regression datasets when feature names are
anonymised** — so Method B depends on the generated descriptions surviving.
*Changes:* `persist_top_features_and_update_description` (adaptation 3 of §9) and schema construction.
*Direction:* join the gain frame back to the generation JSON on the feature name and carry `logic`,
`transform`, `type` and `base_columns` into the schema entry, exactly as `find_feature_metadata`
(`main_func.py:860`) already extracts them for memory. For the raw metrics, build the schema entries
from the approved metric register (`FEATURE_ENGINEERING_REVIEW.md` §16.2) — name, professional meaning,
unit class, denominator partner — not from the column name alone.
*A related finding not previously recorded:* before fitting, MALMAS rewrites every column name with
`re.sub(r"[^a-zA-Z0-9_]", "_", name)` (`main_func.py:642`), so `Accurate passes, %` becomes
`Accurate_passes___` and `Short / medium passes per 90` becomes `Short___medium_passes_per_90`.
**Checked: across all 81 approved metric names and all 405 slot-suffixed variants, this produces zero
collisions** (`inspection/x02_schema_hazards.out`, H1), so it is safe — but the fitted model's feature
names differ from the names the LLM proposed, and provenance must record both.

### 3.12 Player-grouped internal evaluation within development

*Original:* `KFold(n_splits=5, shuffle=True, random_state=42)` for classification; `KFold(shuffle=False,
random_state=None)` for regression. No grouping, no stratification, and the regression variant is
unshuffled and unseeded.
*Why adapt:* players recur. Market value DEF multi has 61,241 development rows from 23,029 players —
2.66 rows per player; destination DEF multi has 21,763 rows from 15,464 players. Row-level folds put the
same player on both sides of a fold, inflating every gain and biasing acceptance toward features that
encode player identity.
*Changes:* CV construction only (adaptation 5 of §9).
*Direction:* `GroupKFold` / `StratifiedGroupKFold` on `pid`, seeded, for both task types. This is
internal to MALMAS's scoring and is **separate from** the frozen 80/20 development/test split, which is
never re-derived and never crossed. The test split is not involved in generation at all (§2.4).
*Open:* **D2** again (fold count on the small cells), and whether the internal fold assignment is fixed
once per cell and reused for every candidate — it should be, so gains are comparable across candidates
and rounds.

### 3.13 Leakage prevention

*Original:* two active leaks and one latent one. `target_bin_avg` puts **per-decile target means into
the prompt** (`main_func.py:179-190`). `fill_values_from_data` builds category inventories from the
**full frame** including test, and `enriched_description.json` is cached across splits. And nothing
constrains a generated function to be stateless.
*Why adapt:* all three are disqualifying for a study whose central claim rests on a clean held-out test.
*Changes:* schema construction, the loader, and a validation step on generated code.
*Direction:* (a) remove `target_bin_avg` entirely — adaptation 4 of §9; (b) compute every schema
statistic on development rows only, and never cache an enriched description across cells or splits;
(c) withhold the test split from generation (§2.4); (d) a **season-provenance guard** — adaptation 6 of
§9 — rejecting any candidate expression that references a column from a season later than the anchor, or
any column outside `available_to_feature_engineering`; (e) record the set of columns each generated
function actually touched, so (d) is checkable after the fact rather than only by reading the code.
*Open:* none of principle. The guard's implementation (static analysis of the generated source versus
column-access instrumentation at execution) is a build decision; instrumentation is the more reliable of
the two.

### 3.14 Safe and reproducible execution of generated transformations

*Original:* `exec(code, injected_globals, local_vars)` in-process, after dynamically importing every
module the LLM named (`main_func.py:337-367`). Unbounded outer retry (`pipeline.py:208`). Transformations
persisted as `dill`-pickled closures with no source.
*Why adapt:* this is arbitrary code execution inside the research environment, with an import path the
model controls; and a pickled closure is not a reproducible research artifact.
*Changes:* `extract_and_execute_function`, the retry loop, and the run outputs (adaptations 8, 9, 10 of
§9).
*Direction:* restrict the injected namespace to an explicit allow-list (`pd`, `np`, `math`, and nothing
the model names itself), reject rather than import any `import` line outside it, execute in a separate
process with a wall-clock and memory limit, and **store the generated source text** alongside the
pickle so every feature can be re-derived and read. Bound the **outer** loop as well as the inner one —
§9 item 9 bounds the repair loop at three attempts, but the unbounded `while True` above it is the
actual failure mode; a failed agent-round should be recorded as failed and abandoned.
*Open:* none of principle. Whether execution is isolated by subprocess or by a stricter in-process
sandbox is a build decision; subprocess isolation with a timeout is the simpler and stronger option.

### 3.15 Computational efficiency and intermediate storage

*Original:* one five-fold CV for the base frame plus one per candidate, per agent, per round, on the
full training frame, with `preprocess_X` re-run inside every call.
*Why adapt:* the arithmetic, with the published defaults (6 agents, 4 rounds, 5 folds) and the original
rule applied unchanged per target (`inspection/x02_schema_hazards.out`, H5):

| candidates per agent-round | 1 target (original) | classification_B (2) | market value (6) | destination (10) |
|---:|---:|---:|---:|---:|
| 6 | 840 fits/cell | 1,680 | 5,040 | 8,400 |
| 10 | 1,320 | 2,640 | 7,920 | **13,200** |
| 15 | 1,920 | 3,840 | 11,520 | **19,200** |

At ten candidates per agent-round the destination family alone needs **105,600 model fits across its
eight cells**, each a 500-tree XGBoost on up to 21,763 rows × 800 columns, and market value multi is
larger still (61,241 rows). This is the single adaptation area where the arithmetic, not a preference,
forces a decision.

LLM volume by contrast is modest and is **independent of the target count**: 24 generation calls + 24
code calls (up to 96 with repairs) + 24 local summaries + 4 global summaries = **76–148 calls per cell,
2,432–4,736 over all 32 cells**.

*Changes:* evaluation scope and caching; **not** the acceptance rule.
*Direction — four levers, all of which leave `accept(c) ⇔ g(c) > 0` untouched:*
1. **Evaluate gains on a fixed development subsample** where the cell is large. MALMAS already does
   this for TabPFN (`main_func.py:701-703`). The gain remains a marginal cross-validated gain on
   development data; only its estimation set shrinks. This is the largest lever and the one most
   consistent with the published method.
2. **Cache the base-frame CV per round.** The original recomputes `train_cv_Classifier(df_train)` once
   per `evaluate_new_feature_gain_cv_cls` call — that is once per agent per round, where the base frame
   is identical across agents within a round. Caching it per (round, target) removes ~6 of every 7
   base fits with no change in result.
3. **Hoist `preprocess_X` out of the fold loop.** It currently runs on the whole frame inside every CV
   call; its output depends only on the frame, not the fold.
4. **Cap candidates per agent-round.** The prompts ask for 1–2 features per field, which on a
   203-concept schema could return far more than ten; an explicit cap bounds the budget directly.

*Intermediate storage:* materialise each accepted feature once per cell and keep it as a column in a
per-cell parquet rather than recomputing from the closure; keep the rejected candidates' definitions and
gains but not their values.
*Open:* **D9 — the largest open decision in this document.** The subsample size for gain evaluation in
the large cells (market value and destination multi), the candidate cap, and the number of rounds, as
one coherent budget. These cannot be set from arithmetic alone: they need the pilot's measured
per-fit wall-clock (§5.5). Until that measurement exists, any figure here would be a guess.

---

# Part 4 — Outputs and research documentation

## 4.1 The distinction that governs everything else

MALMAS produces two things, and conflating them would damage both Method B and Method C.

> **The complete candidate history** is every feature any agent ever proposed, in any round, accepted or
> not — with its definition, its code, its gains and the reason it was accepted or rejected. It is a
> *research record*. It is never used as a feature pool.
>
> **The retained feature pool** is the subset MALMAS itself accepts: every candidate whose aggregate
> marginal cross-validated gain was strictly positive. Within it, a further subset — the top
> `long_memory_feature_num` per agent-round by gain — was additionally *persisted into the base frame*,
> which means later candidates were evaluated in its presence. That is a provenance fact about the
> pool, not a second tier of membership.

In the original implementation the history is only partially recoverable: rejected candidates survive in
`unused_procedural` memory, but the generation JSON, the generated code, the per-candidate gains outside
memory, the prompts and the token counts are all discarded. **Our runs must retain the history in full.**

**The same retained pool serves both Method B and Method C.** Method B applies adapted LLM-Select to it;
Method C applies the same statistical selection as Method A to it. There are **no independent generation
runs for the hybrid method** — 32 generation runs total, frozen after they complete
(`FEATURE_ENGINEERING_REVIEW.md` §15.2). This is also why §4.2 insists on definitions and descriptions
rather than only matrices: a pool that is only a matrix of values cannot be handed to a data-free
selector.

## 4.2 What every run must retain

| # | artifact | why it is needed |
|---|---|---|
| 1 | every candidate proposed, with round and agent | the history; the denominator for every acceptance rate |
| 2 | its name, as proposed **and** as sanitised for fitting | the two differ (§3.11); provenance must bridge them |
| 3 | its executable definition — **the generated source text**, not only the pickled closure | reproducibility; re-derivation without the original process |
| 4 | its `logic`, `transform`, `type` and `base_columns` from the generation JSON | **hard prerequisite for Method B** (§3.11) |
| 5 | its professional/semantic description, written for a reader | LLM-Select input; the research write-up |
| 6 | its input dependencies — the columns the code actually touched | the leakage guard (§3.13e); the depth check |
| 7 | its `min_slots_required` and the share of the population where it is computable | §3.7; the availability column in the selection tables |
| 8 | its **per-target gain vector**, with the valid count behind each gain | §3.4, §3.5; the only way to answer the collapse question (§5.4) |
| 9 | its aggregate gain and the accept/reject decision with its reason | the acceptance record |
| 10 | whether it was persisted into the base frame, and in which round | later gains are conditional on this |
| 11 | the memory state after every round — all five stores, per agent | the memory-evolution record; the paper's mechanism |
| 12 | the Router's selection per round and the performance history behind it | §1.3; the selection asymmetry across families (§3.10) must be visible |
| 13 | every prompt sent and every response received, hashed and stored | reproducibility; the §5 pilot's qualitative checks |
| 14 | per-call tokens (input, output, cache-read), latency, model id, temperature, stop reason | §3.2; cost accounting |
| 15 | failed agent-rounds: the error, the attempts made, the abandonment | the original hides these in an unbounded retry (§3.14) |
| 16 | the final feature matrices for the development split, per cell | the pool, materialised once |
| 17 | missingness and availability per retained feature | selection needs it; §3.7 |
| 18 | the run manifest: cell, seed, library versions, config, Stage 1 fingerprints, start/end, total cost | §16.2 |

Items 4, 5, 6, 7 and 8 are the ones the original discards and that the **selection stage cannot be run
without**. Nothing in §4 begins the selection stage; this list exists so that nothing selection needs is
lost.

## 4.3 Proposed on-disk layout

```
stage_03_advanced/
  MALMAS_TECHNICAL_REVIEW.md          this document
  reference/                          source manifest and references to the upstream repository
  inspection/                         the read-only Stage 1 inspection scripts and their outputs
  runs/<family>_<POS>_<setting>/      one directory per representation cell, written once and frozen
      manifest.json                   item 18
      candidates.parquet              items 1,2,4,5,6,7,9,10 - one row per candidate
      gains.parquet                   item 8 - one row per (candidate, target)
      definitions/<candidate>.py      item 3 - the generated source, as text
      memory/round_<r>_<agent>.json   item 11
      router.json                     item 12
      calls/<n>.json                  items 13,14,15
      features_development.parquet    item 16
      pool.json                       the retained pool - the authoritative hand-off to selection
```

`pool.json` is the single artifact the selection stage reads. `candidates.parquet` is the research
record and is a strict superset of it.

---

# Part 5 — Preparation for an initial pilot

## 5.1 Recommended scope

**Two cells, not one, and deliberately chosen to be opposites.**

| cell | why |
|---|---|
| `destination_performance / GK / multi` | 3,461 development rows, 303 available columns, **6 targets**, five season slots with 28–65% structural absence at slots 3–5, 6 datetime and 14 string context columns, and the Router's `temporalfeature` path enabled. It exercises every adaptation at once and is small enough to run cheaply. |
| `classification_A / MID / single` | 553 development rows, 176 columns, **1 target**, three classes, no slot axis, `temporalfeature` type-excluded. It is the closest thing in our study to an unmodified MALMAS run, so a divergence here points at our changes rather than at our data. |

Published defaults otherwise: `Nround=4`, `min_effective=2`, `long_memory_feature_num=4`, `temp=1.0`,
six agents, hybrid router with `use_llm=False`. **Running them with the published defaults is the
point** — the pilot measures our adaptations against the method as published, not against a tuned
variant.

## 5.2 What the pilot must verify

| # | question | how it is answered | the §16.3 counterpart |
|---|---|---|---|
| 1 | **Input interpretation** — do the agents use the schema correctly? Do they reference real columns, respect the available block, and understand the slot contract? | the generation JSON versus the column list; count of candidates referencing withheld or non-existent columns | yes |
| 2 | **Feature generation quality** — are the candidates professionally meaningful, or generic transforms of arbitrary fields? | read every candidate from both cells; classify by whether the `logic` string is a football statement or an arithmetic one | yes |
| 3 | **Historical construction** — do agents produce slot-indexed, availability-aware expressions, or default to slot 1? | share of multi-cell candidates that reduce over observed slots versus fixed-slot forms; §3.9 | **yes — the explicit §7.13 check** |
| 4 | **Multi-target evaluation** — does the aggregate collapse onto the easiest target? | rank-correlation of the per-target gain vectors across candidates; share of accepted candidates driven by a single target | **yes — pilot question 2** |
| 5 | **Numerical validity** — no infinities, no constant columns, no NaN-propagation, no silent dtype damage | assert over every materialised candidate before it reaches the evaluator | yes |
| 6 | **Reproducibility** — same seed, same prompts, same cell → is the pool stable? | run the small cell twice from a clean cache; compare pools and gains | yes |
| 7 | **Memory and feedback** — do the original mechanisms function on our data? | do conceptual summaries appear from round 2, does `min_effective=2` gate them, does the Router's performance history move, does feedback name real features | yes |
| 8 | **Leakage prevention** — do the guards fire? | deliberately seed one candidate that references a withheld column and one that references a later season; both must be rejected and logged | yes |
| 9 | **Computational requirements** — measured wall-clock per model fit at each cell size | time the evaluator; extrapolate §3.15's fit counts to real hours | yes |
| 10 | **API cost** — measured tokens and cost per run, with and without prompt caching | the per-call log from §3.2 | yes |
| 11 | **The adapter binds** — do all five substitutions take effect, and does upstream behave as read? | the startup assertions pass (§7.2.6); the run log shows our `generate_response` serving every call including the Router's; the agent prompts loaded are ours; `test_Classifier` is never reached | new — it exists because §7.2 runs upstream rather than reimplementing it |

Questions 9 and 10 are the ones that unblock decision **D9**, which cannot be settled any other way.
Question 11 is cheap and should be run first: if the adapter does not bind, every other measurement is
measuring the wrong thing.

## 5.3 Verified findings versus assumptions

**Verified from source or from the frozen data** — these do not need the pilot:

- every statement in Part 1 about the original implementation, with file and line references;
- the acceptance rule `gain > 0`, the `ΔAUC + ΔACC` gain, the top-`k` persistence, the retention set;
- the lost `logic` strings, `target_bin_avg`, `fillna(0)`, the unshuffled regression CV, the unsandboxed
  `exec`, the unbounded outer retry, the absent `ablations.py`, the full-frame category inventories;
- the Router's default near-no-op behaviour;
- all 32 cells' row, player, column, block and target counts;
- target coverage by market-value horizon and the uniform coverage of the destination family;
- structural absence by slot in every multi-season cell;
- the 63.8% schema-entry reduction from concept-level description;
- the sanitisation collision check (zero collisions across 81 names and 405 slot variants);
- the fit-count and LLM-call arithmetic of §3.15 — arithmetic, not timing;
- **the licence finding** (§7.1) — recorded once; the approved position is to proceed.

**Assumptions that only implementation or the pilot can test:**

- that Claude follows the JSON contract and the slot instruction reliably enough that the repair loop
  stays rare — the published repair protocol assumes a particular failure rate;
- that candidates are professionally meaningful rather than generic on a 203-concept schema; the
  bundled datasets are 8–12 columns wide and ours are 20× that;
- that four rounds produce a pool large enough to make selection meaningful on our cells;
- that the aggregate multi-target gain does not collapse onto one target;
- that the per-fit wall-clock makes any budget in §3.15 feasible at all;
- that the memory mechanisms, tuned on small datasets, still produce useful conceptual rules here;
- that `min_effective=2` is reachable in round 1 on the thinnest cells;
- that prompt caching across the six agents of a round delivers the expected saving.

## 5.4 What the pilot must not do

It does not tune prompts for better results, does not change the acceptance rule, does not run the
other 30 cells, and does not touch the test split. Its output is a report with measurements and a
recommendation on **D9**, not a feature pool for the study.

---

# Part 6 — Independence of the research branches

No classical engineered feature, EDA conclusion, feature group, normalisation output or selection
result was inspected or used. The classical branch directory does not exist in this working tree, and
nothing outside `stage_03_advanced/` was read except the frozen Stage 1 artifacts
(`stage_01_data_construction/`, read-only), `FEATURE_ENGINEERING_REVIEW.md` and
`measurement/revision9/p04_sets.json` — all of which are shared, approved inputs that both branches
consume by design.

Nothing outside `stage_03_advanced/` was written. The MALMAS repository was cloned outside the project
tree, read only, and never executed.

**The coordination point stands unchanged.** The statistical feature-selection protocol is to be agreed
between the classical and hybrid methods before final selection. Nothing in this document chooses a
selection criterion, threshold, cross-validation scheme or stability rule. One measured fact is
offered as input to that later discussion, because it is a property of the shared frozen data rather
than of either branch: **structural absence is 0.00% in all sixteen single-season cells and 22.7–83.3%
at slots 3–5 in the multi-season cells**. Any selection protocol applied to both settings will be
operating on populations of very different effective size per candidate, and that asymmetry should be
on the table when the protocol is agreed.

---

# Part 7 — Attribution, implementation provenance, and the decisions requiring approval

## 7.1 The licence finding, and the approved position — recorded once

**Verified at commit `241c405` (2026-04-23), the current head of the default branch.** The repository
carries **no explicit licence**: no `LICENSE`, `COPYING` or `NOTICE` at the root, no licence statement or
copyright notice in `README.md`, and no `setup.py` or `pyproject.toml` carrying a licence field. The only
licence file anywhere in the tree is `baselines/LLMFE_demo/LICENSE` — MIT, Copyright (c) 2025 Nikhil
Abhyankar — which belongs to the vendored LLMFE *baseline*, a third party's work included for comparison,
and does not apply to MALMAS. The citation block is an anonymous ACL 2026 submission, OpenReview
`GQmJkf1fVl`, with a contact address at USTC.

**The approved position.** The absence of an explicit licence is **not treated as a blocker.** The
authors released the implementation publicly alongside the paper; this study's use is strictly academic
and non-commercial. The study will:

- **attribute the method** to its authors wherever it is used or described;
- **cite the paper and the repository**, including the exact commit inspected (`241c405`), in the
  methodology section and in any published artifact;
- **document every adaptation**, which Part 3 of this document already does and §7.2 records at the
  level of the individual function and configuration surface;
- **carry no part of the `baselines/` tree**, which vendors DFS, AutoFeat, OpenFE, CAAFE, OCTree and
  LLMFE under their own separate upstream licences and which this study does not need — the design has
  exactly three methodologies and no additional methodological baseline
  (`FEATURE_ENGINEERING_REVIEW.md` §1.2).

This section is the whole record. It is not reopened elsewhere in this document and should not be
reopened in the branch.

## 7.2 Implementation approach — the upstream implementation as the technical foundation

**The objective is methodological fidelity to MALMAS, not a framework inspired by it.** The authors'
implementation is therefore run as published, and our work is confined to a thin adapter layer around
it. This section is measured, not aspirational: the substitution surface below was enumerated from the
source by static analysis, and it is small.

### 7.2.1 Three layers

```
┌─ upstream ─────────────────────────────────────────────────────────────────┐
│  MALMAS at commit 241c405, obtained from the authors' repository,          │
│  UNMODIFIED, checked out OUTSIDE this repository and referenced by          │
│  commit id. No upstream file is copied into stage_03_advanced/, and         │
│  no modified copy of any upstream file is produced anywhere.                │
└────────────────────────────────────────────────────────────────────────────┘
                              ▲ imported, and configured
┌─ adapters (ours, stage_03_advanced/malmas_adapter/) ───────────────────────┐
│  the Stage 1 cell loader · our prompt_files/ · five substituted functions   │
│  · the run harness, logging and output writers · the startup assertions     │
└────────────────────────────────────────────────────────────────────────────┘
                              ▲
┌─ runs (ours, stage_03_advanced/runs/<cell>/) ──────────────────────────────┐
│  one frozen directory per representation cell — Part 4                      │
└────────────────────────────────────────────────────────────────────────────┘
```

### 7.2.2 What needs no code change at all — the configuration surface

Four of the largest adaptation areas turn out to be configuration, because of how the original resolves
its inputs. **Verified from source:**

| surface | why it is configuration | serves |
|---|---|---|
| **the six agent prompts and the code prompt** | every prompt path is **relative to the process working directory** — `global_config.prompt_path_list` lists `prompt_files/*.txt`, `pipeline.py:348` opens `"prompt_files/codegeneration.txt"`, `router.py:18` opens `"prompt_files/router.txt"`. Running the process from our run directory, which contains our own `prompt_files/`, substitutes all eight prompts with no code change. | §3.4 target family · §3.9 slot contract · §3.11 metric meanings |
| **the data loader** | `read_data_class` is **duck-typed**: `pipeline.py:55,60` call only `.get_seed_list()` and `.read_data()`. Our `Stage1Cell` class satisfies the contract directly. | §3.1 parquet · §2.3 schema · §3.13 development-only statistics |
| **all run parameters** | `global_config` is a plain module imported from the repository root via `path_helper.add_base_to_sys_path(2)`, and `set_params` already mutates it at runtime. Model, temperature, task, metric, estimator settings and seed are all set from our harness. | §3.2 model · §3.3 task type |
| **the output location** | `cache_dir` is `f"memory_files/{task}/{task_name}/{seed}"`, **relative to the working directory** (`pipeline.py:68`). Running from `runs/<cell>/` puts the memories, `func_list.pkl` and `router_summary.json` where Part 4 wants them. | Part 4 |

### 7.2.3 The substitution surface — five functions, enumerated exactly

`main_func.py` declares no `__all__`, and `pipeline.py:4` and `memory.py:9` each do
`from .main_func import *`, which **binds names into those modules at import time**. A substitution
must therefore be applied to each importing module. A static scan of every reference — calls and bare
name references alike, since `generate_response` is passed to `asyncio.to_thread` rather than called —
gives the complete surface:

| # | function substituted | set on | upstream reference | the approved §9 item it carries |
|---|---|---|---|---|
| 1 | `generate_response` | `main_func`, `pipeline` (`:211`, `:227`), `memory` (`:222`, `:263`) | `main_func.py:272` | §3.2 Claude · §4.2 per-call logging · the call budget of §7.2.5 |
| 2 | `extract_and_execute_function` | `pipeline` (`:237`) | `main_func.py:315` | §3.14 sandbox · §3.7 `min_slots_required` · §3.13 provenance guard · source capture |
| 3 | `evaluate_new_feature_gain_cv_cls` and `evaluate_new_feature_gain_cv` | `pipeline` (`:338`, `:339`) | `main_func.py:380`, `:442` | §3.4 multi-target vector · §3.5 per-target row sets · §3.8 NaN passthrough · §3.12 grouped CV |
| 4 | `persist_top_features_and_update_description` | `pipeline` (`:409`) | `main_func.py:77` | §3.11 restore the lost `logic`/`type` · §3.13 drop `target_bin_avg` |
| 5 | `get_xgboost_feature_importance` | `pipeline` (`:80`) | `main_func.py:37` | §3.8 NaN passthrough in the importance table |

`router.py:333` re-imports `generate_response` from `.main_func` **at call time**, so substituting it on
`main_func` is sufficient there. Nothing in `router.py`, `model_factory.py` or `path_helper.py` is
substituted at all.

**The entry point is `memory_aware_pipeline_async` (`pipeline.py:305`), not
`MALMAS_random_experiments_async` (`:33`).** The inner function *is* the published method — the round
loop, the Router, the agents, the memory, the acceptance rule. The outer function is benchmarking
scaffolding: a seed sweep, a CSV feature cache and the two `test_Classifier` calls that score the method
against a baseline. Our design freezes **one** run per cell and takes the *pool* as the output, not a
test score (`FEATURE_ENGINEERING_REVIEW.md` §15.2), so the scaffolding is simply not called. This also
delivers **D5 for free**: `test_Classifier` is never reached, so the test split never enters the process.

### 7.2.4 What is not changed — the fidelity statement

Everything not listed in §7.2.2 and §7.2.3 runs exactly as the authors wrote it:

- the round loop, the warmup, the concurrency within a round, and the between-round frame mutation;
- the Router — its capability table, both selection strategies and their union;
- the two-stage JSON → Python protocol and the three-attempt repair with the traceback fed back;
- **the acceptance rule `gain > 0`** (`pipeline.py:275`) and the partition into positive and negative;
- **the gain formula** — `ΔAUC + ΔACC`, `Δnrmse` — reproduced inside the substituted evaluator;
- **the top-`k`-by-gain persistence** into the base frame (`main_func.py:95`);
- all five memory stores, the `min_effective` gate, the round-2 activation, the local and global
  conceptual summaries;
- the internal XGBoost and its settings (`model_factory.py:65-77`).

The substituted evaluator is the one place where care is owed, because it carries the gain formula. It
reproduces the published formula per target and then aggregates (§3.4); the acceptance test applied to
the aggregate is upstream's own, untouched.

### 7.2.5 The two adaptations that resist substitution, and how they are handled

Both live inside `run_agent_task`'s body. Replacing that function would mean copying ~130 lines of the
authors' logic into our tree — the one thing this approach exists to avoid. Neither needs it.

**The unbounded outer retry** (`pipeline.py:208`). Rather than touch the loop, the substituted
`generate_response` carries a **call budget per (agent, round)** and raises once it is exhausted. The
exception propagates out of upstream's loop, the agent-round is recorded as failed and abandoned
(Part 4, item 15), and below the budget the loop behaves exactly as published. §9 item 9's intent is met
without a line of upstream changing.

**`min_slots_required` enforcement and the provenance guard** (§3.7, §3.13). The substituted
`extract_and_execute_function` returns a **wrapped** callable: it records the columns the generated
function reads, rejects any reference outside `available_to_feature_engineering` or to a season later
than the anchor, applies the depth requirement to the output, and retains the generated source text.
Because upstream calls the returned object and nothing more (`pipeline.py:237-239`), the enforcement
point moves into the object we hand back.

### 7.2.6 Safeguards, because binding substitution is fragile in one specific way

If upstream moves, a substitution target can move with it and fail silently. Three measures:

1. **The commit is pinned** — `241c405` — and recorded in every run manifest.
2. **Startup assertions**: before any run, assert that each of the five target names exists in each
   module it must be set on, and that the SHA-256 of each upstream file matches
   `reference/MALMAS_SOURCE_MANIFEST.md`. A mismatch aborts rather than runs.
3. **The substitutions are applied in one place**, a single adapter module, so the surface is auditable
   as a list rather than scattered through the harness.

### 7.2.7 Attribution and redistribution

The method is the authors'. The study attributes it, cites the paper and the repository at commit
`241c405`, and documents every adaptation — §7.2.2 and §7.2.3 are that documentation, at the level of
the individual function.

**No permission to redistribute modified source is assumed, and none is needed**, because no modified
source is produced. This repository contains our adapter code and a commit reference; it contains no
upstream file, no fork and no patched copy. A reader reproducing the study obtains MALMAS from the
authors' repository at the pinned commit and applies our adapter to it. `baselines/` is neither used
nor obtained.

## 7.3 Decisions requiring approval before implementation

| # | decision | recommendation | why it needs you |
|---|---|---|---|
| **D1** | The Claude model and temperature, fixed and recorded for all 32 runs. | Fix one model id for the whole study; the pilot measures its code-generation reliability. | Changes the candidate pool and the cost; must not drift mid-study. |
| **D2** | Internal CV fold count, especially on the thinnest cells (classification_A GK single: 110 development rows, with only 7 Superstar). | Keep the published 5 folds with `StratifiedGroupKFold`; accept the variance rather than alter the rule. | A departure from the published method if changed. |
| **D3** | The normalisation that makes per-target gains commensurable before the equally weighted mean. | Relative, unit-free per §9; the exact expression needs your sign-off. | It is the one place the acceptance rule's *input* is redefined. |
| **D4** | Whether per-target gains are equally weighted when their valid counts differ (market value: 54% vs 94%). | Equal weighting, per §9, with valid counts reported alongside. | Weighting by count would make the aggregate a different statistic. |
| **D5** | Whether the test split is withheld from generation entirely. | Withhold it — and note this now costs nothing: entering at `memory_aware_pipeline_async` rather than the benchmarking wrapper (§7.2.3) means `test_Classifier` is never reached. | Confirm that taking the pool, not a baseline comparison, as the run's output is what you intend. |
| **D6** | How `min_slots_required` is established — declared by the agent, inferred from the code, or both. | Both, with disagreement treated as a rejected candidate. | Affects the acceptance mechanism's scope. |
| **D7** | Whether a fixed-slot candidate is rejected or recorded with its reduced computable population. | Record it and let the gain speak; do not add a rejection rule. | Rejecting would add an acceptance mechanism the brief forbids. |
| **D8** | What `club_key_d` and other very high-cardinality identifiers look like in the schema the LLM sees. | Describe the concept and the cardinality; do not list values. | A judgement about what the model is told. |
| **D9** | **The evaluation budget** — development subsample size for gain evaluation in the large cells, candidate cap per agent-round, number of rounds, as one coherent budget. | Settle it **after** the pilot measures per-fit wall-clock; any figure now would be a guess. | The largest open decision. §3.15 shows 10⁵ fits for the destination family alone under the unchanged rule. |

## 7.4 Readiness

Everything §1 and §2 of the brief asked to establish is established and evidenced. The adaptation
analysis (§3) is complete across all fifteen areas, and every adaptation it proposes either implements
an already approved item of `FEATURE_ENGINEERING_REVIEW.md` §9 or confines itself to the scope of the
computation, never the acceptance rule. The output specification (§4) and the pilot design (§5) are
ready to execute.

**Nothing blocks the build. The budget alone is blocked on the pilot**, which exists to measure it.
The implementation approach is settled and recorded in §7.2: the authors' code runs unmodified, four of
the largest adaptation areas are configuration, and the whole code surface is five substituted
functions. The remaining nine decisions shape the runs rather than gate them; **D1, D3 and D9** are the
three that must be fixed before the first production run rather than during the pilot.

---

## Evidence

| file | what it holds |
|---|---|
| `reference/MALMAS_SOURCE_MANIFEST.md` | the inspected commit, digests of every file read, the repository inventory, the absent `ablations.py` |
| `inspection/x01_input_surface.py` → `out/x01_cells.csv`, `x01_blocks.csv`, `x01_targets.csv`, `x01_input_surface.out` | the 32-cell input surface: rows, players, blocks, concepts, targets and their coverage |
| `inspection/x02_schema_hazards.py` → `out/x02_dtypes.csv`, `x02_schema_hazards.out` | H1 name sanitisation, H2 dtypes and datetime presence, H3 the known-context block, H4 structural absence by slot, H5 the fit and call budget |
| `inspection/x03_prompt_payload.py` → `out/example_payload/`, `out/x03_payload_sizes.csv`, `x03_prompt_payload.out` | the concrete MALMAS input structure built from a real Stage 1 schema, and naive-versus-compressed payload sizes for all 32 cells |

All three scripts are read-only over Stage 1 and call no API.
