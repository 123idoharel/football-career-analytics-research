# Pilot and production estimates

2026-12-20, rebuilt on the partially completed `p1c` live run. Every figure is
labelled **MEASURED** or **DERIVED/ASSUMED**. The single biggest uncertainty is
named first so it is not buried: **the effect of low effort has not been
measured.** `p1c` ran at medium.

---

## 1. What `p1c` measured (effort=medium, interrupted in round 2)

| quantity | value |
|---|---|
| billed calls | 50 -- 17 generation, 20 code, 13 memory |
| spend | **$0.161933** |
| wall clock, first to last call | 1,349 s = 22.5 min |
| LLM latency, summed | 978 s = **72% of wall** |
| everything else (feature build + evaluation) | 371 s = 28% |
| rounds completed | 2 whole, plus 0.63 of round 2 = 2.63 round-equivalents |
| candidates evaluated | 228 (140 in round 0, 79 in round 1) |
| calls per round | 19, 17, 12 (partial) |
| **truncations** | **0 of 17 generation calls** |
| repair calls | 3, $0.00728 |
| mean generation latency / output | 36.2 s / 7,443 tokens |

Two derived rates used throughout:

- **$0.0616 per round** ($0.161933 / 2.63)
- **372 s of LLM latency per round** (978 / 2.63)
- **1.63 s per candidate** of non-LLM time (371 s / 228) on `cA_MID_s`

## 1b. The truncation result is a CONTROLLED comparison

All three paid runs executed at `effort=medium` -- the override was in place
from the first one. That is not only bad news: it means effort was **constant**
across the whole series, so the truncation improvement is attributable to the
prompt change and not to a configuration difference.

| run | effort | per-field mandate | generation calls | truncated |
|---|---|---|---|---|
| `p1` | medium | present | 24 | **22 (92%)** |
| `p1b` | medium | present | 8 | **4 (50%)** |
| `p1c` | medium | **REMOVED** | 17 | **0 (0%)** |

`p1b` and `p1c` share effort, model and the 24,000-token ceiling; they differ
in the mandate alone. 4 of 8 becomes 0 of 17. Total paid across the series:
**$0.4581**.

## 2. The thinking split -- why low effort should help, and by how much

MEASURED on `p1c`, estimating text at 3.6 chars/token:

| call kind | output tokens | text | thinking | thinking share |
|---|---|---|---|---|
| generation | 126,533 | ~42,600 | ~83,900 | 66% |
| code | 87,681 | ~28,100 | ~59,600 | 68% |
| memory | 5,207 | ~4,200 | ~1,000 | 19% |
| **all** | **219,421** | ~74,900 | **~144,500** | **66%** |

Output bills at 5x input, so: input was 32% of spend, output 68%, and
**thinking alone was ~45% of total spend**.

**ASSUMPTION.** Low effort reduces thinking, not text. If it cuts thinking by
40-70%, spend falls 18-32% and generation latency falls roughly in proportion
to output tokens. The tables below use **-25% spend and -35% LLM latency**, the
middle of that bracket. **This is the one number the pilot exists to measure.**

## 3. Evaluation cost per candidate

MEASURED, single candidate, 200 trees, 5 fold workers x n_jobs=2:

| cell | rows | targets | fits | s/fit |
|---|---|---|---|---|
| `cA_MID_s` | 553 | 1 | 5 | 1.818 |
| `dp_GK_m` | 3,461 | 6 | 30 | 1.166 |
| `mv_DEF_m` | 19,997 | 3 | 15 | 2.735 |

MEASURED in the live run, the same cell `cA_MID_s`: **1.63 s per candidate**,
i.e. 0.326 s/fit -- **5.6x cheaper than the benchmark**. The reason is real and
matters: upstream hands a whole agent's columns to the evaluator in **one call**
and the baseline fits are cached across the batch, so the marginal candidate is
far cheaper than an isolated one.

**DERIVED.** Per-fit cost is interpolated linearly in rows between the two
extreme measured points, then multiplied by the batching factor
**0.179** (= 1.63/5 / 1.818) observed in the live run. The batching factor is
measured on one cell only and assumed to carry.

| stage | cell | eval rows | targets | fits | s/candidate |
|---|---|---|---|---|---|
| P1 | `classification_A/MID/single` | 553 | 1 | 5 | **1.63 (measured)** |
| P2 | `destination_performance/GK/multi` | 3,461 | 6 | 30 | ~6.3 (derived) |
| P3 | `market_value/DEF/multi` | 19,997 (sampled) | 3 | 15 | ~7.3 (derived) |

## 4. Stage estimates, at the approved low effort

Candidate count per cell: **~350 over 4 rounds** (measured 140 + 79 for rounds
0 and 1; rounds 2-3 assumed to fall to ~70 and ~60). Calls per cell: **~72**
(measured 19 and 17 per round).

| | P1 `p1d` | P2 `p2d` | P3 `p3d` |
|---|---|---|---|
| cell | cA_MID_s | dp_GK_m | mv_DEF_m |
| rounds x agents | 4 x 6 | 4 x 6 | **1 x 1** (`unaryfeature`) |
| API calls | ~72 | ~72 | ~4 |
| candidates | ~350 | ~350 | ~30 |
| LLM time | ~16 min | ~16 min | ~1 min |
| evaluation time | ~10 min | ~37 min | ~4 min |
| **wall clock** | **~26 min** | **~53 min** | **~5 min** |
| tokens in / out | ~1.6M / ~0.4M | ~2.5M / ~0.4M | ~0.1M / ~0.02M |
| **cost** | **~$0.18** | **~$0.24** | **~$0.02** |
| stage cap | $0.60 | $0.60 | $0.20 |

**Pilot total: ~85 minutes, ~$0.44, against a $1.40 cap.**

Ranges, honestly: cost $0.38-0.52 depending on where low effort lands in the
bracket; wall clock 75-105 minutes, and absolute timings vary ~2x with machine
load (measured: the same cell took 57.0 s loaded and 33.8 s idle), so treat the
minutes as planning figures, not promises.

**The launcher's own stage estimates (25/45/25 min) are stale.** P2 is the one
that matters: ~53 min against its stated 45, because 6 targets x 5 folds is 30
fits per candidate. P3's 25 min is a large overestimate -- it is one agent for
one round.

## 5. The 32-cell production grid, reconciled

Same assumptions throughout: 4 rounds, 6 agents, ~350 candidates, ~72 calls per
cell, low effort, the approved sample cap of 20,000 rows where a cell is
sampled.

| | |
|---|---|
| evaluation | **22.0 h** |
| LLM | **8.6 h** |
| **total, sequential** | **~30.6 h** |
| **cost** | **~$7.48** |
| median cell | 47 min |
| slowest four | `dp_DEF_m` 164 min, `dp_MID_m` 152, `dp_FWD_m` 149, `dp_DEF_s` 124 |
| fastest | `cA_GK_s` 25.5 min |

Evaluation, not the LLM, is **72% of the production grid** -- the opposite of
the pilot cell, where the LLM was 72% of the wall clock. The reason is the
10-target `destination_performance` cells: 50 fits per candidate.

**This supersedes the earlier "8.8 h" figure**, which came from the
parallelism benchmark before any live candidate counts existed. It assumed far
fewer candidates per cell than `p1c` actually produced. The correction is
large and upward; it is better to state it now than to discover it at hour 9.

Running three cells concurrently (each already using 5 fold workers x n_jobs=2)
would put the grid at roughly **10 h wall clock**, subject to the memory
ceiling measured earlier: 994 MB peak RSS per process, 2-3x that under
parallel fits.
