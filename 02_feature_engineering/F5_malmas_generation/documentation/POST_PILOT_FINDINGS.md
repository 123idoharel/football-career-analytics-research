# MALMAS post-pilot corrections and findings

2026-12-21. Everything below is measured from the three completed pilot runs.
No paid call was made in this round. All pilot artefacts are preserved; the only
additions are `feature_provenance.csv`, `features_full_development.parquet` and
the renamed `feature_identity.superseded.csv`.

**Pilot totals: 658 candidates, 209 billed calls, $0.5833, 2.41 h.**

| run | cell | rounds | cand | calls | spend | status |
|---|---|---|---|---|---|---|
| p1d | classification_A/MID/single | 4 | 373 | 78 | $0.2040 | FAILED at export, recovered |
| p2d | destination_performance/GK/multi | 3 | 135 | 51 | $0.1208 | complete |
| p3d | market_value/DEF/multi | 3 | 150 | 80 | $0.2585 | complete |

---

## 1. Confirmed corrections

### 1.1 The analysis script

**The crash.** `grp.transform` resolved to `DataFrame.transform`, the bound
method, so `.dropna()` on it raised. It is `grp['transform']`.

**The acceptance counts were not inconsistent -- they were six different
populations reported as one.** The chain is now explicit and reproduces every
run exactly:

| run | generated | evaluated | valid | gain>0 | -top4 | -name | persisted |
|---|---|---|---|---|---|---|---|
| p1d | 373 | 373 | 371 | 214 | 129 | 4 | **81 = 81** |
| p2d | 137 | 135 | 121 | 22 | 0 | 0 | **22 = 22** |
| p3d | 152 | 150 | 138 | 101 | 35 | 0 | **66 = 66** |

Two things had been missed. The persistence limit is **4**, not 5:
`config.long_memory_feature_num = 4` is what `runner.py:638` passes, and
`persist_top`'s own `top_k: int = 5` default is dead code. Simulating at 4
reproduces 81/22/66 exactly; at 5 it gives 97/22/78. Second, `persist_top`
silently skips a feature whose NAME already exists in the working frame
(6 in p1d, 1 in p3d) -- upstream behaviour, now counted rather than absorbed.

`gain` is the **mean** across targets, not the max.

**The historical-depth claim was a measurement error.**
`infer_min_slots_required` returns 1 whenever the code calls any of
mean/sum/max/min/std/median/count or any NaN helper. Nearly every feature does,
for some purpose. A flat 1 across 658 candidates is the M8 gate passing, not a
statement about history. It answers "may this run for a player with one observed
season?", and 1 is the correct, desirable answer.

Depth measured properly, from the slots the code actually reads:

| setting | candidates | deepest slot read | read slot 2+ |
|---|---|---|---|
| multi | 285 | {1: 6, 2: 8, 4: 9, 5: 262} | **279 (97.9%)** |
| single | 373 | no `_s{n}` columns exist | n/a |

Pooling a single-season cell with two multi-season cells is what made depth look
uniform. P1 is a `single` cell; its zeros are a property of the cell.

**P1 is now reported as two distinct claims.** Originally persisted, per the
live log: **81**. Recovered offline from saved definitions: **85** -- the wider
set, because it also holds the 4 that a name collision blocked from persisting.
Persisted features not recoverable: **0**.

### 1.2 Population dependence now fails closed

This was a real leak. An uncovered operation was noted and then fell through to
pandas, which pools every row in the frame it is handed; during fold evaluation
that includes the validation rows. Measured across the pilot:

| operation | executions |
|---|---|
| `groupby.transform("size")` | 35 |
| `groupby.rank(pct=False)` | 10 |
| `groupby.transform(<lambda>)` | 1 |

All three are now replayed against the fit rows only:

- **`size`** -> the fitted group count. A group with no fit row has a fitted
  size of exactly 0 -- the true statistic, not a missing value. Stated because
  it is a modelling choice.
- **`rank(pct=False)`** -> the same average-method position, undivided.
- **a callable** -> replayed only when it REDUCES each group to one value;
  then the fitted value broadcasts exactly like a named aggregation.

Anything still unreplayable (a non-average tie rule, a non-reducing lambda)
raises `PopulationLeakRefused` instead of pooling. Refusing turns a silent leak
into a rejected candidate: the pool loses a feature, the evaluation keeps its
meaning.

Verified against the 9 real pilot definitions that use these operations:
**uncovered = 0, and 46 columns differ from the pooled run.** The leak was real
and the correction changes the numbers.

Population statistics continue to use the complete permitted fold-training
reference population, independently of the evaluation sample.

### 1.3 The sandbox false positive

`save = _slot_matrix(df, "Save rate, %")` -- an ordinary local variable in the
goalkeeper cell -- was rejected as though it were `np.save`. A name in
`FORBIDDEN_ATTRS` is now rejected when it is an **attribute**, or **imported**,
or **not locally bound**. The import route stays closed because the bare-name
check was load-bearing for `from pandas import read_csv`.

17/17 probes: six legitimate locals pass; `np.save`, `df.to_csv`,
`pd.read_csv`, from-import, aliased import, import-then-shadow, unbound call,
dunder access and `open` all still rejected.

### 1.4 Provenance was wrong in three ways

`_agent_labels()` invented `agent0..agent5` (upstream exposes no `agent_names`)
and stamped every feature `n_rounds - 1`. Because those invented labels never
matched the real agent keys in `_recorded_formulas()`, **every** formula lookup
missed and `unique_concat` fell back to hashing the column VALUES -- so the
column named `logic_digest` in fact held a values hash, and `fillna(0)` made an
all-NaN column hash like an all-zero one. Keying on `(name, digest)` then
recorded **0** duplicates, because all the names are distinct.

`malmas_adapter/provenance.py` derives provenance from the `persisted` events
and keeps three digests apart:

| digest | what it identifies | what it settles |
|---|---|---|
| source | the normalised definition MODULE | which code produced it |
| logic | the agent's description | nothing on its own -- a hint |
| values | the materialised column | **duplication, decisively** |

| run | features | agents | rounds | source | logic | values | exact duplicates |
|---|---|---|---|---|---|---|---|
| p2d | 22 | 6 | 0/1/2 | 15 | 22 | 17 | **5** |
| p3d | 66 | 6 | 0/1/2 | 18 | 66 | 63 | **3** |

All 8 duplicates are across **different agents**, with different names **and**
different descriptions. No description-based test would have found them.

---

## 2. Measured pilot findings

### 2.1 Round contribution

Persisted per round: p2d **11 / 5 / 6**, p3d **24 / 21 / 21**.

Best gain decays in p3d (0.00427 -> 0.00192 -> 0.00075) but the median
persisted gain holds near 0.0004. In p2d round 1 is nearly worthless
(best +0.00003) yet round 2 recovers (+0.00086), so **the decay is not
monotone** and a two-round configuration cannot be justified on it: round 3
still supplies 27% of p2d's features and 32% of p3d's.

### 2.2 The ten-candidate budget

**It works as a volume control, not as a quality ordering.** Agents self-limit
to 9-11 per agent-round against P1's 16. The cap bound only **4 times** across
both runs, each setting aside exactly one feature.

Whether agents put their best ideas first:

| run | Spearman(position, gain) | best within first 10 |
|---|---|---|
| p1d (no instruction) | +0.038 | 15/23 |
| p2d (instruction) | median +0.067 | 15/15 |
| p3d (instruction) | **-0.110** | 14/18 |

The instruction produces at most a weak effect, and p2d's 15/15 is not evidence
-- those agents emitted at most 11 features, so "the first ten" is nearly all of
them. **The honest reading: agents do not reliably order by eventual gain.**
Because truncation almost never happens, this costs little: 4 features set
aside in total. Truncation is a backstop, and it is behaving like one.

### 2.3 All-null features -- root cause established

26 all-null verdicts across the two multi cells. Two hypotheses were tested and
refuted first: it is **not** deep-slot starvation (all-null candidates read
*shallower* slots, 4.31 vs 4.85) and **not** the evaluation sample (sample and
full population agree: 0%/0%, 21%/23%, 100%/100%).

The cause is a single mechanism with two forms. **The agent names a column it
cannot read, and its own defensive helper returns NaN instead of raising.**

- **p2d, 14 of 14**: the column does not exist in any spelling. Agents
  underscore spaces and convert punctuation -- they write `Exits_per90_s1`
  where the real column is `Exits per 90_s1`, and `Save_rate_pct_s1` for
  `Save rate, %_s1`.
- **p3d, 8 of 12**: the column exists in the development frame but is **not in
  the cell's permitted inputs** (442 of 894 columns). On the full frame these
  features are healthy (0-23% NaN); on the permitted frame they are 100% NaN.
  The remaining 4 are genuinely all-null on any frame.

This is worth fixing at the prompt level -- giving agents the permitted column
names verbatim -- and would recover roughly 10% of candidates in multi cells.
**It is a methodological change and is NOT implemented.**

### 2.4 Quality and diversity

| run | agents | families | median pairwise \|r\| | pairs > 0.95 |
|---|---|---|---|---|
| p2d | 4-5 per agent, all 6 represented | 6 | 0.048 | 8 of 231 |
| p3d | 10-12 per agent, very even | 7 | 0.058 | 15 of 2080 |

Redundancy is low. The professional families are spread across goalkeeping,
passing, defending, availability, valuation, tier/club and trajectory, so the
pool is not concentrated in one kind of construction.

### 2.5 Is further efficiency justified? No.

The measured evaluation cost is
**seconds/candidate = 3.550 + 0.000401 x rows + 1.399 x targets**
(an exact fit to three observations: 553/1 -> 5.17 s, 3461/6 -> 13.33 s,
13194/3 -> 13.04 s; it has no residual and therefore no internal error estimate).

The row coefficient is small. Extending sampling to **every** cell over 10,000
rows -- including the three unsampled `destination_performance/*/multi` cells,
the most expensive in the run -- saves **0.60 h of 13.85 h, just 4%.**

**Sampling is not the lever; targets are.** `destination_performance` carries
10 targets, which costs 14 s per candidate before a single row is read. That is
not negotiable: the targets are the objective.

Recommendation: **no further efficiency change.** The remaining levers are
fewer rounds (rejected above on measured contribution) and a smaller cap
(already at 10, and rarely binding).

---

## 3. Production readiness

### 3.1 Features reproduce on the complete development populations

Every persisted feature was rebuilt from its saved definition against the frame
the candidate was entitled to read, on the **full** development population:

| run | features | rows | rebuilt | degenerate |
|---|---|---|---|---|
| p2d | 22 | 3,461 | **22/22** | 0 |
| p3d | 66 | **61,241** | **66/66** | 0 |

P3's 66 features were discovered against a 13,194-row evaluation sample and
materialise cleanly on all 61,241 development rows. This answers the sampling
question directly: **the sample constrains discovery, not materialisation.**

Written to `features_full_development.parquet` in each run directory. No LLM
call is needed to recompute them -- the definitions are executable Python.

One caveat found and fixed in the reproduction script itself, not the pilot:
coercing output to numeric destroyed `valuation_band_s1`, a legitimate
categorical, reporting a healthy column as degenerate.

### 3.2 The 32 production runs, from measured pilot data

| objective | cells | eval | API | total | spend |
|---|---|---|---|---|---|
| classification_A | 8 | 1.7 h | 2.2 h | 3.9 h | $1.31 |
| classification_B | 8 | 1.7 h | 2.2 h | 3.9 h | $1.31 |
| market_value | 8 | 4.0 h | 2.2 h | 6.2 h | $1.31 |
| destination_performance | 8 | 6.4 h | 2.2 h | 8.6 h | $1.32 |
| **all 32** | | **13.9 h** | **8.6 h** | **22.5 h** | **$5.25** |

Ranges: 18.5-26.5 h, $3.98-$6.52. Expected volume: ~4,640 candidates,
~2,112 billed calls, ~81,200 model fits.

The five most expensive cells are `destination_performance/{DEF,MID,FWD}/multi`
(63.5, 58.9, 57.7 min) and `destination_performance/{DEF,MID}/single`, all
driven by their 10 targets.

---

## 4. Remaining limitations

1. **The cost model is an exact fit to three points.** It cannot estimate its
   own error. The quoted ranges are judgement.
2. **Agents do not reliably prioritise.** Truncation is a backstop that rarely
   fires, so this is currently cheap, but a tighter cap would make it expensive.
3. **The all-null mechanism is understood but not fixed** -- roughly 10% of
   candidates in multi cells are lost to column names the agent cannot read.
   Fixing it is a methodological change awaiting approval.
4. **`persist_top` still drops a name-colliding feature silently.** It is now
   counted and reported, but the behaviour is upstream's and unchanged.
5. **Only `market_value/*/multi` is sampled.** Measured as nearly irrelevant
   (4%), so this is a documented choice, not an oversight.

---

## 5. Decisions requiring approval

Nothing below is implemented.

| # | change | measured effect |
|---|---|---|
| A | Give agents the exact permitted column names in the prompt | recovers ~10% of candidates in multi cells |
| B | Extend sampling to every cell over 10,000 rows | saves 4% of evaluation time -- **not recommended** |
| C | Reduce to two rounds | saves ~1/3 of runtime and spend; costs 27-32% of the feature pool -- **not recommended** |

**Recommended production configuration: unchanged.** Three rounds, six agents,
at most ten candidates per agent-round with no minimum, 200 trees, five
player-grouped folds, low effort, current sampling policy.

---

## 6. Proposal A, the sample discrepancy, and the leakage scope
*(added 2026-12-21, after approval of proposal A)*

### 6.1 Proposal A — agents now receive literal column names

**The defect.** `schema.build_description` sent each concept as a *pattern*,
`<base>_s<k>`, and left the agent to reconstruct the real name. Agents
sanitise: they wrote `Exits_per90_s1` for `Exits per 90_s1` and
`Save_rate_pct_s1` for `Save rate, %_s1`. Their own defensive
missing-column guard then returned NaN, the feature was null for every row,
and `reject_all_null` discarded it. This is where 14 of 14 P2 all-null
features came from.

**The change.** Every concept entry now carries `exact_columns`: the literal
names, verified in all 32 cells to equal the permitted input set exactly and
to contain no name that is not a real column. `_schema.column_names` states
the rule with a correct/wrong example, and the same rule is appended to all
six staged agent prompts under the gated `## FEATURE BUDGET` marker.

**Cost.** The payload grows 23–26% on multi-season cells (GK/multi 21,233 →
27,368 chars) and 6% on single-season. Input tokens bill at one fifth of
output, so the projected effect on the 32-run total is under $1.

**A defect found in the rule itself.** One revision built the `if_unsure`
text with `is not` standing between two string literals. Python read it as a
comparison operator, so the field parsed, imported and would have shipped the
boolean `True` into the payload. `t21` now asserts every value in
`COLUMN_NAME_RULE` is a string.

**A diagnostic, not a rejection.** `sandbox.near_miss_columns` records
`{written name -> the real column it almost certainly meant}` whenever a
string literal is not a real column but its sanitised form matches exactly one
real column's. It is recorded per candidate as `unknown_columns` and nothing
is rejected or rewritten on its basis. Replayed over the pilot definitions it
names 6 of the all-null columns in one P2 module and 0 in P3 — partial
coverage, because an agent that invents a concept outright, or builds its name
with an f-string, leaves no matching literal. Proposal A addresses the cause;
this only makes a recurrence legible.

### 6.2 The P3 sample size: 9,992, not 13,194 — RESOLVED

The run recorded `evaluation_population = 9,992`. An earlier ad-hoc call to
`cell.evaluation_sample(dev, 10_000)` returned 13,194, and that larger number
reached the cost model.

**The run is right.** `_sample_strata` composes its strata from whatever
columns the frame carries, and `max(1, ...)` keeps at least one player per
stratum:

| frame | columns | strata | rows drawn |
|---|---|---|---|
| `development(needed)` — what the run uses | 446 | 7 | **9,992** |
| `development()` — the ad-hoc call | 894 | 4,595 | 13,194 |

With 4,595 strata the per-stratum minimum dominates the draw. The run's frame
is the correct one and its draw is within 0.1% of the approved 10,000.

Two consequences. The cost model was refitted on (9,992, 3) and its
coefficients are now `3.554 + 5.566e-4·rows + 1.308·targets`. And because the
sensitivity is real rather than hypothetical, `runner.py` now refuses a draw
that exceeds the target by more than half, naming the stratum count, instead
of quietly scaling the run's cost.

### 6.3 Do the leakage corrections change the pilot's conclusions? NO

Three measurements, in increasing strength.

1. **Operation coverage.** 19 of 74 definition modules use an operation that
   the correction newly covers — 9 a bare `.rank()`, 9
   `transform('size')`, 1 `transform(lambda)`, 2 `.quantile(`. So the gap was
   not hypothetical. *(An earlier reading of the coarse
   `cross_row_primitives` column put this at zero; that column records only
   `groupby`/`transform`/`rank` and cannot see the `pct` flag or the callable.
   The figure above comes from scanning the sources.)*

2. **Values on the full population.** All 88 persisted features rebuild
   bit-identical to the pilot's own `accepted_features_development.parquet`.
   This alone proves little — with `fit_mask=None` the corrected module passes
   through by design.

3. **Values under a real fold mask** — the only place a leak could live. Each
   definition was executed twice, once with fold 0 held out and once pooled:

   | run | refused under the split | values differ split vs pooled | identical |
   |---|---|---|---|
   | p2d/dp_GK_m | 0 | 0 | 22 |
   | p3d/mv_DEF_m | 0 | 4 | 62 |

   **No persisted feature is refused**, so none was evaluated through a
   fall-through path. The 4 whose values are population-sensitive were already
   recorded `fitted_per_fold = True` in the pilot, so the split was honoured
   for them at evaluation time. The difference between split and pooled is the
   mechanism working, not a leak.

**Conclusion.** No pilot gain, acceptance or ranking changes. The correction
earns its place in production, where ~4,640 candidates will be evaluated and a
quarter of modules reach for an operation that previously fell through.

### 6.4 The feature matrix is now joinable

`features_full_development.parquet` carried no key: it aligned to the
development population by row order alone, which feature selection cannot rely
on. The key is now resolved and its uniqueness verified, because the cells do
not share one spelling — `market_value` is keyed `(pid, season)`, while
`destination_performance` carries no `season` at all and is keyed
`(pid, obs_id)`, with `pid` repeating across 3,461 rows for 2,082 players.
`pid` always travels besides, since it is the column the player-grouped folds
use. A cell with no unique key raises rather than exporting a positional
frame.

### 6.5 Per-feature source columns

`columns_read` is recorded while the whole module runs, so it is the
*module's* reads — attributing all of them to each feature overstates every
feature's dependencies (a 1-column ratio was credited with 64). Provenance now
carries `source_columns` and `source_columns_basis`:

| basis | p2d | p3d | meaning |
|---|---|---|---|
| `formula` | 18 | 60 | the formula names the columns outright |
| `sanitised_name` | 4 | 1 | the formula names none; the feature name does |
| `unresolved` | 0 | 5 | neither does; `module_columns_read` is left to stand |

83 of 88 resolve. The basis travels with the columns so a column named in a
formula is never read as one inferred off a name. Matching is
boundary-anchored after a false positive: `age` matched inside "Aver**age**",
attributing `age_s1..age_s5` to a feature whose text merely began "Average
sweeping actions".
