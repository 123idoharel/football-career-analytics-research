# Classical Feature Engineering — Career Classification
## Preliminary Methodological Investigation

**Stage 2, classical branch. Objective family: career classification (Versions A and B).**
**Status: investigation and planning only. No EDA, no feature construction, no selection, no model
training, no API call was performed. Nothing outside this directory was created or modified.**

Binding specification: `feature_engineering/FEATURE_ENGINEERING_REVIEW.md` (revision 10).
Data: the frozen Stage 1 datasets, read-only
(`feature_engineering/stage_01_data_construction/`, `STAGE_01_FINAL_STATUS.md`).

> **Superseded in three places by `RAW_INFORMATION_BASE_AND_PRINCIPLES.md`.** That document settles the
> three decisions raised in Part 7 below, adds the historical-transfer, injury and sub-position blocks
> to the raw base, and records the measured finding that `Contract expires` and `On loan` are an
> export-time snapshot and therefore inadmissible. Part 6's research plan stands, with Rounds 2 and 4
> extended to the new blocks. Everything else here is unchanged.

---

## Contents

| part | what it establishes |
|---|---|
| **0** | How to read the evidence grades used throughout |
| **1** | The approved research framework this branch works inside |
| **2** | Exactly how the preliminary study's classical feature engineering worked |
| **3** | What has changed, measured against the preliminary study |
| **4** | What the expanded data makes possible |
| **5** | The recommended methodological direction |
| **6** | The proposed EDA and feature-construction research plan |
| **7** | Three decisions required before EDA begins |
| **8** | Limitations recorded in advance |

---

## Part 0 — Evidence grades

Every claim below carries one of four grades, and they are not interchangeable.

| grade | meaning |
|---|---|
| **IMPLEMENTED** | read out of the preliminary study's executed code or its frozen output artifacts |
| **MEASURED HERE** | computed in this investigation from the frozen Stage 1 datasets or the preliminary study's frozen tables; the computation touched nothing and wrote nothing |
| **DOCUMENTED** | stated in an approved design document; not independently re-verified here |
| **PROPOSED** | a direction recommended by this document. Not a finding, not a measurement, not a feature definition |

Nothing in Parts 4, 5 and 6 is a measured result. Those parts are proposals, and they are written so
that each one names the EDA question that would decide it.

---

## Part 1 — The approved framework this branch works inside

### 1.1 The two classification versions

**DOCUMENTED** (`FEATURE_ENGINEERING_REVIEW.md` §5), **populations MEASURED HERE** from the frozen
datasets.

Both versions use the same three-class outcome — **Superstar / Elite / Regular** — and both are retained
in full; either may ultimately be chosen as the primary formulation.

| | **Version A** | **Version B** |
|---|---|---|
| question | does *additional historical information* improve prediction of a fixed future outcome? | how well can subsequent development be predicted *from different stages of a career*? |
| outcome window | fixed **RS6–RS10** at every input depth | begins after each cutoff, capped at five subsequent qualifying seasons |
| label | the **same** label for a player at every depth | a **different** label at every depth |
| what varies with depth | input information only | input information **and** the target |
| eligibility | ≥6 observed qualifying seasons, at every depth | ≥ depth + 3 (RS1 ≥4 … RS1-5 ≥8) |
| a cross-depth difference measures | the contribution of historical information | the *difficulty* of the question at successive career stages |

**MEASURED HERE — the built populations.**

| | single (depth 1) | multi (depths 2 / 3 / 5) | rows | distinct players |
|---|---|---|---:|---:|
| **Version A** | 2,101 | 2,101 at each depth | **8,404** | **2,101** |
| **Version B** | 3,754 | 2,826 / 2,101 / 1,031 | **9,712** | **3,754** |

Version A single, by position: GK 135 · DEF 795 · MID 681 · FWD 490 — **these are exactly the
preliminary study's RS1 row counts**, and the multi-season MID counts 664 / 658 / 655 are exactly its
RS1-2 / RS1-3 / RS1-5 counts. Stage 1 reproduces the preliminary population, not an approximation of it.

**Both versions share one 80/20 player-grouped split group** (Version A: 1,714 dev / 387 test single;
5,142 / 1,161 multi. Version B: 3,036 / 718 single; 4,851 / 1,107 multi). Use the `split` column; never
re-derive it.

### 1.2 The representation architecture

**Two independently developed representations per position** — single-season and multi-season. This
separation is **final and approved; it is not reopened here and no unified-representation experiment is
proposed.**

**MEASURED HERE — the structural fact that governs everything in the multi-season classification cell.**
Classification depth is **exact, not ragged**: `n_obs_seasons == depth` on every row, and the three
depth blocks are individually rectangular.

| depth | slots filled | Version A observations | Version B observations |
|---|---|---:|---:|
| 2 | s1, s2 | 2,101 | 2,826 |
| 3 | s1–s3 | 2,101 | 2,101 |
| 5 | s1–s5 | 2,101 | 1,031 |

The multi-season dataset is a **stack of three depth blocks in one cell**, and §12.1 runs selection
**once per cell** — so one feature list must serve depths 2, 3 and 5 simultaneously. This gives
§6.3.1's "available-slot reduction, never a fixed five-slot expression" rule a very sharp consequence
here: **a fixed five-slot expression would be defined on exactly one third of Version A's multi cell
(2,101 of 6,303) and on 17.3% of Version B's (1,031 of 5,958)**, while a two-slot reduction is defined
on all of both.

A further structural consequence, **MEASURED HERE**: position is assigned per depth, so a player can
occupy different positional groups at different depths. Version A multi holds 2,417 DEF rows over 837
distinct players, not 3 × 805.

### 1.3 What a representation may read

**MEASURED HERE** from `STAGE_01_INPUT_SPECIFICATION.json` and `STAGE_01_COLUMN_REGISTRY.csv`.
Illustrated on MID; the shape is identical for every position, with the metric count varying.

| block | single (MID) | multi (MID) |
|---|---|---|
| `predictive_inputs` | **82** = 71 metrics + 11 | **400** = 5 static + 79 × 5 slots |
| of which non-metric | `age`, `height`, `weight`, `foot`, `birth_country`, `passport_country`, `mv_end_eur`, `mv_start_eur`, `tier`, `tier_best`, `n_comps` | the same, slotted, **plus `minutes_s{k}` and `matches_s{k}`**; `height`, `weight`, `foot`, `birth_country`, `passport_country` stay static |
| `known_context_inputs` | 0 (that block is destination-only) | 0 |
| `history_structure_inputs` | **94** | **387** |
| of which | 71 `avail_{metric}`, plus `slot_rs1..rs5`, `obs`, `g1..g4`, `n_obs_seasons`, `span_years`, `n_gap_years`, `n_rows` | the same, slotted |
| withheld | 11 identifiers, 3 eligibility, 1 target, 2 provenance | 19 identifiers, 1 eligibility, 1 target, 1 provenance |

Two things worth stating plainly because they are easy to get wrong:

- **Season is available.** `slot_rs{k}` is the calendar season of slot *k*, is classified
  `history_structure`, and is therefore available. **MEASURED HERE: `slot_rs1 == cutoff_season` on every
  row of every classification dataset**, so the identifier `cutoff_season` adds nothing that `slot_rs1`
  does not already give. §7.7 of the review is consistent with this: "season is available to every
  methodology as context".
- **League and club identity are not available.** `comp` and `club` (8 competitions, 137–200 clubs) are
  classified `identifier`. Only `tier` (1 = Top-Five, 2 = Tier-2), `tier_best` and `n_comps` carry
  competitive context. This matters in Part 7.

### 1.4 The prediction cutoff

**DOCUMENTED** (§6.3.2). For classification, **the cutoff is the end of the input window and varies with
the input depth** — RS1, RS2, RS3 or RS5 — so there are four cutoffs, not one. Version A's *outcome*
window stays RS6–RS10 at every depth; Version B's begins after each cutoff. Every value entering a
representation must be as at the cutoff or earlier, including economic and contextual values, not only
professional metrics.

### 1.5 The approved classical feature families

**DOCUMENTED** (§11). Specified at family level deliberately; the definitions are this stage's work.

| family | single | multi |
|---|---|---|
| Level — current-slot metrics, per 90 and percentages | ✓ | ✓ |
| Peer standing — percentile within (position, season), minimum cell 30 | ✓ | ✓ |
| Context — league tier, club tier, minutes share, competitive-level count | ✓ | ✓ (plus tier movement) |
| Economic — per §7.11 | ✓ (level) | ✓ (level **and** development) |
| Opportunity — minutes, appearances, minutes per appearance, share at best tier | ✓ | ✓ |
| Availability — the indicators of §8 | ✓ (measurement only) | ✓ (measurement **and** slot) |
| **Development** — gap-aware change, trend, acceleration, persistence, volatility, in peer-percentile space | — | ✓ |
| **Consistency** — expanding sd, coefficient of variation, worst and best slot | — | ✓ |

### 1.6 The selection protocol already fixed

**DOCUMENTED** (§10.5, §12.1, §10.6). The mechanical guard (target-independent: constants, >95% missing,
exact duplicates and |r| > 0.999, correlation pruning at |r| > 0.90) then: ANOVA F screening →
correlation pruning at |r| > 0.90 → **a model-based selector with survival in ≥60% of bootstrap
resamples**. Run **once per cell** on the whole development population of that cell, then frozen.
Screening statistics are **pairwise-complete** with the complete-pair count recorded and a minimum of
500 rows per statistic. The feature budget per cell is derived from the classical arm's stability
output and imposed on the LLM arm as a top-*k* cut.

**The bootstrap-stability stage is new relative to the preliminary study.** That matters — see 2.5.

---

## Part 2 — Exactly how the preliminary study worked

Reconstructed from the executed implementation and the frozen artifacts, not from the manuscript.

**Primary sources read:**

| artifact | role |
|---|---|
| `scripts/build_pre_model_raw_datasets.py` (1,483 lines) | **the entire feature construction**. Builds the 16 RAW datasets |
| `01_execution_checkpoint_E00_E07/scripts/selector.py` | the frozen `AnovaCorrSelector` |
| `01_execution_checkpoint_E00_E07/scripts/pipelines.py` | the eight modelling pipelines |
| `01_execution_checkpoint_E00_E07/e07_feature_selection/` | the frozen selection outputs |
| `PRE_MODEL_RESEARCH_DESIGN.md` (2,972 lines) | the frozen specification and its rationale |
| `E19_RAW_VS_NORMALIZED/` + `sagi_pool/SAGI_NORMALIZED_EXPERIMENT_ARTICLE_MASTER.md` | the executed normalization comparison |

### 2.1 The pipeline, end to end

**IMPLEMENTED.**

```
Combined Data (8 competitions, 2015/16–2025/26)
  → Research-Season indexing (dense rank of qualifying calendar year; MIN_QUAL = 450 minutes)
  → player × Research-Season consolidation
  → horizon-restricted position assignment
  → horizon aggregation at four horizons: RS1, RS1-2, RS1-3, RS1-5
  → candidate pools: common + positional + development
  → 16 RAW candidate files
  → [ population / target freeze ]
  → join final_class LAST
```

The script's own docstring states the governing discipline: *"NO model is trained, NO feature selection
is run, NO temporal adjustment is applied. The target is joined LAST and never influences feature
construction."* This is enforced in code: the join happens after every feature column exists, and fails
hard if any player does not match.

### 2.2 The four aggregation families

**IMPLEMENTED** (`consolidate`, lines 434–537; `agg_percent` / `agg_wmean`, 544–567). Every raw metric
belongs to exactly one family, and the family determines how it combines — first across clubs within a
Research Season, then across Research Seasons within a horizon.

| family | rule | note |
|---|---|---|
| **ACC** accumulators | sum | goals, assists, shots, cards … |
| **PER90 / PADJ** | **minutes-weighted mean** | the standard rate form |
| **AVG** averages | **volume-weighted mean** | `Average pass length` weighted by *total* pass volume; `Average long pass length` weighted by **long**-pass volume — recorded in the design as the "§10.3 correction" |
| **PCT** percentages | **numerator and denominator reconstructed from a volume partner**, then re-divided | `_num::` / `_den::` columns are carried so the horizon-level percentage is an exact recomputation, never an average of ratios |

Two hand-built quantities sit outside the families: `clean_sheet_rate = Clean sheets / Matches played`,
and `minutes_share`, clipped to (0, 1.05).

**This is the single most reusable element of the preliminary methodology.** It is correct, it is
non-obvious, and it is exactly what the expanded percentage-heavy metric sets will need.

### 2.3 The candidate pools

**IMPLEMENTED** — the exact frozen sets.

**Professional pools** (spec Table B, revision 3): **GK 12 · DEF 21 · MID 23 · FWD 21**, 39 distinct
names.

**Common block** — 9 columns at RS1, 10 at multi-season:

| sub-block | columns |
|---|---|
| profile | `age_at_first_observed_rs` (exact continuous age to the RS1 season start, never rounded, anchored at RS1 so it is identical in every horizon file), `height_cm` |
| participation | `minutes_share_horizon`, `minutes_per_appearance_horizon`, (+ `weakest_season_minutes_share_horizon` at multi) |
| market-value level | `mv_log_last_horizon` — the latest within-horizon valuation, `mv_end_eur` falling back to `mv_start_eur` |
| market history | `prior_paid_transfers_horizon`, `prior_max_paid_transfer_fee_log_horizon` (`log1p`) |
| availability | `inj_days_out_horizon` |
| tier context | `tier1_minutes_share_horizon` |

**Development block** — multi-season only; 7 at RS1-2, 8 at RS1-3 and RS1-5, and one more for DEF at
every multi horizon:

| kind | columns |
|---|---|
| professional trends | 4 per position, **5 for DEF** |
| role | `minutes_share_trend_horizon` |
| economic | `mv_recent_change_horizon` (log last − log previous); **plus `mv_vs_prior_peak_horizon` at RS1-3 and RS1-5 only** — the two collapse to one column at RS1-2 and the script refuses to emit both |
| tier | `tier_direction_horizon` ∈ {−1, 0, +1} |

**MEASURED HERE — total candidate slots: 559**, distributed:

| | RS1 | RS1-2 | RS1-3 | RS1-5 |
|---|---:|---:|---:|---:|
| GK | 21 | 29 | 30 | 30 |
| DEF | 30 | 39 | 40 | 40 |
| MID | 32 | 40 | 41 | 41 |
| FWD | 30 | 38 | 39 | 39 |

### 2.4 The development form, and why it was chosen

**IMPLEMENTED.** One formula, no horizon branching, no professional trend at RS1:

```
Form A:  trend(x) = x[last observed horizon season] − mean(x[earlier observed seasons])
```

**DOCUMENTED rationale** (§18.1), and it is good rationale:

- At RS1-2 every candidate form — last − previous mean, last − previous peak, last − first, late mean −
  early mean, linear slope — is **the same number** (pairwise |r| = 1.000). RS1-2 admits exactly one
  trend formulation.
- Level contamination (|r| between the trend and the metric's own level): A 0.05–0.12, lowest of the
  five; "last − peak" worst at 0.04–0.24 because subtracting a maximum is mechanically tied to scale.
- Form C ("last − first") looked more stable on drop-one instability (0.41 vs A's 0.45), but **that is
  an artefact**: at RS1-5 it ignores three of five seasons, so three of five drop-one variants are
  no-ops. It was rewarded for discarding information.
- **The decisive non-statistical reason: Form A assumes nothing about calendar spacing.** 9.1% / 14.5% /
  24.7% of eligible players have a calendar gap inside RS1-2 / RS1-3 / RS1-5, with gaps up to six years.
  A linear slope on the research-season index is therefore *not* a rate of change per year, and the
  study adopted a terminology rule forbidding the words slope, rate and time trend for these features.

**Why only four trends per position** (§18.2): the project had already built the maximal version —
6 metrics × 10 representations = 60 trend columns per position — and measured it at **+0.0174 to +0.0312
standalone but −0.0007 to +0.0004 incremental**. A trend copy of every column is a known dead end in
this project.

### 2.5 The statistical selection, and what it actually did

**IMPLEMENTED** (`selector.py`, 129 lines, frozen):

1. **Median imputation**, fitted on the fitting rows only, with `keep_empty_features=True` so the matrix
   width cannot silently change.
2. **ANOVA F-test** on the imputed matrix; keep where **F > 0.4**, strict.
3. **Correlation pruning at |r| > 0.90**, strict, **iteratively**: enumerate the upper triangle, sort by
   `(−|r|, idx_a, idx_b)` so the walk is a pure function of the matrix even under ties, drop one member
   of the top pair, **recompute R, repeat**.
4. Pair resolution order: concept-preference table (**empty at freeze**) → higher F → lexicographic.

`fit()` is only ever given inner-train, outer-train, or the full development 80% — so selection sat
inside the cross-validation and a separate frozen set was fitted on the full development population.
**That nesting discipline is a genuine strength and should be carried forward.**

**MEASURED HERE — what the selection removed.**

| | count |
|---|---:|
| candidate slots | **559** |
| dropped by ANOVA F > 0.4 | **62** |
| dropped by correlation |r| > 0.90 | **13** |
| unscoreable (constant / non-finite) | **0** |
| **selected** | **484 (86.6%)** |

Retention by cell ranged from **71.9%** (`MID_RS1`) to **97.5%** (`DEF_RS1_5`).

**The study recorded this honestly rather than tuning around it.** `ANOVA_SELECTIVITY_REPORT.md` states:
*"under the null `P(F > 0.4) = 0.67`, so roughly two thirds of pure noise survives the ANOVA stage, and
the real reduction is expected from correlation pruning. Low selectivity is a recorded finding, never a
failure, and never a reason to change the threshold."*

**But the correlation stage did not supply that reduction either — it removed 13 features in total
across all sixteen datasets.** MEASURED HERE, all 13 decisions were resolved by `anova_higher_F`, and
they concentrate on three structural pairs: `minutes_share_horizon` ↔
`weakest_season_minutes_share_horizon` (|r| 0.91–0.93), `mv_recent_change_horizon` ↔
`mv_vs_prior_peak_horizon` (0.97–0.98), and GK `Conceded goals per 90` ↔ `xG against per 90`
(0.90–0.92).

**The honest summary: the preliminary study did not really perform feature selection. It performed
near-total retention with documented awareness.** With a 39-metric raw base and a ~35-column candidate
pool, that was defensible. **With an 81-metric base it is not**, and this is the single most important
reason the selection stage must be strengthened — which §12.1 of the approved framework already
anticipates by adding the ≥60% bootstrap-stability requirement.

**MEASURED HERE — what always survived, and what did not.** Across all 16 cells, three non-professional
features were retained **100%** of the time:

| feature | cells | retained | rate |
|---|---:|---:|---:|
| `age_at_first_observed_rs` | 16 | 16 | **100.0%** |
| `mv_log_last_horizon` | 16 | 16 | **100.0%** |
| `tier1_minutes_share_horizon` | 16 | 16 | **100.0%** |
| `prior_max_paid_transfer_fee_log_horizon` | 16 | 15 | 93.8% |
| `minutes_share_horizon` | 16 | 14 | 87.5% |
| `mv_recent_change_horizon` | 12 | 10 | 83.3% |
| `minutes_share_trend_horizon` | 12 | 10 | 83.3% |
| `tier_direction_horizon` | 12 | 10 | 83.3% |
| `height_cm` | 16 | 13 | 81.2% |
| `minutes_per_appearance_horizon` | 16 | 13 | 81.2% |
| `mv_vs_prior_peak_horizon` | 8 | 6 | 75.0% |
| `prior_paid_transfers_horizon` | 16 | 12 | 75.0% |
| `weakest_season_minutes_share_horizon` | 12 | 9 | 75.0% |
| `inj_days_out_horizon` | 16 | 11 | **68.8%** |

Age, economic level and top-tier exposure share are the three features the preliminary evidence
supports most strongly. Injury days out is the weakest member of the common block. These are retention
rates under a permissive screen, not effect sizes — but they are the only direct empirical signal the
preliminary study gives about its own non-professional features, and they are worth carrying as priors.

### 2.6 What the preliminary study did *not* do

| | |
|---|---|
| **No transformation inside feature construction** | no log, power, winsorising or clipping of professional metrics; only `mv_log_last_horizon` and `prior_max_paid_transfer_fee_log_horizon` are logged, and those are economic |
| **No peer standing / percentile features** | deliberately excluded from the RAW arm so the RAW-vs-NORMALIZED comparison stayed clean (§20.1, §26); `mv_pos_pctile_*` was removed from the common pool for this reason |
| **No interactions, no ratios between metrics, no composites** | the "two volume composites" were given a final exclusion |
| **No consistency family** | no expanding standard deviation, coefficient of variation, worst/best slot |
| **No acceleration or persistence** | only the single Form A difference |
| **No gap-aware change** | gaps were *handled* by choosing a spacing-free form, not *represented* as a feature |
| **No league or club context as a feature** | `league_changed_in_horizon_h` removed in revision 2; `winter_transfer_h` removed; `last_rs_tier_movement` not built because the data could not support it |

Preprocessing lived in the modelling pipeline, not in feature engineering: **median impute →
[SMOTE] → [StandardScaler for linear and neural models only] → LR / RF / XGB / MLP**.

### 2.7 The normalization arm — executed, and its result

This is the part the brief's §4 most depends on, and the part where documentation and implementation
diverge.

**DOCUMENTED motivation** (§24.4). A percentile-translation diagnostic: for players moving into the
Top Five, compare their within-league-season percentile of G+A per 90 before and after.

| league | movers | mean percentile shift | correlation |
|---|---:|---:|---:|
| Eredivisie | 570 | −12.7pp | 0.30 |
| Primeira Liga | 381 | −13.3pp | 0.35 |
| **Championship** | **859** | **−17.5pp** | 0.25 |
| League One / 3. Liga / Regionalliga | 219 / 119 / 74 | −21.1 / −20.8 / −23.0 | — |

The design concluded: *"A simple within-league-season normalization should suffice; no translation model
is required"*, and specified the Experiment-2 axis as **league × coarse position × calendar season**.

**IMPLEMENTED — and the axis is different.** The executed NORMALIZED arm defines its reference
population as **R(p, s) — coarse position × calendar season**, with the eight competitions **pooled**
and, verbatim, **"no league-specific parameters"**. The formula is a robust z against that reference:

```
center(p,f,s) = median over R(p,s) of T(x)
scale(p,f,s)  = IQR over R(p,s) of T(x) / 1.349
z             = (T(x) − center) / scale
```

with five label-free transformations chosen by a pre-registered distributional rule — `ROBUST_Z`,
`LOG1P_ROBUST_Z`, `SQRT_ROBUST_Z`, `LOGIT_ROBUST_Z`, and `LOGIT_HALDANE_ROBUST_Z` (Haldane–Anscombe
empirical logit, defined at 0% and 100% with no ε) for percentages with boundary mass. Percentile rank,
plain z, clipped logits, shrinkage and winsorising were all evaluated and **none was used**. No clipping
is applied; extreme scores are kept. Normalization is applied at the **season row**, before
consolidation — so a horizon feature is a weighted mean of season-relative z-scores, and a trend
measures change in **season-relative standing**. Aggregation partners (the volume behind a percentage,
the event weight behind an average) are **kept raw**, because z-scored weights would be negative in
41–54% of rows and would rebuild percentages as large as −2,040%.

**IMPLEMENTED — the result (E19, executed, validated and sealed, 2026-10-20).** Pre-specified H3 label:
**`mixed / partial evidence`**.

| level | metric | mean Δ (NORM − RAW) | positive / negative |
|---|---|---:|---:|
| 16 overall-horizon cells | position-stratified macro ROC AUC | **−0.0020** | 9 / 7 |
| 16 overall-horizon cells | position-stratified macro AP | **+0.0023** | 8 / 8 |
| 64 matched cells | macro ROC AUC | −0.0026 | 33 / 31 |
| 64 matched cells | macro AP | +0.0034 | 32 / 32 |

The two pre-registered co-primary metrics point in **opposite directions**, and in **0 of 8**
horizon × metric combinations do all four algorithms agree on the sign.

**Two conclusions follow, and they are different conclusions.**

1. **Season-only robust-z normalization is not worth paying for.** It was implemented carefully, with
   label-free transformation selection and a correct partner-handling rule, and it produced a near-zero
   effect whose sign depends on which metric you read.
2. **The competitive-level adjustment the §24.4 diagnostic actually motivated was never tested.** The
   diagnostic measured a **−17.5pp league-level percentile shift**; the implemented arm removed only
   *season* effects and explicitly used no league parameter. **The league/tier question is open, not
   answered.** This is the clearest example in the preliminary study of a documented proposal that the
   implementation did not carry out, and it should not be recorded as a negative result for
   competitive-context adjustment.

### 2.8 Strengths and limitations of the preliminary methodology

**Strengths, all verified in implementation.**

- The aggregation layer is correct and carefully thought through — percentages reconstructed from
  numerator and denominator rather than averaged, two distinct volume weights for the two average-length
  metrics, deterministic position tie-breaking, and a hard assertion on the horizon window.
- The target is joined last and the build fails if anything about it is irregular.
- Form A is chosen on real evidence, including the right non-statistical reason, and the terminology
  rule that follows from it is intellectually honest.
- The trend set is deliberately small, on measured grounds, rather than mechanically applied to
  everything.
- Selection is nested inside cross-validation and the resolution order is fully deterministic.
- Negative and inconvenient results — ANOVA's low selectivity, H3's mixed verdict, the co-primary
  disagreement — are published rather than smoothed.

**Limitations.**

- **Selection barely selected.** 86.6% retention with a threshold the authors knew passes two thirds of
  noise, and a correlation stage that fired 13 times in total.
- **The raw base was narrow.** 39 distinct metrics across four positions. Whole professional dimensions
  — pass direction, pass destination, reception, flank-specific crossing, duel structure, finishing
  quality, discipline — were simply not represented.
- **Development was one formula on four metrics.** No consistency, no acceleration, no persistence, and
  — because Form A was chosen precisely to be spacing-free — calendar gaps were avoided rather than
  modelled, even though they affect a quarter of RS1-5 players.
- **Context was one number.** `tier1_minutes_share_horizon` plus a three-valued direction indicator.
- **GK was thin and stayed thin.** n = 135 with 10 Superstars at every horizon; the design explicitly
  deferred the GK modelling and cross-validation question rather than solving it.
- **Peer standing was excluded by design, not on evidence.** It was reserved for Experiment 2 to protect
  the RAW-vs-NORMALIZED comparison, and the normalization that was actually tested used z-scores, not
  percentiles. So percentile-space representation has never been tested in this project at all.

---

## Part 3 — What has changed

### 3.1 The professional metric sets

**MEASURED HERE.** Original pools from the executed `POOLS` constant; current sets from
`measurement/revision9/p04_sets.json`.

| position | original | current | added | **original metrics missing from the current set** |
|---|---:|---:|---:|---|
| GK | 12 | **21** | +9 | **0** |
| DEF | 21 | **71** | +50 | **0** |
| MID | 23 | **71** | +48 | **0** |
| FWD | 21 | **68** | +47 | **0** |
| distinct names | 39 | **81** | +42 | **0** |

**Every one of the 39 original metrics is retained in the current set for its own position.** The
expansion is a strict superset per position, so nothing in the preliminary study becomes
unreproducible, and any comparison between the preliminary feature set and a new one is a comparison on
a common base.

### 3.2 Which professional dimensions became representable

**MEASURED HERE** — grouping the 42 newly available metric names by football dimension.

| dimension | previously | now available (examples) |
|---|---|---|
| **Pass direction** | absent | `Forward passes per 90`, `Back passes per 90`, `Vertical passes per 90`, and their three accuracy partners |
| **Pass destination / penetration** | absent | `Passes to final third per 90`, `Passes to penalty area per 90`, `Through passes per 90`, `Smart passes per 90`, `Deep completions per 90`, `Deep completed crosses per 90`, each with an accuracy partner |
| **Pass length structure** | partial (long only) | `Short / medium passes per 90`, `Average pass length, m`, `Accurate short / medium passes, %` alongside the existing long-pass columns |
| **Reception** | absent | `Received passes per 90`, `Received long passes per 90` — the other half of possession involvement |
| **Flank-specific crossing** | absent | `Crosses from left flank per 90` / `from right flank`, their accuracies, `Crosses to goalie box per 90` |
| **Duel structure** | partial (defensive + aerial) | `Duels per 90`, `Duels won, %`, `Offensive duels per 90`, `Offensive duels won, %` — the full duel decomposition |
| **Finishing quality** | partial (xG, goals) | `Shots per 90`, `Shots on target, %`, `Goal conversion, %`, `Head goals per 90`, `Non-penalty goals per 90`, `Penalties taken`, `Penalty conversion, %` |
| **Creation depth** | partial (xA) | `Key passes per 90`, `Shot assists per 90`, `Second assists per 90`, `Third assists per 90` |
| **Carrying / explosiveness** | partial (progressive runs) | `Accelerations per 90`, `Dribbles per 90`, `Successful dribbles, %` |
| **Summary actions** | absent | `Successful attacking actions per 90`, `Successful defensive actions per 90` |
| **Discipline / contact** | partial (yellow cards) | `Fouls per 90`, `Fouls suffered per 90` |
| **GK distribution** | 4 columns | +9: `Short / medium passes per 90`, `Vertical passes per 90`, `Forward passes per 90`, `Accurate passes, %`, `Accurate vertical passes, %`, `Shots against per 90`, `Aerial duels per 90`, `Successful defensive actions per 90`, `Back passes received as GK per 90` |

The structural change is that **almost every rate now has a companion that completes it**: a volume for
each percentage, a direction for each pass count, a received for each given, a left for each right.
Previously the sets were sparse enough that a metric usually stood alone.

### 3.3 Non-professional information

| | preliminary study | now available in the Stage 1 classification cells | change |
|---|---|---|---|
| **demographic** | age (exact, continuous), height | `age`, `height`, `weight`, `foot`, `birth_country`, `passport_country` | +4, including two categorical nationality fields |
| **economic** | `mv_log_last_horizon`, `prior_paid_transfers`, `prior_max_fee` | `mv_end_eur`, `mv_start_eur`, **slotted per season in multi** | the *within-season* pair is new; the Transfermarkt prior-transaction block is **not** in the Stage 1 classification inputs |
| **competitive context** | `tier1_minutes_share`, `tier_direction` | `tier`, `tier_best`, `n_comps` **per slot**, plus `comp` / `club` present but withheld as identifiers | tier is now a per-season series rather than one summary |
| **exposure** | `minutes_share`, `minutes_per_appearance`, `weakest_season_share` | `minutes_s{k}`, `matches_s{k}` in multi; **withheld in single** — see Part 7 | asymmetric |
| **availability** | `inj_days_out_horizon` | **not present** in the classification cells; `avail_{metric}` indicators are present | injury exposure is lost; measurement availability is gained |
| **history structure** | `rsN_calendar_year` audit columns, not features | `slot_rs1..rs5`, `g1..g4`, `n_obs_seasons`, `span_years`, `n_gap_years`, `n_rows_s{k}`, `obs_s{k}` — **all available as inputs** | calendar gaps are now first-class |

Two of these are losses and should be stated as such: **`inj_days_out_horizon` and the Transfermarkt
prior-transfer block have no counterpart in the Stage 1 classification inputs.** Injury days out was the
weakest member of the preliminary common block (68.8% retention), so little is lost there; the prior-fee
feature was the fourth strongest (93.8%), so its absence is worth noting in the final report.

### 3.4 Measured properties of the expanded base that constrain construction

**DOCUMENTED, VERIFIED in the approved framework** (§7.4–§7.7). These are facts about the raw base and
they shape what can responsibly be built.

**Coverage.** Source presence is ≥99.85% on all 231 approved assignments. But *valid* values fall below
95% in 17 assignments, and **100% of the gap is denominator-zero** — not one row anywhere loses a value
for another reason. The extremes:

| metric | position | valid | undefined | cause |
|---|---|---:|---:|---|
| `Penalty conversion, %` | FWD | **0.246** | 0.721 | penalty taking is a team role |
| `Accurate smart passes, %` | DEF | 0.374 | 0.291 | the denominator is itself collapsing |
| `Accurate crosses from left flank, %` | DEF | 0.601 | 0.364 | a defender who plays the other side |

**Exact-zero saturation.** 15 approved metrics are exactly zero on ≥50% of their position's rows.
All but one are genuine measurements. The exception — **`Back passes received as GK per 90`, 93.0%
exact zero** — is flagged as a vendor fault with a provider query recorded as a prerequisite; no result
may be attributed to goalkeeper distribution on that column alone.

**Redundancy.** Pairs at |r| ≥ 0.90: GK 1, DEF 12, MID 12, FWD 6. **No pair reaches 0.99 anywhere**, so
no two approved metrics are substitutes. The strongest are structural and predictable — `Passes per 90`
↔ `Short / medium passes per 90` (0.983), `PAdj Sliding tackles` ↔ `Sliding tackles per 90` (0.982),
`Passes per 90` ↔ `Received passes per 90` (0.961).

**Historical comparability.** 17 metric-position rows drift ≥1.00 sd across 2015–2025. The worst is
**`Smart passes per 90` at 2.66 sd in DEF**, a monotone eleven-season collapse rather than a single
break, and its accuracy partner degrades with it. `Interceptions per 90` drifts 1.61 sd and its
possession-adjusted twin still drifts 1.37 — **possession adjustment is not a comparability fix**.
`Vertical passes per 90` (GK) is the only upward-drifting metric in any approved set.

### 3.5 Peer-standing cell sizes — the one place the classification data is genuinely thin

**MEASURED HERE.** §11 requires peer standing as percentile within (position, season) with a minimum
cell of 30. Computed *inside* the classification datasets:

| | Version A single, observations per season | seasons below 30 |
|---|---|---:|
| GK | 73 / 19 / 16 / 15 / 7 / 5 | **5 of 6** |
| DEF | 398 / 107 / 90 / 65 / 78 / 57 | 0 of 6 |
| MID | 339 / 83 / 84 / 69 / 66 / 40 | 0 of 6 |
| FWD | 236 / 75 / 50 / 50 / 42 / 37 | 0 of 6 |

Version B single is the same picture: GK below 30 in **6 of 8** seasons, minimum 10; DEF/MID/FWD clear
it everywhere (minima 79 / 71 / 42).

**The peer reference population therefore cannot be the classification dataset itself for GK.** The
natural external reference already exists inside Stage 1: `data/_core/s09_u8_rs_panel.parquet` — the
eight-league research-season panel, **23,706 player-research-seasons, 1,546–2,551 rows per season,
2015–2025**, carrying the full metric block. The preliminary normalization arm made the same choice for
the same reason, building its reference from the whole qualifying same-position population
(GK 2,485 rows / 751 players) rather than from the 2,101 study players. **Whether this branch may read
that panel is a decision, not an assumption** — Part 7, item 3.

---

## Part 4 — What the expanded data makes possible

**Everything in this part is PROPOSED.** Each entry names the dimension it covers and the EDA question
that would justify or kill it. None is a feature definition.

### 4.1 The governing principle

> **Do not apply the preliminary study's formulas to 81 metrics.** 81 metrics × (level + trend +
> consistency + percentile + gap-aware change) is roughly 1,200 candidates per positional cell against
> 2,101 observations. That is not feature engineering; it is a guarantee that selection does the
> thinking. The expansion's value is **better coverage of professional dimensions**, not more columns
> per dimension.

Two measured facts from the preliminary study support this directly: a trend copy of everything was
built and measured at **−0.0007 to +0.0004 incremental**; and the ANOVA screen passes two thirds of pure
noise, so a large pool is not protected downstream.

### 4.2 Professional feature families worth investigating

| family | what the expansion newly supports | why it could matter for career class | EDA question |
|---|---|---|---|
| **Completed-ratio pairs** | almost every percentage now has its volume partner approved as an input | separates *does it often* from *does it well* — the preliminary sets usually had only one side | do volume and accuracy carry separable class signal, or does one dominate? |
| **Directional passing profile** | forward / back / vertical / lateral volumes and accuracies | progression intent is a role signature that a per-90 pass count cannot express | does directional share add over total volume within position? |
| **Penetration depth** | final third → penalty area → deep completions → through / smart passes | an ordered sequence of increasing risk and reward; plausibly the clearest "level" signal in midfield | is a depth gradient monotone in outcome class? |
| **Involvement balance** | `Received passes per 90` against `Passes per 90` | distinguishes a player the structure runs through from one who merely recirculates | does the give/receive relationship separate classes within position? |
| **Duel decomposition** | `Duels`, `Offensive duels`, `Defensive duels`, `Aerial duels` with their win rates | the preliminary sets had defensive and aerial only; offensive duel engagement is a forward and winger signature | does offensive duel volume/success add over dribble metrics? |
| **Finishing quality separation** | shots, shots on target %, goal conversion %, non-penalty goals, head goals, penalties taken | separates volume, accuracy, conversion and set-piece responsibility, which xG alone merges | does conversion efficiency survive next to xG, or is it noise at these sample sizes? |
| **Creation depth** | key passes, shot assists, second and third assists | second/third assists measure build-up contribution that assists cannot see — **but they are exact-zero on 51–74% of rows** | is the non-zero *incidence* more informative than the rate? |
| **Set-piece and responsibility signals** | `Penalties taken` (zero on 72.1% of FWD) | taking penalties at all is a status fact about standing in the squad | does a binary responsibility indicator separate classes better than the ratio? |
| **Positional flank asymmetry** | left/right crossing volumes and accuracies | a side-specific profile distinguishes full-backs and wingers inside one positional group | is a flank-dominance ratio stable enough within player to be a trait? |

### 4.3 Representation families enabled by the Stage 1 structure, not by the metric expansion

| family | what makes it possible now | EDA question |
|---|---|---|
| **Consistency** | depth is exact per block, so an expanding standard deviation or coefficient of variation is computable on 100% of the multi cell at min 2 slots | is within-player variability informative beyond the mean, and does it differ by class? |
| **Gap-aware change** | `g1..g4`, `span_years`, `n_gap_years` are available inputs | do calendar gaps carry signal (injury, loan, relegation) beyond what minutes share already says? |
| **Tier trajectory** | `tier` and `tier_best` are now a per-slot series, not one summary | is the *path* through competitive levels more informative than the preliminary three-valued direction? |
| **Economic trajectory** | `mv_end_eur` **and** `mv_start_eur` per slot | the within-season pair gives an intra-season revaluation the preliminary study could not compute |
| **Measurement-availability structure** | `avail_{metric}_s{k}` for every metric and slot | is the availability pattern itself informative, or purely a data artifact? |
| **Peer standing** | the u8 panel supplies 1,546–2,551 reference rows per season | does percentile space beat raw space for classification — a question this project has **never** tested |

### 4.4 What the expansion does *not* fix

- **GK is still thin.** 135 observations in Version A, 255 in Version B single, 10 Superstars. More
  metric columns make this worse, not better: GK goes from 12 to 21 inputs against the same 135 rows.
- **Much of the outcome is already visible at the cutoff.** DOCUMENTED (§5.5): in Version A, **356 of
  447 non-Regular players — 79.6% — already satisfy a qualifying class on RS1–RS5 evidence**; in Version
  B, 21.3% at RS1 rising to 78.2% at RS1-5. No feature can change this, and every reported result must
  carry it.
- **Season 2015 dominates the single-season setting.** MEASURED HERE: 398 of 795 DEF, 339 of 681 MID,
  236 of 490 FWD and 73 of 135 GK single-season observations have their cutoff in 2015 — around half.
  Any season-conditioned construction is fitted mostly on one season.

---

## Part 5 — Recommended methodological direction

**PROPOSED throughout.**

### 5.1 Preserve

| principle | why |
|---|---|
| **The four aggregation families and their weighting rules** | verified correct, and more necessary now than before: the expanded sets are percentage-heavy and the numerator/denominator reconstruction is the only way to aggregate them without bias |
| **Numerator/denominator carrying for every percentage** | mandatory, not optional |
| **Form A as the baseline development form** | its two strongest justifications — RS1-2 collapse and spacing-independence — are properties of the design, not of the old metric set |
| **The terminology rule** | no development feature is called a slope, a rate or a time trend |
| **Target joined last; nothing target-derived inside construction** | |
| **Selection nested inside cross-validation**, with a deterministic resolution order | |
| **Deliberate restraint on how many metrics get a development copy** | the −0.0007 to +0.0004 incremental measurement stands |
| **Publishing inconvenient results** | the preliminary study's best habit |

### 5.2 Reconsider

| item | the issue | proposed direction |
|---|---|---|
| **ANOVA F > 0.4 as the screen** | passes two thirds of noise by the authors' own calculation; with 81 metrics it screens nothing | keep ANOVA as the §12.1 screening *statistic*, but let the **≥60% bootstrap-stability model-based selector** do the real reduction, as §12.1 already requires. Report the screen's selectivity, as the preliminary study did |
| **Correlation pruning at \|r\| > 0.90** | fired 13 times in 16 datasets because the pool had no near-aliases; the new pool will generate many | keep the threshold (it is fixed by §10.5 and shared with the hybrid arm) but populate the **concept-preference table**, which was empty at freeze. Structural pairs — `Passes` ↔ `Short/medium passes`, PAdj ↔ conventional, `Goals` ↔ `Non-penalty goals` — should be resolved by stated professional preference, not by a 0.001 difference in F |
| **One trend form only** | with exact depth blocks, acceleration and persistence are now computable and well-defined | investigate a small number of second-order forms, each with the stated justification §6.3.1 requires, and each reported with its defined share |
| **Context as a single number** | `tier1_minutes_share` plus a direction indicator was the whole of competitive context | investigate a tier trajectory family — but see 5.4 on what is and is not available |
| **Exclusion of peer standing** | excluded to protect a comparison that has since been run and answered | §11 approves peer standing explicitly; investigate it properly |

### 5.3 Replace

| item | why | proposed replacement |
|---|---|---|
| **The fixed 4-trends-per-position list** | it was chosen conceptually against a 12–23 metric pool and does not transfer to 68–71 | choose development targets by the same concept-first rule the preliminary study used, applied to the new dimensional map of 3.2 — explicitly **not** by extending the old list |
| **Mechanical extension of formulas across metrics** | 81 × 5 forms is not a design | a **dimension-first** pool: identify the professional dimensions (3.2), choose a small number of representatives per dimension, then apply forms to representatives |
| **"No transformation" as a blanket rule** | it existed to keep the RAW arm clean for a comparison that is now finished | transformation becomes an ordinary, evidence-driven decision — with the preliminary study's own label-free selection rule as a usable precedent |

### 5.4 Normalization and competitive-context adjustment

This is where the investigation produced its most actionable finding.

1. **Do not re-run season-only robust-z normalization as a feature-construction default.** It was
   implemented well and measured at mean ΔAUC −0.0020 / ΔAP +0.0023 with no algorithmic sign agreement.
   Treat that as settled for *this* representation choice.
2. **The competitive-level question is open.** The −17.5pp Championship percentile shift that motivated
   adjustment in the first place was a **league** effect, and the implemented arm pooled all eight
   competitions with no league parameter. Nothing in the project has tested a league- or tier-conditioned
   adjustment.
3. **But what is available for it is tier, not league.** `comp` is withheld as an identifier (Part 7,
   item 2). With `tier` and `tier_best` available, a **tier-conditioned** peer standing or adjustment is
   buildable today; a league-conditioned one needs a decision.
4. **Peer standing in percentile space has never been tested in this project.** The normalization arm
   used robust z and explicitly rejected percentile rank. §11 approves percentile standing. It is a
   genuinely open and cheap question.
5. **If any transformation is adopted, reuse the preliminary study's partner rule.** Aggregation
   partners must stay raw; a transformed weight produces negative weights on 41–54% of rows and
   percentages outside [0, 100]. That finding is implementation-verified and transfers directly.

### 5.5 How the two settings should differ

Per §6.3.1, and sharpened by the exact-depth structure measured in 1.2:

- **Single-season** carries Level, Peer standing, Context, Economic (level), Opportunity and
  Availability (measurement only). It has no history columns to leave undefined. The budget that would
  otherwise go to history is available for **within-season structure** — ratios between metrics,
  directional and depth profiles, involvement balance.
- **Multi-season** carries all of the above computed from the current slot (`min_slots_required = 1`),
  **plus** Development and Consistency as **available-slot reductions** with declared minima. A feature
  requiring 3+ slots is permitted with justification and is reported with its defined share — which here
  is exactly computable: **a 3-slot feature is defined on 2/3 of Version A's multi cell, a 5-slot feature
  on 1/3**; for Version B, **52.6%** and **17.3%**.
- **No fixed-slot expression** where an available-slot form expresses the same quantity.

### 5.6 Whether Versions A and B can share construction principles

**Yes for principles, no for fitted artifacts.** Recommended:

- **Share**: the family definitions, the aggregation rules, the development forms, the declared minima,
  the transformation decisions, the naming scheme.
- **Do not share**: anything fitted. Each version's cell is its own `(version, position, setting)` unit,
  with its own development population, its own screening statistics, its own stability selection and its
  own budget, per §12.1 and §10.6.
- **Peer-standing reference parameters are the one case needing an explicit rule.** If standing is
  computed against an external panel, the reference is a property of the *season and position*, not of
  the version — so both versions would legitimately use the same reference. That is a defensible shared
  artifact, but it must be a stated decision, and the reference must be computed without reference to
  either version's labels.

A note worth carrying: **Version A's population is a strict subset of Version B's** (2,101 ⊂ 3,754), and
Version B's additions are rare-class poor — at RS1, only 7 of 1,654 added players (0.42%) are
Superstars against Version A's 3.52% base rate, an **8.4× dilution** (DOCUMENTED, §5.3). A feature that
looks strong in B may be carried by the added, easier population.

---

## Part 6 — The proposed EDA and feature-construction research plan

**PROPOSED.** Five rounds. Everything runs on the **development population only**, per §13. No round
touches the test split, no round fits a predictive model, and each round's output is a written finding
plus the decisions it licenses.

### Round 1 — Understand the cells

*Questions.* What is actually in each of the 16 classification cells — class balance by position, depth
and season; the 2015 concentration; GK's thinness; how the depth blocks differ in age, tier and economic
level; how much of each cell is development.

*Why it must come first.* The depth blocks are different populations as well as different depths. A
feature that looks informative at depth 5 may be describing a selected survivor group.

*Decides.* Which cells can support how many features; whether GK needs a stated separate treatment;
whether season must enter the peer reference.

### Round 2 — Understand the raw base inside the classification population

*Questions.* Per position and setting: distributional shape of each of the 81 metrics (skew, zero mass,
boundary mass, tail-to-core); the undefined share of each percentage *within this population*, which is
smaller than the full-panel population the §7.4 figures describe; the correlation structure, including
how the 12 DEF and 12 MID pairs at |r| ≥ 0.90 behave here; the drift of the 17 flagged metrics across
the six to eight cutoff seasons actually present.

*Why.* §7.4–§7.7's figures are measured on the full 131-competition eligible population. The
classification population is eight leagues, 2,101–3,754 players, mostly 2015. The numbers will differ
and the differences matter.

*Decides.* Which metrics need a transformation and which; which pairs go in the concept-preference
table; whether any metric's drift is severe enough within this population to require season context.

### Round 3 — Dimensional structure and representative selection

*Questions.* Do the dimensions of 3.2 behave as coherent blocks inside each positional group — a
correlation/clustering view, not a target-aware one? Within a block, which metric is the most stable
and least redundant representative? Does the block structure differ between positions, and between
single and multi?

*Why.* This is the round that prevents 1,200 candidates. It replaces "apply every form to every metric"
with "choose representatives, then apply forms".

*Decides.* The dimensional map and its representatives — the backbone of the candidate pool. Reported as
a table, since it is the main construction decision of the branch.

**Constraint: this round is target-free.** The preliminary study's equivalent — §18.3's trend-set
selection — states "No target label was consulted", and the same discipline applies.

### Round 4 — Representation choices, tested as questions

Four sub-questions, each answerable descriptively on development data:

| # | question | what settles it |
|---|---|---|
| 4a | **Raw or percentile?** Does within-(position, season) standing separate classes more cleanly than the raw value? | class-conditional distributions and separation in both spaces, per position, with the GK cell-size constraint respected |
| 4b | **Does competitive level need conditioning beyond `tier1_minutes_share`?** | the §24.4 diagnostic re-run on this population at the tier grain: how far does a player's standing move between tiers? |
| 4c | **Which development forms earn a place?** Form A against a small set of alternatives on the exact depth blocks, plus consistency and gap-aware forms | redundancy with the level, stability, and defined share — the preliminary study's own criteria, which were sound |
| 4d | **Volume, accuracy, or both?** For the newly completed ratio pairs | within-pair correlation and class-conditional behaviour of each side |

### Round 5 — Candidate construction and the selection protocol

*Construction.* Build the pool from Round 3's representatives and Round 4's decisions. Every candidate
carries, from the moment it exists: its family, its source metrics, its `min_slots_required`, its
transformation, its defined share within its cell, and the comparability flag of any drifting metric it
inherits (§7.7, §16.2).

*Pool size target.* **PROPOSED**: a candidate pool on the order of 150–350 per cell, not 1,000+. The
exact figure follows from Round 3; what is being proposed is the order of magnitude and the discipline
that produces it.

*Selection.* The §12.1 protocol: mechanical guard → ANOVA F screening (pairwise-complete, count
recorded, ≥500 rows per statistic) → correlation pruning at |r| > 0.90 with a **populated**
concept-preference table → model-based selection with **≥60% bootstrap stability**. Once per cell, on
development only, then frozen.

*Reporting.* Per cell: candidates in, survivors at each stage, the stability distribution, the final set
with each feature's defined share and complete-pair count, and the budget. The preliminary study's
`ANOVA_SELECTIVITY_REPORT.md`, `correlation_decisions.csv` and `feature_selection_provenance.csv` are a
good template and should be reproduced in form.

> **Coordination gate.** The selection protocol is a **coordination point with the hybrid branch**
> (`stage_03_advanced/`). The threshold values, the stability rule, the cross-validation scheme and the
> budget derivation must be agreed before final selection runs, so the method comparison stays fair.
> This branch proposes; it does not unilaterally fix them.

### What is explicitly out of scope for this branch

Model training; any use of the test split; any modification to Stage 1 or to `stage_03_advanced/`;
reopening the single/multi separation; reopening the metric sets, the populations, the class
definitions, the split or the 900-minute rule; paid API calls; and the controlled history-depth
experiment, which §6.4 defers to the later research stage.

---

## Part 7 — Three decisions required before EDA begins

Each is a question about the frozen Stage 1 *metadata*, not about the data. None requires a dataset to
be rebuilt. All three block work in Round 1 or Round 4.

### 7.1 Exposure is withheld in every single-season cell

**MEASURED HERE.** `minutes` and `matches`, unslotted, are classified **`population_eligibility`** with
the justification "exposure at the observation", and are therefore **not available to feature
engineering** — in `classification_A|*|single`, `classification_B|*|single`,
`destination_performance|*|single` and both market-value settings. Slotted, `minutes_s{k}` and
`matches_s{k}` **are** `predictive_input` and are available.

The columns are physically present (MEASURED HERE: MID single `minutes` ranges 455–4,406, mean 1,936).

**The conflict.** §11 of the approved framework lists the **Opportunity** family — "minutes,
appearances, minutes per appearance, share at the best tier" — as available in the **single-season**
setting. Under the registry as frozen, none of it is buildable there. The preliminary study's
`minutes_share_horizon` and `minutes_per_appearance_horizon` — retained in 87.5% and 81.2% of its
sixteen cells — would have no single-season counterpart.

**Recommendation.** Treat exposure at the observation as a predictive input in the single-season
setting, as it already is in the multi-season setting. It is known at the cutoff, it is not
target-derived, and the asymmetry appears to be a by-product of the eligibility screen reading the same
column. If the answer is instead that exposure stays withheld, the Opportunity family is dropped from
the single-season setting and §11 should record that.

### 7.2 League and club identity are withheld

**MEASURED HERE.** `comp` (8 competitions) and `club` (137–200 clubs) are classified `identifier` in
every classification cell. `tier`, `tier_best` and `n_comps` are available. Season is available via
`slot_rs{k}`.

**Why it matters.** The one competitive-context question the preliminary study left genuinely open
(2.7) is a **league**-level effect, measured at −17.5pp for the Championship. Tier is a two-valued proxy
for it. §11's Context family also names "club tier", which is not derivable from the available columns.

**Recommendation.** Decide explicitly whether `comp` may be used — and if so, whether as a **grouping
key** for constructing a within-league-season standing (the player's own league identity never entering
the vector) or as a feature in its own right. The first is the weaker and more defensible request and is
all that Round 4b needs. If the answer is no, Round 4b runs at the tier grain and the finding is
reported as a tier result, not a league result.

### 7.3 The peer-standing reference population

**MEASURED HERE.** §11 requires peer standing at a minimum cell of 30. Computed inside the
classification datasets, **GK fails in 5 of 6 Version A seasons and 6 of 8 Version B seasons** (minimum
cell 5 and 10 respectively). DEF, MID and FWD clear it everywhere.

`data/_core/s09_u8_rs_panel.parquet` — the eight-league research-season panel, **23,706
player-research-seasons, 1,546–2,551 per season, 2015–2025**, with the full metric block — is the
natural reference, and the preliminary normalization arm made exactly this choice for exactly this
reason.

**Recommendation.** Permit this branch to read that panel **read-only, as a reference population only**,
under three conditions: a season's reference uses only that season's rows (so nothing post-cutoff
enters); no label from either version touches it; and the resulting parameters are published as a frozen
artifact inside this directory. If the answer is no, peer standing is confined to DEF/MID/FWD and GK is
reported as not supporting the family — which should then be recorded alongside the GK limitation
already carried from Stage 1.

---

## Part 8 — Limitations recorded in advance

1. **GK is thin, in both versions.** 135 observations and 10 Superstars (Version A), 255 and a 10-player
   minimum season cell (Version B single). The preliminary study deferred the GK modelling and
   cross-validation question explicitly; it is still open, and the expanded set makes the input-to-row
   ratio worse, not better. Carry it as a named risk; do not solve it by changing the architecture.
2. **A large share of the outcome is already visible at the cutoff** — 79.6% of Version A's non-Regular
   players, 21.3%–78.2% of Version B's by depth. Every result must state this.
3. **Season 2015 carries roughly half of every single-season positional cell.** Season-conditioned
   construction is fitted mostly on one season.
4. **17 metric-position assignments drift ≥1.00 sd across the research range**, the worst being a
   2.66 sd monotone collapse in `Smart passes per 90`. Possession adjustment does not fix it. Any
   feature built on these inherits the flag.
5. **`Back passes received as GK per 90` is a flagged data-integrity concern** (93.0% exact zero). No
   goalkeeper-distribution claim may rest on it until the provider query resolves.
6. **Version B's wider population is rare-class poor** (8.4× Superstar dilution among its additions), so
   cross-version feature comparisons are confounded by population, not only by target definition.
7. **Two preliminary inputs have no Stage 1 counterpart in the classification cells** —
   `inj_days_out_horizon` and the Transfermarkt prior-transfer block. The second was the fourth most
   consistently retained feature in the preliminary selection.
8. **Deep features are structurally limited by the exact-depth design.** In Version A's multi cell a
   3-slot feature is defined on 2/3 of observations and a 5-slot feature on 1/3; in Version B, 52.6% and
   17.3%. Permitted with justification, reported with the share.
9. **This investigation read implementation and frozen artifacts, not every design document.** The
   normalization arm's transformation-selection evidence lives in the partner's pool and was read from
   its article master rather than re-executed. Nothing here was re-measured from the preliminary study's
   source data.

---

## Appendix — Source artifacts read

| artifact | evidence drawn |
|---|---|
| `research/academic_research/scripts/build_pre_model_raw_datasets.py` | pools, trends, common block, aggregation families, Form A, horizon assembly, validation gates, expected shapes |
| `research/academic_research/01_execution_checkpoint_E00_E07/scripts/selector.py` | the frozen ANOVA/correlation selector |
| `.../scripts/pipelines.py` | impute → SMOTE → scale → model |
| `.../e07_feature_selection/TABLE_A.csv`, `ANOVA_SELECTIVITY_REPORT.md`, `correlation_decisions.csv`, `feature_selection_provenance.csv`, `final_feature_sets.csv`, `unscoreable_features.csv` | 559 → 484, the 62 ANOVA drops, the 13 correlation decisions, per-feature retention |
| `research/academic_research/PRE_MODEL_RESEARCH_DESIGN.md` | §11, §12, §17–§21 rationale; §24.4 the normalization diagnostic; §25 the schema; §26 the RAW/NORMALIZED split; §27 the deferred decisions |
| `research/academic_research/E19_RAW_VS_NORMALIZED/` (`README.md`, `E19_FINDINGS.md`, `E19_METHODS.md`) | the executed H3 comparison and its `mixed / partial evidence` verdict |
| `sagi_pool/SAGI_NORMALIZED_EXPERIMENT_ARTICLE_MASTER.md` §5 | the implemented normalization: reference population, formulas, transformations, ordering, kept-raw partners |
| `feature_engineering/FEATURE_ENGINEERING_REVIEW.md` (rev 10) | §5, §6.1–§6.4, §7.2–§7.13, §8, §10.5–§10.6, §11, §12.1, §13 |
| `feature_engineering/measurement/revision9/p04_sets.json` | the current approved metric sets |
| `stage_01_data_construction/STAGE_01_INPUT_SPECIFICATION.json`, `STAGE_01_COLUMN_REGISTRY.csv`, `README.md` | per-cell input blocks, column roles, availability flags |
| `stage_01_data_construction/data/classification_A/*.parquet`, `classification_B/*.parquet`, `data/_core/s09_u8_rs_panel.parquet` | all measurements labelled MEASURED HERE |

---

**Nothing outside this directory was created or modified. No EDA, preprocessing, feature construction,
feature selection, model training or API experiment was performed. Presented for review and approval
before any of that begins.**
