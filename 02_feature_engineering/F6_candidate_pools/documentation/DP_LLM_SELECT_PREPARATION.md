# LLM SELECT — Stage 2: Destination Club Performance Prediction

**Prepared 2026-12-23. Implementation complete and verified offline. No API call has been made.**

Stage 1 — `classification_A`, `classification_B`, `market_value`, 24 units — is **closed**:
the rule was approved 2026-12-23, applied, materialised and reported
(`FINAL_SELECTION_REPORT.md`, `LLM_SELECT_SENSITIVITY_ANALYSIS.md`).

Stage 2 is `destination_performance`, **8 units** (4 positions × 2 history settings). It uses the
same pipeline, the same methodology and the **same approved rule**:

> Retain a feature if its mean LLM-Score is at least **0.35**, OR if it appears in the
> **top 15 in at least 4 of the 5** independent LLM-Rank repetitions.

The rule is applied *as approved*. No sensitivity analysis is run for stage 2 and no threshold is
re-derived: the threshold was chosen on stage-1 evidence and re-opening it per objective would make
the selection objective-adaptive, which is not what was approved.

---

## 1. Stage separation — how stage 1 is protected

The two stages share one pipeline and must not share one output file. A new module,
`implementation/selection_scope.py`, defines what each stage owns.

| | scope `completed` (stage 1) | scope `dp` (stage 2) |
|---|---|---|
| objectives | classification_A, _B, market_value | destination_performance |
| objective codes it may write | `cA/` `cB/` `mv/` | `dp/` |
| units | 24 | 8 |
| pooled artefact suffix | *(none)* | `_dp` |
| figures to reproduce | `EXPECT` = 1619 / 914 / 705 / 7 / 24 | none — the rule is applied as approved |

Every script takes `--scope`, **defaulting to `completed`**, so running any stage-1 script with no
arguments still reproduces stage 1 exactly. `SCOPE.assert_writable` is called before every write:

```
  PASS blocked -> scope 'dp' may not write to .../final/mv/MID_m
  PASS blocked -> scope 'dp' may not write to .../data/cA/GK_s
  PASS allowed -> .../final/dp/DEF_m
  PASS stage 1 is blocked from writing into dp/
```

**Stage-1 regression, re-run after every change in this document:**

```
  REPRODUCTION CHECK against the sensitivity analysis
    total      expected  1619   got  1619   OK
    orig       expected   914   got   914   OK
    gen        expected   705   got   705   OK
    rank_only  expected     7   got     7   OK
    units      expected    24   got    24   OK
  FINAL_SELECTED_FEATURES.csv          1619 rows
  FINAL_SELECTED_FEATURES_APPENDIX.md  1798 lines
  by clause: {'score': 1354, 'both': 258, 'rank': 7}
```

Identical to the figures reported when stage 1 closed. Stage-1 inputs carry their original
timestamps: `data/cA|cB|mv` 2026-12-22 20:28, `results/cA|cB|mv` 2026-12-23 01:05,
`outputs/malmas/` 2026-12-23 01:15 — none touched by this work.

---

## 2. The candidate pool — the correct evaluation baseline

The pool is **Configuration B originals + the materialised MALMAS-generated features**, exactly as
in stage 1. The raw S2–S5 slot columns are **not** candidates: they were source material for
generation and were never part of MALMAS's own evaluation baseline, which
`runner.configuration_b_columns` restricts to *static columns plus slot 1 only*.

This matters more for stage 2 than it looked: the shared layer gives `destination_performance`
up to 444 predictive inputs at depth 5, of which the evaluation baseline is **92**.

| unit | spec inputs | **Configuration B originals** |
|---|---:|---:|
| GK/single | 35 | **35** |
| GK/multi | 189 | **41** |
| DEF/single | 86 | **86** |
| DEF/multi | 444 | **92** |
| MID/single | 86 | **86** |
| MID/multi | 444 | **92** |
| FWD/single | 83 | **83** |
| FWD/multi | 429 | **89** |

Built for the two units MALMAS has already exported:

```
                              unit  orig  gen  combined  d_oo  d_gg  d_og  removed  candidates
 destination_performance/DEF/multi    92  119       211     0    33     0       33         178
destination_performance/DEF/single    86   36       122     0     7     0        7         115
```

### Duplicate removal — verified, not assumed

`dedupe()` is unchanged. It narrows the search to components at |r| > 0.999, then partitions each
component into **affine-equivalence classes** and keeps one representative per class. A feature that
merely correlates highly but carries residual variance of its own stays in the pool: a within-tier
z-score, a volume-gated percentage and a raw metric are different professional quantities.

For the two dp units: **all 40 removals are `gen`–`gen`**, zero `orig`–`orig`, zero spanning. No
original was displaced by a generated feature, and no professionally distinct quantity was discarded
— every removal is recorded with its `affine_resid_rel` and reason in
`data/dp/*/duplicates_removed.csv`. The 28 % within-generated duplication in DEF/multi (33 of 119)
is higher than stage 1's typical rate and is worth a line in the write-up: the agents converged on
several exact rescalings of the same history summary.

### Materialised, with aligned targets

`data/dp/<POS>_<set>/` now holds `candidates.parquet`, `targets.parquet`, `candidates.csv`,
`duplicates_removed.csv`, `descriptions.csv`. Targets sit in a **separate file** and never beside
the candidates. Row-for-row identity alignment on `obs_id`/`pid` is asserted per unit, and
`targets.parquet` is byte-identical to the source.

---

## 3. What is genuinely objective-specific

### 3.1 The targets are a set, and relevance is judged jointly

`destination_performance` has **6 targets for GK and 10 for each outfield position** — not one
label and not three horizons of one quantity. The approved instruction is one shared feature vector
per position and history setting, so the task is stated jointly and the outcome set is **read from
the cell's own specification**, never hand-typed:

```
TASK
Predict how a footballer will perform AFTER TRANSFERRING TO A NEW CLUB. The prediction is made at
the moment of the move, before the player has played a single match for the destination club. The
outcome is the player's own on-pitch output in the destination spell, measured as this set of
per-90 and percentage metrics:

  - Accurate passes, %
  - Progressive passes per 90
  ... (10 for DEF/MID/FWD, 6 for GK)

A SINGLE feature set must serve ALL of these outcome metrics together. Judge each candidate on how
useful it is likely to be across the whole set, not for any one metric on its own.
```

The `y_` column prefix is stripped before anything reaches a prompt. **The prediction task is what
LLM-Select requires the method to state; the column name is data.** The aggregation is unchanged —
one LLM-Score per feature per unit, Borda within LLM-Rank only — so one shared vector per unit falls
out of the existing machinery with no change to it.

### 3.2 A row is a transfer, not a player-season

The generic `SETTING` text would have misdescribed the unit of observation, so stage 2 uses its own:

- **single** — "Each row is one completed transfer. The features describe the player and their
  circumstances in the single season immediately before the move; no earlier career history is
  available in this setting."
- **multi** — "Each row is one completed transfer, with between two and five consecutive prior
  seasons of the player's record before the move. Features ending in `_s1` are measured in the season
  immediately before the move; features without a season suffix either summarise the available
  history, however deep it is, or describe the move itself."

### 3.3 Three inputs stage 1 does not have

The shared layer v3.1 registers the **known destination environment** as candidate inputs for this
objective only. Descriptions were authored from the shared specification and the club-tier
methodology, not invented:

| column | description given to the selector |
|---|---|
| `tier_d` | League tier of the competition the player is transferring **into**, 1 (strongest) to 8. Known on the day of the move. |
| `club_tier_d` | Strength tier of the **destination** club, 1 (strongest) to 4, from the club-tier resource. Known at the move, **but the tier window is centred on the destination season, so it is a retrospective measure of that club over a period that includes the season being predicted.** |
| `mv_pre_transfer_eur` | Transfermarkt market value recorded immediately before the transfer, in euros. |

**The Club Tier retrospective limitation is preserved and stated inside the description itself**, so
the selector judges `club_tier_d` as it really is rather than as a clean pre-move fact. This is the
sharpest form of the limitation anywhere in the study: for `club_tier_d` the window *contains* the
predicted season. `tier_d` is unaffected — a division is known on the day of the move. Documented,
not resolved, per `club_tier/CLUB_TIER_METHODOLOGY.md` §8.

Description coverage for the two built units is complete — **142 metric dictionary + 36 authored
context + 115 run provenance = 293 of 293**, zero generic fallbacks.

### 3.4 A larger leakage surface, so a stronger guard

Stage-1 objectives carry one or three target columns. `destination_performance` carries its target
set **plus a 42-column prohibited block** of destination outcome-period fields (`minutes_d`,
`matches_d`, `dst_*`, `pos_primary_d`, …) in the same schema. Two guards were added:

1. **Structural** — `assert_no_outcome_columns` in `build_candidate_datasets.py` refuses to build if
   any candidate column *is* a target or a prohibited column. It passed for both dp units.
2. **Textual** — `assert_data_free` now also checks each prompt against the **cell's own** declared
   target and prohibited column names, instead of stage 1's literal `final_class|y_[123]`.

Only names containing an underscore enter the textual guard. The prohibited block includes the bare
word `weight`, and rejecting every description that says "weighted" would repeat the earlier
word-level guard's failure of discarding legitimate football prose. Bare words remain caught
structurally. Verified both ways:

```
  PASS  a target column rejected ('y_Accurate passes, %')
  PASS  a prohibited destination-outcome column rejected ('minutes_d')
  PASS  ordinary football prose ("minutes ... weighted by the strength of the competition") is NOT rejected
```

---

## 4. Verification performed — all offline, zero spend

| check | result |
|---|---|
| stage-1 selection still reproduces `EXPECT` | 1619 / 914 / 705 / 7 / 24 — **OK** |
| stage-1 report still identical | 1,619 rows, 1,798 lines, `{'score': 1354, 'both': 258, 'rank': 7}` |
| stage-1 prompt headers unchanged | verified verbatim |
| stage-1 planned call count unchanged | 14,450 score + 120 rank = **14,570**, the figure actually run |
| dp candidate datasets build | 2 of 2 exported units, 293 candidates |
| no candidate is a target or prohibited column | **pass**, both units |
| dp descriptions complete | 293 of 293, zero generic fallbacks |
| every dp prompt the full run would send | **295 built and accepted** by the data-free guard |
| planted-leak negative test | guard fires on a target column and on `minutes_d` |
| full dp run end-to-end, offline mock | 1,495 calls, 10 of 10 rankings **complete** |
| dp aggregation | 293 features over 2 units |
| dp selection + materialisation (rehearsal) | 2 units written to `final/_offline/` |
| dp consolidated report (rehearsal) | 258 rows, appendix 283 lines, definitions present for all |
| write guard across stages | blocked in both directions |

The offline rehearsal writes under `final/_offline/` and reads tagged repetition files, so it can
never be mistaken for, or overwrite, a real selection. **Retention figures from the rehearsal are
meaningless** — the mock returns uniform random scores. It proves the plumbing, not the selection.

One result from the rehearsal is real and worth keeping: **all 10 rankings completed**, every one via
the three-stage constrained repair. The mock deliberately drops indices to reproduce the live pilot
failure, so this exercises the retry and the repair on a **178-name ordering** — longer than anything
stage 1 asked for.

---

## 5. Scale, cost and the one risk worth naming

Stage 1 actually cost **$2.1487 over 14,623 calls in 62 minutes** ($0.000147/call).

| unit | orig | gen | dup | candidates | basis |
|---|---:|---:|---:|---:|---|
| DEF/multi | 92 | 119 | 33 | **178** | actual |
| DEF/single | 86 | 36 | 7 | **115** | actual |
| FWD/multi | 89 | 60 | 17 | 132 | projected |
| FWD/single | 83 | 84 | 16 | 151 | projected |
| GK/multi | 41 | 62 | 17 | 86 | projected |
| GK/single | 35 | 38 | 7 | 66 | projected |
| MID/multi | 92 | 76 | 21 | 147 | projected |
| MID/single | 86 | 54 | 10 | 130 | projected |

Projections use the median stage-1 generated count for that position and setting with the dp DEF
duplicate rate; the six unexported units could land well outside them.

**Projected: ~1,005 candidates → ~5,025 score calls + 40 rank calls ≈ 5,065 calls ≈ $0.74,
roughly 20–25 minutes.** About one third of stage 1.

**The one risk: DEF/multi's 178-candidate ranking is the longest single prompt in the whole study.**
Stage 1's longest was 167 (`market_value/MID/multi`) and that is the ordering Haiku came back short
on in the live pilot. The ranking prompt is ~51,400 characters (~12,900 input tokens) and needs
~625 output tokens against a `max_rank_tokens` of 8,000 — no truncation risk. The three escalating
stages handle incompleteness and refuse to append anything on merit-free grounds, and
`llm_select_aggregate.py` gives an incomplete ranking **zero** Borda points rather than penalising
the features it omitted. The stage-2 pilot therefore ranks the **largest** unit in full, as stage 1's
did.

### A welcome difference: stage 2 is data-rich

Stage 1's binding constraint was statistical headroom — `classification_A/GK/single` ended at
**3.9 observations per feature** and eight units fell below 10, making regularisation a requirement.
Stage 2 is not in that position: DEF/multi has 21,763 rows against 178 candidates (**122 obs per
candidate before any selection**) and DEF/single 5,807 against 115 (50). The thin units will be the
GK pair, and even those are projected far above stage 1's floor.

### And the targets are essentially complete

Unlike market value's forward horizons, destination targets are observed almost everywhere:
DEF/multi **21,763 of 21,763 on all ten**; DEF/single 5,807 of 5,807 on nine and 5,806 on
`Aerial duels won, %` — **one row**. There is no right-censoring problem here. Per-target observed
counts are recorded per unit regardless, so training drops rows per target rather than per unit.

---

## 6. What is still blocked, and the exact sequence to run

MALMAS has exported **2 of 8** dp units (DEF/multi, DEF/single) and is currently generating
`destination_performance/MID/single`. Nothing in this preparation touched `runs/`,
`outputs/malmas/` or the live process.

`apply_selection.py --scope dp` **refuses to run** while any unit is missing:

```
assert not missing, 'scope dp is not complete: MALMAS has not exported ...'
```

so a partial stage cannot be mistaken for a finished one. On your confirmation that MALMAS has
finished:

```bash
# 1. curate the newly completed cells into outputs/malmas/ and REGISTRY.csv
python -X utf8 -I -W ignore implementation/export_for_selection.py

# 2. candidate pools for all 8 units  (no API calls)
python -X utf8 -I -W ignore implementation/build_candidate_datasets.py --scope dp

# 3. descriptions for every candidate      (no API calls)
python -X utf8 -I -W ignore implementation/build_descriptions.py --scope dp

# 4. offline rehearsal of the whole chain  (no API calls, proves the plumbing on all 8 units)
python -X utf8 -I -W ignore implementation/llm_select_run.py --mode offline --scope dp
python -X utf8 -I -W ignore implementation/llm_select_aggregate.py --tag offline_ --scope dp

#    --- everything above is free; everything below bills the dedicated key ---

# 5. pilot gate: 2 units, score slices + FULL rankings including the largest unit
python -X utf8 -I -W ignore implementation/llm_select_run.py --mode pilot --scope dp

# 6. the study: 5 LLM-Score + 5 LLM-Rank repetitions, Haiku only, no LLM-Seq
python -X utf8 -I -W ignore implementation/llm_select_run.py --mode full --scope dp

# 7. aggregate, apply the approved rule, materialise, report
python -X utf8 -I -W ignore implementation/llm_select_aggregate.py --scope dp
python -X utf8 -I -W ignore implementation/apply_selection.py --scope dp
python -X utf8 -I -W ignore implementation/build_selection_report.py --scope dp
```

Steps 1–4 are free and can run the moment MALMAS finishes. **Steps 5–7 bill the dedicated
`MALMAS_ANTHROPIC_API_KEY` and will not be started without your explicit go-ahead.**

Outputs land at `outputs/selection/llm_select/`: `data/dp/`, `results/dp/`, `final/dp/`,
`candidate_summary_dp.csv`, `FEATURE_DEFINITIONS_dp.csv`, `LLM_SELECT_RESULTS_dp.csv`,
`FINAL_DATASET_SUMMARY_dp.csv`, `FINAL_SELECTED_FEATURES_dp.csv`,
`FINAL_SELECTED_FEATURES_APPENDIX_dp.md`, `SELECTION_MANIFEST_dp.json`.

---

## 7. Methodological constraints carried forward unchanged

Haiku only · 5 LLM-Score + 5 LLM-Rank repetitions · **no LLM-Seq** · Borda **within LLM-Rank only**,
no cross-method aggregation · no stopping rule and no fixed *k* · the selector is **data-free**
(section 10.2): no observation, target value, gain, correlation or model metric reaches any prompt ·
descriptions instead of bare names (section 10.1 adaptation A1) · rankings returned as indices (A2) ·
no temperature sent (A3) · thresholds never derived from the classical arm · no correlation pruning
at 0.90 · no noise-based candidate rejection · positions and history settings kept separate ·
MALMAS artefacts under `runs/` and `outputs/malmas/` never modified · the API key never requested,
printed, hardcoded or written to any artefact.

---

# 8. READINESS — all eight units constructed and validated (2026-12-23)

MALMAS production closed at 32 of 32 cells. The eight destination_performance
units are exported, and this stage is now built and validated end to end on all
of them. **No paid API call has been made.**

## 8.1 Independent verification of the MALMAS deliverable

Counted from the materialised `features.parquet` files, not from the registry:

| unit | rows | generated | provenance rows | identity rows | obs_id unique |
|---|---|---|---|---|---|
| DEF_m | 21,763 | 119 | 119 | 119 | yes |
| DEF_s | 5,807 | 36 | 36 | 36 | yes |
| FWD_m | 15,842 | 78 | 78 | 78 | yes |
| FWD_s | 4,507 | 52 | 52 | 52 | yes |
| GK_m | 3,461 | 23 | 23 | 23 | yes |
| GK_s | 1,150 | 63 | 63 | 63 | yes |
| MID_m | 17,006 | 106 | 106 | 106 | yes |
| MID_s | 4,546 | 27 | 27 | 27 | yes |
| **total** | | **504** | **504** | **504** | |

`COMPLETE.json -> facts.provenance_features` reports a SMALLER number per unit
(66, 31, 54, 42, 19, 51, 59, 19 = 341). This is not a shortfall: that field
counts only the entries whose `provenance_source == 'run_provenance'`. The
remaining 163 are `candidate_record` (provenance recovered from the candidate
log) and `disambiguated_duplicate` (22 features that two agents proposed under
the same name, renamed with an agent/hash suffix to keep them distinct). All
504 are materialised with a full provenance row.

## 8.2 Candidate pools — the exact counts requested

| unit | original (Config B) | generated | combined | duplicates removed | **candidates** |
|---|---|---|---|---|---|
| GK / single | 35 | 63 | 98 | 18 | **80** |
| GK / multi | 41 | 23 | 64 | 5 | **59** |
| DEF / single | 86 | 36 | 122 | 7 | **115** |
| DEF / multi | 92 | 119 | 211 | 33 | **178** |
| MID / single | 86 | 27 | 113 | 10 | **103** |
| MID / multi | 92 | 106 | 198 | 32 | **166** |
| FWD / single | 83 | 52 | 135 | 17 | **118** |
| FWD / multi | 89 | 78 | 167 | 19 | **148** |
| **total** | **604** | **504** | **1,108** | **141** | **967** |

Final pool: 604 original + 363 surviving generated = 967.

## 8.3 Duplicate removal — genuine restatements only

All 141 removals: |r| = 1.000000 exactly, affine residual <= 5.4e-07.
79 bit-identical, 62 exact rescalings. **No feature was removed for being
merely highly correlated** — the minimum |r| among removals is 1.000000.

By kind: gen-gen 140, orig-gen 1, **orig-orig 0**.

The single orig-gen removal is MID/multi `xA_per90_level_adjusted_s1`, dropped
in favour of the original `xA per 90_s1`. Despite its name the generated
feature is an exact affine function of the raw metric within this unit, so the
"level adjustment" carries no information here. The ORIGINAL was kept.

## 8.4 Representation, alignment and eligibility

* **Observation** — one row per completed transfer; `obs_id` unique in every
  unit; candidate and target frames row-for-row aligned on `obs_id` (verified
  positionally, not by join) in all 8 units.
* **Targets** — GK 6, outfield 10. Present and aligned; targets byte-identical
  to source.
* **Definitions** — 967 of 967 described, **0 generic fallbacks**
  (363 run_provenance, 462 metric dictionary, 142 authored context).
* **Categorical features** — 35 non-numeric candidates: `foot`, `pos_primary`,
  the generated `*_band` ordinals, and 8 `datetime64` columns
  (`tm_prior_max_fee_date_s1`, `tm_prior_last_paid_date_s1`). Selection is
  data-free so these are judged from their descriptions; **the two date columns
  must be encoded (e.g. days before cutoff) at modelling time — they cannot be
  fed to an estimator as datetimes.**
* **Temporal eligibility** — every original candidate is a Configuration B
  column; **0** raw `_s2`.. `_s5` slot columns among the originals.
  `expected_goal_contribution_change_s1_vs_s2` matches that name pattern but is
  a MALMAS-generated year-on-year change that reads s1 and s2 internally and
  emits one value, which is what the multi setting exists for.
* **Leakage** — 0 candidates are targets or prohibited outcome columns, in all
  8 units.

## 8.5 High missingness is structural, not defective

14 candidates exceed 50% missing. Every one is "not applicable" rather than
"unknown": `tm_prior_*_date` and the fee-ratio features derived from them are
null when the player never had a paid transfer (66-80%); `Penalty conversion, %`
is null when no penalties were taken; `injury_concentration_ratio` (GK/single,
91.8%) is null when there were no injuries. No candidate is all-NaN or
constant in any unit.

## 8.6 Offline validation performed

| check | result |
|---|---|
| prompts built and accepted by the data-free guard | **975** (967 score + 8 rank) |
| guard negative test | rejects a planted target and a planted prohibited column; does NOT reject ordinary prose ("minutes", "weighted") |
| longest ranking prompt | DEF/multi, 178 names, 51,429 chars, ~12.9k input / ~625 output tok vs `max_rank_tokens` 8,000 |
| offline full run, 8 units | 5/5 score reps per unit, 0 errors; 40/40 rankings complete |
| offline aggregate | 967 features, 5 score + 5 rank reps each |
| pilot gate (`--dry`) | **PASSED** — including "ranking is a permutation (178 distinct)" |
| stage-1 regression | 1619 / 914 / 705 / 7 / 24 all OK, unchanged |

The offline retention figure (850 of 967) comes from uniform random mock
scores and is **meaningless**; it proves only that the chain runs.

## 8.7 Cost and runtime, calibrated from stage 1

Stage 1 actually spent **$2.148677** over 14,623 calls (8,980,254 input /
2,501,304 output tokens) in 62.2 min. That reproduces exactly at $0.10/MTok
input and $0.50/MTok output, and gives 0.2552 s/call at 8 workers.

| run | calls | input tok | output tok | cost | runtime |
|---|---|---|---|---|---|
| pilot | 50 | ~58k | ~10k | **~$0.01** | **<1 min** |
| full | 4,875 (+retries ~4,892) | ~3.95M | ~0.84M | **~$0.81** | **~21 min** |

Default caps (pilot $0.50/400 calls; full $6.00/20,000 calls) leave ample
headroom.

## 8.8 Execution commands (PowerShell)

Run from `stage_03_advanced`. The key is read from `MALMAS_ANTHROPIC_API_KEY`
or prompted for; it is never written to any artefact.

```powershell
# 1. short live pilot  (~$0.01, <1 min) - 12 scored features per unit,
#    but the FULL 178-name ranking
python -X utf8 -I -W ignore implementation\llm_select_run.py --mode pilot --scope dp

# 2. full study  (~$0.81, ~21 min) - only after the pilot gate passes
python -X utf8 -I -W ignore implementation\llm_select_run.py --mode full --scope dp

# 3. aggregate, apply the approved rule, materialise, report  (free)
python -X utf8 -I -W ignore implementation\llm_select_aggregate.py --scope dp
python -X utf8 -I -W ignore implementation\apply_selection.py --scope dp
python -X utf8 -I -W ignore implementation\build_selection_report.py --scope dp
```

Steps 1 and 2 can be combined so the key is entered once:

```powershell
python -X utf8 -I -W ignore implementation\llm_select_run.py --mode pilot --scope dp --then-full
```

`export_for_selection.py` is deliberately NOT re-run: it `rmtree`s and rewrites
every cell's `defs/`, and the registry already records all 32 cells as
exported. Re-running it would rewrite stage-1 artefacts for no gain.

Selection rule unchanged: **mean Score >= 0.35 OR Top 15 in at least 4 of 5
Rank repetitions**, applied per unit, one shared feature vector per position
and history setting. Haiku only, 5 + 5 repetitions, no LLM-Seq, Borda within
LLM-Rank only.
