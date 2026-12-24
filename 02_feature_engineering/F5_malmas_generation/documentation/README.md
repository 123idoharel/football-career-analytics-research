# Stage 3 — Advanced Feature Engineering

The advanced branch of the Stage 2 fork: **MALMAS**, **LLM-Select** and the **hybrid** methodology.
It consumes the **shared enriched raw layer** read-only, and does not modify it, Stage 1, the approved
methodology, the classical branch (`stage_02_classical/`) or the professional-level research.

The binding specification is `../FEATURE_ENGINEERING_REVIEW.md` (revision 10) and
`../SHARED_RAW_INFRASTRUCTURE_SPECIFICATION.md`.

## ▶ For the paper: [`METHODOLOGY_RECORD.md`](METHODOLOGY_RECORD.md)

The research-ready record of how this configuration was chosen: every adopted
parameter with the experiment behind it, the alternatives measured and
rejected, technical corrections kept separate from methodological decisions,
measured results from estimates, and the estimates that proved wrong.

## Revised configuration (v3.2, approved 2026-12-20)

The optimisation package is **built and offline-validated**; no paid call has been made under it. Read
**`implementation/REVISED_CONFIGURATION.md`** first -- it carries the complete before/after
configuration, the status of all 31 documented defects, revised cost and runtime estimates with their
assumptions, the revised pilot protocol and the readiness criteria for the 32 production runs.

**v3.3 (2026-12-20).** The v3.2 pilot ran at `effort=medium` and was billed $0.1619, because an
argparse default in `run_malmas.py` silently overrode the approved `RunConfig.effort='low'`.
`RunConfig` is now the single authority and the approved configuration is verified against the
**bound SDK request** and a **real estimator instance** before any call is possible; a live run that
differs is refused. Four sandbox escape routes found by measurement were closed -- see
`implementation/SANDBOX_AND_ISOLATION.md`, which also states what is **not** protected. Estimates
rebuilt on live data in `implementation/PILOT_ESTIMATES.md`: pilot ~85 min / ~$0.44, the 32-cell grid
**~30.6 h / ~$7.48** (the earlier 8.8 h was wrong).

**v3.5 (2026-12-21).** P1 completed all four rounds, 78 paid calls and $0.2040 and then failed at
parquet export because two agents had chosen the same feature name. It was recovered offline
(`implementation/recover_run.py`, 81/81 persisted features plus 4 that a
name collision had silently blocked at persistence), and the live path now assigns
deterministic formula-derived identifiers (`malmas_adapter/identity.py`).
The remaining stages continue with `run_pilot.ps1 -FromStage 2`, which does not
re-pay for P1. See `implementation/P1_RECOVERY.md` and
`implementation/P2_P3_RECOMMENDATION.md`; **32 of the 85 recovered columns are
population-dependent and do not recover exactly** -- that limitation is stated in full
in the recovery document.

**v3.4.** Both execution paths now enforce the same restrictions:
`execute_isolated()` used to run generated code with the full builtins (nothing
in production routed there, but it was a second rule set), and both paths now
build their namespace from one function. The pilot also records evidence for
two **deferred** decisions -- smaller evaluation samples, and three rounds
versus four -- at zero extra model fits. Neither is implemented; see
`implementation/PILOT_EVIDENCE.md`. The approved configuration is unchanged.

The pilot writes to fresh run directories `p1d` / `p2d` / `p3d`; every earlier attempt stays where it
is, including `p1c`, which is the medium-effort evidence (0 of 17 generation calls truncated).

Headline changes: `effort=low`; the mandatory per-field enumeration removed from `unaryfeature`,
`localpattern` and `localtransform`; the field dictionary compacted and the distribution block extended
to **all six** agents; 200 XGBoost trees; five player-grouped folds retained; parallel fold fitting;
and an identical request is never paid for twice after a truncation. `max_tokens` is held at 24,000 so
that consumption under the revised prompts is measured before the budget is narrowed.

Three things are deliberately **not** claimed: that truncation is resolved (its cause is identified and
addressed, but only a live run can confirm it), what `effort=low` does to feature quality, and how many
calls a complete cell takes -- no cell has ever finished, and that single gap puts a factor of two on
every cost figure.

## ▶ The raw data: [`../stage_01_data_construction/enriched/README.md`](../stage_01_data_construction/enriched/README.md)
>
> **Both methodologies read the same 32 datasets and the same `INPUT_SPECIFICATION.json`** — no
> branch-specific dataset, no branch-specific input list, so the two cannot drift. See
> [`SHARED_RAW_INPUT_LAYER.md`](SHARED_RAW_INPUT_LAYER.md). This branch does not define, reconstruct,
> enrich or duplicate any of it. The earlier `enriched_v1_career_classification/` layer is superseded.
>
> **Verified from this branch, against the saved datasets** — `x19_verify_shared_layer.py`:
> **800 checks, 0 failed** over all 32 cells (files, SHA-256, rows, schema width, splits, players,
> split disjointness, class membership, class coverage, class disjointness, depth nesting, and the
> absence of any target or prohibited column from every candidate list). Plan §3.7.0.
>
> **The input boundary is two rules** (plan §3.3), over the shared layer's **16 roles in 5 classes**.
> A candidate may *read*, during construction, a `predictive_input`, a structured source, `pos`, a
> `transfer_linkage` column, the non-identifying part of the destination or source environment,
> permitted supporting context, or an availability flag. Only a `predictive_input` column enters the
> model *as a raw column*. **League and club names and identifiers are readable for neither purpose**
> — they are retained for data construction, linkage and validation only, and competitive context runs
> on `tier` (plan §5.2). Six further class-3 columns are withheld by name (plan §3.9).

## What is here

```
MALMAS_IMPLEMENTATION_PLAN.md  the implementation and experimental plan, rev 7, APPROVED - AUTHORITATIVE
SHARED_RAW_INPUT_LAYER.md      the pointer to the shared raw layer both branches consume
MALMAS_TECHNICAL_REVIEW.md     the source-level investigation it is built on (superseded in 3 places)
reference/                     references to the upstream MALMAS repository (no upstream code is vendored)
inspection/                    read-only inspection scripts over frozen Stage 1, and their outputs
implementation/                the MALMAS integration itself - see below
runs/                          run outputs, one directory per cell per tag (kept short: Windows MAX_PATH)
```

### `implementation/`

```
malmas_adapter/       the integration: 6 substituted functions across 8 bindings, plus wrapper W1
  paths.py            where everything lives; the long-path helper; the short cell codes
  roles.py            the two-rule input boundary, proved against INPUT_SPECIFICATION.json
  cells.py            the 32 cells: populations, targets, folds, the approved sampling
  schema.py           the LLM payload - concept-grouped, professionally described
  sandbox.py          candidate compilation, the import and boundary guards, the test short-circuit
  evaluation.py       the substituted gain evaluators, per target, with the epsilon guard
  llm.py              the Anthropic adapter, call classification, and the budget
  adapter.py          binding, verification, provenance capture, persistence
  runner.py           startup assertions, prompt staging, the run lifecycle
run_malmas.py         the CLI. --offline by default; --live demands both ceilings
tests/                the offline battery; run_all.py runs it and writes the report
reports/              measured outputs: the battery summary, benchmarks, projections
IMPLEMENTATION_NOTES.md  the paper-facing record: what, why, how it relates to upstream, 25 defects
VALIDATION_REPORT.md     what was tested, what broke, what remains - 145 assertions whole, 0 failed
PILOT_PROPOSAL.md        the pilot scope, consumption, compute and spending ceiling - FOR APPROVAL
```

Nothing in `implementation/` modifies, duplicates or re-derives the shared raw layer: it reads the 32
parquet files and verifies their SHA-256 against the shared inventory at startup.

| script | what it measures |
|---|---|
| `x01` | the 32-cell input surface |
| `x02` | schema hazards, dtypes, structural absence by slot, the budget arithmetic |
| `x03` | a first concrete payload and naive-vs-compressed sizes |
| `x04` | the three-valued availability semantics over 96.3 M cells; the complete raw information base |
| `x05` | the budget recomputed against the corrected 112-target inventory |
| `x06` | player repetition per cell; class presence in every validation fold at k = 3, 4, 5 |
| `x07` | complete LLM payloads for four representative cells, measured before and after compression |
| `x08` | why `minutes`/`matches` read as unavailable; everything withheld by reason; source coverage |
| `x09` | the 81 metric definitions, recovered from the existing shared `METRIC_UNIVERSE_INVENTORY.md` |
| `x10` | the four populations per cell; the Configuration A and B input counts |
| `x11` | the injury and transfer-fee blocks in Combined Data: presence, coverage, cutoff safety |
| `x12` | budget scenarios across seven candidate counts, under both baseline configurations |
| `x13` | the club and league identity inventory per cell |
| `x14` | the adopted common specification: metric-set identity, the exact input counts for all 32 cells |
| `x15` / `x16` | Configuration A and B counts, and the payload sizes, remeasured on the adopted specification |
| `x17` | whether the market-value anchor columns duplicate existing valuation fields |
| **`x19`** | **the shared layer verified against the saved datasets — 800 checks, 0 failed** |
| `x20` – `x22` | the per-class contents of every objective; where every valuation and identity column sits; what became of Stage 1's 27 `known_context_inputs` |
| `x23` – `x24` | the anchor identity and target reproduction; the destination temporal guards |
| `x25` | the 16 roles of the shared registry, by objective |
| `x26` / `x27` | every date-valued predictive input against its row's cutoff — 0 post-cutoff values |
| `x28` | Configuration A/B for all 32 cells at every depth; payload objective-invariance |

All are read-only over the shared layer and frozen Stage 1, write only into `inspection/out/`, and call
no API.

## Status

**[2026-12-20] Pilot run 1 ran for 10.6 minutes, was stopped by the user, and is preserved at
`runs/p1/cA_MID_s` (status `FAILED`, $0.1725, 30 candidates, 25 accepted). It exposed nine defects
(12-20) and answered pilot question 7b, which made plan 10.4 a requirement. **Run 2 then died on its
FIRST call for $0.0000** -- raising `max_tokens` to 24,000 crossed the SDK's non-streaming ceiling of
21,333; the adapter now streams, and `t12_request_shape.py` checks the live request shape offline so
a configuration error cannot pass the battery again. All 23 are fixed and validated offline. The
corrected pilot writes to `p1b`/`p2b`/`p3b` and awaits your launch.
See `implementation/PILOT_RUN_01_DIAGNOSIS.md`.**

**[2026-12-19] Plan approved at revision 7. The implementation is built and has passed offline
validation.**

- **Built:** the full adapter — 6 substituted functions across 8 bindings plus wrapper W1, all 32 cells,
  Configuration B, player-grouped folds, independent per-target evaluation, the approved sampling,
  leakage prevention, candidate execution and acceptance, provenance capture, budgets and recovery.
- **Validated offline:** **145 assertions, 0 failed**, plus 22 more in `t13` that pass standalone. **25 defects found and fixed**, 12 of which
  would have corrupted or killed a paid run rather than failing cleanly. Fourteen were invisible to the
  mocked battery; nine of those appeared only against a live model. See `implementation/VALIDATION_REPORT.md`.
- **Not done, deliberately:** no paid API call has been made, **no API key has been requested**, no
  research feature has been generated for use, no predictive model has been trained, and feature
  selection has not begun. **The 32 production runs are out of scope until the pilot is approved.**
- **Approved 2026-12-19:** the pilot (`implementation/PILOT_PROPOSAL.md` — 156 calls, **~$0.55 expected
  after run 1 re-measured it, $2.00 hard ceiling**, ~1.5-2 h compute), and plan §12.8.1 **option A** — retain `claude-haiku-5-5` and
  send **no `temperature`** on any call. All three pilot commands verified ready by `--dry-run`:
  11 startup assertions, 0 failed, no key requested, no call made.
- **The 32 production runs do not follow automatically.** `run_malmas.py` runs **exactly one cell per
  invocation** and exits; nothing in the code enumerates or chains cells. Plan §14.0's boundary stands:
  stop after the pilot and present its findings.

**Implementation approach.** The authors' MALMAS implementation is the technical foundation and is run
**unmodified**, at pinned commit `241c405`, checked out outside this repository. Our work is a thin
adapter layer. Verified from source, the surface is small: the agent prompts, the data loader, every run
parameter and the output location are **configuration, not code** — all prompt and cache paths are
relative to the process working directory and `read_data_class` is duck-typed — and the entire code
surface is **six substituted functions across eight bindings** (`generate_response`, `extract_and_execute_function`, the two
gain evaluators, `persist_top_features_and_update_description`, `get_xgboost_feature_importance`). The
round loop, the Router, the memory system, the two-stage JSON→Python protocol, the gain formula, the
`gain > 0` acceptance rule and the top-`k` persistence all run exactly as published. See
`MALMAS_TECHNICAL_REVIEW.md` §7.2.

**Attribution and redistribution, recorded once.** The repository carries no explicit licence (verified
at commit `241c405`; the only `LICENSE` in the tree belongs to the vendored LLMFE baseline and does not
apply to MALMAS). This is **not** treated as a blocker: the implementation was released publicly
alongside the paper, this study's use is academic and non-commercial, and the study attributes the
method, cites the paper and the repository at the inspected commit, and documents every adaptation.
**No upstream file is copied or modified**, here or anywhere — this repository holds our adapter code
and a commit reference — so no permission to redistribute modified source is assumed or needed. See
§7.1 and §7.2.7; the question is settled and is not reopened in this branch.

**What the pilot must settle before the production runs.** The evaluation sampling (**D9**), the
candidate budget (**D14**) and the choice between Configuration A and Configuration B for the evaluation
baseline (**D13**) are all set from measurement, not arithmetic. Plan §9.5, §11.5 and §6.3 define exactly
what is measured and what would disqualify each option.

**Revision 7 — APPROVED. Shared layer final at v3.1; implementation and pilot authorised.**
Club Tier is integrated into all 32 datasets (**577 shared checks, 0 failed**) and re-verified from this
branch against the saved files (**800 checks, 0 failed**, `x29`). **Populations, targets, metric sets,
history settings and development/test assignments are unchanged.**

> **Authorised scope: implementation, offline validation and the pilot only.** The **32 production
> feature-generation runs and all downstream feature selection remain out of scope** until the pilot's
> findings are presented and approved (plan §14.0). No paid API call has been made.

**What revision 7 changed:**

- **Club Tier is a direct raw candidate input in all 32 cells** — the club's competitive level **1–4
  within its competition-season**, one per observed season (`club_tier`; `club_tier_s1..s5` in multi),
  nullable `Int8`, never imputed. **104 columns, all class 1, all in {1,2,3,4}**, coverage
  0.9971–1.0000, **0 audit columns** from the Club Tier resource leaked (`x30`).
- **Destination gains two row-level class-1 inputs, `tier_d` and `club_tier_d`** — the division moved
  into and the destination club's standing. This **reverses revision 6's finding** that no
  destination-side column is a direct input, and withdraws the consequence drawn from it (a destination
  baseline blind to the destination). `tier_s` stays class 2 because it is an exact duplicate of the
  class-1 `tier` / `tier_s1` (**1.000000**, measured).
- **Input counts rise**: classification and market value GK **33/76/113/187** · DEF and MID
  **84/178/266/442** · FWD **81/172/257/427**; destination **the same plus 2** at every depth.
  **7,136** candidate inputs over the 32 cells, summed from the specification.
- **Configuration A/B** recomputed: B/A **20.4%–21.7%** at depth 5 (destination's B is 2 larger, both
  new inputs being row-level). **Payloads** recomputed; objective-invariance holds to within 3.7%.
- **Plan §3.10 (new) is the temporal review the Club Tier methodology requires at integration.**

**The Club Tier retrospective limitation — preserved and documented, not resolved.** The methodology's
§8 states Club Tier *"is not valid as a point-in-time input to a model predicting forward from S without
a separate temporal review at integration"*; plan §3.10 is that review. Measured: the resource records
**no per-cell window provenance**, so row-level exposure is not attributable; `club_tier(S)` equals
`club_tier(S+1)` on only **0.6356** of 17,471 adjacent pairs, so the subsequent season carries **real**
signal; and `club_tier_d` equals the source-side value on only **0.267–0.302** of rows (mean difference
**1.04–1.11** of a tier), so it is not a near-copy. `club_tier_d`'s window is centred on the destination
season — **the period being predicted**. `tier_d` carries no such exposure.

These were approved as class-1 inputs with the limitation explicitly flagged, so **this plan uses them as
approved** and neither drops nor down-weights them, and **introduces no independent club-ranking
methodology**. What it adds is auditability: every candidate's dependency list records whether it reads a
`club_tier*` column, each run manifest reports the share of accepted features that do, and the pilot
measures it. Plan §3.10.3 states once, plainly, that this sits in tension with D15's rule on post-cutoff
information, and that the tension is resolved by your decision rather than by the plan.

- **The market-value valuation input is renamed `mv_season_end_eur`** (`_s1..s5` in multi) and rebuilt
  from `s03_valuations`. The decision is unchanged — it is the approved season-end valuation and
  `mv_anchor_eur` is not an input — but **revision 5's 0.16%–0.93% missing-input consequence is
  withdrawn**: the rebuilt column is **null on 0 rows in all 8 cells** and equals the anchor at
  **1.000000**.
- **The 18 `ctx_*` columns are prohibited as a *defective* duplicate** — their competition and tier are
  wrong on *every* disagreeing row. So **no `tier_change` column exists anywhere**: the signed tier step,
  the central variable of destination-performance prediction, is now a **generated** feature by design.
- **Q1 and Q2 are both closed**, and with them every raw-information coordination item.

**D15 — APPROVED, and binding on both methodologies.** `mv_source_season_end_eur` is a class-3 supporting
column that is **non-null on every row whose own valuation date postdates the transfer cutoff — 13.6%–20.1%
of rows in each destination cell**. The shared layer is correct (it publishes the *guarded*
`mv_season_end_eur` beside it, NULL on exactly those rows, and neither is a model input), but plan §3.3
rule 1 as written would have let a generated feature read the unguarded one. Plan §3.9 withholds six
class-3 columns by name: that one and its date, the market-value anchor family, `mv_anchor_comp` (a
competition identity filed in class 3), and class 4 in full. **The exclusion of post-cutoff and
target-construction fields is respected by both methodologies**, so it is not a branch asymmetry. The
lesson that generalises: **class 3 is not a safe-to-read set.**

**[CORRECTED — my error] `club_level_*` and `level_*` are not "standing within a league".** Revisions 5
and 6 described them as the club's level inside its competition and used that as the reason for preserving
them. Measured over all 8 destination cells, they are **categorical squad designations** — `first`,
`reserve`, `third`, `U23`, `youth` — with the first team on 96.5%–99.6% of rows, and
`level_* == club_level_*` on **1.000000** of rows. Their definition is the classical session's to clarify
and is not assumed here. They stay readable because they **name no club**, which is the only test §5.2
applies; but **no §7.3 schema description can be written for them until they are defined.**

**D10b stays withdrawn, and Club Tier is why it should have been.** What D10b reached for — club standing
below the resolution of a league tier — arrived through the **shared raw layer agreed by both branches**,
which was the substance of that decision. This branch builds no club measure of its own.

**D14 remains a pilot parameter** — the candidate budget, set from the pilot's measured yield, acceptance
rate and diversity, never by truncating candidates in generation order; uncapped in the 16 classification
cells, which are 1.1% of the study's fit work.

**Also approved and recorded:** the regression gain is the **relative RMSE improvement pooled across the
five folds**; the LLM is **Claude Haiku 5.5**, `claude-haiku-5-5`, with no silent fallback; sampling is
~20,000 for large market-value cells only, with the complete development population in the other 29 of 32
runs; Configuration B stands; duplicate-feature rejection stays withdrawn.

**Two things earlier revisions reduced rather than added.** §10 was cut from 230 lines to 115:
normalisation and percentiles are **not requested**, nothing general is built in advance, and the pilot
measures whether any mechanism is needed at all. The reference-population inconsistency is resolved by
naming the fit population directly — **the complete development population minus the validation fold's
players** — which in 29 of 32 cells changes nothing, because there is no sample.

**The two branches no longer merely use equivalent information — they read literally the same files**
(plan §3.8): one `INPUT_SPECIFICATION.json`, one `FIELD_ROLE_REGISTRY.csv`, one set of 32 parquet files,
verified by SHA-256 from this branch. The professional metric sets are **identical name-for-name**
(GK 21 · DEF 71 · MID 71 · FWD 68, union 81). The one asymmetry is deliberate and on this branch's side
only: MALMAS withholds club and competition identity (§5.2) and the six class-3 columns of §3.9, both
*narrower* than what the shared specification permits the classical branch.

**Three of revision 2's own findings were corrected by better measurements and are withdrawn**: the
`inj_observed` flag (the undocumented-zero case is **1.55%** on the research population, not 40.6%), the
`inj_games_missed` input (**8.27%** of its non-zero rows read post-cutoff), and the transfer-cutoff
"overshoot" (measured against an assumed 1 July start rather than the real 62-day cutoff).
