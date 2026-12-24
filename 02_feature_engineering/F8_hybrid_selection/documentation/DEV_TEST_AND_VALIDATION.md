# Hybrid arm — Development/Test materialisation, validation plan, runtime

Companion to `HYBRID_SELECTION_PLAN.md` and `CATEGORICAL_DATETIME_TREATMENT.md`.
**Nothing has been selected.** Scope: 24 units (cA, cB, mv).

---

## 1. Development / Test — the finding (brief item 7)

### 1.1 MALMAS feature values exist for DEVELOPMENT ONLY

Measured by comparing each cell's full row count in `INPUT_SPECIFICATION.json`
against the rows actually present in `outputs/malmas/<unit>/features.parquet`:

| | rows |
|---|---|
| spec rows, all splits, 24 units | 279,859 |
| rows MALMAS materialised | 224,234 |
| **test rows with NO generated feature value** | **55,625** |

This is by design, not an omission. `Cell.test_schema_frame()` hands the generating
agents a **zero-row** frame carrying only the schema and dtypes (MALMAS plan §12.2),
and `Cell.development()` drops test rows in a single code path, treating the enriched
layer's `split` column as authoritative. **No generating agent saw a single test
observation.** That is the leakage guarantee the design was built around, and it is
why test values must now be computed rather than read.

Selection will use Development only, which is already what the pools contain and is
what both frozen procedures require.

### 1.2 How Test values will be obtained

Each unit carries `defs/` — the frozen feature-definition modules — plus a provenance
row per feature naming its `implementation` module, `entry_point`, `source_digest`
and `logic_digest`. Test values come from **running those frozen modules on the test
rows**. Nothing is re-generated and no agent is called.

The complication is that not every definition is row-wise. Provenance carries
`population_dependent` / `fitted_per_fold` flags:

| | generated candidates |
|---|---|
| flagged `population_dependent = False` | 697 |
| flagged `population_dependent = True` | 429 |
| **total** | **1,126** |

Population-dependence is concentrated in the **single** units (e.g. 29 of 32 in
cA/DEF/single, 56 of 67 in cA/FWD/single) and is near-absent in the multi units — in
a single-season unit there is no history to aggregate, so the agents reached for
cross-sectional comparisons (percentile within tier, z-score against peers).

**Two corrections to that flag, both measured, both important:**

1. **The flag is over-inclusive.** It is largely inherited at module level: only 328
   of 339 modules vary it per feature. Example: `completed_progressive_passes_per_90`
   is flagged `True`, but its formula is
   `Progressive passes per 90 × Accurate progressive passes, % / 100` — purely
   row-wise. 269 features are flagged `True` while their recorded formula shows no
   cross-row operation.
2. **The flag is also under-inclusive in five cases, which is the dangerous
   direction.** These are flagged `False` but are genuinely population-dependent:
   `progressive_pass_pooled_pctile_mean_obs`, `through_pass_outlier_tag_obs`,
   `box_pass_high_volume_share`, `prog_pass_volume_peak_share` (all cB/MID/multi) and
   `xA_high_quality_season_share` (cB/MID/multi). Their formulas say "pooled
   **population** percentile" and "across **all players**". Reading the code confirms
   it — `xA_high_quality_season_share` calls

   ```python
   def _pooled_p75(mat):
       vals = mat.to_numpy(dtype=float).ravel()      # EVERY row, not this row
       vals = vals[~np.isnan(vals)]
       return float(np.quantile(vals, 0.75))
   ```

   `mat` is whatever frame the function is handed. Calling the module on test rows
   would recompute the threshold **from the test population**, producing a feature
   that does not match its own development definition. Two features in the
   categorical set are affected the same way: `low_vertical_accuracy_tail_flag` (a
   within-tier bottom quartile) and `career_phase_by_competitive_context`.

   Two further features — `interception_history_percentile_s1` and
   `interceptions_self_zscore_latest` — look cross-row but are computed **within each
   row's own slot columns**, so their `False` flag is correct.

**Therefore the materialisation rule is:**

> A feature is treated as row-wise **only if** its provenance flag says `False`
> **and** an inspection of its code path confirms no population statistic. Everything
> else goes through fit-on-development / apply-to-test. When the two disagree, the
> stricter reading wins.

**Procedure, per unit:**

1. **Row-wise features** — call the frozen module on the test rows directly. Verify
   by re-running the same module on the development rows and asserting the output is
   **bit-identical** to the stored `features.parquet` column. A feature that fails
   this check is reclassified as population-dependent, not patched.
2. **Population-dependent features** — run the module on the **development rows** to
   capture the fitted quantities (quantile cutpoints, group means and SDs, group
   boundaries, category maps), freeze them as an explicit parameter object, then apply
   those frozen parameters to the test rows. The development output must again
   reproduce `features.parquet` bit-identically.
3. **Test rows never contribute to any fitted quantity** — not to a quantile, a group
   mean, a pooling decision, a category level set, or a selection statistic.
4. Record per feature: module, entry point, `source_digest`, `logic_digest`, the
   route taken (row-wise vs fitted), the fitted parameters, and the reproduction
   check.

### 1.3 Ordering relative to selection

Test materialisation is **not required before selection** and will not be run first.
Selection reads development rows only, so the correct order is: select on
development → materialise test values **for the selected features only** → assemble
final datasets. This avoids computing test values for the ~45% of candidates that
selection discards, and removes any possibility of a test-side quantity influencing
a selection decision.

---

## 2. Statistical validation plan (brief item 4)

Approved thresholds are preserved exactly; every empirical figure is recomputed on
the hybrid pools. The two arms validated differently and that difference is kept.

### 2.1 Career classification — permutation null included

The classical arm used **50 restricted player-block permutations per dataset**
(`METHODOLOGY.md` §2.3). `clsfs.restricted_permutation` permutes each player's whole
label block among players with the same number of rows, which is the correct
treatment of repeated observations. This will be recomputed for the hybrid pools.

**The classical arm's own null and FDP figures (5.4/8.2/12.5/23.5% and
7.8/9.8/12.8/19.4%) are not quotable for the hybrid pool** — the null is pool- and
population-specific, as `clsfs.py`'s author's note states. Reported per unit and
pooled: observed pass rate, null pass rate, pass-rate gap, estimated FDP, and the
GK/outfield ratio (the classical arm's assumption-free statement).

The classical arm disclosed that the permutation-stage redundancy step is an
approximation (10 of 133 pairs had incomplete overlap); the same disclosure will be
reproduced beside the hybrid tables.

### 2.2 Market value — no permutation null

`THRESHOLD_SENSITIVITY.md` states plainly: "Nothing is recomputed: no association,
**no permutation**, no alternative measure, no model." The market-value arm has no
permutation null, and inventing one for the hybrid arm would depart from the approved
methodology. Its validation is:

* the **threshold sensitivity sweep** over the threshold ladder, recomputed on the
  hybrid measurements, with the finding that post-redundancy sets are **not nested
  across thresholds** even though relevance sets are (a feature kept at a strict
  threshold can be dropped at a looser one, because the looser rule makes its
  near-duplicate relevant and the pair then conflicts) — compare recorded sets, never
  assume a subset relation;
* a `g08`-equivalent validation suite, including the check that a recorded Spearman
  recomputes on **development rows** and differs from the all-rows value.

### 2.3 Retention by professional / economic category

Reported for both arms, using each arm's own approved taxonomy — they differ:

* **classification**: `block` (current / historical A / B / C), `block6` (economic
  development, economic information, engineered current, other current context, other
  historical, professional development, raw professional), `group`.
* **market value**: `gtax.pro_category` — goalkeeping, discipline, finishing, chance
  creation, progression and carrying, defending, duels and aerial, passing.

MALMAS-generated features carry no such label. They will be assigned by the **same
rule objects** (`gtax.PRO_RULES` regexes for mv; the classification block mapping for
cls), with any feature the rules do not match reported honestly as `unmatched`
rather than forced into a category.

### 2.4 Original vs MALMAS-generated contribution

Per unit and pooled: candidates, relevant, redundancy-removed and selected, split by
origin; retention rate by origin; share of the final vector by origin; and the
redundancy decisions where an original and a generated feature met, recording which
won and at which step of the five-step rule. Counting will keep the two units
separate throughout — candidate **variables** and feature **columns** are different
numbers and both are reported, as the classification methodology requires.

---

## 3. Non-nested pools (brief item 6)

Documented in `HYBRID_SELECTION_PLAN.md` §1.3 and carried into every comparative
table. In one line: after reconciling the `_s1` suffix — the classical arm names a
cutoff-season column `Accurate passes, %` where the hybrid pool names it
`Accurate passes, %_s1`, and the two are **bit-identical** on common rows — 1,080 of
1,176 hybrid originals match a classical candidate, while 612 of 1,692 classical
candidates have no hybrid counterpart (the whole hand-engineered layer `A1–A6`,
`BA_*`/`BB_*`/`BC_*`/`BD_*`, `C1–C3`, `D1`, `E1–E2`, `F0xx`), and 96 hybrid originals
(the injury and prior-transfer blocks) are absent from the classical pool. The arms
therefore differ in **two** ways at once, and no result may be reported as though the
hybrid pool were an augmented superset.

---

## 4. Estimated execution time

Measured, not guessed. `clsfs.fit` timed on three real hybrid units (results
discarded, nothing written); market-value costs timed on the dominant primitives.

| stage | measurement | estimate |
|---|---|---|
| `clsfs.fit`, per unit | 0.06 s (cA/GK/single) · 0.40 s (cB/DEF/single) · 0.53 s (cB/DEF/multi) | **< 15 s** for all 16 units |
| mv measures frame, largest unit | mv/DEF/multi: rank measures 36.5 s per horizon × 3, deciles 1.9 s, Pearson matrix 2.2 s | ~115 s |
| mv, all 8 units | the four multi units dominate | **8–12 min** |
| mv redundancy + encoding | iterative, on common rows | **2–4 min** |
| classification permutation null | 50 permutations × 16 units × ~0.4 s | **6–10 min** |
| validation, sensitivity sweep, reports | recomputation + document generation | **5–10 min** |
| **total selection + validation** | | **25–40 min** |

Test materialisation, run afterwards and only for selected features, adds an
estimated **10–20 min** (dominated by re-running modules on 55,625 test rows and the
bit-identical development reproduction checks).

No API calls. No cost. Single machine, no parallelism assumed.

---

## 5. Decisions still open

Everything in `CATEGORICAL_DATETIME_TREATMENT.md` needs a yes or no — 23 features,
recommended as 15 ordinal, 5 unordered, 1 binary, 2 datetime-to-elapsed-days.

Three points inside it are genuine judgement calls rather than bookkeeping:

**O1 — the datetime recommendation changed after measurement.** The earlier plan
recommended parking both date features on the assumption that the ≥ 50% coverage gate
would park them anyway. That assumption was wrong. Coverage is **0.67–0.80 in the
classification multi units** (so they pass the gate and will be screened), and
`gsel` has **no coverage gate at all** — coverage there is only a redundancy
tie-break. The decision cannot be deferred to the gate, so the recommendation is now
elapsed-days with the subpopulation restriction recorded as a limitation.

**O2 — `height_band` is two different features sharing one name.** cB/DEF/single uses
`under_185 / 185_to_191 / over_191`; mv/GK/multi uses `short / average / tall /
very_tall` plus an `unknown` level. They were generated independently with different
cut points. They must be encoded separately per unit and never pooled or compared
across units, and mv/GK/multi's `unknown` must be restored to missing rather than
given an integer.

**O3 — whether to recompute the classification permutation null at all.** It is the
largest single cost (6–10 min) and the only way to report a hybrid FDP. The
alternative is to omit it and state that no null is claimed for the hybrid pool.
Either is defensible; reusing the classical arm's figures is not.
