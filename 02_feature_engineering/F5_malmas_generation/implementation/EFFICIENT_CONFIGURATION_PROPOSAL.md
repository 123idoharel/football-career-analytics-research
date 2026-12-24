# A more efficient MALMAS configuration — investigation and proposal

2026-12-21. Built from **P1's completed four-round run** plus six offline
measurements. **Nothing is implemented. No paid call was made. Awaiting
approval.**

The guiding principle is accepted: MALMAS is a feature-engineering mechanism,
not the predictive modelling stage, and its internal evaluation only has to
identify promising, diverse, professionally meaningful features.

---

## Headline

| | current approved | proposed | change |
|---|---|---|---|
| candidates per cell | 373 (measured, P1) | ~165 | **−56%** |
| 32-cell grid, evaluation | **67.5 h** | **27.0 h** | **−60%** |
| remaining pilot (P2+P3) | 2.5 h, 1 full + 1 benchmark | **~2.4 h, two full runs** | same time, more evidence |

**The candidate cap is the lever. Sampling is not.** Of the 60% grid
reduction, **56 points come from the cap plus three rounds and only 10 points
from a 10,000-row sample.** That is a measured result and it was not what I
expected either — the reason is in §4.

---

## 1. What P1's 373 candidates actually contained

All 373 were re-materialised from the saved definitions (370 non-degenerate).

### Professional families

| family | candidates | share |
|---|---|---|
| normalisation / relative-to-peer (`z_within`, `pct_rank`) | 137 | **36.7%** |
| rate (`per_90`, per appearance) | 97 | **26.0%** |
| other / direct construction | 45 | 12.1% |
| age / career stage | 35 | 9.4% |
| share / proportion | 31 | 8.3% |
| temporal / trend / consistency | 10 | 2.7% |
| availability / injury / minutes | 9 | 2.4% |
| efficiency / over-performance residual | 5 | 1.3% |
| economic / market value | 4 | 1.1% |

**Two mechanical families are 63% of the pool.** The professionally
interesting ones — temporal patterns, over-performance residuals, economic
constructions — are **19 candidates between them, 5%.** That is the clearest
single statement about where the volume goes: into repeated normalisations and
rates, not into new ideas.

### How much distinct information

Greedy clustering on pairwise correlation over the development population:

| threshold | candidates carrying information not already present |
|---|---|
| abs corr > 0.999 | 278 of 370 (75%) |
| abs corr > 0.99 | 246 of 370 (66%) |
| **abs corr > 0.95** | **198 of 370 (54%)** |
| abs corr > 0.90 | 164 of 370 (44%) |

**Roughly 46% of the pool is a near-duplicate of something else in it.**

### The decisive structural fact

**Persistence already keeps at most `top_k = 5` per agent per round**, and the
observed maximum was **4**:

| agent | r0 | r1 | r2 | r3 | candidates generated |
|---|---|---|---|---|---|
| crosscompositional | 4 | 4 | 4 | 3 | **109** |
| localtransform | 4 | 4 | 4 | 4 | 58 |
| aggregationconstruct | 4 | 4 | 4 | 4 | 66 |
| temporalfeature | 4 | 3 | 4 | 4 | 57 |
| localpattern | 4 | 4 | 2 | 3 | 56 |
| unaryfeature | 2 | 0 | 3 | 1 | 27 |

`crosscompositional` **generated 56 candidates in round 0 and persisted 4.**
Every one of the other 52 was evaluated at full price and discarded. **16 of 24
agent-rounds produced more than 10.**

**So the candidate volume is not justified.** The pipeline cannot use more than
five per agent-round, and roughly half the pool duplicates itself.

---

## 2. A cap of 10 per agent per round

### The evidence is not one-sided, and the difference matters

Reconstructing the order each agent **wrote** its features (from the assignment
sequence in its own saved code), of the 81 persisted features:

- **31 were within the agent's first 10**
- **14 came after position 10** — a cap would have excluded them
- 36 could not be located by name in the source (my extraction covers 191 of
  373 assignments, so this is a **56% sample**, not the whole run)

And the 14 are not stragglers. **Their median gain is +0.01015 against +0.00606
for all 81 persisted** — the later-written features were, if anything, better.
`temporalfeature` wrote its three best at positions 13, 15 and 17 of 17.

**Agents do not write their strongest ideas first.** A cap enforced by
truncating whatever arrives would therefore throw away good features.

### So: ask for prioritisation, do not truncate

| | |
|---|---|
| **In the prompt** | "Produce **at most 10** features. There is no minimum. Choose the strongest ideas in your specialisation — do not add transformations to fill the allowance. If you have three good ideas, return three." |
| **Enforcement** | If an agent returns more than 10, keep **its own first 10 in its own declared order** and record the overflow (count and names) in the round ledger. Never reorder by gain: gain is not known before evaluation, and reordering would mean paying for the evaluation we are trying to avoid. |
| **Why this is not arbitrary truncation** | The agent is *asked to select*, which changes the ordering problem — the measurement above describes agents that were never told to prioritise. Overflow truncation is the backstop, not the mechanism. |

The per-field mandate is already removed from three agents, so the prompt
surface for this exists.

**Residual risk, which P1 cannot settle:** we do not know how well agents
self-prioritise when asked. If they prioritise no better than they ordered in
P1, the cap costs real features. **P2 is the test** — it should record, per
agent-round, how many were produced, whether the limit was respected, and the
gain rank of each within its agent-round.

**Family protection.** Simulating a 10-cap on P1 (selecting by measured gain,
an upper bound) retains **all nine families** — including the scarce ones, at
temporal 4, efficiency 2, economic 1. They survive, but they are thin, so the
prompt should name the under-represented families rather than relying on the
cap alone to protect them.

---

## 3. Revised remaining pilot — costed

Using the cost model of §4, fitted on five measured points.

| | P2 destination_performance/GK/multi | P3 market_value/DEF/multi |
|---|---|---|
| rounds | 3 | 3 |
| agents | 6 | 6 |
| max candidates / agent / round | 10 | 10 |
| expected candidates | ~165 | ~165 |
| evaluation population | **3,461 — all of it** | **9,992** (sampler target 10,000) |
| estimators / folds / effort | 200 / 5 player-grouped / low | 200 / 5 player-grouped / low |
| **per candidate** | 23.2 s | 22.1 s |
| **evaluation** | **1.06 h** | **1.01 h** |
| LLM generation | ~0.17 h | ~0.17 h |
| **total wall clock** | **~1.25 h** | **~1.20 h** |
| **API cost** | **~$0.13–0.18** | **~$0.13–0.18** |

**Remaining pilot: ~2.4 h and ~$0.27–0.36**, against $0.6621 already spent
across all runs and a $2.00 ceiling.

This is **the same wall clock as the current plan** (P2 four rounds 2.22 h +
P3 one-round benchmark 0.31 h = 2.53 h) and buys a **full three-round run on
market value** instead of a single-agent runtime benchmark. On the pilot's own
terms the proposal is strictly better value, not a compromise.

### Two rounds instead of three

| | distinct features retained (P1 measure) | grid evaluation |
|---|---|---|
| 4 rounds | 60 (100%) | 39.1 h at cap 10 |
| **3 rounds** | **49 (82%)** | **29.9 h** |
| 2 rounds | 35 (58%) | 20.0 h |

Two rounds saves a further ~10 h on the grid and costs **24 percentage points
of the feature pool**. I recommend **three**: the drop from 82% to 58% is the
steepest step on the curve, and round 2 is where cross-agent composition first
has anything to compose. If the grid must fit a tighter budget, two rounds on
the ten largest cells and three elsewhere is better than two everywhere.

---

## 4. Internal evaluation populations — the measurement that changes the answer

Measured on `market_value/DEF/multi` by setting the sampler's target and
rebuilding the run, so the **real player-grouped stratified sampler** produced
the population (not a hand-rolled subset):

| sampler target | realised rows | players (of 18,390) | **s / candidate** | saving |
|---|---|---|---|---|
| 22,180 (approved) | 22,116 | 6,661 | 30.90 | — |
| **10,000** | **9,992** | **3,004** | **24.59** | **−20%** |
| 5,000 | 5,024 | 1,501 | 21.50 | −30% |

**Halving the sample does not halve the cost.** Fitting
`s = a + b·rows + c·targets` on all five measured points:

```
s/candidate = 6.894 + 0.00085·rows + 2.231·targets     (residuals ±3.6 s)
```

At P3's scale the **row-independent part is 42% of the cost** — five folds
times three targets of model construction, encoding, baseline preparation and
scoring, none of which shrinks with the sample. That is why the sampling lever
returns 10 points of the 60 and the candidate cap returns 56.

`eval_mask` does restrict the **fits**, not merely the scoring — I checked
(`rows_for_target` intersects it, and the fold fits take those rows), so the
20% is real work removed, just a minority of the work.

**Recommendation: adopt a 10,000-row cap.** It is nearly free to implement,
costs 20% of evaluation on the ten large cells, and the reliability evidence
supports it (median abs gain/SE projects to 3.28 at 10,000 against 4.89 at
22,116). **But do not expect it to be the saving** — and 5,000 buys only 10
points more while halving the players represented, which I would not do.

All five constraints hold unchanged: whole players are drawn within strata by
`cell.evaluation_sample`, the population is **built once per run and used
unchanged** for every candidate in that cell, population-dependent statistics
remain on the complete permitted fold-training reference population (plan 10.4,
`t11`/`t14`), **test rows are never touched** (`t08`), and nothing here reaches
feature materialisation or downstream training.

---

## 5. Further efficiency

| opportunity | measured value | recommendation |
|---|---|---|
| **Reuse identical evaluations** | 20 of 373 candidates (**5.4%**) are exact (name, formula) repeats | Worth doing. Cache on normalised formula + a digest of the baseline it is scored against, so context identity is part of the key. The repeat keeps its own record, provenance and the cached gain — a recorded reuse, as `identity.py` already does for names. |
| **Avoid uninformative constructions** | 46% of the pool near-duplicates at abs corr > 0.95; 63% is normalisations and rates | The cap plus explicit family guidance addresses this at generation, which is where it is cheap. **I do not propose rejecting candidates on redundancy** — that would be post-hoc rejection and the gain > 0 rule stays. |
| **Focus later rounds on new information** | later rounds already produce *moderately* distinct features (median 0.53 / 0.68 / 0.70) | The prompt can show each agent what is already in the baseline and ask for complements. Low cost, unmeasured benefit. |
| **Let agents use earlier generated features** | **0 of 373 candidates in any round read a single earlier generated feature**, with 62 available entering round 3 | **The largest unexploited opportunity, and the one I am least sure about.** Not blocked — reading one compiles cleanly; the prompt simply never says they are inputs. Done naively it is a **leakage risk**: a population-dependent feature consumed by another feature needs its fold-specific value, and plan 10.4's refit machinery would have to follow the dependency. Recommend **investigating separately before enabling**, not folding it into this change. |
| **Degenerate-column skip** | only **2 of 341** produced columns are all-NaN or constant | Not worth implementing. |

**Correction to an earlier figure of mine:** I previously reported ~20% of
evaluations as avoidable, counting 55 zero-gain candidates. Only **1 of those
55 is degenerate**; the other 54 are varying columns a 200-tree model never
split on, which is not knowable in advance. The defensible figure is **5.4%**,
from exact duplicates alone.

All existing safeguards are retained: uniqueness and provenance
(`identity.py`, `t17`), the sandbox and credential handling, safe interruption
and partial-result recovery, and the call/spend budgets.

---

## 6. Revised estimates, from P1's actuals

### Tokens and calls, measured on P1

| kind | calls | input | output | mean output | cost | LLM time |
|---|---|---|---|---|---|---|
| generation | 24 | 646,463 | 124,837 | 5,201 | $0.12707 | 543 s |
| code | 26 | 109,085 | 92,919 | 3,573 | $0.05737 | 344 s |
| memory | 28 | 136,678 | 11,892 | 424 | $0.01962 | 84 s |
| **total** | **78** | **892,226** | **229,648** | 2,944 | **$0.20405** | **971 s** |

Input is **44% of cost** despite output billing at 5×, because the schema
payload dominates every prompt. Note what that implies: **the candidate cap
reduces output tokens, not input.** Fewer rounds reduce both.

### Projected for the proposed configuration

| | P1 as run | proposed per cell |
|---|---|---|
| rounds | 4 | 3 |
| candidates | 373 | ~165 |
| generation calls | 24 | 18 |
| total calls | 78 | ~59 |
| output tokens | 229,648 | ~120,000 |
| input tokens | 892,226 | ~670,000 |
| **model fits** | ~5,600 | **~2,475** |
| API cost | $0.20405 | **~$0.14** |

Model fits: candidates × folds × targets (×1 baseline per round). The **−56%
candidate reduction carries straight through to fits**, which is why it
dominates the runtime.

### The 32-cell grid

| | 373 candidates | 216 (cap 10, 4 rounds) | **165 (cap 10, 3 rounds)** |
|---|---|---|---|
| full sample | 67.5 h | 39.1 h | 29.9 h |
| **cap 10,000** | 61.0 h | 35.3 h | **27.0 h** |
| cap 5,000 | 56.5 h | 32.7 h | 25.0 h |

**67.5 h → 27.0 h, a 60% reduction.** API cost across 32 cells: roughly
**$6.53 → $4.48**. Wall clock, not cost, is the binding constraint.

**Treat the grid hours as ±25%.** The model is fitted on five points from
three cells and interpolates between them; `destination_performance/*/multi`
cells have ten targets, beyond any measured point.

### Effects on diversity and quality

**Supported by P1:**
- Volume above ~10 per agent-round cannot reach the baseline — persistence
  keeps at most 5, observed 4.
- 46% of the pool near-duplicates at abs corr > 0.95.
- Three rounds retain 82% of the distinct-feature pool, two rounds 58%.
- A 10,000-row sample costs 20% of evaluation and leaves the median candidate
  at ~3.3 standard errors.

**Not supported — the honest uncertainties:**
- **How well agents self-prioritise when asked for their 10 best.** P1's
  agents were never asked, and their writing order was *negatively* related to
  quality. This is the main risk in the proposal.
- Whether the +11 distinct features of round 4 holds with 6 or 10 targets.
- Whether any of the gain-magnitude evidence transfers to the **regression
  objectives** — all of it comes from one classification cell with one target.
  P3 under this proposal would give the first real regression evidence.
- Whether 200 trees behaves comparably on 10,000 rows and on 553.

---

## 7. Continuation plan

1. **Approve or amend** this configuration. Nothing is implemented yet.
2. On approval, implement: the prompt limit and its overflow backstop, the
   10,000-row sampler cap for large cells, `n_rounds = 3`, P3 promoted to six
   agents, and the identical-candidate cache.
3. Extend the battery: the cap is respected and overflow recorded; the sampler
   still draws whole players and preserves target coverage at 10,000; the cache
   never changes a gain or a provenance record; `t08`'s test-row exclusion and
   plan 10.4's split still hold at the reduced sample.
4. Run the whole battery, verify readiness from both directories, and present
   the launch command. **No paid call without your approval.**
5. Run P2, review the per-agent prioritisation evidence **before** P3 — that is
   the cheapest point at which to discover that agents prioritise badly.
6. Present P2 and P3 findings before the 32 production runs.

P1 is preserved and is not re-run. The continuation remains
`run_pilot.ps1 -FromStage 2`.
