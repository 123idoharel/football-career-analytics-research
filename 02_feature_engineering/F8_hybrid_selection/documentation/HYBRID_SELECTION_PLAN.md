# Hybrid arm — statistical feature selection on the MALMAS-augmented pools

**Status: PLAN ONLY. Nothing has been selected. Awaiting approval.**
Scope: `classification_A`, `classification_B`, `market_value` — 24 experimental units.
`destination_performance` is excluded until its classical methodology is approved.

Everything in this arm lives under `feature_engineering/hybrid/`. No MALMAS, classical
or LLM SELECT artefact is read for anything but input, and none is written.

---

## 1. What the hybrid candidate pools are

The pools are **exactly the vectors that entered LLM SELECT**, re-read from
`stage_03_advanced/outputs/selection/llm_select/data/<obj>/<POS>_<s|m>/`:
the Configuration B original predictors (cutoff-season `_s1` columns plus static
columns) combined with the materialised MALMAS features, after the verified
affine-equivalence duplicate removal.

**LLM SELECT's outputs are not used.** No score, no Borda rank, no selected vector
and no `selected_by` column is read anywhere in this arm. Only `candidates.csv`,
`candidates.parquet` and `targets.parquet` are inputs.

### 1.1 Candidate counts per experimental unit

| unit | rows | players | rows/player | original | generated | **candidates** | numeric | categorical | datetime |
|---|---|---|---|---|---|---|---|---|---|
| classification_A/GK/single | 110 | 110 | 1.00 | 33 | 5 | **38** | 37 | 1 | 0 |
| classification_A/GK/multi | 330 | 110 | 3.00 | 39 | 53 | **92** | 88 | 2 | 2 |
| classification_A/DEF/single | 653 | 653 | 1.00 | 84 | 32 | **116** | 113 | 3 | 0 |
| classification_A/DEF/multi | 1,981 | 685 | 2.89 | 90 | 34 | **124** | 119 | 3 | 2 |
| classification_A/MID/single | 553 | 553 | 1.00 | 84 | 48 | **132** | 122 | 10 | 0 |
| classification_A/MID/multi | 1,604 | 608 | 2.64 | 90 | 68 | **158** | 154 | 2 | 2 |
| classification_A/FWD/single | 398 | 398 | 1.00 | 81 | 67 | **148** | 146 | 2 | 0 |
| classification_A/FWD/multi | 1,227 | 470 | 2.61 | 87 | 53 | **140** | 136 | 2 | 2 |
| classification_B/GK/single | 211 | 211 | 1.00 | 33 | 38 | **71** | 68 | 3 | 0 |
| classification_B/GK/multi | 319 | 160 | 1.99 | 39 | 55 | **94** | 91 | 1 | 2 |
| classification_B/DEF/single | 1,154 | 1,154 | 1.00 | 84 | 60 | **144** | 141 | 3 | 0 |
| classification_B/DEF/multi | 1,880 | 906 | 2.08 | 90 | 49 | **139** | 135 | 2 | 2 |
| classification_B/MID/single | 938 | 938 | 1.00 | 84 | 23 | **107** | 105 | 2 | 0 |
| classification_B/MID/multi | 1,480 | 750 | 1.97 | 90 | 31 | **121** | 117 | 2 | 2 |
| classification_B/FWD/single | 733 | 733 | 1.00 | 81 | 43 | **124** | 118 | 6 | 0 |
| classification_B/FWD/multi | 1,172 | 607 | 1.93 | 87 | 46 | **133** | 129 | 2 | 2 |
| market_value/GK/single | 3,993 | 3,993 | 1.00 | 33 | 26 | **59** | 58 | 1 | 0 |
| market_value/GK/multi | 12,264 | 3,708 | 3.31 | 39 | 33 | **72** | 68 | 2 | 2 |
| market_value/DEF/single | 16,420 | 16,420 | 1.00 | 84 | 46 | **130** | 128 | 2 | 0 |
| market_value/DEF/multi | 61,241 | 18,390 | 3.33 | 90 | 73 | **163** | 159 | 2 | 2 |
| market_value/MID/single | 13,815 | 13,815 | 1.00 | 84 | 48 | **132** | 130 | 2 | 0 |
| market_value/MID/multi | 49,067 | 17,218 | 2.85 | 90 | 77 | **167** | 163 | 2 | 2 |
| market_value/FWD/single | 12,249 | 12,249 | 1.00 | 81 | 67 | **148** | 146 | 2 | 0 |
| market_value/FWD/multi | 40,442 | 14,758 | 2.74 | 87 | 51 | **138** | 134 | 2 | 2 |
| **TOTAL** | | | | **1,764** | **1,126** | **2,890** | **2,805** | **61** | **24** |

Counts are post-duplicate-removal. Machine-readable: `hybrid/pools/POOL_INVENTORY.csv`.

### 1.2 Verification performed

* **Development population is identical to the classical arm in all 24 units** — key
  sets compared exactly (`obs_id`, or `pid`+`depth` for classification_B, or `pid`
  for classification_A/DEF/single). Zero rows on either side only. The pools are
  already development-only; the stage-3 reader drops test rows in one code path and
  treats the enriched layer's `split` column as authoritative.
* Candidate and target frames are row-for-row aligned; keys unique; no all-NaN and
  no constant candidate column.
* Duplicate removal re-checked: every removal in these 24 pools sits at |r| = 1.000000
  with affine residual below the 1e-6 tolerance, and **orig–orig removals are 0**.
  Nothing was removed for being merely highly correlated.

### 1.3 What the hybrid pool is, relative to the classical pool — read this before interpreting any result

After reconciling the `_s1` suffix (the classical arm names a cutoff-season column
`Accurate passes, %` where the hybrid pool names it `Accurate passes, %_s1`; the two
were verified **bit-identical** on common rows), the classification comparison is:

* **1,080 of the 1,176** hybrid original predictors match a classical candidate.
* **612 of the 1,692** classical candidates have **no** hybrid counterpart. These are
  the classical arm's hand-engineered layer: `A1–A6` (market-value trajectory),
  `BA_*`/`BB_*`/`BC_*`/`BD_*` (slope, `vs_prev`, `vs_peak`, `vs_mean_prior` per
  metric), `C1–C3` (league progression), `D1`, `E1–E2` (history extent) and the
  `F0xx` composites.
* The 96 hybrid originals with no classical counterpart are the injury block
  (`inj_count`, `inj_days_out`, `inj_max_days`) and the prior-transfer block
  (`tm_prior_*`).

So the hybrid arm is **not** "classical pool plus MALMAS features". It is:

> the shared raw cutoff-season and static base (~1,080 variables), with
> **MALMAS-generated features replacing the classical arm's hand-engineered
> history and composite layer**.

That is the scientifically interesting contrast — generated features versus
hand-engineered features on a common base — but it must be stated, because a
hybrid-versus-classical comparison is **not** a nested-pool comparison and any claim
that the hybrid pool "adds" to the classical one would be false.

---

## 2. The approved classical procedures

The two objectives have genuinely different procedures. Both have a frozen reusable
implementation whose author's note states it is intended for the MALMAS/hybrid pools.
**Neither rule is re-implemented here.**

### 2.1 Career classification — `clsfs.py` (approved 2026-12-22)

`stage_02_classical/career_classification/feature_selection/final/select/clsfs.py`
API: `fit(frame, candidates, unordered=[...], config=APPROVED) -> Selection`,
`transform(frame, sel)`. Depends only on numpy/pandas/scipy.

| stage | rule |
|---|---|
| 0 validity gate | coverage ≥ 50%, non-constant on own complete cases, ≥ 20 complete cases. Failures are **PARKED with a recorded reason**, never silently dropped. |
| 1 pooling | unordered levels held by < 10 **distinct players** pooled to `__other__`. Missing stays missing. |
| 2 relevance (numeric/ordinal) | η² ≥ **0.0085**, \|Spearman ρ\| ≥ **0.085**, max\|Cliff δ\| ≥ **0.12495** over scoreable contrasts — **pass ≥ 2 of 3**. |
| 2 relevance (unordered) | group ω² ≥ **0.010** on the pooled variable — one criterion only, because ρ and δ need an ordering the variable lacks. |
| 3 encoding | one-hot on pooled levels, **no hand-dropped reference level**. |
| 4 redundancy | \|Pearson r\| ≥ **0.90** on pairwise-complete rows (floor ≥ 100 rows and ≥ 50 distinct players), pruned iteratively, walk order (−\|r\|, a, b). |
| 5 representation | survivors are the selection. **No count, quota, budget or position-specific rule.** |

Classes `Regular / Elite / Superstar`; contrasts Regular–Elite, Elite–Superstar,
Regular–Superstar. η² is the share of **the feature's** variance between classes; no
p-value is taken from F anywhere.

**Five-step retention rule**, decided on the pair's **common rows**:
1. more relevance criteria passed on the common rows;
2. higher η² where the margin is material (≥ 0.005);
3. higher coverage over the whole frame;
4. higher η² at any margin — an ordering device, explicitly not a significance claim;
5. lexicographic.

### 2.2 Market value — `gsel.py` (approved 2026-12-23)

`stage_02_classical/market_value/final/selection/scripts/gsel.py`
API: `select(panel_dev, candidates, measures, target_cols, categorical=, id_col=)`.

| stage | rule |
|---|---|
| relevance | \|Spearman ρ\| ≥ **0.050** **OR** bias-corrected correlation ratio η ≥ **0.050**, at **any** of the three horizons. η = `sqrt(max(ε², 0))`, over **decile groups of the FEATURE** (or a categorical's own levels). **The target is never discretized.** |
| redundancy | among relevant variables, \|Pearson r\| ≥ **0.90**, resolved iteratively in descending \|r\| on **common rows**, by: 1 criteria passed · 2 correlation ratio, material margin (Δε² ≥ **0.005**) · 3 coverage · 4 correlation ratio, immaterial margin · 5 lexicographic. |
| categoricals | pooled below **10 distinct players**, screened as **one variable each**, kept out of the numeric redundancy graph; indicator-level redundancy belongs to encoding. One-hot **after** the variable survives, reference level dropped. |
| measurement floor | `MIN_N = 200` rows. |

Targets are the three horizons `y_1`, `y_2`, `y_3` (log growth rate relative to the
cutoff valuation). Relevance is "at any horizon" — a variable useful for one horizon
is retained for the shared vector.

**Threshold provenance, to be reproduced verbatim in the write-up:** 0.050 was chosen
by review over the recommended 0.070 because at 0.100 the `vs_prev` operator retains
0 of 35 and the league-level block 1 of 12 — strict thresholds delete parts of the
approved design rather than filter it. 0.050 is half the published small-effect floor
(Cohen 1988) and is labelled a study-specific adaptation throughout. No claim of
universal optimality, genuine association or predictive improvement is made.

### 2.3 Data-split requirements — identical in both arms

Both procedures are **fitted on DEVELOPMENT ROWS ONLY**. `clsfs.fit` sees only the
rows it is handed; `gsel.select` takes `panel_dev`. The hybrid pools are already
development-only and verified row-identical to the classical arm (§1.2), so no
re-splitting is required or permitted.

Final datasets carry all rows of all splits with identifiers, target and split
unchanged; only the *fitting* is restricted. Refitting inside a CV fold is the
ordinary path for both implementations.

---

## 3. Applying the procedures to the hybrid pools

### 3.1 What transfers unchanged

Relevance rules, thresholds, the 2-of-3 and OR logic, the |r| ≥ 0.90 redundancy
threshold, both five-step retention rules, pooling at 10 distinct players, the
validity gate, and the development-only discipline. **No threshold is re-derived and
no rule is re-tuned for the hybrid pool** — doing so would make the procedure
pool-adaptive and destroy the comparison.

### 3.2 Adaptations required, with justification

**A1 — classify the 23 non-numeric candidates.** The approved classification config
declares `unordered=['foot', 'pos_primary']`. The hybrid pools contain 23 distinct
non-numeric candidates: those two (plus `pos_primary_s1`, the multi-unit name for the
same variable), two datetime columns, and **18 MALMAS-generated categoricals** that
did not exist in either classical pool. Each must be routed, and the routing changes
which criteria apply:

| candidate | levels | proposed routing |
|---|---|---|
| `foot` | 2–4 | unordered → ω² / η only (as approved) |
| `pos_primary`, `pos_primary_s1` | 5–26 | unordered → ω² / η only (as approved; `_s1` is the same variable) |
| `low_vertical_accuracy_tail_flag` | 2 | **numeric 0/1** — a binary feature's correlation ratio is well defined, and the market-value arm already recorded this precedent when `HC1` and a 92%-zero feature were mis-binned |
| 14 `*_band` / `*_stage` / `*_phase` features | 3–4 | **ordinal integer code**, then the full numeric treatment — these are ordered by construction (age, height, workload, precision bands) and discarding the order would waste two of three criteria |
| `career_phase_by_competitive_context` (24), `competition_context_cell` (8) | 8–24 | **unordered** — interaction cells with no natural order |

*Justification:* the approved rule already distinguishes ordered from unordered and
applies different criteria to each. Routing a genuinely ordered band as unordered, or
an interaction cell as ordinal, would misapply the approved rule rather than preserve
it. The ordinal codes are read from the band labels, never fitted.

**A2 — the two datetime candidates.** `tm_prior_max_fee_date_s1` and
`tm_prior_last_paid_date_s1` appear in 12 of 24 units with up to 1,614 distinct
values. **The classical classification pool contains no date-valued candidate at
all**, so there is no precedent to follow. They cannot enter Spearman or a decile
correlation ratio as datetimes. Options in §4.

**A3 — market value needs a measures builder.** `gsel.select` does **not** compute the
measurements frame; the caller supplies one row per (variable, horizon) carrying
`abs_rho` and `eta`. The classical arm built it in `g01_measures.py`. The hybrid arm
must build the same frame for the new candidates, calling the **same primitives**
(`g00_stats.eta_corrected`, `g00_stats.feature_groups`, `BINS = 10`, scipy Spearman).
This is the only new computation in the arm, and it reproduces the approved
measurement exactly rather than reinterpreting it. It will be validated by
recomputing a sample of the classical arm's own recorded measures and matching them.

**A4 — the classification permutation null does not transfer.** `clsfs.py`'s author's
note is explicit: the null is pool- and population-specific. The classical arm's
reported null rates (5.4/8.2/12.5/23.5%) and FDP estimates are **not quotable** for
the hybrid pool. `clsfs.restricted_permutation` is provided and permutes each
player's whole label block among players with the same number of rows — which is the
correct handling of the repeated-`pid` structure. Whether to spend the compute on a
hybrid null is a decision in §4.

**A5 — clustered observations.** Every multi unit and all of market value has
repeated players (market_value/DEF/multi: 61,241 rows over 18,390 players, 3.33 per
player; classification_B is keyed by `pid`+`depth`, so one player appears at several
history depths). The approved procedures already handle this where it matters —
pooling support is counted in **distinct players**, the redundancy floor requires
≥ 50 distinct players, and the permutation null permutes player blocks. No row-level
resampling or row-level split may be introduced anywhere in this arm.

**A6 — cost of the redundancy graph.** `pair_matrix` is O(n²) in candidates and
linear in rows. The largest unit is market_value/DEF/multi at 163 candidates ×
61,241 rows. The classical arm already ran this scale; the note to compute the matrix
once per unit and reuse it is carried forward.

### 3.3 Proposed procedure, per unit

1. Read `candidates.csv`, `candidates.parquet`, `targets.parquet` from the LLM SELECT
   data directory. Assert development-only and key alignment against
   `outputs/REGISTRY.csv`. Read nothing else from stage 3.
2. Route every candidate by type per A1/A2; record the routing with its reason.
3. **classification_A / classification_B** — `clsfs.fit(dev, candidates,
   unordered=[...], config=APPROVED)`, then `clsfs.transform`. Report both counting
   units: candidate **variables** and feature **columns**.
4. **market_value** — build the measures frame (A3), then `gsel.select(panel_dev,
   candidates, measures, target_cols=['y_1','y_2','y_3'], categorical=[...],
   id_col='pid')`, then `gsel.encoded_columns`.
5. Materialise `X` and aligned `y` per unit under `hybrid/out/<obj>/<POS>_<s|m>/`,
   carrying identifiers unchanged.
6. Emit per unit: relevance table (every candidate, every statistic, its criteria and
   its fate), redundancy decisions (dropped, kept, |r|, rows, step, reason), pooling
   and encoding spec, parked features with reasons, and the dimension summary.
7. Validate: recompute every recorded statistic from the frozen output's development
   rows; assert no all-NaN or constant column; assert targets byte-identical to
   source; assert the development population still matches the classical arm.

### 3.4 Deliberately excluded

No model fitting, no cross-validation, no imputation, no scaling, no resampling, no
count or budget target, no position-specific rule, no threshold re-derivation, no use
of any LLM SELECT output, and no correlation pruning other than the approved
|r| ≥ 0.90.

---

## 4. Outstanding decisions — approval needed

**D1. The two datetime candidates.** SUPERSEDED - see CATEGORICAL_DATETIME_TREATMENT.md and DEV_TEST_AND_VALIDATION.md O1. The "park them" recommendation below rested on an assumption that measurement disproved: coverage is 0.67-0.80 in the classification multi units (passes the gate) and gsel has NO coverage gate. Revised recommendation: elapsed days before cutoff.
  * **(a) Park them**, recorded with the reason "date-valued, outside the approved
    measurement scope" — most conservative, keeps the arm strictly inside the
    approved rule. *Recommended.*
  * (b) Convert to "days before cutoff" and treat as numeric. Defensible and
    informative, but it introduces a derived feature the approved pool never had, and
    their 66–80% missingness is structural ("no prior paid transfer"), so the
    measured association would be computed on a self-selected subpopulation.
  * (c) Convert to a binary "has a prior paid transfer" indicator — but
    `tm_prior_paid_transfer_count` is already in the pool and would make it redundant.

**D2. The 14 ordinal band features.** Confirm the A1 routing — ordinal integer code
then full numeric treatment. The alternative (treat as unordered, ω² only) is
available and stricter; it would apply one criterion instead of three and is the more
conservative reading of "unordered categorical".

**D3. The hybrid permutation null.** Recompute per pool with
`clsfs.restricted_permutation` (cost: 24 units × B permutations × the full relevance
pass), or omit and state that no null is claimed for the hybrid pool. Omitting is
cheaper and honest; recomputing is the only way to report a hybrid FDP. **The
classical arm's figures may not be reused either way.**

**D4. Reporting the §1.3 non-nesting.** Confirm that the hybrid-versus-classical
contrast is to be reported as "MALMAS-generated features replacing the hand-engineered
history/composite layer on a shared raw base", not as an augmented superset. This
changes what the arm can claim and should be settled before any result is written.

**D5. `classification_B` identity.** It is keyed by `pid`+`depth`, so the same player
contributes several rows at different history depths. Confirm that distinct-player
support counting (already in both procedures) is sufficient, and that no
depth-stratified handling is wanted.

---

## 5. Directory layout

```
hybrid/
  docs/   HYBRID_SELECTION_PLAN.md   (this file)
  pools/  POOL_INVENTORY.csv         (the 24 pools, counts and composition)
  impl/   (empty until approval)
  out/    (empty until approval)
```

Nothing outside `hybrid/` is written by this arm.
