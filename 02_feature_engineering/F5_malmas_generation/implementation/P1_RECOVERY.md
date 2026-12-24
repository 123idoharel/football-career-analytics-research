# P1 recovery -- what was lost, what was recovered, what was not

2026-12-20. P1 (`p1d`, cell `classification_A/MID/single`) ran to completion:
**four rounds, 78 paid calls, $0.2040, 2,928 s, 373 candidates evaluated, 81
features persisted, zero truncations.** It then failed on its last line that
touches disk.

```
accepted = pd.concat([f for f in train_mem if len(f.columns)], axis=1)
accepted.to_parquet(...)
ValueError: Duplicate column names found: ['age_career_stage', ...]
```

P1 was **not re-run**. Everything below is reconstructed from what it had
already written.

---

## 1. The defect

Upstream returns **one frame per agent**. Two agents working the same cell
sometimes choose the same feature name. `pd.concat(axis=1)` keeps both columns
and parquet refuses the frame.

Measured in P1: **373 candidate records, 341 distinct names, 24 names produced
by more than one agent -- every one across agents, none within a single
agent.** Of those 24, **12 have a different formula** under the same name.

Identical gains give the duplicates away. `successful_progressive_passes_per_90`
was generated four times: `temporalfeature:r0` and `crosscompositional:r0` both
scored +0.00870, `localtransform:r2` and `localpattern:r2` both scored +0.00461.
Two agents, one formula, one round, one number.

## 2. The collisions reached further than the export

This was the part worth checking rather than assuming. `persist_top_features_
and_update_description` skips a feature whose name is already present:

```python
if fname not in pos.columns or fname in df_train.columns:
    continue
```

So the export was the *second* casualty. The first was persistence: a feature
from a later agent whose name another agent had already taken **never entered
the baseline at all**, whatever its own gain. In P1 that silently cost **4
distinct formulas**. The 81 `persisted` events carry 81 distinct names, which
is why nothing looked wrong at the time.

**Evaluation was not affected.** Upstream evaluates one agent's frame per
call, so a cross-agent collision cannot reach inside a single evaluation. Every
recorded gain stands, and none was recomputed.

## 3. Deterministic unique identifiers

`malmas_adapter/identity.py`, used by both the recovery and the live
finalisation, so the two cannot drift.

```
<name>                        the first formula seen under that name
<name>__<agent><round>_<h>    any further formula, h = sha256 of the
                              NORMALISED formula, first 8 hex
```

Three properties, each tested in `t17`:

- **Lossless.** The original name, formula, agent and round are retained for
  every feature. The identifier disambiguates the column; it never replaces the
  provenance.
- **Order-independent.** The suffix comes from the formula, not from the
  position in the list, so the same agent-round always yields the same
  identifier whatever order the agents finish in. Comments and blank lines are
  normalised away first, so one formula written twice is recognised as one.
- **Consolidation is recorded, never silent.** Where name *and* formula
  coincide, it is one feature found twice: one column is kept and every
  producer is listed in `duplicate_of`.

The rejected alternatives: deduplicating on name drops a distinct feature, and
positional suffixes (`_1`, `_2`) are not reproducible.

One defect was found by the test and fixed. The first version consolidated only
against the *first* digest seen for a name, so three agents who independently
wrote the same formula in round 1 produced three columns instead of one. The
rule is one column per distinct formula.

## 4. What was recovered, and what could not be

`python recover_run.py --run ../runs/p1d/cA_MID_s`

| | |
|---|---|
| definitions re-executed | **25 of 25**, 0 failed, 388 columns produced |
| development population | **553 rows**, index identical to the run's |
| persisted features recovered | **81 of 81** |
| distinct formulas the collision had blocked, now restored | **4** |
| recovered representation | **85 columns x 553 rows** |
| entirely-NaN columns | 0 |
| constant columns | 0 |

The saved definitions are re-executed through **the same restricted namespace
the run used** -- recovery gets no privileges the run did not have -- and the
entry point is resolved with the run's own `select_entry_point`, because the
agents name their own function (`derive_features`,
`build_derived_features`, `compute_age_peak_features`). Guessing a name would
have silently executed a helper.

Gains are **copied** from `candidates.jsonl`. Nothing was re-evaluated. Only
the column *values* were recomputed, because they were never serialised.

### Verified against the run's own measurements

Ten round-0 persisted features were re-evaluated against the round-0 baseline
(84 columns, as the run recorded). **Eight reproduce the recorded gain to
1e-9.**

### What cannot be recovered exactly -- stated plainly

**Two of the ten differ**, and both are population-dependent:

| feature | recorded | re-evaluated |
|---|---|---|
| `attacking_actions_pct_rank_within_club_tier` | +0.010587 | +0.006814 |
| `age_tier_zscore` | +0.014422 | +0.005868 |

The run's manifest records **20 of 25 agent-rounds as population-dependent
(share 0.80) and 1,200 refits performed**: under plan 10.4 a population
statistic is refitted on each fold's training set from the recorded
*primitives*. A materialised column carries values, not primitives, so
re-evaluating it cannot reproduce that refit.

**32 of the 85 recovered columns (38%) are population-dependent and carry this
caveat; the other 53 are row-local and recover exactly.** The recovered values
are a faithful re-execution of the saved code over the correct population. What
they are not is a reproduction of the fold-aware refit, and I have not
established which of the two numbers a downstream model should prefer. If the
gains of the 32 matter for selection, they must be re-measured through the
candidate path, not read off the recovered frame.

One defect in the recovery was caught before it mattered: the first version
guessed a split column named `malmas_split`, found none, and fell back to the
whole 681-row frame -- which would have executed candidate code over the 128
**test** rows. It now uses the cell's own `development()` selector. The
assertion that dev is smaller than the frame is permanent.

## 5. Regression test

`tests/t17_duplicate_names.py`, **26 assertions**, registered in the battery.
It reproduces the original failure (including the parquet refusal), then holds
the repair to the three promises above across agents *and* rounds, at P1's
scale, and asserts the runner's finalisation actually routes through it and
that the raw `axis=1` concat is gone.

Nothing in the battery had covered this: every earlier test either ran a single
agent or used the mocked responder, which returns no features at all.

## 6. The `age_career_stage` input-boundary error

**It is neither a legitimate restriction nor a system inconsistency. The
premise was simply false, and the cost was real.**

What the generated code said, in round 2:

```python
# The grouping key (club_tier) is not among the declared base_columns,
# so this feature is returned as NaN rather than referencing it.
# The career-stage key is not present in the input boundary, so this
# feature is returned as NaN rather than referencing it.
```

Measured against the system:

- `boundary.may_read('club_tier')`, `'tier'`, `'tier_best'`, `'age'` -- **all
  True.** 162 columns are readable in this cell.
- `club_tier` and `age_career_stage` are both **present in the round-2
  prompt**.
- Compiling candidate code that reads `age_career_stage` **is not rejected**.

So nothing blocked these features. `base_columns` is upstream's own output
format -- each feature group declares the column it derives from -- and the
agents treated their own declaration as a boundary, then wrote NaN rather than
reach past it.

**The cost was small, and smaller than I first reported.** My first count said
78 features were abandoned this way; that was wrong. `grep -c "_nan_series"`
counts every occurrence of the token -- the helper's own definition, and the
guard branches inside other helpers that fall back to NaN when a column is
missing -- not features. Counting the actual `out[name] = _nan_series(idx)`
assignments gives **2 features across the whole run**, both evaluated, neither
scoring a recorded gain.

So the false premise cost two features, not seventy-eight. It is still worth
recording, because the reasoning behind it was wrong and would scale: an agent
that believes a readable column is off-limits will keep writing NaN instead of
features.

There is a genuine inconsistency underneath, and it is a different one:
**previously generated features are advertised but never used.** 62 generated
features were in the baseline entering round 3, and **not one candidate in any
round read a single earlier generated feature** -- despite the prompt listing
them, with their gains, under "Valid features generated". It is not blocked;
reading one compiles cleanly. The agents were simply never told they could.
This bears directly on the round-count question in `P2_P3_RECOMMENDATION.md`,
and changing it would be a methodological change requiring approval.

## 7. Continuation

P1 is complete and needs nothing further. The identifier fix is in the live
finalisation path, so P2 and P3 cannot fail the same way, and each writes
`feature_identity.csv` beside its features.
