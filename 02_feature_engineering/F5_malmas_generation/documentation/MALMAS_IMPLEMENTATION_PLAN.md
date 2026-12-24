# MALMAS — Implementation and Experimental Plan

**Branch:** `feature_engineering/stage_03_advanced/` · **Revision 7, 2026-12-19** · **Status:** APPROVED. **Shared layer finalised at v3.1; implementation and pilot authorised (§14.0).**
**Companion:** [`MALMAS_TECHNICAL_REVIEW.md`](MALMAS_TECHNICAL_REVIEW.md) — the source-level investigation
this plan builds on. Where the two differ, **this document is authoritative**.

Nothing has been implemented. No feature has been generated, no model trained, no API called, no
selection begun. Stage 1 was read only and was not rebuilt or modified.

## How to read the markings

| marking | meaning |
|---|---|
| **[FACT]** | verified from the pinned upstream source, or measured from the frozen data; a script and an output file are named |
| **[FIXED]** | an approved research decision; not reopened here |
| **[COORDINATE]** | must be agreed with the classical branch before implementation. **As of revision 6 exactly one remains, and it is not about raw information**: the downstream candidate pool and the statistical feature-selection protocol (§6.7) |
| **[PROPOSED]** | an adaptation this plan proposes, needing approval |
| **[PILOT]** | a question only measurement can answer; the pilot is designed to answer it |
| **[FLAG]** | something found that needs your decision, reported rather than resolved unilaterally |
| **[CORRECTED]** / **[WITHDRAWN]** | a statement in an earlier revision of this plan that the evidence has since overturned |
| **[INFORMATIONAL]** | an update received about work elsewhere; recorded for scope, not investigated or designed here |

## What changed in revision 7 — the shared layer finalised at v3.1

**Club Tier is integrated into all 32 datasets** and the shared layer is final at **v3.1, 577 validation
checks, 0 failed**. Re-verified from this branch against the saved files: **800 checks, 0 failed**
(`x29_verify_v31.py` → `x29_cell_verification_v31.csv`), plus a Club Tier census and a temporal review
(`x30`, `x31`). **Populations, targets, metric sets, history settings and development/test assignments
are unchanged** — verified row for row, player for player.

| § | change |
|---|---|
| **3.2** | **Block 5 gains `club_tier`** — the club's competitive level **1–4 within its competition-season**, one value per observed season (`club_tier` in single, `club_tier_s1..s5` in multi), nullable `Int8`, **never imputed**. **104 `club_tier*` columns across the 32 datasets**, all class 1, all verified in domain {1,2,3,4}. |
| **3.2** | **Destination gains two row-level class-1 inputs: `tier_d` and `club_tier_d`** — the division moved into and the destination club's standing. This **reverses revision 6's finding** that no destination-side column is a direct model input. `tier_s` stays class 2 because it is an exact duplicate of the class-1 `tier` / `tier_s1` (**1.000000**, measured). |
| **3.7.1** | **All input counts rise.** classification and market value: GK **33/76/113/187** · DEF and MID **84/178/266/442** · FWD **81/172/257/427**. Destination: **the same plus 2** at every depth — GK **35/78/115/189** · DEF and MID **86/180/268/444** · FWD **83/174/259/429**. Total across the 32 cells **7,136** (v2 7,024 → v3 7,120 → v3.1 7,136), verified by summing the specification. |
| **3.10 (new)** | **The temporal review the Club Tier methodology requires at integration.** Its §8 states Club Tier "is not valid as a point-in-time input to a model predicting forward from S without a separate temporal review at integration". §3.10 is that review, with measurements. **The limitation is preserved and documented, not resolved, and no independent club-ranking methodology is introduced.** |
| **6.3** | Configuration A/B recomputed: **B/A = 20.4%–21.7%** at depth 5, 33.8%–35.7% at depth 3, 50.6%–52.6% at depth 2, 100% in single. Destination's B is 2 larger because `tier_d` and `club_tier_d` are row-level, not slotted. |
| **7.7** | Payloads recomputed on v3.1; the objective-invariance result holds (spread 0.6%–3.7%). |
| **14.0** | **The Club Tier gate is lifted. Implementation and pilot testing are authorised**; the 32 production runs and downstream selection remain out of scope pending pilot approval. |

### What changed in revision 6 — the completed shared raw infrastructure

The classical session has built, validated and closed the **shared enriched raw layer for all three
research objectives**: `stage_01_data_construction/enriched/`, 32 datasets, **370 validation checks,
0 failed**. It supersedes the earlier classification-only layer and every objective-specific raw-data
arrangement. **This branch now reads exactly the same 32 datasets and the same
`INPUT_SPECIFICATION.json` as the classical branch** — there is no branch-specific dataset and no
branch-specific input list, so the two cannot drift.

**It was verified against the saved datasets, not taken from the documentation**
(`x19_verify_shared_layer.py` → `x19_cell_verification.csv`): **800 independent checks, 0 failed**,
covering every cell's file, SHA-256, row count, schema width, split counts, player counts,
split disjointness, class membership, class coverage of the schema, class disjointness, depth nesting
and the absence of any target or prohibited column from every candidate list.

| § | change |
|---|---|
| **3** | **The source is now the shared layer**, not the classification-only one. 32 cells, not 16. All counts in §3.7 move from *specification* to **verified**. |
| **3.7** | **The destination counts are corrected and are now identical to the other three objectives** — GK 32/74/110/182 · DEF and MID 83/176/263/437 · FWD 80/170/254/422. Revision 5's destination figures (46/97/94 …) and its **14-column known-context block are withdrawn**: the shared layer classifies the whole destination environment as **class-2 raw information to construct features from**, and supplies **no** destination-side column as a direct model input. |
| **3.7.1** | **The market-value current-valuation input is renamed `mv_season_end_eur`** (`_s1..s5` in multi). The decision is unchanged — it is the approved season-end valuation and `mv_anchor_eur` is not an input — but the column is rebuilt from `s03_valuations`, and **revision 5's measured consequence is withdrawn**: the input is now **null on 0 rows in all 8 cells** and equals the anchor at **1.000000**. No row loses a current-valuation input. |
| **3.9 (new)** | **One genuine inconsistency, reported not fixed unilaterally.** `mv_source_season_end_eur` is a class-3 `supporting_context` column that is **non-null on every row whose own valuation date postdates the transfer cutoff** — 13.6%–20.1% of rows per destination cell. The shared layer is correct (it publishes the *guarded* `mv_season_end_eur` beside it, NULL on exactly those rows, and neither is a predictive input), but **§3.3 rule 1 as written would let a generated feature read the unguarded one.** §3.9 names the class-3 columns MALMAS does not read. |
| **3.3** | The role taxonomy is extended from nine roles to the shared layer's **16 roles in 5 classes**, and the readable surface is stated per class, per objective. |
| **5.1, 5.3** | **The `ctx_*` block is prohibited as a defective duplicate** — its competition and tier are wrong on *every* disagreeing row. §5.3's contextual table is rebuilt on the authoritative `_d` / `_s` descriptors. **There is now no `tier_change` column at all**: the signed tier step, the central variable of the destination objective, is something MALMAS must **construct**. |
| **6.3** | **Configuration A versus B** — B/A = 20.4%–20.9% at depth 5, 33.8%–34.5% at depth 3, 50.6%–51.4% at depth 2, 100% in single. Revision 2's destination figures (22.8%–26.5%) are withdrawn with the known-context block that produced them. *[Superseded in revision 7: the destination cells regained two row-level inputs (`tier_d`, `club_tier_d`), so B/A there is 21.0%–21.7% and the four objectives are **near**-identical, not identical. Current figures in §6.3.]* |
| **7.7** | The payload is **objective-invariant to within 0.6%–1.6%** at the column level, so the classification measurements now cover all 32 cells. "Not yet measurable" is withdrawn. |
| **14.0** | **Readiness is no longer classification-only.** All 32 datasets exist, are verified and are ready — but **all 32 runs are now gated on the finalised Club Tier infrastructure**, so that every run starts from the same final information base. The offline pilot stages are not gated. |
| **3.9** | **APPROVED and closed**, and it **binds both methodologies**, so it is no longer part of §3.8's branch asymmetry. |
| **5.3** | **[CORRECTED — my error] `club_level_*` / `level_*` are not "standing within a league".** Measured: categorical squad designations — `first`, `reserve`, `third`, `U23`, `youth` — with `level_* == club_level_*` on 1.000000 of rows. Their definition is the classical session's to clarify; this plan withdraws its own description and the justification built on it. |
| **15** | **Q1 is closed** — the destination cutoff is the `transfer_cutoff` column, with a guard verified at **0 post-cutoff values** across 44,362 `tm_prior_*` dates and all 8 cells. **D14 is the only open item**, and it is a pilot measurement. |

### What changed in revision 5 — the two final decisions

Both decisions **remove** something this plan had proposed, and both make it simpler.

| § | change |
|---|---|
| **3.7.1** | **`mv_anchor_eur` is NOT a predictive input.** The current valuation input is the approved season-end market value — **renamed `mv_season_end_eur` / `mv_season_end_eur_s1..s5` in revision 6** — exactly as in the other three objectives. The anchor is retained for **target construction, valuation reconstruction and validation** only. Target definitions and eligible populations are unchanged. Revision 4's recommendation to include it is withdrawn. **No market-value-specific column is added, so the §3.7 input counts stand unchanged.** *(Revision 5 recorded a 0.16%–0.93% missing-input consequence here; **revision 6 withdraws it** — the rebuilt column is null on 0 rows.)* |
| **3.3, 5.2, 5.4, 12.3** | **League and club identity is not exposed to feature generation at all** — not as a model input, and **not as a grouping key readable by generated code**. Revision 4 had made `comp` and `club` readable for grouping; that is withdrawn. They are retained for **data construction, linkage and validation** only. `pos` remains readable, because position is not identity. **Competitive context and every relative professional comparison are built on the approved `tier` information**; the other approved non-identifying contextual variables are preserved (§5.3). |
| **3.3, 13** | **The identity-detection mechanism is withdrawn**, as the decision makes it unnecessary. Revision 4's caution about candidates constant within a club, and pilot question 7c that would have counted them, are both removed: a candidate cannot read the key, so the failure mode does not arise. |
| **5.3** | **D10b, the club-strength measure, is withdrawn.** A measure derived from a specific club's competitive record is a club-level quantity however it is computed. The coarseness of a tier number is accepted as the cost of the rule. The `club_level_*` / `level_*` fields stay readable because they name no club. *(Revision 6 described them as a club's level within its tier; **that description is withdrawn as wrong** — see §5.3.)* |
| **15** | **D10 and Q2 are closed. Q2′ is closed rather than coordinated**, since neither anchor column is an input. One pilot parameter (D14) and one coordination item (Q1) remain. |

### What changed in revision 4

| § | change |
|---|---|
| **3** | The enriched career-classification datasets, their input specification and field-role registry are **consumed read-only**. The classical session is separately investigating the equivalent infrastructure for market value and destination performance; both branches will consume the result. |
| **3.3** | **The input-boundary contradiction is resolved** — two rules: readable-for-construction versus raw-column-into-the-model. |
| **8.3** | **D3 closed: the relative RMSE improvement, pooled across the five folds.** |
| **10** | **Cut from 230 lines to 115.** Normalisation and percentiles are **not requested**; nothing general is built in advance; pilot question 7 decides whether anything is needed. |
| **10.3** | **The reference-population inconsistency is resolved:** the fit population for fold *f* is **the complete development population minus the players in val(f)** — not the sampled training rows. In 29 of 32 cells this changes nothing. |
| **12.8** | The LLM configuration is recorded: **Claude Haiku 5.5, `claude-haiku-5-5`**, with no silent fallback. |
| **14.0** | **The readiness statement** — career classification first, on the existing enriched datasets. |

## Where the brief's requirements live

| requirement | section |
|---|---|
| *revision 6:* verify the complete shared infrastructure against the saved datasets | **§3**, **§3.7**; `x19_cell_verification.csv` — 800 checks, 0 failed |
| *revision 6:* the exact 32-dataset inventory, one cell per MALMAS run | **§3.7.0** |
| *revision 6:* consistency with the approved MALMAS methodology | **§3.9** (the one inconsistency), §3.7.1, §5, §6.3, §7.7 |
| common raw data infrastructure, consumed read-only | **§3**; inventory §3.7; equivalence §3.8 |
| the market-value valuation input: season-end value, not the anchor | **§3.7.1** |
| league and club identity not exposed to feature generation | **§3.3**, **§5.2**, §5.4, §12.3 |
| regression gain: pooled relative RMSE improvement | **§8.3** |
| LLM: Claude Haiku 5.5, identifier verified and recorded | **§12.8** |
| candidate budget from the pilot, no truncation by order | **§11**, pilot question 8 |
| sampling: ~20,000 for large market-value cells only | **§9.3** |
| Configuration B; duplicate rejection stays withdrawn | **§6.3**; **§6.6** |
| normalisation — do not overcomplicate | **§10**, reduced to the principle plus a measurement |
| resolve the reference-population inconsistency | **§10.3** |
| final consistency of the input-boundary rules | **§3.3** |
| readiness to begin with career classification | **§14.0** |
| *carried from earlier rounds:* single versus multi · identity · targets · evaluation · budget · technical · pilot | §4 · §5 · §2 · §8 · §11 · §12 · §13 |

## Evidence produced for this plan

| script | output | what it establishes |
|---|---|---|
| `x04_information_base.py` | `x04_availability_semantics.csv`, `x04_information_base.csv` | the three-valued availability semantics over 96.3 M metric cells |
| `x05_corrected_budget.py` | `x05_budget.csv` | the budget against the corrected 112-target inventory |
| `x06_fold_feasibility.py` | `x06_repetition.csv`, `x06_folds.csv` | player repetition; class presence in every validation fold at k = 3, 4, 5 |
| `x07_llm_payloads.py` | `payloads/<cell>/`, `x07_payload_measurements.csv` | four complete LLM payloads, measured before and after compression |
| **`x08_input_amendments.py`** | `x08_minutes_matches.csv`, `x08_withheld.csv`, `x08_source_coverage.csv` | why `minutes`/`matches` are unavailable; everything withheld by reason; source coverage |
| **`x09_metric_dictionary.py`** | `x09_metric_dictionary.json` | the 81 metric definitions, recovered from the existing shared inventory |
| **`x10_populations_and_baselines.py`** | `x10_populations.csv` | the four populations per cell; the Configuration A and B input counts |
| **`x11_combined_data_amendments.py`** | `x11_block_presence.csv` | the injury and transfer-fee blocks in Combined Data: presence, coverage, cutoff safety |
| **`x12_budget_scenarios.py`** | `x12_budget_scenarios.csv` | budget scenarios across seven candidate counts, under both configurations |
| **`x15` / `x16` (inline)** | `x15_config_ab_adopted.csv`, `x16_payload_adopted.csv` | Configuration A and B input counts, and the payload sizes, remeasured on the adopted specification |
| **`x17` (inline)** | `x17_anchor_duplication.csv`, `x17_anchor_duplication_detail.csv` | whether the market-value anchor columns duplicate existing valuation fields, over all 8 cells |
| **`x14_common_input_inventory.py`** | `x14_common_input_inventory.csv` | the adopted common specification: metric-set identity, the exact input counts for all 32 cells, and the classification counts reproduced from the classical layer |
| **`x19_verify_shared_layer.py`** | `x19_cell_verification.csv` | **the shared layer verified against the saved datasets — 800 checks, 0 failed** (files, SHA-256, rows, schema width, splits, players, split disjointness, class membership, class coverage, class disjointness, depth nesting, no prohibited or target column in any candidate list) |
| **`x20_class_contents.py`** | (stdout) | the exact per-class contents of every objective × setting |
| **`x21_reconcile_rev5.py`** | (stdout) | where every valuation and every identity column sits, per objective — the revision-5 reconciliation |
| **`x22_known_context_history.py`** | (stdout) | what became of Stage 1's 27 `known_context_inputs` under the shared layer |
| **`x23_temporal_verify.py`** | (stdout) | the anchor identity, target reproduction, the destination date guard, and that no target or prohibited column reaches any candidate list |
| **`x24_guard_check.py`** | (stdout) | the destination valuation guard: **0 post-cutoff non-null values in all 8 cells** |
| **`x26` / `x27`** | `x27_mv_date_guard.csv` | every date-valued predictive input versus its row's cutoff: **0 post-cutoff values** over 457,590 market-value and 44,362 destination date values |
| **`x28_payload_configab.py`** | `x28_payload_shared.csv`, `x28_config_ab_shared.csv` | Configuration A/B for all 32 cells at every depth, and payload objective-invariance |
| (plus `x01`–`x03` from the review) | | the input surface, schema hazards, first payload |

---

# 1. The approved original methodology, preserved

## 1.1 Retained unchanged — [FACT], with upstream citations

| mechanism | upstream | retained |
|---|---|---|
| **Six specialised agents** — Unary, CrossCompositional, AggregationConstruct, LocalPattern, LocalTransform, Temporal | `prompt_files/*.txt`, `global_config.prompt_path_list` | yes, all six, prompts structurally unchanged |
| **Router** — hybrid capability filter plus performance history, `use_llm=False` by default | `router.py:18`, `:152`, `:333` | yes, including the capability exclusions |
| **Iterative generation and evaluation** — `Nround` rounds, each: route → generate → code → execute → evaluate → persist | `pipeline.py:305`–`:420` | yes |
| **Five memory stores** — procedural, unused-procedural, feedback, conceptual summary, agent performance | `memory.py` | yes |
| **Feedback into the prompt** — top-5 by gain, the invalid list, the conceptual summary from round 2 | `pipeline.py:180`–`:206` | yes |
| **Accepted vs persisted** — accepted = every candidate with gain > 0, returned in the pool; persisted = the top `long_memory_feature_num` per agent-round, concatenated into the working frame and registered in `description` | `pipeline.py:289`, `main_func.py:95`–`109` | yes, as a distinction with real consequences (§14.1) |
| **Positive-marginal-gain acceptance** — `is_effective = each_gain > 0`, no threshold, no ranking cut | `pipeline.py:275`–`276` | **yes — the acceptance rule is untouched** |

No new feature-generation methodology is introduced. No noise-based or alternative acceptance
procedure is introduced.

## 1.2 Necessary technical adaptations — [PROPOSED]

| | adaptation | why it is necessary |
|---|---|---|
| T1 | Run upstream unmodified and out of tree; our code is an adapter layer around it | fidelity, and no modified source is produced or redistributed |
| T2 | Substitute the LLM client for a Claude client with per-call logging | upstream targets an OpenAI-compatible endpoint; the study needs a cost and token record |
| T3 | Execute generated code in an allow-listed namespace, in a separate process, with wall-clock and memory limits | upstream `exec`s model output in the host process |
| T4 | A hard per-agent-round API call budget that terminates | upstream's retry loop is unbounded (§12.5) |
| T5 | Full provenance logging — every prompt, response, candidate, gain and disposition | upstream discards nearly all of it (§14.3) |
| T6 | One isolated run directory per cell, asserted empty | upstream's memory and CSV caches reload silently from the working directory (§12.6) |

## 1.3 Necessary methodological adaptations — [PROPOSED]

| | adaptation | upstream behaviour it replaces | where |
|---|---|---|---|
| M1 | Preserve NaN; do not fill numeric missing with 0 | `preprocess_X` fills every numeric NaN with 0 (`main_func.py` `preprocess_X`) | §10.4 |
| M2 | Player-grouped, stratified, fixed folds | `KFold(5, shuffle=True, random_state=42)` — ungrouped, unstratified (`train_cv_Classifier`) | §8.5 |
| M3 | Multi-target: per-target gains on each target's own valid rows, equally weighted | one `target_column` | §8.4 |
| M4 | Regression gain = relative baseline-error improvement | `RMSE / mean(y)`, unusable on a log ratio | §8.3 |
| M5 | Restore `logic` / `type` into the persisted description | upstream reads them from a frame that never carries them | §12.3 |
| M6 | Drop the `target_bin_avg` helper from the agent namespace | a target-conditioned aggregate; target leakage by construction | §10.2 |
| M7 | Input-boundary, season-provenance and dependency guards on generated code | none | §12.3 |
| M8 | Record `min_slots_required` and the computable population share | none | §6.5 |
| M9 | State the depth-adaptive objective in the prompt; do not prescribe formulas | none | §6.4 |
| **M10** | **A compact evaluation baseline (Configuration B), separated from the generation input** | baseline = the whole input frame | **§6** |

## 1.4 Configurable parameters — [FACT] / [PROPOSED]

| parameter | upstream default | README example | proposed | status |
|---|---|---|---|---|
| `Nround` | 3 | 4 | **4** | [FIXED] |
| agents | 6 | 6 | **6** | [FIXED] — all six preserved, each with the FULL approved field dictionary including distribution statistics (§1.4.1) |
| `n_splits` | 5 | 5 | **5** | [FIXED] |
| `min_effective` | 2 | 2 | **2** | [FIXED] |
| `long_memory_feature_num` (`top_k`) | 5 | 4 | **4** | [FIXED] |
| generation / code / conceptual temperature | 1.0 / 0.2 / 0.6 | same | **generation 1.0 preserved; code and conceptual cannot be sent** | **[FLAG] §12.8.1 — `claude-haiku-5-5` rejects a non-default temperature with a 400** |
| router | hybrid, `use_llm=False` | same | **same** | [FIXED] |
| XGBoost | 500 trees, lr 0.02, depth 6, `hist` | same | **200 trees**, lr 0.02, depth 6, `hist` | **[ADAPTED] 2026-12-20 §1.4.1 — measured: 83% decision concordance, ~2.2x faster. A stated research position, not a neutral tuning.** |
| LLM | OpenAI-compatible | — | **Claude Haiku 5.5**, id `claude-haiku-5-5` | [FIXED] by instruction, id recorded (§12.8) |
| candidates per agent-round | **uncapped** | — | **§11** | [PILOT] |
| evaluation population | full | 1,000-row sample for TabPFN | **§9** | [PILOT] |

### 1.4.1 Approved adaptations of 2026-12-20 — the optimisation package

Two paid pilot runs cost **$0.2962** (the per-call logs; the run manifests say $0.2761 and are stale by $0.0201 because `p1` was interrupted after its last snapshot -- see implementation note 31) and established that the configuration as planned was not affordable
across 32 cells: projected **$6.37–$12.74 and roughly 112 hours of evaluation**, with **54% of all
spend** going to responses that were truncated and discarded. This section records the package approved
in response, the evidence for each element, and — where the evidence is not yet in — says so.

The implementation is complete and the whole offline battery passes: **13 scripts, 229 assertions, 0
failed, 1338 s**. The revised pilot writes to fresh run directories `p1c` / `p2c` / `p3c`, leaving every
earlier attempt in place. Details, the full defect ledger and the launch instructions are in
`implementation/REVISED_CONFIGURATION.md`.

Three categories, kept deliberately separate:

**(a) Technical — the mechanism is unchanged and the output is provably identical.**

| change | effect | evidence |
|---|---|---|
| Parallel fold fitting (`fit_workers=5`, `fit_n_jobs=2`) | **1.50x–2.58x per candidate**, the grid's most expensive cell getting the best gain | **Verified bit-identical** to sequential, `atol=0`, with and without plan 10.4 per-fold columns (t14) |
| Compacted field dictionary | **-22%** input tokens | Measured on the real 85-entry payload: 49,675 → 38,634 characters |
| No re-send of a request that truncated | removes a duplicate charge | 4 of 4 retried truncations in run 2 failed identically; refused now before the client (t15) |

**(b) Methodological — these change what the mechanism does and are stated as research positions.**

| change | what it costs | evidence |
|---|---|---|
| **200 trees** (from 500) | **5 of 30** accept/reject decisions flip; gain correlation 0.776 | Replay of 30 real candidates from paid run 1 |
| **`effort=low`** (from medium) | unknown effect on feature quality | Thinking was 38–61% of output tokens; **effect on quality is UNMEASURED** |
| **Per-field mandate removed** from `unaryfeature`, `localpattern`, `localtransform` | the agents no longer attempt to cover all 85 fields | Root cause of truncation: 85 fields × 1–2 features = 85–170 objects |

**(c) Expansions — more is given, not less.**

All six agents now receive the **full** field dictionary *including* the distribution block that
previously reached one agent only. This is possible because upstream routes `enrich_description` to
`localpattern` alone (`pipeline.py:180`, read-only), so both dictionaries are now the enriched one.
Measured: **16,497 tokens before for the five distribution-less agents, 16,510 after for every agent
with distribution** — the compaction pays for the richer content almost exactly.

**What was explicitly NOT done.** No candidate-count cap (`fit` the generated features, do not ration
them). No agent removed or silently skipped. No change to `gain > 0`, the sampling policy,
Configuration B, target definitions, the development/test separation, or any leakage safeguard.
`n_splits` stays at **5** — 3 folds was tested and rejected at a gain correlation of **-0.744**.
`max_tokens` stays at **24,000** by instruction, so that consumption under the revised prompts is
*measured* before the budget is narrowed.

**The honest limits of this section.** Three questions cannot be answered from offline work and are the
revised pilot's purpose:

1. **Does truncation actually stop?** The cause is identified by measurement and the fix addresses that
   cause, but the text volume is set by what the model returns. *Not resolved until a live run says so.*
2. **What does `effort=low` do to feature quality?** No offline proxy exists for this.
3. **How many calls does a complete cell take?** Neither paid run finished one. Every cost figure here
   spans a factor of two for this reason alone.

## 1.5 Reconciling the paper, the repository defaults and this configuration

| item | paper | repository | ours |
|---|---|---|---|
| rounds | 3–5 depending on table | `Nround=3` default, 4 in the README | **4** — the README's worked value |
| router | LLM-assisted described | `use_llm=False` default | **repository default**, so routing is deterministic and reproducible |
| evaluation metric | "AUC" for classification | always `ΔAUC + ΔACC`; the `metric` argument never reaches the gain | **the repository's actual behaviour**, documented in §8.2 |
| memory ablation | reported | `ablations.py` absent from the release | not reproduced; out of scope |

---

# 2. The prediction targets

## 2.1 The distinction that was being missed — [FACT]

Stage 1's registry role `target` is a **withholding** classification: it marks a column as not available
to feature engineering. It is not a list of prediction objectives. Three column groups carry that role
without being objectives:

| column | what it actually is | evidence |
|---|---|---|
| `route` (classification_B) | the **derivation record** that produced `final_class` — a 41-value string such as `MV_ELITE+A_market+PERFORMANCE`, `superstar`, `none` | cross-tab with `final_class`: `route` determines it |
| `mv_t1_eur`, `mv_t2_eur`, `mv_t3_eur` | the **future valuation levels** the targets are built from | `y_k == log(mv_tk_eur / mv_anchor_eur)` to 1e-9 on 99.8%+ of rows |
| `avail_y_*`, `has_t*`, `n_targets` | target **availability indicators** | boolean mirrors of the target columns |

## 2.2 The corrected inventory — [FIXED]

| objective | cells | targets per cell | kind | evaluations |
|---|---:|---:|---|---:|
| Classification A | 8 | **1** (`final_class`) | 3-class | 8 |
| Classification B | 8 | **1** (`final_class`) | 3-class | 8 |
| Market value | 8 | **3** (`y_1`, `y_2`, `y_3`) | continuous log growth | 24 |
| Destination — GK | 2 | **6** | continuous per-90 | 12 |
| Destination — DEF / MID / FWD | 6 | **10** | continuous per-90 | 60 |
| **total** | **32** | | | **112** |

**112 target evaluations, not 144.** The architecture is unchanged: **32 MALMAS generation runs, one
shared feature representation per cell.** No per-target run exists.

> **[FACT] Verified cell by cell against the shared layer** (`x19_cell_verification.csv`): every cell's
> `targets` list has exactly the length this table predicts — 1, 1, 3, 6 and 10 — and **no target or
> target-metadata column appears in any candidate list in any of the 32 cells.** The GK destination
> targets are `y_Conceded goals per 90`, `y_Shots against per 90`, `y_Exits per 90`,
> `y_Accurate passes, %`, `y_Passes per 90`, `y_Forward passes per 90`; the outfield ten are listed in
> §3.7.0's source. The classification target column is **`final_class`** (Regular / Elite / Superstar),
> not `y` or `label`. **All three market-value horizons share one representation per position and
> history setting, and all 6 or 10 destination targets share one representation** — confirmed by the
> one-to-one cell↔run correspondence of §3.7.0.

## 2.3 The computational budget — [FACT]

`x05_budget.csv`, `x12_budget_scenarios.csv`. Per cell, per round, per target: one base cross-validation
plus one per candidate, each over 5 folds. The base frame is identical across the six agents of a round
(`pipeline.py:394`–`400` versus the single mutation at `:409`), so caching it is **exactly equivalent**
and saves 11.9%.

| candidates per agent-round | internal fits, all 32 runs |
|---:|---:|
| 2 | 29,120 |
| 4 | 56,000 |
| **6** | **82,880** |
| **8** | **109,760** |
| **12** | **163,520** |
| 16 | 217,280 |
| 24 | 324,800 |

**[FACT] The LLM call count does not depend on the candidate count at all** — see §11.1. It is
`4 rounds × 6 agents × 2 calls = 48` generation and code calls per cell, **1,536 across the 32 runs**,
plus router and conceptual-summary calls.

---

# 3. The shared raw input specification, consumed read-only

> **This section replaces revision 2's §3 and revision 5's classification-only scope.** The classical
> session has investigated, verified, built and closed the **shared raw infrastructure for all three
> research objectives**. Those definitions are **adopted verbatim**. Nothing here is independently
> redefined, no additional raw-information block is introduced, and no shared dataset is modified.
> Where revision 2 differed, revision 2 is withdrawn — including one of its own measurements, §3.6.

**The single authoritative source, for both methodologies:**

```
stage_01_data_construction/enriched/
├── README.md                  the entry point
├── INPUT_SPECIFICATION.json   32 cells × 5 classes   ← inputs are taken from here, never from df.columns
├── FIELD_ROLE_REGISTRY.csv    15,664 rows, 16 roles, 0 unclassified
├── DATASET_INVENTORY.csv      the 32 datasets with counts, players and SHA-256
├── VALIDATION.txt             370 checks, 0 failed
└── data/<objective>/<POS>_<setting>.parquet
```

Governing specification: `SHARED_RAW_INFRASTRUCTURE_SPECIFICATION.md` (Part 6 is the implementation
record); destination structure: `DESTINATION_TRANSFER_STRUCTURE.md`; branch pointer:
`SHARED_RAW_INPUT_LAYER.md` in this directory. The earlier
`enriched_v1_career_classification/` layer and `CAREER_CLASSIFICATION_INPUT_LAYER.md` are
**superseded**. Only the approved specification was read; no classical EDA finding, engineered feature,
feature group or selection result was consulted.

> **[FACT] Verified independently, against the saved datasets.** `x19_verify_shared_layer.py` →
> `x19_cell_verification.csv`: **800 checks, 0 failed.** Every cell's file exists; its SHA-256 matches
> `DATASET_INVENTORY.csv`; row count, schema width, development and test counts, and player count all
> agree with both the inventory and the specification; **0 players appear in both splits** in any cell;
> every column named in every class is present in the parquet; the five classes **cover the schema with
> nothing unclassified and no overlap**; the depth lists nest strictly 2 ⊂ 3 ⊂ 5 and depth 5 equals the
> headline list; and **no target, target-metadata or prohibited column appears in any candidate list in
> any of the 32 cells.** The documentation was not taken on trust.

## 3.1 Professional metrics — identical, verified set-for-set — [FACT]

| position | classical | advanced (`p04_sets.json`) | identical as sets |
|---|---:|---:|---|
| GK | 21 | 21 | **yes** |
| DEF | 71 | 71 | **yes** |
| MID | 71 | 71 | **yes** |
| FWD | 68 | 68 | **yes** |
| union | **81** | **81** | **yes** |

Not merely equal in count — the same metric names, exactly (`x14_common_input_inventory.out` §A).
DEF and MID are identical in membership. The 81-entry metric dictionary of §7.3 describes this same
universe.

## 3.2 The approved raw candidate inputs — adopted verbatim — [FIXED]

| block | fields | single | multi |
|---|---|---|---|
| 1 professional performance | the 21 / 71 / 71 / 68 metrics above | observed season | `_s1..s5` |
| 2 demographic and physical | `age` | slotted | `_s1..s5` |
| | `height`, `foot` | once | **static, once — not slotted** |
| 3 playing exposure | `minutes`, `matches` | **yes** | `_s1..s5` |
| 4 positional | `pos_primary` — **DEF, MID, FWD only** | yes | `_s1..s5` |
| 5 competitive context — **league** | `tier` (1–8) | yes | `_s1..s5` |
| 5b competitive context — **club** *(v3)* | **`club_tier`** (1–4 within the competition-season) | yes | `_s1..s5` |
| 5c **known destination environment** *(v3.1, destination only)* | **`tier_d`**, **`club_tier_d`** | yes | **row-level, not slotted** |
| 6 market value | the two economic values — **named per objective, see below** | yes | `_s1..s5` |
| 7 injuries | `inj_count`, `inj_days_out`, `inj_max_days` | yes | `_s1..s5` |
| 8 historical transfer | `tm_prior_move_count`, `tm_prior_paid_transfer_count`, `tm_prior_max_fee_eur`, `tm_prior_max_fee_date`, `tm_prior_last_paid_fee_eur`, `tm_prior_last_paid_date` | **excluded** | `_s1..s5` |

**Block 6, the two economic inputs, differ by objective in name and only in name** — the same two
quantities (the season-start value and the end-of-period value) in every objective
(`x21_reconcile_rev5.py`):

| objective | season-start value | end-of-period value |
|---|---|---|
| classification_A / _B | `mv_start_eur` | `mv_end_eur` |
| market_value | `mv_season_start_eur` | **`mv_season_end_eur`** (§3.7.1) |
| destination_performance | `mv_season_start_eur` | **`mv_pre_transfer_eur`** on the cutoff-side season; `mv_season_end_eur_s{k}` for k ≥ 2 |

Destination uses `mv_pre_transfer_eur` on slot 1 because its cutoff falls **inside** the source season:
that column is dated at or before `transfer_cutoff` by construction, verified at **0 violations in all
8 cells** (`x23_temporal_verify.py`). It is **not slotted** — one value per observation, the slot-1
position. Slots k ≥ 2 are whole prior seasons and use the ordinary season-end value.

**Revision 2's Amendment 1 is confirmed by the classical specification**: `minutes` and `matches` are
predictive inputs, and the eligibility-screen classification that withheld them was a metadata error.

## 3.3 The role taxonomy and the input boundary — [FIXED]

> **The contradiction in revision 3 is resolved here.** Revision 3 called `predictive_input` "the only
> role a candidate may read" and said "reading anything else is a rejection". That contradicted the
> adopted specification's own role semantics, which describe structured sources as *available for
> construction* and reference keys as *readable during construction*. **The two things revision 3
> conflated are separated below: what a candidate may READ while being constructed, and what may ENTER
> the model as a stored raw column.**

**[FACT] Revision 6 adopts the shared layer's own taxonomy in full: 16 roles in 5 classes**
(`FIELD_ROLE_REGISTRY.csv`, 15,664 rows, 0 unclassified; `x25_roles.py`). Revision 5's nine roles were
a strict subset — the five new ones (`transfer_linkage`, `destination_environment`,
`source_environment`, `target_metadata`, `target_availability`) exist because the shared layer now
covers the destination and market-value families this branch had not yet seen.

| class | role | fields | readable during construction | enters the model as a raw column |
|---|---|---|---|---|
| **1** | **`predictive_input`** | §3.2 — **7,136** entries over the 32 cells: **1,780** in each of the three non-destination objectives and **1,796** in destination | **yes** | **yes — the only role that does** |
| **2** | `structured_source` | `passport_country`, `pos_list` | **yes** — they exist to be parsed | no, never in stored form |
| **2** | `context_reference_key` | `pos` | **yes** — position is not identity, and `pos_primary` is already an input | no |
| **2** | `context_reference_key` | **`comp`, `club`** | **NO — decided** (§5.2) | **no** |
| **2** | `transfer_linkage` | the move's own non-identifying structure: `is_return`, `same_club_family`, `same_period`, `cross_calendar`, `gap`, `start_gap_days`, `k`, `stratum`, `transfer_cutoff`, `transfer_evidence`, the ordering and eligibility provenance | **yes** | no |
| **2** | `destination_environment` | **`tier_d`**, `level_d`, `club_level_d`, `fmt_d`, `season_d`, the destination window dates | **yes** | no |
| **2** | `destination_environment` | **`club_d`, `club_key_d`, `club_family_d`, `comp_d`, `comp_d_raw`** | **NO — identity** (§5.2) | **no** |
| **2** | `source_environment` | **`tier_s`**, `tier_best_s`, `level_s`, `club_level_s`, `age_s`, `minutes_s`, `matches_s`, `n_comps_s`, `pos_primary_s`, `fmt_s`, `season_s`, the source window dates | **yes** | no |
| **2** | `source_environment` | **`club_s`, `club_key_s`, `club_family_s`, `comp_s`, `comp_s_raw`** | **NO — identity** (§5.2) | **no** |
| **3** | `supporting_context` | `tier_best`, `n_comps`, `pos`, `pos_primary` on GK, `season`, `season_end`, the pre-transfer valuation date, lag and source | **yes** | not automatically; a candidate built from them is judged on its gain like any other |
| **3** | `supporting_context` | **the named exclusions of §3.9** | **NO** | **no** |
| **3** | `supporting_availability` | `avail_<metric>` per slot — 5,544 entries | **yes** — the §4.1 three-valued contract and every adaptive historical reduction depend on them | no |
| **3** | `structural_metadata` | `slot_rs{k}`, `rs_s{k}`, `obs_s{k}`, `slot_s{k}`, `n_rows{_sk}`, `g1..g4`, `depth`, `depth_name`, `depth_i`, `n_obs_seasons`, `span_years`, `n_gap_years`, `qual_rank` | **no** — they describe how the row was assembled, not the player | no |
| **3** | `join_provenance_only` | `pid`, `obs_id`, `wy`, `tm_id` | **no** | no |
| **4** | `target`, `target_availability`, `target_metadata` | `final_class`; `y_1..y_3`; the 6 / 10 destination targets; `has_t{H}`, `season_end_t{H}`, `t{H}_comp_in_scope`, `avail_y_*` | **no** | no |
| **5** | `outcome_period`, `withheld`, `excluded` | the destination outcome block, `dst_*`, every `_d` outcome column, `mv_t{1,2,3}_eur`, `player_name`, §3.4's exclusions, **the 18 defective `ctx_*`** | **no** | no |

**The boundary is two rules, not one:**

1. **Construction.** A candidate may read a `predictive_input`, a `structured_source`, `pos`, a
   `transfer_linkage` column, the **non-identifying** part of `destination_environment` or
   `source_environment`, a permitted `supporting_context` column, or an availability flag. Reading
   **any club or competition identity** (§5.2), **any column named in §3.9**, or anything in
   `structural_metadata`, `join_provenance_only`, class 4 or class 5, is a rejection. This is a
   permissions rule about what a feature may be derived from.
2. **The model.** Only a `predictive_input` column enters the evaluation baseline or the candidate pool
   **as a raw column**. Everything else reaches the model only through a generated feature accepted on
   its gain.

**What rule 1 permits:** a nationality indicator parsed from `passport_country`, a multi-position flag
from `pos_list`, a **tier**-relative or position-relative comparison, a count of observed seasons
obtained from the availability flags, and — in the destination cells — **the signed tier step
`tier_d − tier_s`, the level step within the tier, a return indicator and the calendar gap.**
**What it blocks:** every club and competition identity (§5.2); the §3.9 columns; `n_obs_seasons` or
`depth`, which are artefacts of how the slot frame was assembled rather than facts about the footballer —
this is also what settles §4.3; and `tm_id` or `wy`, which are join keys.

> **[FACT] The destination objective's central variable must now be constructed, not read.** The shared
> layer prohibits the whole `ctx_*` block as a **defective** duplicate (§5.1), and `ctx_tier_change` with
> it. **No `tier_change` column exists in any of the 32 datasets.** The signed tier step — the single most
> important contextual quantity in destination-performance prediction — is therefore exactly the kind of
> thing MALMAS exists to generate, from two readable class-2 columns. The shared specification states the
> same intent: "tier change, contextual relationships and every other derived quantity are left to feature
> engineering".

> **League and club identity is not readable at all** — not as an input, and not as a grouping key during
> construction. **Relative professional comparisons are built on `tier`**, which is an approved
> predictive input and the sanctioned competitive-context axis (§5). The other approved non-identifying
> contextual variables are preserved: `tier_best`, `n_comps`, the squad-level fields, club continuity,
> calendar and the pre-transfer economics (§5.3). **`club_level_*` and `level_*` are readable because they
> name no club; what they mean is pending clarification and no schema entry for them can yet be written
> (§5.3).**

> **[RESOLVED] Revision 4 carried a caution here** — that a candidate grouping on `club` could return a
> value constant within that club, a club encoding arriving as a number — together with a pilot
> measurement to detect it. **Both are withdrawn: the decision to make `comp` and `club` unreadable
> removes the possibility, so no detection mechanism is needed.**

## 3.4 Exclusions — adopted verbatim, with their measured reasons — [FIXED]

| field | measured reason |
|---|---|
| **`inj_games_missed`** | computed from the **resolved end** of the injury; **1,898 of 43,348** overlapping records (4.38%) end after their season end, affecting **1,825 of 22,059** non-zero player-seasons (**8.27%**) — it reads post-cutoff information |
| `birth_country` | **equals the first element of `passport_country` on 1.0000 of rows** in all eight cells — exact, not approximate |
| `weight` | not a per-season measurement: it varies for 3.73% of multi-season players while `height`, which cannot change, varies for **4.06%**. The series tracks source revision |
| `tm_prior_paid_sale` | identical to `tm_prior_paid_transfer_count > 0` in every cell; the count is strictly more informative |
| `tm_identity_present` | join, validation and provenance only; 0.9976–1.0000 on the development cells |
| `contract_expires`, `on_loan` | a 2026 export-time snapshot, not a historical value |

**Revision 2 proposed `inj_games_missed` as an input. It is withdrawn** — the classical measurement
shows it reads post-cutoff information, which is exactly the kind of thing this plan exists to prevent.

## 3.5 Injury missingness — the agreed rule — [FIXED]

**Revision 2 proposed an `inj_observed` flag that would turn undocumented zeros into NaN. That is
withdrawn in favour of the classical branch's measured rule**, which is both simpler and better
evidenced:

> An injury zero means **"nothing documented"**, not "no injury". **50.4%** of in-scope player-seasons
> are all-zero; of those, only **1.55%** belong to a player with no Transfermarkt identity. A
> `tm_prior_*` zero is the same kind of statement — documented movement covers **0.9920–1.0000** of
> occupied slots, and the no-identity case is ≤ 0.24%.

So the two kinds of zero are **not** in a 40% / 60% split as revision 2's cruder sample suggested; the
undocumented-because-unidentified case is **1.55% and 0.24%**, which is small enough that the classical
branch keeps the zeros as zeros and records the caveat rather than injecting missingness. The
discriminator, `tm_identity_present`, is retained for validation and **excluded as a candidate**.
Revision 2's larger figure came from sampling Combined Data across the whole player universe rather
than the in-scope research population; on the research population the classical measurement governs.

**The leakage rule, measured:** the four injury fields are defined on records **overlapping** the
season, with `inj_days_out` the union of intervals **clipped to days inside** the season. Over 47,539
spells: `inj_days_out` > season length **0**; `inj_max_days` > season length **0**;
`inj_max_days` > `inj_days_out` **0**; nulls **0**. Every retained injury field is bounded inside its
own season window, which ends at or before the prediction cutoff at every depth.

## 3.6 Transfer-history cutoff — revision 2's finding corrected — [FACT]

**Revision 2 reported that 8.70% / 10.51% of `tm_prior_*` dates fell "inside the season they describe",
by up to 62 days, and concluded that the block must be re-derived rather than used. That conclusion is
withdrawn.** The measurement compared the dates against **1 July**, an assumed season start, which is
not the block's cutoff. The classical branch measured the real one, over all 88 in-scope league-season
files:

| | |
|---|---|
| `transfer_history_cutoff − season_start` | **exactly 62 days** — min, median and max all 62 |
| cutoff strictly before that season's end | **88 of 88** |
| rows whose `last_paid_date` exceeds their own cutoff | **0** |
| rows whose `max_fee_date` exceeds their own cutoff | **0** |

The 62 days *are* the cutoff, not an overshoot past it. For an objective whose prediction cutoff is the
end of the input window:

```
slot-k transfer cutoff = slot-k season_start + 62 days  <  slot-k season_end  <=  prediction cutoff
```

so **no post-cutoff transfer can enter at any depth.** The block is adopted as-is; no re-derivation.

**The lag, recorded rather than repaired.** Because the cutoff falls 62 days into the season, a transfer
completed *during* a season first appears in the next season's record, so a player's latest move may be
invisible at slot `s1`. **The representation lags; it never leads** — the safe direction. It is a
property of the source, stated and not patched.

**[CLOSED in revision 6] The destination version of this question.** Revision 5 left it open: the
classical specification's §6.6 said *"the destination family's version of this correction is a separate
question with a destination-side rule attached, and is not settled here"*, and destination performance
is the one objective whose cutoff is **the arrival transfer itself**, not a season end, so the inequality
above does not close. **The shared layer settles it with a per-row guard rather than a per-family rule**:
each destination row carries its own `transfer_cutoff`, and any slot whose transfer-history cutoff
postdates it has all six `tm_prior_*` fields set to **NULL** — 2,386 slot-observations. Verified from
this branch: **0 of 44,362 non-null `tm_prior_*` date values postdate their row's cutoff**, in all 8
destination cells (`x26_tm_prior_cutoff.py`). The same check over the market-value cells, whose cutoff is
the anchor season's end, returns **0 of 457,590** (`x27_mv_date_guard.csv`). **Q1 is closed** (§15.2); the
62-day property above continues to describe the lag, which is unchanged.

## 3.7 The exact final raw input inventory — [FACT], verified

`x14_common_input_inventory.csv`, `x19_cell_verification.csv`. Counts are **predictive inputs** — the
only role that enters the model as a raw column (§3.3 rule 2). The readable-for-construction surface is
wider, as §3.3 rule 1 sets out.

### 3.7.0 The 32 datasets — one cell, one MALMAS run — [FACT]

**Every count below was read from the parquet files themselves and cross-checked against
`DATASET_INVENTORY.csv` and `INPUT_SPECIFICATION.json`; all three agree in all 32 cells, and every
SHA-256 matches.** `cand` is the depth-5 candidate count in multi, the single-season count in single.

| # | cell = one MALMAS run | rows | development | test | players | schema | cand | targets |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `classification_A/GK/single` | 135 | 110 | 25 | 135 | 98 | 32 | 1 |
| 2 | `classification_A/GK/multi` | 405 | 330 | 75 | 135 | 364 | 182 | 1 |
| 3 | `classification_A/DEF/single` | 795 | 653 | 142 | 795 | 198 | 83 | 1 |
| 4 | `classification_A/DEF/multi` | 2,417 | 1,981 | 436 | 837 | 864 | 437 | 1 |
| 5 | `classification_A/MID/single` | 681 | 553 | 128 | 681 | 198 | 83 | 1 |
| 6 | `classification_A/MID/multi` | 1,977 | 1,604 | 373 | 750 | 864 | 437 | 1 |
| 7 | `classification_A/FWD/single` | 490 | 398 | 92 | 490 | 192 | 80 | 1 |
| 8 | `classification_A/FWD/multi` | 1,504 | 1,227 | 277 | 578 | 834 | 422 | 1 |
| 9 | `classification_B/GK/single` | 255 | 211 | 44 | 255 | 89 | 32 | 1 |
| 10 | `classification_B/GK/multi` | 395 | 319 | 76 | 194 | 361 | 182 | 1 |
| 11 | `classification_B/DEF/single` | 1,431 | 1,154 | 277 | 1,431 | 189 | 83 | 1 |
| 12 | `classification_B/DEF/multi` | 2,293 | 1,880 | 413 | 1,116 | 861 | 437 | 1 |
| 13 | `classification_B/MID/single` | 1,156 | 938 | 218 | 1,156 | 189 | 83 | 1 |
| 14 | `classification_B/MID/multi` | 1,826 | 1,480 | 346 | 925 | 861 | 437 | 1 |
| 15 | `classification_B/FWD/single` | 912 | 733 | 179 | 912 | 183 | 80 | 1 |
| 16 | `classification_B/FWD/multi` | 1,444 | 1,172 | 272 | 750 | 831 | 422 | 1 |
| 17 | `market_value/GK/single` | 4,978 | 3,993 | 985 | 4,978 | 105 | 32 | 3 |
| 18 | `market_value/GK/multi` | 15,432 | 12,264 | 3,168 | 4,638 | 389 | 182 | 3 |
| 19 | `market_value/DEF/single` | 20,546 | 16,420 | 4,126 | 20,546 | 205 | 83 | 3 |
| 20 | `market_value/DEF/multi` | 76,634 | **61,241** | 15,393 | 23,029 | 889 | 437 | 3 |
| 21 | `market_value/MID/single` | 17,239 | 13,815 | 3,424 | 17,239 | 205 | 83 | 3 |
| 22 | `market_value/MID/multi` | 61,194 | **49,067** | 12,127 | 21,530 | 889 | 437 | 3 |
| 23 | `market_value/FWD/single` | 15,294 | 12,249 | 3,045 | 15,294 | 199 | 80 | 3 |
| 24 | `market_value/FWD/multi` | 50,426 | **40,442** | 9,984 | 18,394 | 859 | 422 | 3 |
| 25 | `destination_performance/GK/single` | 1,416 | 1,150 | 266 | 1,391 | 227 | 32 | 6 |
| 26 | `destination_performance/GK/multi` | 4,364 | 3,461 | 903 | 2,616 | 507 | 182 | 6 |
| 27 | `destination_performance/DEF/single` | 7,274 | 5,807 | 1,467 | 7,199 | 335 | 83 | 10 |
| 28 | `destination_performance/DEF/multi` | 27,337 | 21,763 | 5,574 | 15,464 | 1,015 | 437 | 10 |
| 29 | `destination_performance/MID/single` | 5,730 | 4,546 | 1,184 | 5,677 | 335 | 83 | 10 |
| 30 | `destination_performance/MID/multi` | 21,312 | 17,006 | 4,306 | 13,105 | 1,015 | 437 | 10 |
| 31 | `destination_performance/FWD/single` | 5,671 | 4,507 | 1,164 | 5,604 | 329 | 80 | 10 |
| 32 | `destination_performance/FWD/multi` | 19,798 | 15,842 | 3,956 | 11,637 | 985 | 422 | 10 |
| | **total** | **372,761** | **298,316** | **74,445** | | | | **112 evaluations** |

**The correspondence is exactly one-to-one: 32 datasets, 32 cells, 32 MALMAS runs, one shared feature
representation per run.** A run's representation serves every target in its own row of the table — which
is why 32 runs cover **112** target evaluations and not 32: 8 + 8 (one class label each) + 24 (three
market-value horizons × 8) + 72 (6 destination targets × 2 GK cells + 10 × 6 outfield cells). This is
the §2.2 inventory, and the data now confirms it cell by cell.

**The three sampled cells are the three in bold** — the only development populations above 20,000 to
which §9.3's rule applies. Destination DEF multi at 21,763 also exceeds 20,000 but destination always
runs complete (§9.3), so **29 of 32 runs use the complete development population.**

### 3.7.1 Candidate input counts

**The 16 classification cells — reproduced from the classical specification, all 16 matching:**

| position | single | depth 2 | depth 3 | depth 5 |
|---|---:|---:|---:|---:|
| GK | **33** | **76** | **113** | **187** |
| DEF | **84** | **178** | **266** | **442** |
| MID | **84** | **178** | **266** | **442** |
| FWD | **81** | **172** | **257** | **427** |

The arithmetic: single = metrics + 13 (`age`, `height`, `foot`, `minutes`, `matches`, `pos_primary`,
`tier`, **`club_tier`**, the two economic values, `inj_count`, `inj_days_out`, `inj_max_days`), GK + 12
having no positional input. Multi at depth *D* = 2 static (`height`, `foot`) + *D* × per-slot, where
per-slot = metrics + 17 (the 10 slotted non-metric fields + `pos_primary` + the 6 transfer fields),
GK + 16.

**The market-value cells — the same counts exactly.** The 8 destination cells carry **two more at
every depth**, being the known destination environment:

| position | single | depth 2 | depth 3 | depth 5 |
|---|---:|---:|---:|---:|
| GK | **35** | **78** | **115** | **189** |
| DEF / MID | **86** | **180** | **268** | **444** |
| FWD | **83** | **174** | **259** | **429** |

> **[CORRECTED in revision 7] `tier_d` and `club_tier_d` are direct raw candidate inputs.** Revision 6
> stated that "the shared layer supplies no destination-side column as a direct model input at all", and
> drew consequences from it — a destination baseline with no destination context, and a candidate count
> independent of the objective. **v3.1 reverses that**: the division moved into and the destination
> club's standing are **class 1**, row-level, in both settings and at every depth, on the ground that
> both are fixed and known on the day of the move. Revision 6's "what this costs" paragraph is therefore
> **withdrawn** — the destination baseline is no longer blind to the destination. What remains true from
> it: every *other* destination-side quantity (level, return, calendar, window dates) still reaches the
> model only through a generated feature, and **every destination outcome column stays prohibited** —
> `minutes_d`, `matches_d`, `n_comps_d`, `tier_best_d`, `pos_primary_d`, `age_d`,
> `multi_club_season_d`, `pos_destination_season`, `dst_*`, `y_*`.
>
> **Revision 6's correction of revision 5 stands**: the 18 `ctx_*` columns remain prohibited as a
> defective duplicate, and **no `tier_change` column exists** — the signed step is still MALMAS's to
> construct, now from two class-1 inputs (`tier_d − tier_s1`) rather than from class-2 columns.
> Verified: **0 predictive inputs across all 32 cells carry a `ctx_` prefix, a `dst_` prefix or a `y_`
> prefix**, and the only `_d` suffixed inputs anywhere are `tier_d` and `club_tier_d`.

**So the candidate count is a function of position, depth and whether the objective is destination.**
**7,136** `predictive_input` entries over the 32 cells — 1,780 in each of classification_A,
classification_B and market_value, and **1,796** in destination_performance — summed directly from the
specification and matching the shared README. The prompt schema, the Configuration A/B arithmetic
(§6.3), the payload (§7.7) and the budget (§11) are computed from these, and the three non-destination
objectives still share one set of figures.

### 3.7.2 The market-value current-valuation input — DECIDED — [FIXED]

> **The current valuation input is the approved season-end market value — `mv_season_end_eur` in
> single, `mv_season_end_eur_s1..s5` in multi — exactly as in the other three objectives.
> `mv_anchor_eur` is NOT a predictive input.** It is retained for **target construction, valuation
> reconstruction and validation** only. Target definitions and eligible populations are unchanged.

This closes Q2. **No market-value-specific economic column is added**, so the market-value counts in
§3.7.1 stand unchanged. The consistency point is the decisive one: market value carries the same two
economic inputs as classification and destination, which is what makes the cross-objective comparison
clean.

**[FACT] Revision 6 — the column is renamed and rebuilt, and the decision is better served by it.** In
the shared layer the market-value end-of-period input is `mv_season_end_eur`, taken directly from
`s03_valuations.mv_end_eur` rather than from the old dataset column of that name. `mv_anchor_eur` sits in
class 3 `supporting_context` in all 8 cells, and is **not** a candidate input anywhere. Remeasured on
the shared datasets (`x23_temporal_verify.py`, all 8 cells, all rows):

| measured | value |
|---|---|
| `mv_season_end_eur` equals `mv_anchor_eur` | **1.000000 in all 8 cells** — they are the same quantity, to 1e-6 |
| `mv_season_end_eur` null | **0 rows, in all 8 cells** |
| `mv_anchor_eur` null | **0 rows, in all 8 cells** |
| `y_k == log(mv_t{k}_eur / mv_season_end_eur)` | max \|difference\| **1.83e-06** on 71,756 / 55,758 / 42,267 DEF-multi rows for k = 1, 2, 3 |
| `mv_anchor_eur` class, all 8 cells | `supporting_context` — **never a predictive input** |
| `mv_start_eur_anchor` class, all 8 cells | `supporting_context` — **never a predictive input** |

> **[WITHDRAWN] Revision 5's measured consequence.** Revision 5 recorded that the season-end column was
> null on 20–141 rows per cell (0.16%–0.93%) where the anchor was not, so those rows would lose a
> current-valuation input. **That no longer holds and is withdrawn.** The rebuilt `mv_season_end_eur` is
> null on **0 rows in all 8 cells**. No row has a missing current valuation, and the M1/NaN provision is
> not exercised for this field. Nothing in the run manifest needs to report it.

> **[FACT] What the measurement now says, stated plainly because it changed.** Revision 5 argued that
> the anchor should be excluded partly because it *is* the target's denominator while the season-end
> column carried the same information on 99.82%–99.98% of rows without that coupling. In the shared
> layer the two columns are **identical at 1.000000**, so that distinction has collapsed: the approved
> input is the exact denominator of the target. **This is intrinsic to the approved target** — growth is
> defined relative to the current valuation, so a model predicting growth necessarily knows the quantity
> it is growing from, and that is legitimate and required, not a leak. What decision 1 therefore
> achieves is narrower than revision 5 claimed, and still worth having: MALMAS reads the approved,
> objective-consistent, named input column and never the target-construction column, so the three
> objectives are specified identically and no target-side field is reachable from feature generation
> (§3.9).

### 3.7.3 Prediction cutoffs and the withheld information — [FACT], verified

| objective | one row is | prediction cutoff | verified |
|---|---|---|---|
| classification_A / _B | one player-season in the eight-competition population | the research season's end | the cutoff **is** the season end, so a season-window aggregate cannot reach past it |
| market_value | one anchor season with a resolved season-end valuation and ≥ 1 future valuation | the anchor season's end | **0 post-cutoff values** over **457,590** date-valued predictive inputs, all 8 cells (`x27_mv_date_guard.csv`) |
| destination_performance | one club-to-club transfer: a source player-season paired with the destination season that follows | **`transfer_cutoff`**, which can fall **inside** the source season | **0 post-cutoff values** over **44,362** `tm_prior_*` dates; the valuation guard bites on 15,583 slot-values and leaves **0 late non-null** in all 8 cells (`x24_guard_check.py`) |

**What is withheld, and why** — class 5, verified absent from every candidate list in all 32 cells:
the destination outcome block (`dst_*`, every `_d` outcome column, `minutes_d`, `matches_d`,
`pos_destination_season`, `tier_best_d`), the future valuations `mv_t{1,2,3}_eur`, `player_name`,
§3.4's six measured exclusions, and **the 18 defective `ctx_*` columns** (§5.1).

## 3.8 Equivalence of the two branches — the confirmation requested

| dimension | classical | advanced | equivalent |
|---|---|---|---|
| professional metric sets | GK 21 · DEF 71 · MID 71 · FWD 68, union 81 | **identical names** | **yes, verified** |
| minutes and matches | predictive inputs | predictive inputs | **yes** |
| demographics | `age` slotted; `height`, `foot` static; `weight` and `birth_country` excluded | **same** | **yes** |
| economics | the two block-6 values per slot, named per objective (§3.2) | **same columns, same specification** | **yes** — Q2 closed |
| injuries | `inj_count`, `inj_days_out`, `inj_max_days`; `inj_games_missed` excluded; zeros kept with the 1.55% caveat | **same** | **yes** |
| transfer history | the 6 `tm_prior_*` fields, **multi only**; destination guarded at `transfer_cutoff` | **same**, **0 post-cutoff values measured** | **yes** — Q1 closed |
| competitive context | `tier` input; `tier_best`, `n_comps` supporting | **same** | **yes** |
| single vs multi | single = the one observed season, no career history, **no `tm_prior_*`** | **same** (§4.3) | **yes** |
| club and league identity | `comp`, `club` are **reference keys** — construction, linkage, validation | **not exposed to feature generation at all** — neither as model inputs nor as readable grouping keys (§5.2) | **yes** |
| structural metadata | not an input | not an input | **yes** |
| destination and source environment | **class 2** — raw information to construct features from | **same class, minus the identity columns** (§5.2) | **yes**, with the advanced branch stricter by decision |
| what each adds | nothing | nothing | **the two branches read the same 32 files** |
| the §3.9 class-3 exclusions | **applies — approved as a shared rule** | **applies** | **yes, symmetric** |
| what each withholds beyond the shared spec | nothing | **club and competition identity (§5.2)** | a deliberate, approved asymmetry |

> **[FACT] The branches no longer *use* equivalent information — they read literally the same files.**
> One `INPUT_SPECIFICATION.json`, one `FIELD_ROLE_REGISTRY.csv`, one set of 32 parquet files, verified
> byte-for-byte by SHA-256 from this branch (`x19_cell_verification.csv`). There is no branch-specific
> dataset and no branch-specific input list, so drift is structurally impossible rather than merely
> avoided. **Q1 and Q2 are both closed.**
>
> **The one asymmetry is intentional and is on this branch's side only: club and competition identity**
> (§5.2, your decision). It is *narrower* than what the shared specification permits and adds nothing the
> classical branch lacks. Where the comparison is of methods on the same information, that asymmetry has
> to be stated in the results, and §14.4 records it. **§3.9 is no longer part of that asymmetry** — it
> was approved as a rule binding both methodologies.

## 3.9 Post-cutoff and target-construction fields — the class-3 exclusions — [FIXED], **APPROVED**

> **APPROVED 2026-12-19, and it binds BOTH methodologies.** *"The exclusion of post-cutoff information
> and target-construction fields must be consistently respected by both methodologies."* This is
> therefore **not** an advanced-branch narrowing like §5.2; it is a shared rule, and the classical
> branch applies the same exclusions.
>
> The inconsistency it resolves was between **§3.3 rule 1 as revision 5 wrote it** — which permits a
> candidate to read any `supporting_context` column — and **the standing approved rule that post-cutoff
> and target-side information never enters feature generation.** The shared layer is correct and this
> branch has not modified it. **Class 3 is not a safe-to-read set as a whole**, and that is the lesson
> that generalises beyond these six columns.

**[FACT] The finding.** In all 8 destination cells, `mv_source_season_end_eur` — a class-3
`supporting_context` column — is **non-null on every single row whose own valuation date postdates the
transfer cutoff** (`x24_guard_check.py`, re-run per cell):

| destination cell | rows whose valuation date is after the cutoff | of those, non-null in `mv_source_season_end_eur` | non-null in the guarded `mv_season_end_eur` |
|---|---:|---:|---:|
| GK single | 238 (16.8%) | **238** | 0 |
| GK multi | 594 (13.6%) | **594** | 0 |
| DEF single | 1,349 (18.6%) | **1,349** | 0 |
| DEF multi | 4,301 (15.7%) | **4,301** | 0 |
| MID single | 1,151 (20.1%) | **1,151** | 0 |
| MID multi | 3,473 (16.3%) | **3,473** | 0 |
| FWD single | 1,061 (18.7%) | **1,061** | 0 |
| FWD multi | 3,380 (17.1%) | **3,380** | 0 |

The two columns agree on only 0.799–0.864 of rows, and the difference is exactly the guard: the shared
layer publishes the **guarded** `mv_season_end_eur` (NULL on precisely those rows) alongside the
**unguarded** source value and its date, so that the guard is auditable. Neither is a predictive input.
**That is a correct design for an audit trail. It is not a safe surface for generated code.**

**[FIXED] The resolution: a named withheld list inside class 3.** Neither methodology reads these
columns, in addition to everything already blocked by §3.3 rule 1. The §12.3 guard enforces it by name.

| objective | withheld from feature generation, inside class 3 | why |
|---|---|---|
| destination_performance | **`mv_source_season_end_eur`**, `mv_source_season_end_date` | post-cutoff on 13.6%–20.1% of rows — the finding above |
| market_value | **`mv_anchor_eur`**, `mv_anchor_date`, `mv_anchor_season_end`, `mv_anchor_comp_in_scope`, `n_targets`, `mv_start_eur_anchor` | target construction and validation only (decision 1, §3.7.2) |
| market_value | **`mv_anchor_comp`** | a **competition identity** that sits in class 3 rather than class 2 (decision 2, §5.2) |
| all | class 4 in full — `has_t{H}`, `season_end_t{H}`, `t{H}_comp_in_scope`, `avail_y_*` | target metadata; knowing *whether* a target exists is target-side information |

**Three things this list deliberately does not do.** It does not restrict generated features in any
other way — the duplicate-feature rejection stays withdrawn, and a candidate built from a permitted
duplicate valuation (`mv_end_eur`, `mv_start_eur`, `mv_season_end_eur` in destination) is judged on its
gain like any other, since those are guarded, pre-cutoff and merely redundant. It does not add a
mechanism; it adds six names to a guard that already exists. And it does not touch the shared data,
the class assignments or any target definition.

**[FIXED] Approved as a shared rule.** The alternative — leaving `mv_source_season_end_eur` readable —
would allow a generated feature to use a valuation resolved after the prediction cutoff on up to a fifth
of the destination rows, which the approved methodology forbids. Because the rule binds both branches,
**the finding travels with the shared specification**: it is recorded here, in
`SHARED_RAW_INPUT_LAYER.md`, and is the classical session's to mirror in its own guard. **D15 is closed.**


## 3.10 Club Tier — the temporal review required at integration — [FLAG], preserved not resolved

> **This section exists because the Club Tier methodology asks for it by name.** Its §8: Club Tier
> *"describes a club's competitive standing rather than forecasting it, and **it is not valid as a
> point-in-time input to a model predicting forward from S without a separate temporal review at
> integration**."* Integration is this branch and the classical one. §3.10 is that review.
>
> **The limitation is preserved and documented, not resolved. No independent club-ranking methodology
> is introduced here, and none may be** — a backward-only variant, if one is ever wanted, is the
> classical session's to build, exactly as Club Tier itself was.

### 3.10.1 What the resource does — [FACT], from its own methodology

The tier for a club-season **S** is averaged over a window **centred on S**: `{S−1, S, S+1}`, widening
symmetrically to ±2 then ±3 only when the narrower window yields nothing. Realised usage: **3 seasons on
46.4% of cells, 2 on 27.9%, 1 on 17.0% — so 83.0% draw on more than one season**, and radius ±1 suffices
on 85.9%. **It uses information from after the season it describes, by design**, and the methodology
says so in those words. Averaging is what sharpens it: discrimination 0.872 → **1.225** goal-difference
gap, persistence 0.4726 → **0.7051**.

### 3.10.2 What that means for each objective — [FACT], measured here

| objective | prediction cutoff | the exposure | `tier` equivalent |
|---|---|---|---|
| classification_A / _B | the research season's end | `club_tier` / `club_tier_s{k}` describe seasons whose window reaches into **S+1**, i.e. **past the cutoff** | none — `tier` is a division, known at the time |
| market_value | the anchor season's end | the same | none |
| destination_performance | `transfer_cutoff` | `club_tier_s{k}` as above, **and `club_tier_d` is the sharpest case**: its window is *centred on the destination season*, which **is the outcome period** | **`tier_d` carries no exposure** — the division moved into is known on the day of the move |

**Two measurements of my own, because the aggregate alone does not say how much is at stake**
(`x31_club_tier_temporal.py`):

| measured | value | what it means |
|---|---|---|
| the published resource records **no per-cell window provenance** — no `n_seasons`, `radius` or `seasons_used` column | — | **row-level exposure is not attributable** from what is published. The review can only be stated at the documented aggregate, and that is itself a finding |
| `club_tier(S) == club_tier(S+1)` for the same club | **0.6356** (17,471 adjacent pairs); \|difference\| ≤ 1 on 0.9006; mean \|difference\| **0.4995** on a 1–4 scale | the tier **moves materially** between adjacent seasons, so a window including S+1 carries **real** S+1 signal. This is not a formality |
| `club_tier_d` versus the source-side `club_tier` / `club_tier_s1`, all 8 destination cells | **equal on 0.267–0.302** of rows; mean \|difference\| **1.04–1.11** | `club_tier_d` is **not** a near-copy of the source value — it carries substantial independent information about the destination club, in a window that includes the season being predicted |
| `tier_d` null | **0 rows, all 8 cells**; `club_tier_d` null on 3–44 rows | the clean input is also the complete one |

### 3.10.3 The one tension with an already-approved rule — stated once — [FLAG]

**§3.9 (D15, approved, binding on both methodologies) says post-cutoff information never enters feature
generation.** On the shared layer's own account, `club_tier_d` draws on the destination season, and
`club_tier` / `club_tier_s{k}` draw on the season after the one they describe. **Those two statements
are in tension, and the tension is real rather than terminological.**

**It is resolved by your decision, not by this plan.** Club Tier and `club_tier_d` were approved as
class-1 inputs with the retrospective limitation explicitly flagged and explicitly preserved, which is a
different instruction from D15's and a later one. **This plan therefore uses them as approved**, and
does not quietly drop, down-weight or substitute them. What it adds is auditability, not restriction:

| measure | where |
|---|---|
| **Every candidate's dependency list records whether it reads a `club_tier*` column** — M7 already logs read columns; §12.3 marks this one explicitly as `reads_retrospective_input` | §12.3 |
| **Each run manifest reports the share of accepted features depending on a retrospective input**, per cell | §14.3 |
| **The pilot reports it as a measured quantity**, so the paper can state it rather than infer it | §13.3, pilot question 11 |
| **The limitation is reproduced verbatim in the paper material**, with the measurements above | §14.4 |

**Nothing is excluded and no threshold is introduced.** A feature built on `club_tier_d` competes on its
gain like any other, and whether it survives is a feature-selection question downstream. **The one thing
this plan refuses to do is let the exposure be invisible.**

> **[FACT] For the record, what is NOT affected.** `tier`, `tier_s1..s5` and `tier_d` are divisions,
> known at the time, and carry no retrospective exposure. The 24 non-destination cells carry the weaker
> form only (a window reaching one season past the cutoff, never into the target's own measurement
> period for classification, and never into the valuation horizon for market value). **`club_tier_d`, in
> the 8 destination cells, is the only case where the window overlaps the period being predicted.**

---

# 4. Single-season versus multi-season information

## 4.1 The availability semantics — [FACT], measured

Measured over **96,262,510 metric cells** across the 16 multi cells
(`x04_availability_semantics.csv`):

> **The representation is three-valued, and the two kinds of absence are distinct.**
>
> | state | meaning | measured |
> |---|---|---|
> | `slot_sN` **null** | the player has **no N-th prior season at all** — every metric at slot N is structurally absent | 0.0% at s1 and s2; **24.7% / 45.4% / 61.0%** at s3 / s4 / s5 |
> | `slot_sN` present **and** `avail_<m>_sN` **False** | **the season exists, but metric *m* is not measurable in it** | **746,927 cells — 0.78%**, in all four families (0.47%–0.90%) |
> | `avail_<m>_sN` **True** | measured | — |
>
> **`avail_<m>_sN` ⇔ `<m>_sN` non-null, exactly: 0 discordant cells in 96.3 million.**

A reduction over a player's observed seasons must therefore range over `{k : avail_m_sk}`, **not** over
`{k : slot_sk present}`. The two differ on 0.78% of cells.

## 4.2 Ordering, depth and calendar — [FACT]

| question | answer |
|---|---|
| slot order | `s1` is the season immediately before the cutoff, `s5` the oldest — by recency, not calendar position |
| which season fills slot N | `rs_sN` |
| depth | `slot_sN` presence; `n_obs_seasons` |
| calendar gaps | `g1..g4` between consecutive slots, `n_gap_years`, `span_years`. Slots in 2016/2019/2020 and in 2018/2019/2020 are both three seasons with different `g` vectors |
| metric-level absence | `avail_<m>_sN`, per §4.1 |
| column naming | metric and availability columns **always** use `_sN`. Only the slot-presence column varies: `slot_rsN` in classification_B, both in classification_A, `slot_sN` elsewhere. The adapter resolves this per cell; the schema exposes one name |

## 4.3 The single-season boundary — settled by the common specification — [FIXED]

The question revision 2 raised as decision D11 is **closed by the adopted specification**, and more
cleanly than revision 2 proposed. Two of its rules settle it outright:

| adopted rule | consequence |
|---|---|
| the whole history-shape block — `slot_rs{k}`, `rs_s{k}`, `obs_s{k}`, `slot_s{k}`, `n_rows{_sk}`, `g1..g4`, `depth`, `depth_name`, `depth_i`, `n_obs_seasons`, `span_years`, `n_gap_years` — has role **`structural_metadata`** | **none of it is a predictive input, in either setting.** Revision 2 argued case-by-case for withholding most of it from single; the common specification withholds all of it from both, which is stricter and simpler |
| the 6 `tm_prior_*` transfer fields are **excluded in single** and slotted in multi | **D11b is answered: transfer history is career history, and the single setting does not get it.** Revision 2 argued these were point-in-time attributes like `age`; the classical branch's reading governs, and this plan adopts it |

**[FACT] Verified in the enriched layer: no `tm_prior_*` column exists in any single-season file.**

So the single-season input set is exactly §3.2's "single" column: the observed season's metrics, `age`,
`height`, `foot`, `minutes`, `matches`, `pos_primary` (outfield), `tier`, `mv_start_eur`, `mv_end_eur`,
`inj_count`, `inj_days_out`, `inj_max_days` — and, for the 8 destination cells, the class-2 known
context. Nothing that describes a season other than the observed one, and nothing that describes the
shape of a history the setting does not read.

**The distinction applies identically to classification, market value and destination performance.**

## 4.4 The multi-season setting — [FIXED]

Per slot `s1..s_depth`: the professional metrics with their availability flags, `age`, `minutes`,
`matches`, `pos_primary` (outfield), `tier`, `mv_start_eur`, `mv_end_eur`, `inj_count`,
`inj_days_out`, `inj_max_days`, and the 6 `tm_prior_*` transfer fields. **`height` and `foot` are
static — carried once, not slotted** — because they are not per-season measurements. The slot structure
itself (`rs_sN`, `slot_sN`, `g1..g4`, `span_years`, `n_gap_years`, `n_obs_seasons`) remains
`structural_metadata`: the adapter uses it, the prompt **describes** it so the agents understand the slot
contract (§7.5), and **no candidate may read it as an input** (§12.3).

That last point deserves a sentence, because it is a real constraint and it was not in revision 2. A
feature such as *"mean of metric m over the player's observed seasons"* reads `m_s1..m_s5` and the
`avail_m_sk` flags — both of which it may read, availability being described in the contract. A feature
such as *"metric m divided by the number of observed seasons"* would read `n_obs_seasons`, which is
structural metadata, and is **rejected**. The information is not lost: the same quantity is obtainable
by counting the availability flags, which is itself an observation about the data rather than an
assembly artefact.

## 4.5 Depth-adaptive features — [FIXED] + [PROPOSED]

*A feature capable of reading five season slots does not necessarily require five observed seasons.*
The plan separates **the slots a feature reads** from **the slots it needs**:

| form | reads | `min_slots_required` | computable on |
|---|---|---:|---:|
| `mean over observed slots of m` | s1..s5 | **1** | 100% |
| `slope over observed slots of m` | s1..s5 | **2** | 100% (s1, s2 never absent) |
| `std over observed slots, min 3 seasons` | s1..s5 | **3** | 75.3% |
| `m_s1 − m_s3` | s1, s3 | **3** | 75.3% |
| `m_s1 − m_s5` | s1, s5 | **5** | 39.0% |

`min_slots_required` is the **actual transformation semantics**, derived from the reduction the code
performs and the availability flags it consults — **never** from the set of slot columns the function
touches. A function that reads all five and reduces over `{k : avail_m_sk}` has
`min_slots_required = 1` and is **not** rejected (§12.3). Features requiring real depth are retained
when professionally justified, with their computable share recorded; **no candidate is rejected for
requiring depth** — that would add an acceptance rule.

---

# 5. Club and league identity

## 5.1 Where identity actually appears — [FACT]

`x13_identity_inventory.csv`, measured on development rows of all 32 cells:

> **Club and competition identity is available in the 8 destination cells only.** The other 24 cells
> carry no club or competition identity whatsoever — their only high-cardinality categoricals are
> `birth_country` (29–173 levels) and `passport_country` (44–1,286).

| destination cell | club identity levels | competition levels |
|---|---|---:|
| GK single | `club_d` ≈ 929, `club_key_d` 927, `club_family_d` 921, `obs_s1` 960 | 131 / 129 |
| DEF multi | 2,924 / 2,906 / 2,850 / 2,886 | 131 / 131 |
| MID multi | 2,766 / 2,749 / 2,707 / 2,771 | 131 / 131 |
| FWD multi | 2,769 / 2,751 / 2,714 / 2,751 | 131 / 131 |

At 2,906 clubs over 21,763 development rows — **7.5 rows per club** — a one-of-K club identity is in
memorisation territory, not generalisation territory.

**[FACT] Revision 6 — two corrections from the shared layer.** First, the identity columns are
**class 2 `destination_environment` / `source_environment` / `context_reference_key`**, not predictive
inputs: `club_d`, `club_key_d`, `club_family_d`, `club_s`, `club_key_s`, `club_family_s`, `comp`,
`comp_d`, `comp_s`, `comp_d_raw`, `comp_s_raw`, `club`, and `comp_s1..s5` / `club_s1..s5` in multi. The
shared specification makes them **freely usable for feature construction**, which the classical branch
may do and **this branch does not** (§5.2). One more sits in class 3 and is easy to miss:
**`mv_anchor_comp`** in the market-value cells, a competition name among the supporting fields — it is
named in §3.9's withheld list for exactly that reason.

> **[FACT] Second, and more important: the entire `ctx_*` block is PROHIBITED as a defective
> duplicate.** The shared layer measured it against the authoritative `_d` / `_s` descriptors:
> `ctx_dst_competition` agrees with `comp_d` on only 0.9905 and `ctx_dst_tier` with `tier_d` on 0.9908
> — and on **every single disagreeing row the `ctx_*` value is the wrong one** (Premier League recorded
> as *Argentina LPF*; Barcelona / La Liga as *Ecuador Liga Pro*). `ctx_dst_club == club_d` on 1.0000, so
> the club is right and only the competition attached to it is wrong. **All 18 `ctx_*` columns are
> therefore class 5, never readable and never an input** — which withdraws revision 5's §5.3 table
> wholesale, since it was built on them.

## 5.2 The decision — identity is not a feature-generation input at all — [FIXED]

Revision 1 proposed retaining identity as an input while omitting its value list from the prompt. **That
was withdrawn** as insufficient: XGBoost receives the categorical column regardless of what the prompt
says. Revision 4 then allowed `comp` and `club` to be read as **grouping keys** during construction.
**That is now withdrawn too, and the rule is simple:**

> **League and club names and identifiers are not exposed to MALMAS as feature-generation inputs — not
> as model inputs, and not as grouping keys readable by generated code. They are retained only for data
> construction, linkage and validation.**
>
> Concretely — the complete list, from the shared registry. **Not readable by a candidate, in any
> cell, under §3.3 rule 1:** `comp`, `club`, `comp_s1..s5`, `club_s1..s5`, `comp_s`, `comp_d`,
> `comp_s_raw`, `comp_d_raw`, `club_s`, `club_d`, `club_key_s`, `club_key_d`, `club_family_s`,
> `club_family_d`, `mv_anchor_comp`, and the high-cardinality `obs_s1`. **Already class 5 and
> unreachable in any case:** `ctx_dst_club`, `ctx_dst_competition`, `ctx_src_competition`.
>
> **What stays readable, because it is not identity:** `tier`, `tier_s`, `tier_d`, `tier_best`,
> `tier_best_s`, `tier_s_raw`, `tier_d_raw`, `level_s`, `level_d`, `club_level_s`, `club_level_d`,
> `same_club_family`, `internal_club_move`, `internal_club_alias_move`, `multi_club_season_s`,
> `n_comps`, `n_comps_s`, `league_scope_corrected`. Each is a tier number, a squad designation, a count,
> or a boolean about the *relationship* between two clubs — **none of them names one**, which is the only
> test §5.2 applies. (`club_level_*` and `level_*` are readable on that test alone; what they *mean* is
> pending the classical session's clarification — see §5.3.)

**Competitive context and every relative professional comparison are built on `tier`**, which is an
approved predictive input available per slot in both settings. **The other approved non-identifying
contextual variables are preserved** — §5.3 lists them.

**This removes the need for any mechanism to detect encoded identity in generated features.** Revision
4's pilot check for candidates constant within a club is withdrawn: a candidate cannot read the key, so
the failure mode does not arise and nothing needs policing. **This is the cleaner resolution**, and it
is the same rule in both branches.

## 5.3 What replaces it — [PROPOSED]

Every column below is already in the frozen destination cells and already available; the change is that
they become the **only** representation of the competitive environment, and they are promoted to
first-class schema entries with professional descriptions.

**[CORRECTED in revision 6]** every `ctx_*` column is withdrawn from this table — they are class 5,
defective (§5.1). What remains is the authoritative `_d` / `_s` descriptor set, all of it class 2 and all
of it readable under §3.3 rule 1:

| concept | columns | what it carries |
|---|---|---|
| destination tier | **`tier_d`** (and `tier_d_raw` as the pre-correction label) | the competitive level being entered, 1–8 |
| source tier | **`tier_s`**, `tier_best_s` (and `tier_s_raw`) | the level being left |
| **tier change** | **no column — MALMAS constructs it** from `tier_d − tier_s` | the signed step; the central variable of the objective, and now a *generated* feature by design (§3.3) |
| **squad level — [CORRECTED], semantics pending** | `club_level_d`, `club_level_s`, `level_d`, `level_s` | **not** competitive standing within a league. See the correction below |
| club continuity | `same_club_family`, `is_return`, `internal_club_move`, `internal_club_alias_move` | a return, or a within-family move — booleans about the relationship, never the club |
| calendar | `fmt_s`, `fmt_d`, `cross_calendar`, `same_period`, `gap`, `start_gap_days`, `within_season_datable`, the four window dates | season-format change, within-season versus between-season, and the gap between windows |
| breadth | `n_comps`, `n_comps_s`, `n_comps_s1..s5` | how many competitions the player featured in |
| historical tier path | `tier_s1..s5`, `tier_best_s1..s5` | the competitive trajectory across the observed history |
| source-season exposure | `age_s`, `minutes_s`, `matches_s`, `minutes_scope_s`, `matches_scope_s`, `pos_primary_s` | the cutoff-side season as the linkage layer resolved it. Verified against the class-1 inputs: `minutes_scope_s == minutes` at **1.000000 / 0.999963**, and `minutes_s` exceeds `minutes` on **14 / 57 rows** (0.19%–0.21%, mean +2.4 minutes) — no systematic post-cutoff exposure |
| pre-transfer economics | **`mv_pre_transfer_eur`** (a class-1 input), with `mv_pre_transfer_date`, `_lag_days` and `_source` readable in class 3 | the market's own read of the move, dated at or before the cutoff on **0 violations in 8 of 8 cells** |
| the move's own structure | `k`, `stratum`, `u3_class`, `transfer_evidence`, `arrival_dated`, `transfer_cutoff` | how the arrival was evidenced and dated |

> **[CORRECTED — my error, 2026-12-19] `club_level_*` and `level_*` are not "the club's standing inside
> its competition".** Revisions 5 and 6 of this plan described them that way, in §3.3, §5.2 and the table
> above, and used that reading as the reason for preserving them as approved contextual variables. **You
> instructed that their definitions are the classical session's to clarify and are not to be assumed, and
> the data shows the description was simply wrong.** Measured over all 8 destination cells, they are
> **categorical strings naming a squad within a club** — `first`, `reserve`, `third`, `U23`, `youth`
> (5 distinct values on the source side, 3 on the destination side in multi) — and the first-team share is
> **96.5%–98.9%** on the source side and **98.1%–99.6%** on the destination side. The "3–5 levels" figure
> in the earlier table was a coincidence of cardinality, not a tier. Also measured:
> **`level_s == club_level_s` and `level_d == club_level_d` on 1.000000 of rows in all 8 cells** — they
> are duplicates under two names.
>
> **What follows, and what deliberately does not.** These columns stay in class 2 exactly as the shared
> layer assigns them, and they remain **non-identifying** — a squad designation names no club — so §5.2's
> rule is unaffected and nothing is reclassified here. What is withdrawn is only *this plan's description
> of what they mean*, and the justification that rested on it. **One practical consequence:** §7.3
> requires a professional description for every schema entry, and **this plan cannot write one for a field
> whose definition is pending.** Until the classical session clarifies them, no schema entry for these four
> columns can be authored — which is one more reason the §14.0 gate is the right one.
>
> **[INFORMATIONAL — 2026-12-19] A historical Club Tier system is under investigation by the classical
> session**, potentially on a **1–4 scale**, representing each club's competitive standing *within* its
> league, complementing the existing 1–8 League Tier across all 131 approved competitions. It would be
> added to the **shared** raw information for all objectives — historical seasons included, and both the
> source and destination club in a transfer observation — and both methodologies would consume it.
>
> **No Club Tier methodology has been approved, and this branch is not investigating or implementing
> one.** The finalised specification will arrive from the classical session; it is adopted, not
> derived here. Recorded now only so the next session does not rediscover it.
>
> **What it would touch when it lands**, so the work is scoped rather than guessed: §3.2 block 5
> (competitive context) gains a field; §3.7.1's counts rise by one per slot in multi and one in single,
> plus the source and destination values in the 8 destination cells; §5.2's readable list and §5.3's
> table gain it as a **non-identifying** contextual variable, which is the class it plainly belongs to;
> §6.3's Configuration A/B arithmetic and §7.7's concept counts follow mechanically. **The overlap
> question revision 6 raised here is withdrawn**: it supposed that `club_level_*` / `level_*` already
> carried standing within a competition, which the correction above shows they do not. They are squad
> designations, so a 1–4 Club Tier would not duplicate them, and this plan asks nothing further about
> either — both definitions come from the classical session.
>
> **[WITHDRAWN] D10b, the club-strength measure.** Revision 3 proposed a target-free, cutoff-safe measure
> of a club's competitive strength, on the ground that strength is not the same thing as a name. **It is
> withdrawn.** Competitive context is to be built on the approved tier information, and a measure derived
> from a specific club's record is a club-level quantity however it is computed. The coarseness of a tier
> number is accepted as the cost of the rule. `club_level_d`, `club_level_s`, `level_d` and `level_s`
> stay readable because they **name no club**, which is the test §5.2 applies — **not** because they
> measure standing within a tier, a description this plan has now withdrawn as wrong.
>
> **D10b stays withdrawn, and the Club Tier note above is the reason it should.** What D10b reached for
> — club standing below the resolution of a league tier — is exactly what Club Tier would supply, and the
> right route for it is the **shared raw layer agreed by both branches**, not a measure this branch
> constructs for itself. That was the substance of the decision, and it is unchanged.

## 5.4 Identity retained for construction, linkage and validation — [FIXED]

Club and competition identifiers remain in the construction layer for exactly three purposes:

| purpose | what it covers |
|---|---|
| **data construction** | assembling the datasets — the work Stage 1 already completed |
| **linkage** | joining Combined Data, `transfers.csv`, `injuries.csv` |
| **validation** | the ordering and chronology checks, and any audit that must identify a club |

**And for nothing else.** Revision 4 allowed a fourth purpose — "justified contextual computation", a
club-level aggregate computed from the identifier before dropping it. **That is withdrawn.** The
distinction is recorded per column in the schema as `role: linkage` versus `role: input`, and the §12.3
input-boundary guard rejects any candidate that reads a `linkage` column, which now includes `comp` and
`club` themselves.

**The same rule applies to both branches.** **D10 is closed.**


---

# 6. How MALMAS constructs historical representations

## 6.1 The three layers, separated — [PROPOSED] M10

The brief's instruction to separate three things is the key to this section. Upstream conflates all
three into one object, the frame `df_train`:

| layer | what it is | upstream | proposed |
|---|---|---|---|
| **(1) Generation input** | what the agents are told exists, and what the generated function may read | `df_train` and its `description` | **all permitted raw columns, every slot** — unchanged |
| **(2) Evaluation baseline** | the model the candidate's marginal gain is measured against | `df_train` — i.e. identical to (1) | **Configuration A or B, below** |
| **(3) Downstream pool** | what is handed to feature selection | the accepted features plus `df_train` | **current-season raw + non-historical context + genuinely engineered features** |

**[FACT] Why the layers are currently one object.** `pipeline.py:238` calls the generated function as
`func(df_train.drop(columns=[target_column]))`, and `pipeline.py:338`–`339` pass the **same**
`df_train` to the evaluator as `base_features_df`. One frame, two jobs.

## 6.2 The two configurations

| | **Configuration A** | **Configuration B** |
|---|---|---|
| agents receive | all historical raw columns | all historical raw columns — **identical** |
| generated function may read | all historical raw columns | all historical raw columns — **identical** |
| evaluation baseline | **all** permitted columns, every slot | **slot 1 and unslotted columns only** — the current season plus non-historical context |
| gain answers | "does this add anything beyond every raw historical observation?" | "does this add anything beyond a current-season representation?" |
| persistence | accepted top-k joined to the baseline, as upstream | identical mechanism, joined to the compact baseline |

**[FACT] The measured size difference, remeasured on the shared layer across all 32 cells and every
depth** (`x28_config_ab_shared.csv`; `x15_config_ab_adopted.csv` for the classification cells, which it
reproduces exactly). A multi cell's frame carries the depth-5 column set, with slots beyond a row's own
depth null, so the operative count is the depth-5 one:

| cell | Configuration A (all slots) | Configuration B (static + slot 1) | B / A |
|---|---:|---:|---:|
| GK multi | **187** | **39** | **20.9%** |
| DEF / MID multi | **442** | **90** | **20.4%** |
| FWD multi | **427** | **87** | **20.4%** |
| **destination** GK / FWD / DEF-MID multi | 189 / 429 / 444 | **41 / 89 / 92** | **20.7%–21.7%** |
| **single**, any position | 33 / 81 / 84 (destination 35 / 83 / 86) | the same | **100.0%** |

> **[UPDATED in revision 7]** Recomputed over all 32 cells at every depth
> (`x32_config_ab_v31.csv`). The three non-destination objectives remain identical to each other;
> **destination's B is exactly 2 larger** because `tier_d` and `club_tier_d` are row-level rather than
> slotted, so they sit in the compact baseline at every depth. The ratio band is therefore
> **20.4%–21.7%** at depth 5, 33.8%–35.7% at depth 3 and 50.6%–52.6% at depth 2.
> **Revision 2's destination row (196 / 436 / 451 → 52 / 100 / 103, 22.8%–26.5%) stays withdrawn** — it
> came from the 14-column `ctx_*` block, which is prohibited, not from these two approved inputs.

Two things follow exactly rather than approximately. **In the single setting the two configurations are
the same object** — there is no slot axis to remove, so A = B identically — which means **this decision
concerns the 16 multi cells only.** And within multi the ratio depends on depth: 51% at depth 2, 34% at
depth 3, 20% at depth 5. Because the frame is sized for depth 5, the 20% figure is the one that governs.

## 6.3 The recommendation — Configuration B, with reasons

**[PROPOSED] Adopt Configuration B.** Four arguments, in order of weight.

**1. Configuration A systematically rejects exactly the features the study is for.** A historical
summary such as *mean of `Goals per 90` over the observed seasons* is a near-linear function of five
columns a Configuration A baseline already holds. A 500-tree gradient-boosted model recovers it
internally, so the measured marginal gain is near zero and the candidate is **rejected** by the
positive-gain rule. The rule is correct; the baseline is what makes it answer the wrong question. Under
Configuration A, the better the summary, the more redundant it looks.

**2. Configuration B's baseline is the deployment representation, so the gain means what we need it to
mean.** The stated objective of layer (3) is a compact representation — current-season raw plus
engineered features, **not** 400 to 800 raw historical columns. Marginal gain should be measured
against the representation the feature will actually live in. Under Configuration B the baseline is
precisely *the pool minus the engineered features*, which makes the quantity internally consistent:
`gain(c)` is the contribution of `c` to the representation that will be selected from.

**3. It is a strictly better test of the research question.** The three approaches being compared —
classical construction, MALMAS, and the hybrid — are all compared on their ability to produce a compact
informative representation. Configuration A would score MALMAS's features against a baseline no other
approach is given.

**4. It is substantially cheaper, and that is a side effect rather than a reason.** Fit cost scales
roughly with column count, so Configuration B costs roughly **20%–27%** of Configuration A per fit in
the multi cells. This is what buys the candidate headroom in §11.

**The cost of Configuration B, stated honestly.** It departs from upstream's literal behaviour: upstream
measures marginal gain against the full input frame, and we measure it against a subset. It is a
**methodological adaptation (M10), not a faithful reproduction**, and the plan records it as such. It
also rewards *any* historical information, including a renamed raw historical column — which is why
§6.6 is not optional under Configuration B.

**[FIXED] Neither configuration is run as a second full experiment.** Configuration A is the control the
pilot measures on a small cell (§13.3, question 6) so that the choice is evidenced rather than asserted;
the 32 production runs use one configuration.

## 6.4 Technical feasibility — [FACT], a single substitution point

Configuration B needs the baseline to differ from the generation frame. The generation frame must stay
complete, because `func` reads it. The mechanism:

| | what happens |
|---|---|
| `df_train` passed to `memory_aware_pipeline_async` | **the complete frame**, all slots — so `func(df_train.drop(...))` at `pipeline.py:238` can read every historical column |
| our substituted `evaluate_new_feature_gain_cv` / `..._cls` | receives `base_features_df = df_train` as upstream does, and **restricts it internally** to `baseline_columns + [target]` before cross-validating |
| `baseline_columns` | = slot-1 and unslotted permitted columns, **plus every feature persisted in earlier rounds** — tracked in adapter state, keyed by run |
| persistence | `persist_top_features_and_update_description` concatenates onto the complete `df_train` as upstream does; the adapter appends the name to `baseline_columns` |
| `get_xgboost_feature_importance` (`pipeline.py:80`) | our substitution restricts it to the same `baseline_columns`, so the importance string the agents see describes the baseline they are being measured against |

**Both evaluators and the importance function are already in the six-function substitution set (§12.1).
Configuration B adds no new substitution and no upstream modification.** It is one restriction, applied
in three functions we already replace.

## 6.5 Encouraging meaningful historical construction — [PROPOSED] M9, revised

The objective is stated in the prompt; the formulas are not, and **nothing is discouraged.**

**Added to the task description for every multi-season cell** (the complete proposed text):

```
HISTORICAL OBJECTIVE. The season slots are a short per-player time series. The purpose of this run
is to find compact, meaningful representations of historical ABILITY, DEVELOPMENT, CONSISTENCY and
TEMPORAL PATTERN.

Features that reduce over the player's OBSERVED seasons are useful across the whole population,
because they are defined for a player with one observed season and for a player with five. State
min_slots_required for each feature; a feature that reads all five slots but reduces over the
observed ones requires 1.

You decide what to construct and how. No list of permitted historical formulas is given, and none
is implied by this paragraph.
```

**What changed from revision 2.** Its version ended the first paragraph with *"not to restate the raw
slots. A feature that reproduces, renames, rescales or trivially shifts a single raw slot column will
be rejected before it is scored."* **That sentence is removed.** Per your instruction, agents are not
told that any class of candidate will be rejected, and the depth sentence is now phrased as a
statement of coverage rather than a preference the agent is pushed toward.

**What this deliberately does not do:** it names no operator, supplies no formula library, defines no
professional feature block, does not restrict which slots may be combined, and **does not discourage
any construction the agent considers useful.** It states the objective and leaves the rest to the
agents — which is the point of the method.

**[PILOT] The benefit and the limitation are both measurable.** Question 3 reports the share of
multi-cell candidates by form — adaptive reduction / fixed-slot / slot-1-only — and the distribution of
`min_slots_required`, with and without this paragraph on the same cell. The limitation to watch for is
**convergence**: an explicit objective may push all six agents toward the same family of summaries and
reduce the diversity the Router exists to produce. Question 6 measures that as base-column and transform
overlap across agents.

## 6.6 No duplicate-feature rejection — [WITHDRAWN]

**Revision 2's M11 duplicate-copy guard is withdrawn in full.** The exact-duplicate, affine-duplicate
(\|r\| ≥ 0.999), rank-identical (ρ = 1.0) and degeneracy tests are removed from the plan, as is the
prompt sentence that announced them (§6.5). No correlation threshold is introduced anywhere.

**What this means in practice, stated plainly so the consequence is not a surprise:**

| | |
|---|---|
| agents may generate | transformations, alternative representations, rescalings, monotone relabellings, and **renamed versions of existing variables**, if they consider them useful |
| what decides | **MALMAS's own evaluation and acceptance mechanism** — `gain > 0` against the Configuration B baseline, nothing else |
| the predictable effect under Configuration B | a renamed raw *historical* column **does** add information relative to a current-season baseline, so some such candidates **will** score positively and **will** be accepted. That is the mechanism working as designed, not a defect |
| where redundancy is handled | **the feature-selection stage**, which is where correlated and redundant candidates are supposed to be resolved, and which both Method B and Method C perform |
| what is still recorded | every candidate's base columns, transform, source text and per-target gains, so redundancy is **visible** to selection rather than filtered out of sight before it |

**The compact baseline restriction remains approved and is not a restriction on construction.** The
agents see and may read every permitted historical column (§6.1 layer 1); the restriction applies only
to what the *baseline model* contains (layer 2) and what enters the *pool* as a raw column rather than
as a generated feature (layer 3). An agent is never prevented from building something.

Two things that are **not** affected by this withdrawal, because they are not duplicate rejection:

| retained | why it is different |
|---|---|
| the **input-boundary** guard (§12.3) | it rejects reading a column outside §3.3's readable set — a permissions rule, not a redundancy rule |
| the **numerical-validity** guard (§12.3) | it rejects ±infinity and all-null output, which cannot be scored; a constant column is **no longer rejected** — it will simply score `gain ≈ 0` and fail acceptance on its own merits |

## 6.7 The downstream candidate pool — [PROPOSED]

> **Yes.** The pool handed to feature selection is **current-season raw variables, non-historical
> context, and genuinely engineered features** — *not* the individual raw historical columns.

| in the pool | not in the pool |
|---|---|
| every permitted slot-1 and unslotted raw column | `<metric>_s2 .. <metric>_s5` and the other raw slot columns |
| the structured competitive context of §5 | club and competition identity |
| every **accepted** MALMAS feature (gain > 0), with its per-target gain vector | rejected candidates (retained in the research record only) |
| the transfer and injury derivations of Amendments 2 and 3 at the cutoff | the raw per-slot transfer and injury series |

This is identical to Configuration B's baseline plus the accepted features, which is what makes the two
decisions one decision. **It is compatible with both downstream selection approaches** — Method B's
LLM-Select and Method C's statistical selection both receive the same pool — and it is the definition
the classical branch must share, since the comparison is between representations of the same size class.
**[COORDINATE] — and in revision 6 this is the only remaining coordination item.** It concerns the
*selection* protocol, not the raw-information base, which is now shared outright (§3, §15.2).

---

# 7. The prompt specification

## 7.1 What is transmitted, and what stays local — [FIXED]

> **No player row and no target value is transmitted.** The API receives a schema, a task statement and
> the run's own accumulated memory.

| stays local | transmitted |
|---|---|
| every data row; the parquet files; `pid`; the `split` column | concept names and their executable column names |
| all target **values** | professional meaning, category, unit, denominator partner |
| all candidate computation, materialisation and gain evaluation | data type and season-slot reach |
| the generated code, once executed | aggregate statistics — min / max / mean / sd / median, **development rows only** |
| the feature matrices; the entire test split | per-slot non-null share and the three-valued availability contract |
| the internal model and every fit | objective, cutoff, unit of observation, development population size |
| | **target names, meanings, validity shares and distributional summaries** |
| | MALMAS's own feedback and memory sections, unchanged |

Target *summaries* are transmitted because the agents must know what they are predicting; no target
value for any observation is.

## 7.2 Two objects, not one — [PROPOSED]

The brief's concern is correct in principle and resolved in practice.

**[FACT] Upstream indexes `description` by column name in exactly two places**, both *writes* of a newly
persisted feature (`main_func.py:106`, `:117`). Everywhere else it is **iterated**, not indexed —
including `Router.analyze_dataset`, which walks `description.items()` and buckets by the declared
`type` (`router.py:157`–`164`). A concept-keyed description is therefore compatible with upstream as it
stands.

The adapter nonetheless keeps the two objects separate, because they serve different consumers:

| object | keyed by | consumer | contents |
|---|---|---|---|
| **column registry** (adapter-internal, never transmitted) | executable column name | the input-boundary guard, the season-provenance guard, the duplicate guard, the materialiser, the baseline restriction | dtype, slot index, availability partner, permitted/linkage role, Stage 1 provenance |
| **`description`** (passed to upstream, reaches the LLM) | **concept** | the agents, and the Router's type buckets | professional meaning, category, unit, denominator, type, slot reach, statistics, availability contract |

Every concept entry names its executable columns explicitly (`"columns": "<concept>_s<k>"` plus
`"season_slots": [1..5]`), so the mapping from a prompt concept to a column is unambiguous in both
directions.

## 7.3 The metric definitions — [FACT], located, not authored

**Revision 1 said `METRIC_UNIVERSE_INVENTORY.md` was absent. It is not.** It is at
`research/academic_research/METRIC_UNIVERSE_INVENTORY.md` (35,160 bytes), and it is exactly the shared
documentation §9 asks for.

**Measured** (`x09_metric_dictionary.py` → `out/x09_metric_dictionary.json`):

| | result |
|---|---|
| our approved metrics | **81** |
| matched to the inventory | **81 of 81 — 100.0%** |
| with a professional meaning in prose | **81 of 81** |
| with a professional category | **81 of 81**, over 12 categories |
| percentages with their denominator named (inventory §4.2) | **23** |
| metrics that serve as another metric's denominator | **22** |
| carrying a data-integrity or season-drift note | recorded where present |

| category | n | category | n |
|---|---:|---|---:|
| Passing volume, accuracy and range | 16 | Defensive actions | 6 |
| Chance creation | 13 | Duels | 6 |
| Finishing and shot volume | 9 | Discipline and fouls | 3 |
| Crossing | 8 | Aerial play | 2 |
| Goalkeeping | 8 | Dribbling | 2 |
| Progression | 6 | Provider composites | 2 |

Worked entries, verbatim from the dictionary:

```json
"Accurate passes, %": { "meaning": "overall pass completion",
    "category": "Passing volume, accuracy and range", "denominator": "Passes per 90",
    "positions_recommended": ["GK","DEF","MID","FWD"] }
"PAdj Interceptions":  { "meaning": "interceptions adjusted for the opponent's possession share",
    "category": "Defensive actions", "integrity_note": "season drift DEF 1.40 sd" }
```

**No metric dictionary needs to be authored, in either branch.** D12 is resolved by reuse, and the
inventory is the shared reference both branches cite.

## 7.4 The schema entry

```json
"Progressive passes per 90": {
  "kind": "raw_metric", "type": "numerical",
  "columns": "<concept>_s<k>", "season_slots": [1,2,3,4,5],
  "meaning": "passes that move the ball significantly closer to the opponent's goal",
  "category": "Progression", "unit": "events per 90 minutes played",
  "stats_most_recent_season": {"min":0.0,"max":40.1,"mean":8.2301,"std":2.1868,"p50":8.04},
  "non_null_share_by_slot": {"s1":0.9964,"s2":0.9997,"s3":0.751,"s4":0.542,"s5":0.3769}
}
```

The professional definition is given **once**; the slot axis is declared once in `_schema`; only the
per-slot availability, which genuinely differs, is repeated.

## 7.5 The slot contract, stated once

```json
"_schema": { "history": {
  "slots": "s1 .. s5. s1 is the season immediately BEFORE the cutoff; s5 is the oldest.",
  "three_valued_availability": [
    "1. slot_present_s<k> is null -> the player has NO k-th prior season at all.",
    "2. slot_present_s<k> exists but avail_<m>_s<k> is False -> the season EXISTS but metric m is
        not measurable in it. A different thing from (1); ~0.8% of cells.",
    "3. avail_<m>_s<k> is True <-> <m>_s<k> is non-null. This equivalence is exact." ],
  "reduce_over": "a reduction over observed seasons for metric m must range over
                  {k : avail_<m>_s<k> is True}, NOT over {k : slot_present_s<k> exists}.",
  "calendar": "rs_s<k> identifies WHICH research season fills slot k. g1..g4 are the gap in years
               between consecutive slots; span_years is first-to-last; n_gap_years counts them.",
  "depth_vs_reach": "a feature MAY read all slots while REQUIRING only one observed season. Prefer
                     reductions over observed slots. State min_slots_required for each feature.",
  "population_by_depth": {"s1":1.0,"s2":1.0,"s3":0.7514,"s4":0.5423,"s5":0.3771} } }
```

Every sentence there is a measured §4 finding.

## 7.6 The Temporal agent, where there is no datetime column — [PROPOSED]

**[FACT]** `Router.analyze_dataset` classifies a column as temporal purely from
`description[col]["type"] ∈ {datetime, date, time, temporal}` (`router.py:157`–`164`); it never looks at
the data. Only the 8 destination cells carry real timestamp columns, so under a naive schema the
Temporal agent would be type-excluded in **24 of 32 cells** — including every multi-season cell, which
is explicitly a time series.

**[PROPOSED] Declare `rs_s<k>` with `"type": "temporal"`.** This is truthful, not a workaround:
`rs_s<k>` *is* the season identifier that places slot *k* on the calendar, and `g1..g4` are gaps in
years. The agent is then enabled wherever temporal structure genuinely exists — all 16 multi cells — and
excluded where it does not, which under §4.3 now includes every single cell. **[PILOT]** question 3
checks whether it produces slot-aware features rather than defaulting to slot 1.

## 7.7 Measured payload sizes — remeasured on the adopted specification

**On the enriched classification cells** (`x16_payload_adopted.csv`). Bytes of rendered JSON; tokens at
4 bytes/token.

| cell | input columns | concepts | naive | proposed | change | schema tokens |
|---|---:|---:|---:|---:|---:|---:|
| classification_A MID **single** | 83 | 83 | 14,762 | 27,556 | **+86.7%** | 3.7k → **6.9k** |
| classification_A MID **multi** (depth 5) | 437 | 89 | 79,086 | 40,175 | **−49.2%** | 19.8k → **10.0k** |

> **Concept-level schema construction is a compression device in the multi cells (−49%) and an
> enrichment device in the single cells (+87%).** The single cell has no slot axis to collapse — 83
> columns map to 83 concepts — so there is nothing to compress, while the richer entries add bytes.
> Nothing professionally important is compressed away to save tokens; the single cells pay ~7k tokens
> to tell the model what the metrics mean, and that is the right trade.

**Revision 2's figures are superseded.** They were measured on the pre-adoption Stage 1 column set
(176 / 787 columns, ~16k–22k tokens). The adopted specification is tighter — 83 and 437 — so the
payloads are roughly half the size. The same pattern holds, with the same sign.

**[FACT] Revision 6 — the figures above now cover all 32 cells, and that is measured, not assumed.**
Revision 5 marked the market-value and destination payloads "not yet measurable". They are measurable
now, and `x28_payload_configab.py` → `x28_payload_shared.csv` renders a column-level schema for one
representative cell of each objective × setting over its own development rows:

| objective (DEF or MID) | single: columns / concepts / bytes | multi d5: columns / concepts / bytes |
|---|---|---|
| classification_A | 84 / 84 / 21,917 | 442 / 90 / 120,832 |
| classification_B | 84 / 84 / 21,920 | 442 / 90 / 120,775 |
| market_value | 84 / 84 / 22,274 | 442 / 90 / 121,456 |
| destination_performance | **86 / 86** / 22,732 | **444 / 93** / 122,005 |

> **[UPDATED in revision 7] The payload remains objective-invariant, now to within 3.7%**
> (`x32_payload_v31.csv`). The spread is 3.7% in single and 1.0% in multi, and all of the excess over
> revision 6's 1.6%/0.6% is the two extra destination columns rather than any distributional change.
> Destination carries **93** concepts in multi rather than 90: `mv_pre_transfer_eur`, `tier_d` and
> `club_tier_d` are each unslotted and so each forms its own concept. **`club_tier` adds one slotted
> concept to every cell.**
>
> **So the §7.7 figures measured on classification apply to all 32 cells**, and the destination payload
> is **not** "a little above" the others as revision 5 guessed — the 14-column known-context block that
> would have made it so does not exist (§3.7.1). The absolute byte figures in the table above come from
> a column-level renderer and are **not** comparable with the two rows at the top of this section, which
> were measured with the §7.2 concept schema; the invariance result is what carries over, not the bytes.

The schema is re-sent on every generation call (`pipeline.py:203`), so per-cell prompt volume is roughly
`48 calls × (schema + task)` plus the growing memory sections — on the order of 350k–500k input tokens
per multi cell before caching. **Prompt caching across the six agents of a round**, which receive an
identical schema block, is **[PILOT]** question 10.

**One addition the adopted role taxonomy forces.** `avail_<metric>` columns have role
`supporting_availability`, so they are **not predictive inputs** and are not in the counts above. But the
three-valued contract of §7.5 depends on them, and an adaptive historical reduction must consult them
(§4.4). They are therefore **described in the schema as a contract, not offered as inputs** — one
concept entry, `avail_<metric>_s<k>`, explaining the equivalence and the reduction rule. The §12.3
input-boundary guard permits reading them (§3.3 rule 1), while they remain outside the baseline and the
raw pool (rule 2).

---

# 8. Internal candidate evaluation and acceptance

## 8.1 The principle, preserved — [FIXED]

A candidate is assessed by comparing the internal model on the **current baseline** against the same
model on **baseline + that candidate**, by cross-validation on development data, one candidate at a
time. `is_effective = gain > 0`. Unchanged.

## 8.2 Classification — confirmed — [FACT]

`main_func.py:442`–`493`:

```
gain(c) = (AUC_val(base ⊕ c) − AUC_val(base)) + (ACC_val(base ⊕ c) − ACC_val(base))
```

an **unweighted sum of an AUC difference and an accuracy difference**; the `metric` configuration
parameter never reaches it.

**Multiclass**: `roc_auc_score(y_val, predict_proba(X_val), multi_class="ovr", average="macro")` —
one-vs-rest, **macro-averaged, so the three classes weigh equally regardless of frequency**. Accuracy is
plain `accuracy_score`. Our classes run from 47–82% (Regular) to 3–9% (Superstar), so the two halves
pull in different directions: macro-OvR AUC rewards the rare classes, accuracy rewards the majority.
**This is the published behaviour and is retained unchanged.** It is recorded because it is load-bearing.

**[FACT] The macro AUC is always defined under our fold scheme.** Over all 16 classification cells at
k = 3, 4 and 5 with `StratifiedGroupKFold` on `pid`: **every validation fold contains all three classes
— 0 failures** (`x06_folds.csv`). The thinnest is classification_A GK single at k = 5, where the rarest
class contributes **1 row** to the thinnest validation fold.

## 8.3 Regression — the gain, specified exactly — [PROPOSED] M4

**[FACT] Upstream's `nrmse = RMSE / mean(y)` is unusable here.** Measured development means of
`y_k = log(value at t+k / anchor)`:

| | y_1 | y_2 | y_3 |
|---|---:|---:|---:|
| DEF single | +0.1700 | +0.2692 | +0.3120 |
| DEF **multi** | **−0.0744** | −0.1682 | −0.2813 |
| GK multi | **−0.0922** | −0.1992 | −0.3089 |

Near zero (\|mean\|/sd = 0.148 for `y_1`), **sign-flipping between settings** of the same position, and
negative in every multi cell. A log ratio is centred near zero by construction; its mean is not a scale.

**[PROPOSED] The exact computation, across the five folds:**

```
for each target t, with rows_t = development rows where t is non-null, and the FIXED fold
assignment for this cell restricted to rows_t:

    SSE_base_t      = 0 ;  SSE_cand_t = 0 ;  N_t = 0
    for fold f in 1..5:
        fit  base model      on rows_t ∩ train(f)   ->  predict on rows_t ∩ val(f)
        fit  base ⊕ c model  on rows_t ∩ train(f)   ->  predict on rows_t ∩ val(f)
        SSE_base_t += Σ (y − ŷ_base)²  ;  SSE_cand_t += Σ (y − ŷ_cand)²
        N_t        += |rows_t ∩ val(f)|

    RMSE_base_t = sqrt(SSE_base_t / N_t)         # pooled over folds, not averaged over folds
    RMSE_cand_t = sqrt(SSE_cand_t / N_t)

    gain_t(c) = (RMSE_base_t − RMSE_cand_t) / RMSE_base_t        if RMSE_base_t >= eps
    gain_t(c) = 0, flagged  'degenerate_baseline'                if RMSE_base_t <  eps
```

**Pooled, not averaged.** Pooling squared error over the five validation folds and taking one root is
preferred to averaging five per-fold RMSEs, because the folds differ in size once `rows_t` is
restricted — markedly so for `y_3`, which is valid on 53.9%–63.0% of rows. Averaging would weight a
small fold equally with a large one.

**The ε guard.** `eps = 1e-9 × sd(y_t over rows_t)`, so the threshold scales with the target. Below it
the target contributes **no gain** and the condition is logged per candidate per target; the candidate
is not silently credited or penalised. With a 500-tree model on real football data this does not occur —
the smallest target sd in the study is 0.31 and no baseline approaches a fraction of it — but the guard
is implemented, its ε recorded in the manifest, and its firing count reported.

**Properties.** Dimensionless, so comparable across horizons whose sd differs by 1.8× and across the ten
destination targets whose sd ranges 0.31 to 11.0. Sign-correct: `gain > 0` iff error fell, so the
published acceptance rule keeps its exact meaning. Bounded above by 1. One consequence to be explicit
about: it is a *ratio*, so a 1% error reduction counts the same on a hard target and an easy one — which
is what makes equal weighting across targets meaningful.

> **[FIXED] APPROVED: the relative RMSE improvement, pooled across the five folds.** This is the form
> above — `(RMSE_base − RMSE_cand)/RMSE_base`, with the error pooled over folds rather than averaged over
> per-fold ratios, and the ε guard retained for a degenerate baseline. **D3 is closed.**

The sd-normalised alternative `(RMSE_base − RMSE_cand)/sd(y_t)` is **not adopted**. Pilot question 5 still
computes it alongside, but only as a reported contrast on the same candidates — it cannot change the
approved rule, and nothing downstream depends on it.

## 8.4 Multi-target — the mechanism — [PROPOSED] M3

```
for each candidate c:
    for each ACTUAL prediction target t of this cell (§2.2):
        rows_t    = development rows where t is non-null          # per target, never intersected
        gain_t(c) = §8.2 or §8.3 on rows_t, on the FIXED folds
    G(c)          = mean over t of gain_t(c)                      # equal weights
    accept(c)    <=> G(c) > 0                                     # the published rule, unchanged
```

| mechanism | consumes | also recorded |
|---|---|---|
| **acceptance** | `G(c) > 0` — upstream's `is_effective`, applied to `G` | the full vector and every `N_t` |
| **ranking / persistence** | top `long_memory_feature_num` per agent-round **by `G`** | the vector travels with the feature |
| **Router feedback** | `avg_gain = mean of G over that agent's candidates` (`pipeline.py:405`) — upstream's own aggregation | per-target means per agent per round |
| **feedback memory** | `record_feedback(..., value=G)` — the prompt's top-5 ranks by `G` | the vector stored with it |
| **procedural memory** | unchanged — it records structure, not gains | — |

**[FACT] Per-target row sets bind only for market value** (`x10_populations.csv`): destination targets
are valid on 99.8%–100% and classification on 100%, so `rows_t` is the whole development set there.
Market value by horizon:

| cell | n | y_1 | y_2 | y_3 |
|---|---:|---|---|---|
| GK single | 3,993 | 82.9% | 69.1% | 58.7% |
| GK multi | 12,264 | 90.4% | 70.2% | **53.9%** |
| DEF multi | 61,241 | 93.6% | 72.8% | 55.2% |
| MID multi | 49,067 | 93.9% | 73.5% | 56.4% |
| FWD multi | 40,442 | 93.9% | 73.7% | 56.6% |

`y_3` is genuinely evaluated on a smaller population, and its `N_t` is reported with its gain.

**How the aggregate treats a specialist.** With `T` targets, a candidate improving one by `δ` and
leaving the rest at zero scores `δ/T` and is accepted. One improving a target by `δ` while harming
another by more than `δ` is rejected. So the aggregate **blocks net-harmful specialists, not
specialists.** A feature excellent for `y_Sliding tackles per 90` and mildly harmful for the other nine
will not enter the pool, where a per-target pool would have kept it. Three things make that acceptable:
the per-target vector is **retained in full**, so both selection methods can see which targets a feature
served and prefer it; a pool per target is excluded by the approved architecture, not by this plan; and
the behaviour is measurable — **[PILOT]** question 4 reports the share of accepted candidates driven by
one target and the rank-correlation between per-target gain vectors.

## 8.5 Comparability requirements — [PROPOSED], all four

The brief's four requirements are met by construction, and the fourth needed a correction.

| requirement | how |
|---|---|
| baseline and candidate on the **same observations** | both are fitted and scored on `rows_t`, using the identical index |
| the **same fold assignments** | `StratifiedGroupKFold(5)` on `pid`, seeded and **fixed once per cell**, computed on the full development set and then *restricted* to `rows_t` — never recomputed per target, so fold membership is stable across targets and rounds |
| an unavailable target is **never imputed or zeroed** | `rows_t` excludes it; it never reaches the model |
| missing **candidate values** must not create an unfair comparison | **§8.6** |

**[FACT] Fold mechanics.** Grouping is a near no-op in the 16 single cells (1.00–1.02 rows per player)
and binds hard in the 16 multi cells (1.62–3.33, max group 10) — `x06_repetition.csv`. Stratification is
on the class for classification and on the target-availability pattern (`has_t1`/`has_t2`/`has_t3`) for
market value, so each fold carries `y_3`'s thinner population in proportion. k = 5 everywhere, for
comparability across cells.

## 8.6 Candidate missingness — the reconciliation the brief asked for

Revision 1 contained two statements that do not sit together: that a candidate is "evaluated on the rows
where it is defined", and that the baseline is evaluated on the complete valid-target population. If
both were true the two models would be scored on different populations and the difference would not be
a gain. **The second is correct and the first is withdrawn.**

> **[PROPOSED] A candidate is never evaluated on a reduced row set.** For every target `t`, both the
> baseline and the candidate model are fitted and scored on **all of `rows_t`**. A candidate that is
> undefined on some of those rows enters the model as **NaN on exactly those rows**, and XGBoost's
> native missing-value handling routes them — which is M1's whole purpose.

This is the right treatment for both kinds of absence, and it keeps them distinct:

| case | the candidate's value | what the model sees |
|---|---|---|
| **structural historical absence** — `m_s3` is absent because the player has no third season | NaN | a missing value with a learned default direction; the information "this player has no third season" is itself predictive, and XGBoost can use it |
| **genuine metric missingness** — the season exists but `m` was not measured (0.78% of cells) | NaN | the same |
| **a depth-requiring feature** — `min_slots_required = 5`, computable on 39.0% | NaN on the other 61.0% | the same — and the feature competes against a baseline scored on all rows, so it must earn its place on the whole population |
| **a division by zero or an undefined ratio** | NaN, **never 0 and never ±inf** | the same; infinities are rejected outright by the §10.3 validity guard |

No imputation, no fill, no normalisation is introduced. The only transformation is that infinities
become rejections rather than values.

---

# 9. Representative evaluation sampling

## 9.1 The four populations, named and separated — [FACT] + [PROPOSED]

| | what it is | where it is used | size |
|---|---|---|---|
| **(P1) complete development population** | every development row of the cell | **the prompt statistics, always**; the final materialisation | 110 – 61,241 |
| **(P2) per-target valid population** | `rows_t` = P1 rows where target `t` is non-null | the evaluation of target `t` | identical to P1 except market value (53.9%–93.9%) |
| **(P3) internal evaluation subsample** | a fixed, stratified, player-grouped subset of P1 | **internal candidate scoring only**, where P1 is too large | P1, or the capped size |
| **(P4) materialisation population** | the complete development population, then the test population after the freeze | the retained feature definitions | P1, then the test split |

> **[FIXED] The sample governs internal scoring only. Nothing the run *produces* is restricted to it.**
> The schema statistics are computed on P1. The feature definitions are unrestricted. The final
> matrices are materialised on P4. The test split appears in none of the four until the methodology is
> frozen.

## 9.2 The corrected threshold list — [FACT]

Revision 1 named "the five largest: market value DEF/FWD/MID multi and destination DEF/MID multi", and
also said "all 8 destination cells except DEF/MID/FWD multi". Both were wrong. Measured
(`x10_populations.csv`), **exactly four cells exceed 20,000 development rows**:

| cell | development rows |
|---|---:|
| market_value DEF multi | **61,241** |
| market_value MID multi | **49,067** |
| market_value FWD multi | **40,442** |
| destination_performance DEF multi | **21,763** |

The next three sit below it and would run on the complete population: destination MID multi 17,006,
destination FWD multi 15,842, market value DEF single 16,420. The other 25 cells are well below.

> **[FACT] Revision 6 — re-verified against the shared layer, unchanged.** All 32 development counts
> were read from the parquet files and matched `DATASET_INVENTORY.csv` exactly
> (`x19_cell_verification.csv`, §3.7.0). The four cells above 20,000 are the same four, with the same
> counts. Since §9.3 runs destination complete, **exactly 3 cells are sampled and 29 of 32 runs use the
> complete development population.**

## 9.3 The approved sampling design — [FIXED]

| objective | rule |
|---|---|
| **Market value** | a representative, **player-grouped development sample of approximately 20,000 observations** for cells exceeding that size; the **complete development population** for smaller cells |
| **Destination performance** | the **complete development population in every cell** |
| **Classification A and B** | the **complete development population in every cell** |

> **No separate experiment comparing sample sizes is run.** Revision 2's five-point ladder and its
> pilot question 9 are withdrawn; the pilot measures runtime at scale (§13.2) but does not choose
> between sampling designs.

**[FACT] Which cells this touches** (`x10_populations.csv`): exactly **three** — market value DEF multi
(61,241), MID multi (49,067) and FWD multi (40,442). The next largest market-value cell is DEF single
at 16,420, below the threshold. Destination DEF multi at 21,763 exceeds 20,000 but is a destination
cell, so it runs complete. **29 of the 32 runs use the complete development population.**

Revision 2 named four cells over the threshold and proposed sampling all four; under the approved
design the destination cell is not sampled, so the count is three.

## 9.4 How the market-value sample is built — [PROPOSED]

Constructed once per cell, written into the run manifest, and **used unchanged throughout the entire
run** — every candidate, every target, every agent, every round — so all candidates in a run are scored
on identical rows.

1. **Player-grouped.** Whole players are sampled, never rows, so the internal folds stay group-clean.
   The three sampled cells carry 2.74–3.33 rows per player, so grouping binds hard.
2. **Stratified on the characteristics the instruction names**, as a composite stratum:

| required characteristic | stratum variable |
|---|---|
| age | age band at the cutoff |
| competitive tier | `tier` |
| season | `season` |
| historical depth | `n_obs_seasons` |
| **target availability across the three horizons** | the `has_t1` / `has_t2` / `has_t3` pattern |

3. **A minimum count per stratum**, so no stratum is emptied; the realised sample lands near 20,000
   rather than exactly on it, because whole players are drawn and strata have minima.
4. **Fixed and recorded** — the player list and the realised stratum shares go into the manifest, and
   the realised shares are reported against the complete population.

**Why target availability matters most here** (`x10_populations.csv`): across the three sampled cells
`y_1` is valid on 93.6%–93.9% of rows, `y_2` on 72.8%–73.7%, and **`y_3` on only 55.2%–56.6%**. A
sample that under-represented the `has_t3` pattern would leave the third horizon thin in exactly the
cell where it is already thinnest. The stratum is therefore on the **joint pattern**, not on the three
flags separately.

## 9.5 What sampling does and does not touch — [FIXED]

> **Sampling concerns internal candidate evaluation only. It does not reduce the population for which
> the final representation is constructed, and it does not reduce the reference population for any
> statistic.**

| | affected by the sample? |
|---|---|
| the observations the internal model is **fitted and scored on** | **yes** — this is its entire scope |
| the **schema statistics** sent to the agents | **no** — computed on the complete development population |
| the **reference population** for a population-dependent transform | **no** — the complete development population (§10.5, Q1) |
| the **feature definitions** produced | **no** |
| **`features_development.parquet`** | **no** — materialised on the complete development population |
| the test split | **no** — absent from the process entirely |

The second and third rows are the ones that matter, and the mechanism of §10.4 is what makes the third
true. Without it, a sampled cell's percentile features would be percentiles within 20,000 rows; with
it, they are percentiles within 61,241.

## 9.6 Measures that are exactly equivalent — adopted, no approximation

| measure | why exact | saving |
|---|---|---|
| **cache the base-frame CV per (round, target)** | the base frame is identical across the six agents of a round (`pipeline.py:394`–`400` versus the single mutation at `:409`); upstream already caches it *within* a call (`main_func.py:453`) and we extend that across the round | 11.9% of fits |
| **hoist preprocessing out of the fold loop** | `preprocess_X` is a function of the frame alone; upstream re-runs it inside every CV call | removes 5× redundant full-frame work |
| **fix the fold assignment once per cell** | the folds depend only on `pid` and the seed | makes gains comparable, which §8.5 requires anyway |
| **materialise each single-row feature once** | no statistic is computed over other rows, so no parameter exists (§10.4) | removes repeated transformation cost |
| **skip the benchmarking wrapper** | `MALMAS_random_experiments_async` adds a 3-seed sweep and two full-frame test fits our design does not use | avoids 3× the entire run |

Configuration B's baseline restriction (§6) also reduces fit cost to roughly 20%–27% in the multi cells,
but it is a methodological choice, not an efficiency measure, and is not listed as one.

---

# 10. Population-dependent features and fitted parameters

> **This section is deliberately short.** Revision 3 built a general transformation mechanism before
> establishing that anything needs it. Per the final clarification, that is withdrawn: **nothing general
> is built in advance.** What follows is the principle, the one inconsistency that had to be resolved,
> and the point at which an implementation decision is actually taken.

## 10.1 What is and is not being asked for — [FIXED]

**Normalisation, percentiles and population-relative features are not requested.** No part of this plan
asks for them, no prompt encourages them, and no agent is told they are wanted. They are discussed here
only because **MALMAS may independently decide to generate one**, and if it does, the computation must
be leakage-safe. That is the entire scope of this section.

## 10.2 The principle — [FIXED]

> **The complete development population is available for feature construction and as statistical
> reference information. Sampling concerns internal predictive evaluation only.**

Two populations, named separately, which is what keeps them from being confused:

| | what it is | what it is used for |
|---|---|---|
| **the evaluation rows** | the approved ~20,000 sample in the three large market-value cells (§9.3); the complete development population in the other 29 | the rows the internal model is **fitted and scored on** |
| **the reference population** | the **complete development population**, always | the rows a **statistic is computed from**, where a feature computes one |

## 10.3 The inconsistency, resolved — [PROPOSED]

Revision 3 said two things that do not fit together: that the reference population is the complete
development population, and that inside cross-validation a statistic is fitted on *the training part of
the sampled rows*. Those are different populations, and the second silently discards the first.

**The resolution is to define the fit population for a fold directly, rather than inheriting it from the
sample:**

```
reference population for fold f  =  complete development population  MINUS  the players in val(f)
```

Not the sampled training rows. The sample chooses which rows are **scored**; it has nothing to say about
which rows a statistic is **computed from**. Removing the validation fold's players — whole players,
since the folds are player-grouped — satisfies both requirements at once:

| requirement | satisfied because |
|---|---|
| the complete development population is the statistical reference | every development row outside the fold contributes, sampled or not |
| **validation players must not contribute to parameters fitted for their own fold** | their rows are removed before the statistic is computed, and the fold is grouped by player, so no row of theirs survives anywhere in the fit population |

**[FACT] In 29 of the 32 cells this resolution changes nothing**, because there is no sample: the
reference population for fold `f` *is* `train(f)`. It has an effect only in the three sampled
market-value cells, which is exactly where revision 3's wording would have thrown information away.

**At final materialisation** the reference population is the complete development population, with no
exclusion, and the fitted parameters are **applied unchanged** to the test observations. The test
population is never a reference population. A group or key present in test but absent from development
yields **NaN**, which is counted and reported rather than filled.

**One thing this plan will not claim:** recomputing a statistic inside a validation fold, or inside the
test population, is **not** equivalent to applying parameters fitted on the reference population. They
are different features, and on test it is simply leakage. Fold-local recomputation is therefore not a
treatment anywhere in this plan.

## 10.4 When the implementation decision is taken — [IMPLEMENTED 2026-12-20]

> **The decision has been taken, by measurement.** Pilot run 1 answered question 7b: **12 of 30
> candidates computed a statistic over other rows**, and the recorded primitive set was exactly
> `groupby, rank, transform`. Reading the 18 definitions, the whole observed vocabulary is three
> calls — `groupby(...).transform("mean"|"median"|"std"|"count")`, `groupby(...).rank(pct=True)`
> and `Series.rank(pct=True)`. **No `qcut`, no `value_counts`, no `quantile`, no `rolling`.**
> `implementation/malmas_adapter/population.py` covers those and refuses to guess about anything
> else; an uncovered primitive is recorded in the manifest's `population.primitives_uncovered`
> rather than silently replayed.
>
> **The mechanism is one fit mask, not a statistics store.** A population statistic is computed from
> the masked rows only and applied to every row. Evaluation passes the fold's training rows;
> materialisation passes the development rows against a development+test frame. One mechanism serves
> both, so nothing has to be persisted, keyed by call site or versioned.
>
> **Measured cost, against this section's own claim:** 133 ms per cross-row candidate for all five
> refits on the 553-row cell — **4% of a single model fit**, and each candidate needs five of those
> per target. **No additional model fits**, exactly as costed. The §11 budget is unchanged.
>
> **Measured correctness:** all six population-dependent definitions from run 1, replayed on the real
> 553-row development frame, are **invariant when every held-out row's measured quantities are
> multiplied by 1000**. Without the split the same perturbation moves the fitted rows — that contrast
> is asserted, so the test cannot pass vacuously. With no fit mask the output is **bit-identical** to
> unpatched pandas, so single-row candidates are affected in no way.

### 10.4.1 The original decision rule, retained for the record — [FACT]

Most generated features need none of this. A feature whose value depends on **one row only** — a ratio
of two metrics, a difference between two slots, a log, a per-90 rescaling, a within-player mean or trend
across that row's own slot columns — computes no statistic over other rows, fits no parameter, and has
no reference population. For those, upstream's behaviour is already exactly correct and nothing is added.

> **The plan therefore commits to the principle, not to a mechanism.** Pilot question 7 measures what the
> agents actually generate: how many candidates depend on more than one row, and which library calls they
> use to do it. **If that set is empty or negligible, nothing is built.** If it is not, the fit/apply split
> is implemented **for the primitives that actually appeared** — the design note below records how, so the
> decision is informed rather than reopened.

**[PROPOSED] The implementation, if the pilot shows it is needed.** The adapter already injects `pd`,
`np` and `math` into the sandboxed namespace (T3), so the generated code is never rewritten or parsed —
only the library beneath it changes. An instrumented proxy records what a cross-row reduction computed
(bin edges, per-group statistics, quantile cut-points, a mean and sd, a frequency table), keyed by call
site, and can then **replay** those recorded values onto other rows instead of recomputing them. Fitting
on the fold's reference population and replaying into the validation rows is then five statistic
computations per such candidate and **no additional model fits**, so the §11 budget is unchanged.
A candidate that recorded nothing is single-row by construction, which is also how the two kinds are
told apart — no separate classifier is needed.

**Scope limit, stated so this does not grow:** the proxy covers the primitives the pilot observes and
nothing else. It is not a general transformation framework, and a candidate using a primitive outside
that set is handled by extending the set once, with the measurement that justified it recorded.

## 10.5 What is structurally impossible, independently of all the above — [FACT]

| | mechanism |
|---|---|
| **target leakage** | `func` is called on `df.drop(columns=[target_column])` (`pipeline.py:238`) — the target is not in the frame the generated code receives |
| **test leakage into the gain** | no upstream code in the inner pipeline reads `df_test`'s values, fits on it or evaluates on it — verified by enumerating every `df_test` reference in `memory_aware_pipeline_async` and `run_agent_task`. The frame we pass is in any case zero-row (§12.2) |

One upstream helper **does** read the target and is removed from the namespace: `target_bin_avg`, a
target-conditioned group average. That is **M6**.

## 10.6 Composed features — [PROPOSED]

A later candidate may read a feature persisted in an earlier round; by round 2 those are ordinary columns
of `df_train` (`main_func.py:103`). Every retained feature records its dependency set, and materialisation
replays definitions in persistence order, so a composed feature is computed only after what it reads. A
dependency on an accepted-but-not-persisted feature cannot arise, because a non-persisted feature is never
joined to the frame.

## 10.7 The test population — [FIXED]

The frozen player-grouped 80/20 assignment is authoritative, read from each dataset's own `split` column,
never re-derived. **The test population takes no part in generation, candidate evaluation, prompt
statistics, parameter fitting, configuration decisions or feature selection.** The two classification
versions share one split group, so any cross-version comparison must respect it. The adapter asserts this
by instrumenting the reader and failing if test rows are opened during a run.

---

# 11. Candidate count, rounds and the computational budget

## 11.1 How many features the original prompts actually ask for — [FACT]

This is the fact that reframes the whole question. The upstream agent prompts ask **per field**, not per
call:

| agent | its own instruction, verbatim |
|---|---|
| `unaryfeature` | "For each processable field, generate 1–2 derived features." |
| `localpattern` | "For each field, recommend 1–2 transformed features." |
| `localtransform` | "For each field, recommend 1–2 transformed features." |
| `aggregationconstruct` | "Recommend 1–2 aggregation features for each valid pair of fields (e.g., one categorical × one numerical field)." |
| `crosscompositional` | "Recommend 1 to 2 cross-derived features for each base_columns group." |
| `temporalfeature` | "Recommend 1–2 temporal-aware derived features for each group." |

On a 140–203 concept schema (§6.2), "1–2 per field" is an unbounded ask. **Upstream imposes no cap
anywhere**: `new_columns` is whatever the generated function returns, minus names already seen
(`pipeline.py:256`–`257`). In practice the number is governed by the model's output-token limit, not by
the method.

## 11.2 Two corrections to revision 1's framing — [FACT]

**(a) One generated function returns MANY candidate columns.** `new_fea = func(...)` produces a frame;
`gain` is a DataFrame with one row per column. The LLM cost of an agent-round is therefore **two calls —
one generation, one code — regardless of how many candidates come back.**

> | | per cell | all 32 runs |
> |---|---:|---:|
> | generation + code calls | **48** | **1,536** |
> | **dependence on the candidate count** | **none** | **none** |

**(b) The candidate count does not change the persisted trajectory much.** Persistence is capped by
`long_memory_feature_num = 4` per agent-round, so **at most 96 features per cell are ever persisted**,
whatever the candidate budget. Raising the budget enriches the **accepted pool** — what feeds selection
— far more than it changes the sequence of baselines the run walks through.

| candidates / agent-round | proposed per cell | accepted at a 30% rate | persisted (capped) |
|---:|---:|---:|---:|
| 4 | 96 | 28 | 28 |
| **6** | 144 | 43 | 43 |
| **8** | 192 | 57 | 57 |
| **12** | 288 | 86 | 86 |
| 16 | 384 | 115 | **96** |
| 24 | 576 | 172 | **96** |

## 11.3 How a cap would be enforced, and why it biases diversity — [FACT]

The only interception point before evaluation is the wrapper our `extract_and_execute_function` returns:
it would truncate the frame the generated function produced. **The truncation order is the order the
generated code created the columns** — i.e. the order the agent happened to write them, which carries no
information about quality.

> **A cap applied before predictive evaluation is necessarily arbitrary with respect to feature
> quality, because no gain is known yet.** It would also bias *systematically*, not just randomly: the
> agents iterate fields in schema order, so a cap of 6 on a 192-concept schema would consistently keep
> the first concepts and discard the rest. For the destination cells, where the schema opens with the
> metric block, that means the structured competitive context of §5 would be cut in almost every
> agent-round.

Two mitigations exist and neither is good: shuffling the schema per call (which destroys the stable
prompt prefix prompt-caching depends on), or asking the agent to self-limit (which the brief rightly
treats as changing the prompt). **The conclusion is to avoid needing a tight cap**, not to engineer one.

## 11.4 Budget scenarios — [FACT]

`x12_budget_scenarios.csv`. Work proxy = fits × rows × baseline columns, summed over the 32 runs.

| candidates / agent-round | fits | **Config A**, full population | **Config B + sampling** | B+sample as % of A |
|---:|---:|---:|---:|---:|
| 2 | 29,120 | 2.230 × 10¹¹ | 5.034 × 10¹⁰ | 22.6% |
| 4 | 56,000 | 4.288 × 10¹¹ | 9.680 × 10¹⁰ | 22.6% |
| **6** | 82,880 | 6.347 × 10¹¹ | 1.433 × 10¹¹ | 22.6% |
| **8** | 109,760 | 8.405 × 10¹¹ | 1.897 × 10¹¹ | 22.6% |
| **12** | 163,520 | 1.252 × 10¹² | **2.827 × 10¹¹** | 22.6% |
| 16 | 217,280 | 1.664 × 10¹² | 3.756 × 10¹¹ | 22.6% |
| 24 | 324,800 | 2.487 × 10¹² | 5.615 × 10¹¹ | 22.6% |

> **The decisive comparison: 12 candidates under Configuration B with sampling (2.827 × 10¹¹) costs
> less than half of 6 candidates under Configuration A without sampling (6.347 × 10¹¹).** The §6 and §9
> decisions have already bought the exploration headroom.

Where the work sits at 12 candidates, Configuration B with sampling: destination multi 56.0%, market
value multi 16.8%, destination single 15.1%, market value single 10.9%, and **all 16 classification
cells together 1.1%**.

## 11.5 The recommendation — [PROPOSED]

> **Six is withdrawn as a working value. The proposed starting point is 12 candidates per agent-round,
> with no cap in the 16 classification cells at all.**

| | proposal | reason |
|---|---|---|
| classification cells (16) | **uncapped** — upstream's own behaviour | they are 1.1% of the work; capping them buys nothing and costs fidelity |
| market value and destination cells (16) | **12**, provisional | the largest value that stays under half of revision 1's own budget |
| the final value | **set by [PILOT] question 8** | measured yield, acceptance rate and diversity, not arithmetic |

**[PILOT] question 8 measures what a cap would actually have to do**: how many candidates each agent
returns when uncapped, the acceptance rate by agent and round, the diversity across agents, and whether
the accepted pool is rich enough for the selection comparison. **If the uncapped yield turns out to be
modest — 5 to 15 per agent-round, which the output-token limit makes plausible — then no cap is needed
anywhere and the question dissolves.** That is the outcome to hope for, and it is cheap to establish.

**Rounds, agents and folds stay at 4, 6 and 5** — fidelity parameters, not budget knobs.

> **SUPERSEDED 2026-12-20 — see §1.4.1.** This section originally continued: *"The XGBoost
> configuration stays at upstream's 500 trees, lr 0.02, depth 6; reducing `n_estimators` would be the
> most tempting saving and is not proposed, because it changes the scoring model and therefore which
> candidates are accepted."* **The reasoning was correct and still is.** `n_estimators` has since been
> reduced to 200 by explicit approval, and the consequence it predicted was then measured rather than
> assumed: replaying 30 real candidates, 200 trees preserved 25 of 30 accept/reject decisions and
> flipped 5. The change is therefore recorded as a **methodological adaptation with a known cost**, not
> as an optimisation — which is precisely the distinction this paragraph was written to protect.
> Folds were tested too and **kept at 5**: at 3 folds the gain correlation was **-0.744**, so the
> signal inverted. The original caution was vindicated there.

**Sufficiency of the pool.** At 12 candidates the expected accepted pool is ~86 engineered features per
cell on top of a ~140–203 column compact baseline — a candidate set of roughly 230–290 columns for
selection to work on. That is a reasonable size for both selection methods. The measure of "rich" is
**accepted features per cell and their diversity across the six agents**, both of which are pilot
outputs, and if the configuration starves the pool it is the configuration that changes, not the
acceptance rule.

---

# 12. The technical integration design

## 12.1 The adapter inventory — [FACT], reconciled

> **Six upstream functions are substituted, across eight module bindings**, plus one wrapper that
> substitutes nothing.

| # | function | bound in | upstream | carries |
|---:|---|---|---|---|
| 1 | `generate_response` | `main_func`, `pipeline` (`:211`, `:227`), `memory` (`:222`, `:263`) — **3 bindings** | `main_func.py:272` | T2 Claude + logging, T4 the call budget |
| 2 | `extract_and_execute_function` | `pipeline` (`:237`) | `main_func.py:315` | T3 sandbox, M7 guards, M8 depth, source capture, **the test short-circuit (§12.2)**, and — **only if pilot question 7 shows it is needed** — the fit/apply split of §10.4 |
| 3 | `evaluate_new_feature_gain_cv_cls` | `pipeline` (`:339`) | `main_func.py:442` | M1, M2, M3, **M10 the baseline restriction** |
| 4 | `evaluate_new_feature_gain_cv` | `pipeline` (`:338`) | `main_func.py:380` | M1, M2, M3, M4, **M10** |
| 5 | `persist_top_features_and_update_description` | `pipeline` (`:409`) | `main_func.py:77` | M5, M6, and appending to `baseline_columns` |
| 6 | `get_xgboost_feature_importance` | `pipeline` (`:80`) | `main_func.py:37` | M1, **M10** |
| W1 | `run_agent_task` — **a wrapper, not a substitution** | `pipeline` (`:395`) | — | awaits the original and catches one exception class (§12.5) |

**[FACT] Why each binding is needed.** `main_func.py` declares no `__all__`; `pipeline.py:4` and
`memory.py:9` each do `from .main_func import *`, copying names at import. `router.py:333` re-imports
`generate_response` from `.main_func` **at call time**, so the `main_func` binding covers the Router.
Nothing in `router.py`, `model_factory.py` or `path_helper.py` is substituted.

**[FACT] Four areas need no code change**, because upstream resolves them from the environment: the
eight prompts (all paths relative to the working directory), the data loader (`read_data_class` is
duck-typed — only `.get_seed_list()` and `.read_data()` are called), every run parameter
(`global_config` is a plain module already mutated at runtime by `set_params`), and the output location
(`cache_dir` is relative to the working directory).

## 12.2 The test frame — the stub hazard, resolved

**[FACT] The brief's concern is a real hazard, verified from source.** `new_fea_test = func(df_test...)`
at `pipeline.py:239` sits **inside the same `try` block** as the training call. If the generated function
raises on a degenerate test frame — a `qcut` on two rows, a `groupby` with one group, a division by a
zero column — the exception is caught at `:241`, the repair loop burns its three attempts, `_round`
reaches 0, and `continue` sends the outer loop round again. **A valid candidate would be discarded
because of the stub.**

**[PROPOSED] The resolution, in the wrapper that substitution 2 already returns:**

> The wrapper detects the test call and **returns a correctly-named, correctly-indexed all-NaN frame
> without executing the generated code at all.** The test frame is passed as a **zero-row frame with the
> exact cell schema**, so the wrapper's output is a zero-row frame with the candidate's column names.

| consequence | |
|---|---|
| the generated code **never executes against test data** | strictly stronger than upstream, where it does |
| no stub-induced exception can reject a candidate | the hazard is removed at its source, not worked around |
| every downstream shape stays aligned | `new_fea_test[new_columns]`, the positive/negative partitions and `pd.concat` in persistence all operate on zero-row frames without error |
| candidate acceptance cannot be affected | acceptance reads `gain`, which is computed from the **training** frame only (`pipeline.py:338`–`339`) |

**[PILOT] question 1** asserts this: a deliberately stub-hostile candidate (a `qcut` into 10 bins) must
be accepted or rejected **on its training gain alone**, with no execution recorded against the test
frame.

## 12.3 Safe execution, provenance, depth and the guards — [PROPOSED]

The wrapper is where several requirements land at once, without touching upstream's loop (upstream calls
the returned object and nothing more):

| requirement | how |
|---|---|
| safe execution (T3) | allow-listed namespace — `pd`, `np`, `math` only; any other `import` is a rejection, not a dynamic import; execution in a separate process with wall-clock and memory limits |
| executable definitions preserved | the generated **source text** is written to `definitions/<candidate>.py`, not only the `dill` closure upstream keeps |
| descriptions preserved (M5) | the generation JSON is parsed once and joined to the gain frame on the feature name, so `logic`, `transform`, `type` and `base_columns` survive into the schema and the candidate log |
| dependencies recorded (M7) | every column the function actually read is logged — this drives the input-boundary guard, the season-provenance guard, the §10.3 class and the §10.4 order |
| **depth determined by semantics, not by reach (M8)** | `min_slots_required` is derived from **the reduction the code performs and the availability flags it consults** — never from the set of slot columns touched. A function that reads `m_s1..m_s5` and reduces over `{k : avail_m_sk}` has `min_slots_required = 1` and **is not rejected**. The agent's declaration is recorded alongside; a disagreement is logged and the **inferred** value governs |
| **cross-row dependence** | recorded per candidate: whether its value depends on rows other than its own. In the pilot this is the measurement of question 7b; thereafter it routes a candidate to §10.3's fit population if the mechanism of §10.4 was built, and is a logged property either way |
| numerical validity | ±infinity and all-null output rejected (they cannot be scored); NaN preserved (M1). **A constant column is not rejected** — it scores `gain ≈ 0` and fails acceptance on its own merits (§6.6) |
| input boundary | reject a candidate reading **any club or competition identity** (the complete list is in §5.2), **any column named in §3.9**, or any column in `structural_metadata`, `join_provenance_only`, class 4 or class 5 (§3.3 rule 1). Reading a `predictive_input`, a structured source, `pos`, a `transfer_linkage` column, the non-identifying part of the destination or source environment, permitted supporting context or an availability flag is allowed; only a `predictive_input` column may enter the baseline or the pool as a *raw* column (rule 2). **The guard is driven by the shared `FIELD_ROLE_REGISTRY.csv` plus the two by-name lists, so it cannot drift from the specification** |
| season provenance | reject any expression referencing a season later than the anchor |

## 12.4 Target handling — [PROPOSED]

Upstream carries one `target_column` string and uses it in exactly three places: the `drop` before
applying a generated function (`pipeline.py:238`–`239`) and inside the evaluator. The adapter passes
**one designated column name** as `target_column`, satisfying the drop, while the substituted evaluator
ignores it and reads the cell's **actual target list and per-target row sets** from adapter state keyed
by the run. The frame handed to upstream contains **no target column other than the designated one**, so
no target can reach a generated function. **[PILOT]** question 1 asserts this by checking the column
list every generated function was offered.

## 12.5 Reliable termination — the exception must not be swallowed

**[FACT] Three handlers would swallow an ordinary exception raised by the call budget:**

| | location | code |
|---|---|---|
| 1 | upstream's **inner** repair loop | `pipeline.py:241` `except Exception as e:` → `continue` |
| 2 | upstream's **outer** unbounded loop | `pipeline.py:268` `except Exception as e:` → loops forever |
| 3 | upstream's **own** `generate_response` | `main_func.py:306` `except Exception: print(...); return None` → `pipeline.py:220` raises a plain `Exception`, caught by 2 |

Handler 3 is replaced by substitution 1. Handlers 1 and 2 are upstream's and remain.

**[PROPOSED] The budget raises a class derived from `BaseException`, not `Exception`:**

```python
class AgentRoundBudgetExceeded(BaseException):   # NOT Exception
    ...
```

`except Exception` does not catch `BaseException` subclasses — the mechanism by which
`KeyboardInterrupt` and `SystemExit` escape naive handlers. It therefore passes both upstream handlers
untouched, and `asyncio.gather` (`pipeline.py:400`, no `return_exceptions`) propagates rather than
absorbs it.

**[PROPOSED] Wrapper W1 scopes the abort correctly.** Left alone, a `BaseException` escaping `gather`
would abort the round and so the run. W1 awaits the original `run_agent_task` and catches **only
`AgentRoundBudgetExceeded`**, records the agent-round as failed and returns normally. The other five
agents are unaffected, the round completes, the run continues. W1 contains no upstream logic — it is an
`async def` that awaits the original. **[PILOT]** question 11 proves it with a budget set to 1 call.

## 12.6 Isolated run memory — [PROPOSED]

**[FACT]** Upstream state is relative to the working directory and **reloads silently**:
`cache_dir = f"memory_files/{task}/{task_name}/{seed}"` (`pipeline.py:68`), `AgentMemory._load_memory`
repopulates from `{cache_dir}/{Nround}_{agent}_memory.json` if present (`memory.py:35`), `__del__` writes
on garbage collection (`:31`), and the outer wrapper skips generation entirely if `{Nround}_train.csv`
exists (`:74`–`77`).

Each run executes with its working directory set to its own `runs/<cell>/`, **asserted empty at
startup**. One cell's memory can never be read by another; a re-run is a fresh run, not a resumed one.

## 12.7 Startup assertions and offline tests — [PROPOSED]

**Before any API call:** each of the six names resolves to our object in each module it must be bound
in; the SHA-256 of every upstream file matches `reference/MALMAS_SOURCE_MANIFEST.md`; the run directory
is empty; the resolved prompt directory is ours; the loaded input columns equal the agreed amended input
specification exactly; the Stage 1 digests match. Any mismatch aborts.

**Eight offline tests, all without the API, all required to pass before the pilot spends a token:**

| test | asserts |
|---|---|
| binding | all eight bindings resolve to our objects |
| offline generation | a stub `generate_response` replaying recorded JSON and code runs the loop end to end, deterministically |
| sandbox | a battery — benign transform, one importing `os`, one reading a withheld column, one reading a `linkage` column, one referencing a later season, one returning infinities, one that never terminates — each with its expected verdict |
| **record/replay shim** | a z-score, a tier-group mean, a `qcut` binning and a frequency encoding: each fitted on a training frame, replayed onto a held-out frame, and asserted to equal the hand-computed fit-on-train/apply-to-held-out result; a replay onto a frame with an unseen key yields NaN; a row-level candidate records no parameter |
| **test-stub** | a `qcut`-based candidate is scored on its training gain with no execution against the test frame |
| budget / termination | budget 1: the agent-round is abandoned, the other five complete, the run finishes |
| evaluator | a synthetic frame with a known-useful and a known-useless feature: gain signs, per-target row sets, pooled RMSE, the ε guard, group-clean folds, class presence |
| schema + split | the payload builds for all 32 cells, no withheld column appears, statistics come only from development rows, and an instrumented reader confirms the test rows were never opened |

## 12.8 The recorded LLM configuration — [FIXED]

| setting | value | source |
|---|---|---|
| model family | **Claude Haiku 5.5** | approved by instruction |
| **model identifier** | **`claude-haiku-5-5`** | recorded here; the pilot's first call confirms it resolves, and the exact id that served each call is written to every run's manifest |
| client | the official Anthropic SDK, wrapped by adapter T2 | §12.1 |
| temperature, generation agents | 1.0 | upstream, unchanged |
| temperature, code agent | 0.2 | upstream, unchanged |
| temperature, Router | 0.6 | upstream, unchanged |
| retries | upstream's three repair attempts, unchanged | §1 T6 |
| call budget | T4, terminating (§12.5) | — |

Every request and response is logged with its model id, token counts and latency, so the configuration
that produced each feature is recoverable from the run directory alone. **If the identifier does not
resolve at pilot time, the run stops and the id is corrected before anything else proceeds** — no silent
fallback to another model.

### 12.8.1 Two model constraints found during implementation — **DECIDED 2026-12-19**

> **[DECISION — approved 2026-12-19] Option A.** *"Retain Claude Haiku 5.5 and omit unsupported sampling
> parameters."* The model stays `claude-haiku-5-5`; **no `temperature` is sent on any call**. This is
> what the adapter already implements as its default (`send_temperature=False`), so no code change
> follows. The `--send-temperature` flag remains available but is **not used**, and a run that used it
> would be recorded as such in its manifest. **D1 is unchanged.**
>
> **What this means for the paper.** The generation agents are unaffected — upstream's 1.0 is this
> model's own default. The code agent and the memory agents run at the default instead of 0.2 and 0.6;
> the code step's determinism is carried by the prompt, by `effort`, by three bounded repair attempts
> and by the static-analysis guard, not by a sampling parameter. This is recorded as an **approved
> deviation from upstream's published configuration**, with the reason (the model refuses the value) and
> the alternative that was rejected (option B, 10× the cost to preserve a parameter the paper does not
> analyse).

#### The two constraints as found — [retained for the record]

Both were found while building the client, before any paid call, and both are properties of
`claude-haiku-5-5` rather than of this plan.

> **[FLAG] Constraint 1 — `claude-haiku-5-5` rejects a non-default `temperature` with HTTP 400.**
> On the API version the SDK sends by default, `temperature` must be **1**; any other value is refused,
> on every request, whether or not thinking is used.
>
> **This collides with §1.4 and the table above**, which fix the temperatures at upstream's published
> values — generation **1.0**, code **0.2**, Router and conceptual memory **0.6**. The generation value
> is already 1.0 and is unaffected. **The code agent's 0.2 and the memory agents' 0.6 cannot be sent to
> this model.**
>
> **Why this would have been expensive to discover at pilot time.** Upstream's own `generate_response`
> catches the exception and returns `None` (`main_func.py:306`); `pipeline.py:220` then raises a plain
> `Exception`, which `pipeline.py:268` catches inside a `while True` with no bound. **A 400 on every code
> call would not have failed the run — it would have hung it, silently, for as long as it was left
> running.** Substitution 1 does not swallow the error, so the adapter fails loudly instead; but the
> configuration still has to be decided.

| option | what it preserves | what it costs |
|---|---|---|
| **A — keep `claude-haiku-5-5`, send no `temperature`** *(implemented as the default, `send_temperature=False`)* | the approved model; the generation temperature of 1.0 is the model's own default, so **the generation agents are unaffected** | the code agent runs at the default rather than 0.2, and the memory agents at the default rather than 0.6. Determinism of the code step is then steered by the prompt and by `effort`, not by a sampling parameter |
| **B — use `claude-haiku-4-5`** | upstream's temperature configuration **exactly**, 1.0 / 0.2 / 0.6 | the previous-generation Haiku, and **10× the price** — $1.00/$5.00 per MTok against $0.10/$0.50 |

**Recommendation: option A — approved, see the decision block at the head of this section.** The
temperatures are upstream's defaults rather than a tuned result, the
code agent's determinism is protected by a different mechanism in this integration (three bounded repair
attempts plus a static-analysis guard), and option B multiplies the study's API cost tenfold to preserve
a parameter the paper does not analyse. **The adapter implements A and records
`temperature_sent: false` in every manifest**, so whichever is chosen is visible in the artefact rather
than inferred. **§1.4's temperature row is therefore marked `[FLAG]` pending your decision.**

> **[FACT] Constraint 2 — the token accounting changes, and it is already in the budget.**
> `claude-haiku-5-5` counts the same text as **about 30% more tokens** than the previous Haiku, and
> **adaptive thinking is on by default**, so a response can carry thinking tokens that are billed as
> output. §11's projection therefore uses measured payload bytes **inflated by 30%**, and the client
> sends `output_config={"effort": ...}` on every call so thinking depth is bounded and recorded rather
> than left to the default. This needs no decision — it is priced in.

**[FACT] Pricing used for every cost figure in this plan**, from the model's published list price:
**$0.10 per million input tokens and $0.50 per million output tokens** at prompts of 100,000 tokens or
fewer. The largest payload this study sends is about **14,000** tokens (§7.7), so the cheap tier applies
to **every call the study makes** and the >100K tier ($0.50 / $2.50) is never reached. The rates are
recorded in the adapter beside the code that applies them, and each run's manifest states the basis of
its own cost figure.


---

# 13. The pilot

**Do not run it yet.** This is the design, for approval.

## 13.1 Scope — three cells

| | cell | dev rows | targets | role |
|---|---|---:|---:|---|
| **P1** | `classification_A / MID / single` | 553 | 1 | the closest thing in the study to an unmodified MALMAS run — one target, three classes, no slot axis, Configurations A and B nearly identical. A divergence here points at our adapter, not at our data |
| **P2** | `destination_performance / GK / multi` | 3,461 | 6 | exercises every adaptation at once — multi-target, five slots with 28%–65% season absence, metric-level absence, the structured competitive context of §5, real datetime columns — and is still cheap |
| **P3** | `market_value / DEF / multi` | **61,241** | 3 | **the largest cell in the study, and one of the three that is sampled.** A bounded benchmark, not a full run (§13.2), for the runtime projection and the realised stratum shares of the approved ~20,000 sample |

P1 and P2 run the full configuration: `Nround=4`, six agents, `min_effective=2`,
`long_memory_feature_num=4`, temperatures 1.0 / 0.2 / 0.6, hybrid router, `use_llm=False`, 5 folds,
**uncapped candidates**, complete development population, Configuration B.

## 13.1.1 The measured scope, consumption and ceiling — [FACT]

Full detail, with the exact PowerShell command, is in
[`implementation/PILOT_PROPOSAL.md`](implementation/PILOT_PROPOSAL.md).

| | P1 | P2 | P3 | **total** |
|---|---:|---:|---:|---:|
| candidates | 48 | 48 | 4 | **100** |
| model fits | 260 | 1,560 | 75 | **1,895** |
| compute | 0.36 h | 0.72 h | 0.38 h | **~1.5 h** |
| API calls | 76 | 76 | 4 | **156** |
| input / output tokens | 351k / 68k | 271k / 68k | 67k / 4k | **689k / 140k** |
| **cost** | $0.072 | $0.064 | $0.004 | **$0.14** |

**Proposed hard ceilings, enforced by the runner and terminating:** `--max-calls 390`,
`--max-spend-usd 2.00`, `--max-calls-per-agent-round 12`. The **absolute** worst case — every repair
attempt firing on every call and every response running to the full 8,000-token output limit — is
**$1.73**, so the $2.00 ceiling cannot be reached by any behaviour of the loop.

**Basis.** Payload bytes are measured per cell and inflated **30%** for this model's newer tokenizer;
compute comes from a per-fit benchmark on these exact cells multiplied by an end-to-end overhead factor
of **1.96×**, itself measured on complete offline runs: two full P1 runs took **415.8 s and 429.7 s for
130 model fits** (3.20–3.31 s per fit against 1.63 s predicted in isolation, so 1.96×–2.03×). The lower
end is used; the upper end raises every projection by about 3.5%.

## 13.2 P3, bounded explicitly

One round, one agent (`unaryfeature`), **a fixed set of pre-recorded candidates**, no memory or Router
activity. Its purpose is measurement, not features. It establishes:

| measured | why |
|---|---|
| seconds per internal fit on a 61,241-row frame, at the approved ~20,000 sample and at the complete population, under both Configuration A and Configuration B baselines | the 32-run wall-clock projection, and the measured cost of the baseline choice |
| the realised stratum shares of the approved sample against the complete population — age band, tier, season, `n_obs_seasons`, and the `has_t1`/`has_t2`/`has_t3` pattern | that the sample preserves the characteristics §9.4 requires |
| if any cross-row candidate appeared: the overhead of fitting it five times instead of once | that §10.4 costs what it claims — statistic computations, no extra model fits |

Its features are discarded. API cost: one generation call plus one code call.

## 13.3 What the pilot must establish

| # | question | measured by | unblocks |
|---:|---|---|---|
| 1 | **Integration** — does the run complete against unmodified upstream, with all eight bindings live, our prompts loaded, the zero-row test frame in place, the test short-circuit working and the test rows never opened? | startup assertions, call log, instrumented reader, a `qcut` candidate | everything |
| 2 | **Prompt and schema interpretation** — do agents reference only real, permitted columns, and do they use the slot contract? | share of candidates naming a non-existent, withheld or `linkage` column; share using `avail_*` correctly | **D1**, the schema design |
| 3 | **Historical feature quality** — adaptive reductions, or slot-1 defaults? And does the §6.5 paragraph help or cause convergence? | share by form (adaptive / fixed-slot / slot-1-only); `min_slots_required` distribution; **the same cell run with and without the paragraph** | **M9**, D7 |
| 4 | **Multi-target behaviour** — does the aggregate collapse onto one target? | rank-correlation between per-target gain vectors; share of accepted candidates driven by one target; per-target acceptance rates | D3, D4 |
| 5 | **The regression gain** — relative versus sd-normalised | both computed on every P3 candidate; Spearman ρ; ε-guard firings | **D3 / M4** |
| 6 | **Configuration A versus B, and agent diversity** | the **same candidate set scored under both baselines** on P2: acceptance rate, which candidates flip, and whether A rejects the adaptive historical summaries as §6.3 predicts. Plus base-column and transform overlap across the six agents, and Router selection counts | **D13 (A vs B)**, the diversity question |
| 7 | **Guards, and what generated features actually require** — (a) do the seeded negative tests fire? (b) **how many candidates depend on more than one row, and which library calls do they use?** | (a) three seeded candidates, each rejected: one reading a `structural_metadata` column, one reading `club`, one referencing a later season; (b) the share of candidates computing a cross-row statistic, broken down by primitive — **this is the measurement that decides whether §10.4 is implemented at all, and for which primitives** | **§10.4**, §3.3 |
| 9 | **Runtime at scale, and the sample's realised composition** | the P3 benchmark of §13.2 | the 32-run wall-clock projection. **Not** the sampling design, which is approved |
| 10 | **API calls, tokens and cost** — per call, per round, per cell, with and without prompt caching | the per-call log | **the 32-run cost projection** |
| 11 | **Memory, feedback and termination** | conceptual summaries from round 2; `min_effective` gating; Router history moving; a budget of 1 abandoning one agent-round cleanly | T4, §1.5 |
| 12 | **Feasibility for all 32** | 8–10 extrapolated against §11.4 | **go / no-go** |

Questions 1 and 11 are cheap and run first: if the adapter does not bind or does not terminate, every
other measurement measures the wrong thing.

> **[FACT, 2026-12-19] Three of these are already answered, offline, before any key is requested.**
> The implementation is built and the offline battery runs against unmodified upstream with mocked
> responses (`implementation/tests/`, summarised in `implementation/IMPLEMENTATION_NOTES.md`):
>
> | question | answered |
> |---|---|
> | **1 Integration** | **all 8 bindings resolve to our objects** in all 32 cells; a 2-round run completes against unmodified upstream; **12 of 12 test-frame calls short-circuited and the generated code never executed against test data**; the instrumented reader confirms **no payload statistic came from a test row** |
> | **11 Termination** | a budget of 1 call per agent-round **abandons the agent-rounds cleanly and the run still completes and writes its manifest** — the `BaseException` mechanism passes upstream's three handlers as designed |
> | **7a Guards** | the sandbox battery is **7 of 7**, including a candidate reading `club_s` (identity), one reading `n_obs_seasons` (structural metadata), one reading `minutes_d` (outcome period), one importing `os`, one returning infinities and one that never terminates |
>
> What still needs the live model is everything about **what the agents actually write**: questions 2,
> 3, 4, 6, 7b and 8. **Question 5's two gain forms are both already computed and recorded on every
> candidate**, so it needs only real candidates to report on.

### 13.3.1 One offline measurement the pilot must interpret, not ignore — [FLAG]

On the 553-row P1 cell, a planted **pure-noise** candidate scored a **positive** gain and would have
been **accepted** under the preserved rule `gain > 0`. This is the published rule behaving exactly as
published — it carries no threshold and no ranking cut (§8.1), and **it is not this plan's to change.**

What it means for the pilot: **acceptance is permissive on small cells, and the downstream selection
stage is what filters.** Question 8 must therefore read the acceptance rate against that expectation
rather than treating a high rate as evidence of feature quality, and the pilot should report the
acceptance rate of the *seeded noise control* beside it.

## 13.4 Recommended settings

| parameter | **proposed** | fixed after |
|---|---|---|
| **model** | **Claude Haiku 5.5** — `claude-haiku-5-5`, recorded in §12.8 | [FIXED]; the pilot confirms the id resolves before the production runs |
| **temperature** | generation 1.0 (the model's default); **none sent on any call** | **[DECIDED 2026-12-19 — option A]** §12.8.1 |
| generation / code / conceptual temperature | 1.0 / 0.2 / 0.6 | fixed (upstream) |
| `Nround` / agents / `min_effective` / `long_memory_feature_num` | 4 / 6 / 2 / 4 | fixed |
| router | hybrid, `use_llm=False`, no caps | fixed; question 6 reports pruning |
| internal folds | 5, `StratifiedGroupKFold` on `pid` | fixed |
| evaluation baseline | **Configuration B** | **D13**, evidenced by question 6 |
| candidates per agent-round | **uncapped in the pilot** | **question 8** |
| evaluation population | **complete in P1 and P2**; the approved ~20,000 sample in P3 | [FIXED] by §9.3 |
| regression gain | relative improvement, pooled over folds, ε-guarded | **question 5** |
| seeds per cell | 1, recorded | fixed |

---

# 14. Execution order, the production runs and the retained outputs

## 14.0 Readiness and the start gate — [FIXED]

> **[GATE LIFTED — 2026-12-19] The shared layer is final at v3.1 and implementation and pilot testing
> are authorised.** Club Tier is integrated into all 32 datasets, so every run starts from the same
> final approved information base — which is what the gate existed to guarantee.
>
> **A new boundary replaces it, and it is the operative one:** the authorisation covers
> **implementation, offline validation and the pilot experiment only**. **The 32 production
> feature-generation runs and all downstream feature selection remain out of scope** until the pilot's
> findings are presented and approved (§14.2).
>
> **[2026-12-19] The pilot and plan §12.8.1 option A are approved.** The boundary above is unchanged and
> is enforced structurally, not only by instruction: **`run_malmas.py` runs exactly one cell per
> invocation and exits.** Nothing in the implementation enumerates the 32 cells, queues them, or chains
> one run to the next; `--list-cells` prints the inventory and makes no run. Starting the production
> runs would require three new commands per objective that nobody has written and that this plan does
> not authorise.

| requirement | status |
|---|---|
| the shared raw input specification | **consumed read-only** (§3) — not reconstructed, enriched, duplicated or redefined |
| the datasets | **all 32 exist** — `enriched/`, 372,761 observations, **370 validation checks, 0 failed**, and **800 independent checks from this branch, 0 failed** (§3.7.0) |
| **the Club Tier enhancement** | **DELIVERED at v3.1 and verified** — 104 `club_tier*` columns, all class 1, domain {1,2,3,4}, `Int8`, coverage 0.9971–1.0000, 0 audit columns leaked (`x30_club_tier_census.csv`). The counts, schema, baseline, payload and budget are updated through §3.2, §3.7.1, §6.3, §7.7 and §11 |
| **the Club Tier temporal review** | **DONE — §3.10**, as the Club Tier methodology §8 requires at integration. The limitation is **preserved and documented, not resolved**; no independent club-ranking methodology is introduced. The exposure is made auditable per candidate, per run and in the pilot |
| **`club_level_*` / `level_*` semantics** | **PENDING the classical session's clarification.** Readable (they name no club) but **no §7.3 schema description can be written** until their definition is stated (§5.3). They are class 2 and not inputs, so this does not block implementation |
| input counts verified | **all 32 cells reproduce exactly** against the saved v3.1 files (§3.7.1). Classification and market value are identical objective for objective; **destination carries +2 at every depth** (`tier_d`, `club_tier_d`) |
| targets verified | **112 evaluations** across the 32 cells, confirmed cell by cell (§3.7.0, §2.2) |
| temporal guards verified | **0 post-cutoff values** over 457,590 market-value and 44,362 destination date values (§3.7.3) |
| metric definitions | **81 of 81** from the shared inventory (§7.3) |
| the evaluation population | **the complete development population in 29 of 32**; three market-value multi cells sampled (§9.3) |
| the evaluation baseline | **Configuration B** (§6.3): B/A = 20.4%–20.9% at depth 5 for three objectives, 21.0%–21.7% for destination. **Measured 2026-12-19: Configuration A costs 4.2x–6.1x more per model fit** on real cells — the arithmetic argument for D13 now has a direct measurement behind it (§13.1.1) |
| the gain | macro-OVR AUC in the 16 classification cells (§8.2); the pooled relative RMSE improvement elsewhere (§8.3) |
| the LLM | **`claude-haiku-5-5`** (§12.8) |
| fold count | **k = 5**, all three classes present in every validation fold at k = 3, 4 and 5 in all 16 classification cells |
| candidate budget | **uncapped** in the classification cells — 1.1% of the study's fit work; set from the pilot elsewhere (§11, D14) |
| what runs first | **the pilot** (§13): P1 and P2 are classification cells |

**What remains open.** **§3.9 is approved and closed**; the Club Tier gate is lifted. One item is still
pending from the classical session and does not block: the **`club_level_*` / `level_*` definitions**
(class 2, not inputs). One item is flagged rather than open: **§3.10**, the Club Tier retrospective
exposure, which your instruction is to preserve and document rather than resolve.

**Authorised scope, in order:** the implementation (§12) → offline validation against mocked LLM
responses (§12.7, §13) → the pilot (§13), after its scope, API consumption and maximum spend are
presented and approved and the key is supplied. **Then stop and present the findings.**
**Out of scope until the pilot is approved:** the 32 production feature-generation runs and all
downstream feature selection.



## 14.1 Accepted versus persisted — [FIXED]

> **The complete candidate history** is every candidate any agent proposed — accepted, rejected or
> guard-rejected — with its definition, source, per-target gains, cross-row dependence and disposition.
> It is a research record and is never used as a feature pool.
>
> **The retained feature pool** is the subset MALMAS accepts: every candidate with `G(c) > 0`. Within it,
> the top 4 per agent-round by `G` were additionally **persisted** into the working baseline, so later
> candidates were evaluated in their presence. That is a provenance fact about the pool, not a second
> tier of membership.

**The same retained pool serves Method B (LLM-Select) and Method C (statistical selection).** No
independent generation run exists for the hybrid method.

## 14.2 The runs — [FIXED] / [PROPOSED]

| objective | cells | targets each | fits each at 12 candidates | dev rows |
|---|---:|---:|---:|---|
| classification_A | 8 | 1 | uncapped (≈1.1% of total work) | 110 – 1,981 |
| classification_B | 8 | 1 | uncapped | 211 – 1,880 |
| market_value | 8 | 3 | 4,380 | 3,993 – 61,241 |
| destination — GK | 2 | 6 | 8,760 | 1,150 – 3,461 |
| destination — DEF/MID/FWD | 6 | 10 | 14,600 | 4,507 – 21,763 |
| **total** | **32** | **112 evaluations** | **≈163,520** | 298,316 development rows |

**[PROPOSED] Execution order**, so a problem surfaces on a cheap cell: the 16 classification cells
first; then the 8 destination cells, GK first; then the 8 market-value cells, largest last. Each run
writes its own frozen directory and is sealed — the manifest, pool and candidate log are not revised
after completion. A run failing its startup assertions produces no directory.

**Before the production runs begin:** D3, D9, D10, D11 and D13 are answered and D1 is recorded; the common specification of §3 is
agreed with the classical branch and applied; the eight offline tests pass.

## 14.3 Per-run artefacts — [PROPOSED]

```
runs/<family>_<POS>_<setting>/
  manifest.json            cell, seed, model id, temperatures, every parameter, the baseline
                           configuration, the evaluation sample's player list, epsilon, upstream commit
                           and file digests, Stage 1 digests, library versions, start/end, total cost
  candidates.parquet       one row per candidate: name as proposed and as sanitised, agent, round,
                           logic / transform / type / base_columns, columns actually read, transformation
                           class (section 10.3), min_slots_required (declared and inferred) and the
                           computable share, aggregate gain G, accept/reject with the reason, guard
                           rejections with the statistic that caught them, persisted flag and round
  gains.parquet            one row per (candidate, target): per-target gain, its components, N_t,
                           the epsilon-guard flag
  definitions/<name>.py    the generated source text, as text
  dependencies.json        the dependency set and the topological order for materialisation
  memory/round_<r>_<agent>.json    all five stores after every round
  router.json              selection per round and the performance history behind it
  calls/<n>.json           every prompt and response, tokens in/out/cache-read, model, temperature,
                           latency, stop reason; and every failed or abandoned attempt
  features_development.parquet     the retained pool materialised on the COMPLETE development population
  fitted_parameters.json   ONLY IF cross-row features arose: the parameters fitted on complete development
  pool.json                the authoritative hand-off to selection
```

`pool.json` is the only file the selection stage reads. `candidates.parquet` is a strict superset of it.

## 14.4 What the paper needs — [PROPOSED]

Acceptance rates by agent and round; candidate yield; Router selection counts; the
`min_slots_required` distribution and computable shares; per-target gain vectors and their
rank-correlations (the multi-target collapse evidence); the Configuration A versus B comparison from
pilot question 6; duplicate-guard rejection counts by type; the population-context class count and the
question 7 verdicts; memory evolution across rounds; failure and repair counts; the full cost and
runtime accounting. All of it falls out of §14.3.

**[FACT]** Upstream retains almost none of this: the accepted feature matrix, five memory files, a
`dill` pickle of closures and a router summary. It discards the generation JSON, the generated source,
per-candidate gains outside memory, every prompt, all token counts and the definitions of rejected
candidates. The adapter's logging (T5) is not an embellishment; without it the study has no record.

---

# 15. The four separated lists

## 15.1 Approved research decisions — [FIXED], not reopened

| | |
|---|---|
| architecture | 32 cells = 4 objectives × 4 positions × 2 settings; **one MALMAS run and one shared feature representation per cell**; no per-target run |
| targets | 112 target evaluations (§2.2) |
| population | the frozen player-grouped 80/20 split, read from each dataset's `split` column, never re-derived; the two classification versions share one split group |
| separation | single-season versus multi-season, final and not reopened |
| method | the six agents, the Router defaults, `Nround=4`, `min_effective=2`, `long_memory_feature_num=4`, 5 internal folds, upstream's XGBoost configuration, upstream's temperatures |
| **acceptance** | **the positive-marginal-gain rule, untouched** |
| upstream | the authors' implementation runs unmodified, out of tree, with adapters around it; attribution recorded; no modified source produced or redistributed |
| LLM | **Claude Haiku 5.5**, `claude-haiku-5-5`, recorded in §12.8 |
| single-season inputs | no historical transfer records, no prior-season injury history, no career duration, no gap structure (§4.3) |
| scope | the three approaches and the approved objectives only; no fourth methodology |

## 15.2 Shared raw-information definitions — adopted, consumed read-only

**[FIXED] The shared raw input specification is consumed read-only** (§3): not reconstructed, not
independently enriched, not duplicated, not redefined, and no shared dataset modified. §3.8 records the
confirmed equivalence — and in revision 6 it is stronger than equivalence: **the two branches read the
same 32 files, the same `INPUT_SPECIFICATION.json` and the same `FIELD_ROLE_REGISTRY.csv`**, verified
from this branch by SHA-256 on every file. The shared layer supersedes every objective-specific
raw-data arrangement, including the classification-only layer this plan previously adopted.

**Everything the classical session was still investigating is now built.** Both coordination questions
are closed:

| | question | resolution |
|---|---|---|
| **Q1** | The **destination transfer cutoff**. Revision 5 left this open: classification and market value are safe at every depth because `season_start + 62 days < season_end ≤ prediction cutoff`, but destination's cutoff is the arrival transfer itself, so that inequality does not close. | **CLOSED.** The shared layer defines `transfer_cutoff` per row and applies a uniform per-row guard: a `tm_prior_*` block whose own cutoff postdates it is **NULL** (2,386 slot-observations), and a valuation whose resolution date postdates it is **NULL** (15,583 slot-values). Verified from this branch: **0 post-cutoff values among 44,362 non-null `tm_prior_*` dates**, and **0 late non-null valuations in all 8 cells** (`x24_guard_check.py`, `x26_tm_prior_cutoff.py`). Injuries are recomputed over the **cutoff-clipped** window, reproducing the stored values at 1.000000 with 0 post-cutoff spells contributing. |
| ~~Q2′~~ | **Closed.** Neither anchor column is a predictive input (§3.7.2). | the market-value input is `mv_season_end_eur`, rebuilt, complete and verified |

**One new item replaces them, and it is this branch's to decide, not a coordination item: §3.9.**

**[INFORMATIONAL] One shared-layer enhancement is in flight.** A historical **Club Tier** (1–4,
competitive standing within a league) is under investigation by the classical session, to complement the
1–8 League Tier across all 131 competitions, for all objectives and both sides of a transfer. **No
methodology is approved and this branch is not designing one** — it will be adopted from the finalised
specification, like everything else in §3. Scope and the one open question are recorded at §5.3. It
blocks nothing.

## 15.3 Recommended technical and methodological adaptations — [PROPOSED]

**Technical:** T1 out-of-tree upstream · T2 Claude client with logging · T3 sandboxed execution ·
T4 a terminating call budget · T5 full provenance · T6 isolated run directories · the **zero-row test
frame with a wrapper short-circuit** (§12.2) · the **`BaseException` budget class plus wrapper W1**
(§12.5) · the offline tests (§12.7) · the recorded LLM configuration (§12.8).

**Methodological:** M1 preserve NaN · M2 grouped stratified fixed folds · M3 per-target gains, equally
weighted · M4 the pooled relative RMSE improvement with an ε guard · M5 restore `logic`/`type` · M6 drop
`target_bin_avg` · M7 the two-rule input boundary and the provenance and dependency guards · M8 depth
from semantics, not reach · M9 the historical objective stated in the prompt, **with nothing
discouraged** · **M10 the compact evaluation baseline (Configuration B)**.

**Withdrawn across revisions 3 and 4:** M11, the duplicate-copy guard and its correlation thresholds;
the `inj_observed` missingness rule; revision 2's re-derivation of the transfer block; the five-point
sampling ladder; revision 2's claim that fold-local fitting is not implementable; **and revision 3's
general transformation mechanism, which is replaced by the principle in §10.2 plus a measurement
(pilot question 7) that decides whether anything is built at all.**

## 15.4 Decisions

**Everything methodological is settled.** What remains is **D14**, one parameter the pilot measures, plus
two inputs awaited from the classical session that are not this branch's to decide. Both coordination
items are closed.

| | status |
|---|---|
| **the Club Tier infrastructure** | **[INFORMATIONAL] PENDING — and it is the start gate for all 32 runs** (§14.0, §5.3). No methodology approved; none designed here; adopted from the finalised specification when it arrives. The offline pilot stages are not gated. |
| **`club_level_*` / `level_*` semantics** | **[INFORMATIONAL] PENDING the classical session's clarification** (§5.3). Readable because they name no club; **no §7.3 schema description can be written** until defined. |
| **D14 — the candidate budget** | **[PILOT]** Uncapped in the 16 classification cells (1.1% of the fit work). Set for the other cells from pilot question 8 — measured yield, acceptance rate and diversity — **never by truncating candidates in generation order.** |

**Closed:**

| | |
|---|---|
| **D1** LLM | **Claude Haiku 5.5**, `claude-haiku-5-5`, recorded in §12.8; the pilot confirms it resolves |
| **D3** regression gain | **the relative RMSE improvement, pooled across the five folds**, ε-guarded. The sd-normalised form is reported as a contrast only |
| **D9** evaluation sampling | ~20,000 player-grouped for large market-value cells only; **complete development population in all others** — 29 of 32 runs |
| **D13** evaluation baseline | **Configuration B** |
| **Q1** the destination transfer cutoff | **closed by the shared layer** — the `transfer_cutoff` column with a uniform per-row guard, verified at 0 post-cutoff values (§15.2) |
| **Q2** the market-value valuation input | **closed: the approved season-end market value** — `mv_season_end_eur` / `mv_season_end_eur_s1..s5` in the shared layer, as in the other objectives. **`mv_anchor_eur` is not an input** and is retained for target construction, reconstruction and validation (§3.7.2). No market-value-specific column is added, so the §3.7.1 counts stand. Revision 5's 0.16%–0.93% missing-input consequence is **withdrawn**: the rebuilt column is null on 0 rows |
| **the shared infrastructure** | **closed.** All 32 datasets exist, are verified from this branch (800 checks, 0 failed) and are read by both methodologies from one location (§3, §3.7.0, §3.8) |
| **D2** fold count | k = 5; all three classes survive every validation fold at k = 3, 4 and 5 in all 16 classification cells |
| **D4** target weighting | equal |
| **D5** the test frame | the zero-row stub with the wrapper short-circuit |
| **D6 / D7** depth | `min_slots_required` inferred from semantics; reading five slots is never itself a rejection; depth-requiring candidates retained, the gain decides |
| **D15** the class-3 exclusions | **closed — APPROVED, and binding on both methodologies.** `mv_source_season_end_eur` and its date (post-cutoff on 13.6%–20.1% of destination rows), the market-value anchor family, `mv_anchor_comp` (a competition identity filed in class 3), and class 4 in full. The lesson that generalises: **class 3 is not a safe-to-read set** (§3.9) |
| **D10** identity | **closed.** League and club names and identifiers are not exposed to feature generation at all — not as inputs, not as grouping keys. §5.2 now carries the complete column list, including `mv_anchor_comp`. Competitive context and relative comparisons run on `tier`. Other non-identifying contextual variables preserved. **D10b, the club-strength measure, is withdrawn** |
| **the `ctx_*` block** | **closed by the shared layer** — prohibited as a *defective* duplicate, wrong on every disagreeing row (§5.1). The signed tier step has no column at all and is a **generated** feature by design |
| **D11 / D11b** single-season history | the whole history-shape block is `structural_metadata`; `tm_prior_*` excluded from single |
| **D12** metric definitions | 81 of 81 from the shared inventory |
| **M11** duplicate guard | withdrawn; no further restriction on generated features |
| **the input boundary** | the two-rule form of §3.3 — readable-for-construction versus raw-column-into-the-model. The revision-3 contradiction is resolved |
| **population-dependent features** | the principle of §10.2 is fixed; the resolution of §10.3 is fixed; **the implementation is deferred to measured need** |

## 15.5 What the pilot establishes

| parameter | question |
|---|---|
| the candidate budget, if any | **8** |
| **whether any population-dependent mechanism is needed, and for which primitives** | **7b** |
| whether the historical-objective paragraph helps or causes convergence | **3** |
| Configuration B confirmed against A as a control | **6** |
| runtime at scale, and the realised composition of the approved sample | **9** |
| prompt caching and the cost projection; that `claude-haiku-5-5` resolves | **10** |

---

## Status

| | |
|---|---|
| **blocking the 32 runs** | **the finalised Club Tier infrastructure** (§14.0) — by decision, so that every run starts from the same final approved information base. Also still required: the eight offline tests |
| **not blocking** | the offline pilot stages (§13), which make no API call and generate no feature; D14 (the pilot budget); D10b (club strength); D11b (the stricter single-setting reading) |
| **pending from the classical session** | the Club Tier specification, and the `club_level_*` / `level_*` definitions. **Neither is to be investigated or independently solved here** |
| **the shared infrastructure** | **complete, verified and read-only.** 32 datasets, 370 classical checks + **800 checks from this branch**, 0 failed. Both methodologies read one location |
| **what was read** | the shared enriched layer (read-only), frozen Stage 1 (read-only), Combined Data (read-only), `Values_Transfers_Injuries` (read-only), `METRIC_UNIVERSE_INVENTORY.md`, and the pinned upstream source (read, never executed) |
| **what was written** | only `stage_03_advanced/`. **No shared raw dataset was modified, reconstructed, enriched or duplicated.** Stage 1 was not rebuilt. No classical engineered feature, EDA conclusion, feature group or selection result was inspected |
| **what has not happened** | no implementation, no feature generated, no model trained, no API call, no downstream selection |
