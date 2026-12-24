# Evidence collected during the pilot for two deferred decisions

2026-12-20. **Neither optimisation is implemented.** The pilot runs the
approved configuration unchanged: four rounds, 200 trees, five player-grouped
folds, low effort, the current sampling policy, and `gain > 0` as the sole
acceptance rule. What follows is *recording*, added so both questions can be
answered from the pilot's own output instead of being re-run later.

Everything below costs **zero additional model fits**. It is computed from
out-of-fold predictions that were already made.

---

## 1. Smaller evaluation samples (5,000-10,000 rows)

### What is recorded

Per candidate, per target, in `logs/candidates.jsonl`:

| column | meaning |
|---|---|
| `gain_folds::<t>` | the gain computed separately on each of the five folds |
| `fold_n::<t>` | rows behind each fold |
| `gain_sd_folds::<t>` | dispersion of the gain across folds |
| `gain_se::<t>` | **standard error of the aggregate gain** |
| `n::<t>` | rows behind the aggregate (already recorded) |

### Why this answers the question

The aggregate gain is a mean over folds, so its sampling error is
`sd(per-fold gain) / sqrt(n_folds)`. Because the error of a mean scales with
the square root of the sample,

```
SE(n)  ~=  SE(n_full) * sqrt(n_full / n)
```

so the pilot's `gain_se` at the full sample gives the error at any smaller one
**without evaluating anything twice**. Moving from 20,000 rows to 5,000
doubles the standard error; the decision is then simply whether the gains the
mechanism actually produces stay resolvable at that width.

Measured on `classification_A/MID/single` (553 rows, so the hardest case):

| candidate | gain | SE | &#124;gain&#124;/SE |
|---|---|---|---|
| an informative feature | +0.507 | 0.031 | **16.4** |
| pure random noise | +0.013 | 0.014 | **0.9** |

A feature at 16 standard errors survives a fourfold reduction in sample with
room to spare; one at 0.9 was never distinguishable to begin with.

**Note what the second row shows: pure noise received a positive gain and
would have been accepted.** That is not a defect being fixed here -- `gain > 0`
is the approved rule and noise-based rejection is explicitly out of scope. It
is recorded because it is the same statistic that decides the sample-size
question, and the pilot should surface it.

### What is explicitly NOT affected

This concerns **MALMAS's internal candidate evaluation only**. It does not
touch the population used for feature materialisation or any downstream
training. **Population-dependent statistics remain computed on the complete
permitted fold-training reference population** -- plan 10.4, unchanged, with
`t11` and `t14` still asserting the fit/apply split and the parallel-safety
tripwire.

---

## 2. Three rounds versus four

### What is recorded

One line per round in `logs/rounds.jsonl`:

| field | meaning |
|---|---|
| `candidates_generated`, `candidates_accepted` | the round's raw output and what passed `gain > 0` |
| `features_persisted`, `persisted_names` | what actually entered the baseline, by name |
| `baseline_columns_before` / `_after` | the baseline's growth |
| `max_abs_corr_with_prior_baseline` | per feature: the largest absolute correlation with **any column already in the baseline before this round** |
| `median_redundancy` | the median of those |
| `api_calls`, `llm_seconds`, `cost_usd` | the API side of the round |
| `evaluation_seconds`, `round_wall_seconds` | the compute side |

### Why these fields

The fourth round earns its cost only if it adds features that are **new**, not
re-descriptions of round three's. Counting accepted candidates cannot show
that; correlation against the prior baseline can. A round whose persisted
features all correlate above, say, 0.95 with something already present has
produced duplicates at full price, and `cost_usd` plus `evaluation_seconds`
state that price exactly.

"Professionally meaningful" is a judgement, not a metric, and nothing here
pretends to compute it. `persisted_names` and each feature's recorded `logic`
are written so that judgement can be made on the actual features.

### How the decision gets made

After the pilot, compare rounds 3 and 4 on: features persisted, median
redundancy, and the round's share of total cost and wall clock. `p1c` already
suggests the shape -- 140 candidates in round 0 against 79 in round 1 -- but
it was interrupted in round 2 and cannot speak to round 4.

---

## 3. Safeguards on the recording itself

- The ledger is written inside a `try`; a failure records a
  `round_ledger_failed` event and **cannot fail a paid round**. Evidence must
  never be able to destroy the thing it is evidence of.
- Only new columns and a new file are added. No existing column, score,
  threshold or acceptance decision changes.
- `t04` asserts the dispersion columns exist, are finite, separate signal from
  noise, and leave the approved rule untouched.
