---

## H — Decisions, limitations and reproducibility

### H.1 Corrections made while writing this record

The brief requires that inconsistencies found during documentation be **verified against the
authoritative artefacts, documented, and corrected in the documentation** — not resolved by changing
the research outputs. Four were found. **No research output, selected vector, dataset or approved
configuration was modified.**

| # | what the earlier record said | what the authoritative evidence shows | action |
|---|---|---|---|
| **C1** | MALMAS is *"an anonymous ACL 2026 submission, OpenReview `GQmJkf1fVl`, with a contact address at USTC"* (`MALMAS_TECHNICAL_REVIEW.md` §7.1, written 2026-12-19) | The paper is **published**: Dong, Zheng, Han, Chen, Ruan, Xu, Chen and Chen, ACL 2026, Anthology **`2026.acl-long.503`**; preprint arXiv **2604.20261**. The ACL entry lists code at `github.com/fxdong24/MALMAS`, while the pinned manifest used `github.com/MINE-USTC/MALMAS` | **Corrected in D.1.1.** The original record was accurate on the date it was written and is left unmodified; the paper must cite the published version |
| **C2** | *"Acceptance rate rises sharply with target count — 39.2% at one target, 47.4% at three, 76.7% at ten"* (`METHODOLOGY_RECORD.md` §5, written at **25 of 32** cells complete) | The 76.7% was the one dp cell then finished (`DEF/multi`), which proves to be **the maximum of eight**. The completed eight span **0.188–0.767** and are **not ordered by target count** (GK/single, 6 targets, 0.524 > MID/single, 10 targets, 0.195). The dp objective rate is **45.7%, below market value's 47.4%** | **Corrected in D.5.1.** The underlying mechanism — gain is the mean across targets — remains a real property of the acceptance rule, but the monotone claim does not survive the full grid |
| **C3** | — (not previously stated) | A raw name intersection of the classical and hybrid pools **understates** the overlap in multi-season units, because the two arms name the cutoff season differently (bare name plus named constructions, against a `_s1` suffix). On raw names the shared count is 1,426; normalised it is **2,224**, and classification's apparent Jaccard rises from 0.001 to 0.351 | **Documented in F.4.1.** Both figures are preserved in `T07_pool_nesting.csv`. Any future pool comparison must normalise the slot marker first |
| **C4** | — (a reading hazard, not a record defect) | `reg/REG_*.csv` in the classification arm is the registry of **the final dataset's columns**; its `role == 'candidate'` rows are the **838 selected columns**, not the candidate pool. The candidate pool is in `decide/relevance.csv` (**1,692 rows**). Counting registry rows as candidates understates cA+cB candidates as 838 instead of 1,692 | **Documented here and guarded in `scripts/a04_nesting.py`.** Every table in this record draws classification dimensions from `decide/dims.csv` and `decide/relevance.csv` |

All quantitative tables in this document were regenerated from the authoritative artefacts by the
scripts in [`scripts/`](scripts/) rather than transcribed, and the classical totals reconcile
independently three ways: `dims.csv` + `SELECTION_SUMMARY.csv` give **3,568 → 2,039**; the block
decomposition in `T12` gives **3,568 → 2,039**; and the completion audit in `T01` gives the same.

### H.2 Consolidated register of material methodological decisions

Every decision below was approved before use. **Decisions marked ▲ change which features the method
accepts and must be reported as such in the paper rather than presented as neutral.**

#### Research design

| # | decision | justification | evidence |
|---|---|---|---|
| D1 | Three objectives, with **Classification A and B kept separate** | they differ in outcome window, not merely in labelling; merging would confound the window with the target | A.2–A.3 |
| D2 | **Position-specific units** (GK, DEF, MID, FWD) | the professional metric set is not common across positions; goalkeeping metrics are undefined for outfielders | A.5 |
| D3 | **Two history settings kept separate** | single and multi are disjoint row sets, not nested samples | A.6, B.6 |
| D4 | One **shared feature vector per unit** across its targets | the alternative is a per-target vector, which forecloses multi-task estimation and multiplies the selection burden | C.7, E.4.5 |
| D5 | **Three approaches compared**, with hybrid as the pivot | without the hybrid arm no difference is attributable to generation rather than selection | F.1 |
| D6 | **Development-only selection** in all arms | Test must not inform feature choice | F.6.4, G.11 |

#### Classical feature engineering

| # | decision | justification | evidence |
|---|---|---|---|
| D7 | **Seven measured exclusions** from the raw base | each rejected on a recorded measurement, not on judgement | B.1 |
| D8 | ▲ Four construction families **rejected** | negative empirical results, preserved | B.2 |
| D9 | The **Kendall's-τ duplication correction** | two constructions were near-duplicates of existing inputs | B.2 |
| D10 | ▲ **`mean` substituted for the MV change template** in destination performance | the window mean beat the cutoff on **36 of 36 pairs**, partial +0.35 | B.5 |
| D11 | ▲ **17 approved / 17 excluded** dp constructions | each with a recorded reason | B.5 |
| D12 | **Adaptive reduction** over observed slots, not a fixed depth | lets differently sized histories share one vector | A.6, D.2.6 (M8) |

#### Classical statistical selection

| # | decision | justification | evidence |
|---|---|---|---|
| D13 | ▲ Classification: **2-of-3** at η² 0.0085 / \|ρ\| 0.085 / \|δ\| 0.12495 | a uniform **15% relaxation** of the literature benchmarks; the permutation ratio falls monotonically as the rungs relax (5.35 / **4.23** / 3.33 / 2.23) | C.4, F.6.2 |
| D14 | ▲ Market value: **0.050**, `any` horizon | calibrated on the observed distribution; the curvature test justifies carrying η alongside ρ | C.5 |
| D15 | ▲ Destination performance: **0.100**, `any` target | retained rather than recalibrated; the compounding-permissiveness argument | C.5 |
| D16 | **Three objectives need not share one method** | different target types — unordered classes, a continuous ratio, multi-output performance | C.1 |
| D17 | **Redundancy at \|r\| ≥ 0.90**, five-step retention | step 4 is an ordering device and **explicitly not a significance claim** | C.9 |
| D18 | Categorical: **ordinal → integer code; unordered → screened as one variable, pooled below 10 players, one-hot after survival** | keeps ordinal information on the numeric path and prevents one-hot width inflating the pool | C.8, F.3.2 |
| D19 | **Restricted player-block permutation** as the null | preserves class multiset, within-player pattern and cluster sizes | C.10, F.6.2 |

#### MALMAS

| # | decision | justification | evidence |
|---|---|---|---|
| D20 | **Upstream runs unmodified**; an adapter of six substituted functions | fidelity to the published method rather than a framework inspired by it | D.2.1 |
| D21 | ▲ **Configuration B** as the evaluation baseline (static + slot 1) | Configuration A costs **4.2x–6.1x** per fit; ~481 h against 82.6 h over the grid | D.2.3 |
| D22 | **Latest-season originals, not every historical slot,** enter the pool | the raw slots were generation source material but were never in the baseline any gain was measured against; the generated features already consume the history | D.2.4 |
| D23 | ▲ **200 trees**, not 500 | preserves **83%** of acceptance decisions at ρ = +0.776 for a 3.32x speed-up; **17% of decisions change** | D.4.2 |
| D24 | **5 player-grouped folds**, not 3 | at 3 folds the gain correlation is **−0.744** — the signal inverts | D.4.1 |
| D25 | ▲ **3 rounds**, not 4 | 3 yields **49 of 60** distinct features against 35 at two rounds; round 4 buys ~11 more at **3.1x–6.0x** the price on larger cells | D.4.3 |
| D26 | ▲ **At most 10 candidates per agent-round, no minimum**, agent's own order | agents do **not** write their strongest ideas first (14 of 81 persisted features came after position 10, median gain +0.01015 against +0.00606); resolved by asking agents to self-select rather than by reordering | D.4.4 |
| D27 | ▲ **10,000-row evaluation sample, `market_value/*/multi` only** | halving again saves 10 points more while halving players represented; the ten-target dp cells are **not** sampled | D.4.5 |
| D28 | **`effort=low`** | output tokens are 81% of spend | D.4.6 |
| D29 | **`gain > 0`, no noise-based rejection** | standing constraint, revisited when thin margins emerged and upheld | D.2.2, D.6.3 |
| D30 | **Target-conditioned group means never enter the agent namespace** | upstream injects one — target leakage by construction; avoided **structurally**, not by filtering | D.2.5 (M6) |
| D31 | Duplicate removal by **affine equivalence**, not correlation | a correlation-only pass discarded **22 professionally distinct features** | D.5.3 |

#### LLM SELECT

| # | decision | justification | evidence |
|---|---|---|---|
| D32 | **LLM-Seq excluded** | it is a wrapper; performance information would destroy the comparison. **Cost was not the reason** (~6.8 h, ~$0.81) | E.1.1 |
| D33 | **Features described, not merely named** | the original's names are self-describing; ours are vendor labels and agent identifiers | E.3.1 (A1) |
| D34 | **Rankings returned as indices** | exact lookup, ~half the output tokens | E.4.1 (A2) |
| D35 | **No temperature sent** | Haiku 5.5 rejects it with a 400; the paper's greedy decoding **cannot be reproduced**, and the consequence was measured | E.4.1 (A3), E.4.4 |
| D36 | **5 repetitions** | measured within-feature SD 0.0349 — not deterministic, not pure noise | E.4.4 |
| D37 | **Rank may only promote, never veto** | as a veto Rank reproducibly rejects only **9 of 765**; its self-agreement (0.637) barely exceeds its agreement with Score (0.676) | E.5.2 |
| D38 | ▲ **Rule: mean Score ≥ 0.35 OR top-15 in ≥ 4 of 5** | the analysis **recommended 0.40** (anchored on the pool mean 0.389); **0.35 was approved** to preserve feature diversity. Both are recorded | E.5.3 |
| D39 | **`m ≥ 4`** | the smallest majority a 3-2 bimodal split cannot pass; keeps 8 attacking metrics out of `cA/DEF/single` | E.5.4 |
| D40 | **Three-stage repair** for incomplete rankings, never an append | a byte-identical retry carries no information about the failure; the repair asks the model to place the omitted feature **on merit** | E.4.3 |
| D41 | **Target statistics, gains and downstream performance withheld**, with two guards | the selector must be data-free for the comparison to measure a difference in kind | E.3.2 |

#### Hybrid

| # | decision | justification | evidence |
|---|---|---|---|
| D42 | **Frozen classical selectors imported and called**, not reimplemented | removes implementation drift as an explanation for any difference | F.3.1 |
| D43 | **Nothing added, removed, reordered or recalibrated** | the arm isolates the pool, so the procedure must be held exactly fixed | F.1 |
| D44 | ▲ **Taxonomy rebuilt from definitions**, provenance outranked by definition text | `gtax` cannot read a generated feature and mislabelled **1,165 rows**; provenance is sometimes wrong | F.5 |
| D45 | **30 June cutoff convention** for the two classification objectives | an approximation of at most six months against spans to twenty-five years; an exact league-calendar join would have been a new stage | F.3.2 |
| D46 | **Negative elapsed times set to missing** | a transfer after the cutoff is not negative time | F.3.2 |

### H.3 Limitations

#### H.3.1 Data and availability

1. **Missingness and historical availability.** Pool fill rate is 97.5%–99.8%; 289 of 3,857 candidates
   exceed 5% missing, 122 exceed 20%, 48 exceed 50% and 5 exceed 80%. Coverage below 50% parks a
   candidate with a recorded reason rather than dropping it silently.
2. **Historical depth is uneven.** Coverage of the raw base stops at 2024 for parts of the panel, and
   a multi-season unit's effective depth varies by player. The adaptive-reduction design accommodates
   this but does not remove it.
3. **`club_tier` is retrospective.** The tier window can contain the predicted season. It is carried
   unchanged from the shared enriched layer, is **not repaired**, and every feature derived from it
   inherits the defect. This is a known retrospective variable and must be declared.
4. **`height` differs between the classical and hybrid pools** — complete in one, 96.1% complete in the
   other. The source of the completion lies upstream and was not traced.
5. **One vendor fault is carried**: `Back passes received as GK per 90` is 93.0% exact zero, which is
   why its decile grouping collapses and it is retained in `mv/GK/single` on the correlation ratio
   alone, with an explicit stability caveat in the selection log.

#### H.3.2 Sample size

6. **Goalkeepers are the binding constraint.** Populations run from 110 rows (`cA/GK/single`). Under
   permuted labels **40.5% of goalkeeper candidates still pass the relevance screen** against 6.6% for
   outfield, and the observed-to-null ratio is **1.87 against 17.41**. Goalkeeper retention is high in
   every arm (G.3) and is substantially a small-sample artefact.
7. **The LLM SELECT sample-size floor is tight**: a minimum of **3.9 observations per selected
   feature** at the approved 0.35, with **8 units below 10**, against 4.8 and 6 units at the
   recommended 0.40. This transfers downstream as a regularisation requirement.

#### H.3.3 Design and inference

8. **Repeated observations.** Players contribute 1.62–3.33 rows in the multi cells. This is handled by
   player-grouped folds in MALMAS and by player-block permutation in the classification null, but any
   unadjusted statistic over these rows treats correlated observations as independent.
9. **Multi-target selection.** A shared vector retained on an `any`-target rule means a feature may be
   carried for a single target. The dp threshold argument in C.5 addresses this explicitly, but the
   consequence remains: **relevance to the vector is not relevance to each target.**
10. **Candidate-pool composition differs between arms** and the classical and hybrid pools are not
    nested in any of the 32 units (F.4). Classical-versus-hybrid is a comparison of designs.
11. **The LLM selector may reward description quality.** Generated features arrive with purposeful
    LLM-authored interpretations; approved originals arrive as vendor labels. This confound is
    consistent with the +11.4-point generated-feature preference in G.5 and **cannot be separated from
    genuine feature quality without downstream evaluation.**
12. **Population-dependent generated features.** Some generated constructions involve
    population-relative quantities and are specific to the development population of their own cell.
    The 5 confirmed cases in `cB/MID/multi` must take their pooled statistics from Development, never
    from Test.
13. **LLM scoring and ranking limitations.** Greedy decoding is unreproducible (D35); Rank is
    unreliable as a ranking (0.637, degrading with candidate count) and can omit indices while
    enumerating; the threshold is anchored but not determined by the data, since the score
    distribution has no elbow.
14. **MALMAS acceptance margins can be very thin** (+0.00027) and no noise-based rejection is applied.
15. **The memory ablation cannot be reproduced** from the published MALMAS code: `main_demo/ablations.py`
    is documented in the README but absent from the repository at the pinned commit.
16. **MALMAS provenance is not always self-consistent** (`log1p_short_pass_failure` records
    `source_columns: age` while computing from a passing metric), which is why the taxonomy prefers
    definition text.
17. **The rebuilt taxonomy is a reading of definitions, not a registry.** It agrees with `gtax` on all
    1,725 rows where `gtax` applies, but the generated layer's category assignment rests on
    interpretation. The evidence basis for every feature is recorded so it can be re-judged.

#### H.3.4 Development / Test materialisation status

> **This is the limitation most likely to be misread, and the brief requires it stated plainly:
> Development-only matrices are not Test-ready datasets.**

18. **Feature definition and selection are complete for all 32 units of all three approaches
    (96 of 96 cells).** Final vectors, computed datasets and aligned targets are preserved and
    identifiable for every one.
19. **The classical arm's datasets carry both splits.** The innovative and hybrid arms are
    **Development-only in all four objectives.**

| objective | source rows | development | test |
|---|---:|---:|---:|
| classification_A | 8,404 | 6,856 | 1,548 |
| classification_B | 9,712 | 7,887 | 1,825 |
| destination_performance | 92,902 | 74,082 | 18,820 |
| market_value | 261,743 | 209,491 | 52,252 |

> **74,445 Test rows of 372,761 carry no generated-feature value.**

20. **What remains is materialisation, not selection.** Test values are obtained by running the frozen
    feature definitions with **development-fitted transformations**, with population-dependent
    constructions taking their statistics from the Development frame. No feature is re-chosen, no
    threshold re-evaluated and no model trained. Until that step is run, **the innovative and hybrid
    arms cannot be evaluated downstream.**

#### H.3.5 What this stage does not establish

21. **No predictive claim of any kind.** No downstream model has been trained. Retention, statistical
    relevance and LLM-assessed usefulness are **not** evidence of predictive contribution, and a
    feature rejected by both selectors is not thereby shown to be useless.

### H.4 Reproducibility

#### H.4.1 Authoritative sources, by objective

| objective | specification | selection methodology | authoritative dimensions | selected vectors and data |
|---|---|---|---|---|
| classification A and B | `career_classification/AUTHORITATIVE_FINAL_SPECIFICATION.md`, `eda_single_season/SPEC_SINGLE_SEASON.md`, `historical/SPEC_HISTORICAL.md` | `feature_selection/final/METHODOLOGY.md` | `feature_selection/final/decide/dims.csv`, `decide/relevance.csv` | `feature_selection/final/data/`, `reg/REG_*.csv` |
| market value | `market_value/OBJECTIVE.md`, `market_value/final/SPEC_FINAL.md` | `market_value/final/selection/METHODOLOGY.md`, `THRESHOLD_SENSITIVITY.md`, `SENSITIVITY_FULL.md` | `selection/selected/SELECTION_SUMMARY.csv`, `SELECTION_LOG.txt` | `selection/selected/data/`, `registry/SELREG_mv_*.csv` |
| destination performance | `destination_performance/README.md`, `final/SPEC_FINAL_MULTI.md`, `final/decisions/CONSTRUCTION_DECISIONS.csv` | `destination_performance/selection/METHODOLOGY.md` | `selection/selected/SELECTION_SUMMARY.csv` | `selection/selected/*_selected.txt`, `selection/data/` |
| shared raw layer | `stage_01_data_construction/STAGE_01_REPORT.md`, `scripts/s05_classification_a.py`, `s08_classification_b.py` | — | — | — |

#### H.4.2 MALMAS

| | |
|---|---|
| source manifest, digests, licence position | `stage_03_advanced/reference/MALMAS_SOURCE_MANIFEST.md` |
| configuration selection, pilots, corrections | `stage_03_advanced/METHODOLOGY_RECORD.md` |
| deviations M1–M10, T1–T5 | `stage_03_advanced/implementation/IMPLEMENTATION_NOTES.md` §3.1 |
| technical review and licence | `stage_03_advanced/MALMAS_TECHNICAL_REVIEW.md` §7.1 |
| production registry, per-cell runs | `stage_03_advanced/outputs/REGISTRY.csv`, `outputs/malmas/<code>/<unit>/` |
| pinned commit | `241c40578e659a3cc9100ec733e750db45dfc2ed` (2026-04-23) |

Each cell preserves its configuration, per-round checkpoints, append-only `api_calls.jsonl`, **every
candidate whether accepted or not**, the executable module for each feature, and `COMPLETE.json` with
a per-artefact SHA-256. **Do not modify `runs/` or `outputs/malmas/`.**

#### H.4.3 LLM SELECT

| | |
|---|---|
| methodology and execution | `stage_03_advanced/LLM_SELECT_METHODOLOGY.md` |
| the sensitivity grid and the rule | `stage_03_advanced/LLM_SELECT_SENSITIVITY_ANALYSIS.md` (§8 recommendation, §11 outcome) |
| results and final selection | `stage_03_advanced/LLM_SELECT_RESULTS_ANALYSIS.md`, `FINAL_SELECTION_REPORT.md` |
| pool audit, dp preparation | `stage_03_advanced/LLM_SELECT_POOL_AUDIT.md`, `DP_LLM_SELECT_PREPARATION.md` |
| pool construction (authoritative) | `outputs/selection/llm_select/candidate_summary.csv`, `candidate_summary_dp.csv` |
| per-unit stability | `outputs/selection/llm_select/LLM_SELECT_SUMMARY.csv`, `_dp.csv` |
| final vectors and data | `outputs/selection/llm_select/final/<code>/<unit>/`, `data/<code>/<unit>/` |

Reproduction sequence (offline mode makes no API call and cannot spend):

```
python -X utf8 -I -W ignore build_candidate_datasets.py
python -X utf8 -I -W ignore build_descriptions.py
python -X utf8 -I -W ignore llm_select_run.py --mode offline
python -X utf8 -I -W ignore llm_select_run.py --mode pilot --then-full
python -X utf8 -I -W ignore llm_select_aggregate.py
```

#### H.4.4 Hybrid

| | |
|---|---|
| methodology, validation, limitations | `hybrid/docs/HYBRID_METHODOLOGY_AND_LIMITATIONS.md` |
| results | `hybrid/docs/HYBRID_SELECTION_RESULTS.md`, `DP_HYBRID_SELECTION_RESULTS.md` |
| representations | `hybrid/docs/CATEGORICAL_DATETIME_TREATMENT.md` |
| Development/Test position and the materialisation procedure | `hybrid/docs/DEV_TEST_AND_VALIDATION.md` §1 |
| approved plan | `hybrid/docs/HYBRID_SELECTION_PLAN.md` |
| pooled results | `hybrid/out/HYBRID_SUMMARY.csv`, `HYBRID_SELECTED_FEATURES.csv`, `HYBRID_RELEVANCE.csv`, `HYBRID_REDUNDANCY.csv` |
| taxonomy | `hybrid/out/TAXONOMY_v2_assignments.csv`, `TAXONOMY_dp_assignments.csv`, `CATEGORY_DETAIL_v2.csv` |
| validation | `hybrid/out/VALIDATION_*`, `AUDIT_summary_vs_artefacts.csv` |
| preservation | `hybrid/out/HYBRID_FREEZE_MANIFEST.json` (360/360, 239 checksums) |
| implementation | `hybrid/impl/hprep.py`, `hrun.py`, `hmain.py`, `hvalidate.py`, `hnull_complete.py`, `hmv_repro.py`, `htaxon.py`, `hcat2.py`, `haudit.py`, `hfreeze.py`, and the dp series `hdp_select.py`, `hdp_repro.py`, `hdp_selreport.py`, `hdp_validate.py` |

**Standing hazard:** `s04_select.py` executes its whole pipeline at import time. **Never import it** —
doing so overwrites the classical destination-performance arm's own evidence and data. Call
`gsel.select` directly.

#### H.4.5 This document

| | |
|---|---|
| document parts | `feature_engineering_research/parts/` |
| generated tables | `feature_engineering_research/tables/T01`–`T12` |
| generator scripts | `feature_engineering_research/scripts/a01_audit.py`, `a02_malmas.py`, `a03_compare.py`, `a04_nesting.py`, `a05_taxonomy.py`, `a06_classical_blocks.py`, `a07_appendices.py` |
| **verification** | `scripts/a08_verify.py` — re-checks 67 headline quantities against the tables and the tables against each other. **67 checks, 67 passed, 0 failed** |
| table and appendix index, with provenance | `feature_engineering_research/TABLES_AND_APPENDICES.md` |
| appendices and inventories | `feature_engineering_research/appendices/` |

Every script is standalone, resolves its own paths from its location, and reads only the authoritative
artefacts. Run with `python -X utf8 -I -W ignore <script>`; because `-I` isolates `sys.path`, each
entry point inserts its own directory.

#### H.4.6 Environment and credentials

Python invoked as `python -X utf8 -I -W ignore`. The MALMAS and LLM SELECT runs read their key from
**`MALMAS_ANTHROPIC_API_KEY`** or a hidden prompt, pass it explicitly to one client, scrub it from
`os.environ` once read so no child process inherits it, override `__repr__`, and record only a
non-reversible SHA-256 fingerprint. **`ANTHROPIC_API_KEY` is never read, written or set**, so the
development environment's own authentication and billing are untouched. The key appears in no source
file, configuration, log, manifest or artefact.
