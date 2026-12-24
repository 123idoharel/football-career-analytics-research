# LLM SELECT — methodology and execution record

Approved 2026-12-22. Objectives: career classification (A and B) and market
value, 24 units = objective × position × history setting.
**Execution configuration: 5 × LLM-Score, 5 × LLM-Rank, Haiku only, no LLM-Seq.**

---

## 1. Method

From Jeong, Lipton and Ravikumar, *LLM-Select: Feature Selection with Large
Language Models* (TMLR 2025; arXiv 2407.02694v2), reference implementation
`github.com/taekb/llm-select`.

| | |
|---|---|
| **LLM-Score** | one call per feature. Returns `{reasoning, score}` with the score in [0, 1]. Parsed from text, not logprobs. Repetitions combined by `nanmean`. |
| **LLM-Rank** | one call per unit. Returns a complete ordering of every candidate, instructed not to exclude any. Repetitions combined by Borda **within the method only**. |
| **LLM-Seq** | **not run.** |

**No cross-method aggregation. No stopping rule. No fixed k.** Score and Rank
are reported side by side; the selection threshold is decided after the results
are reviewed, which is where the original leaves it too.

### Why LLM-Seq was excluded

It is a **wrapper**: it trains a model at each step and feeds the performance
back to the selector. Section 10.2 of the feature-engineering review requires
the selector to be data-free — "performance information would turn it into a
wrapper method and destroy the comparison". Cost was not the reason: on the
approved pools LLM-Seq would run at full depth in about 6.8 h for roughly $0.81
with prompt caching. It was excluded on the methodological ground alone.

### Documented adaptations

| | adaptation | why |
|---|---|---|
| **A1** | features are described, not merely named | the original passes bare names, which are self-describing in its benchmarks; ours are vendor labels (`PAdj Interceptions`) and agent identifiers (`two_way_duel_ratio_s1`) |
| **A2** | the ranking is returned as **indices** into the numbered list, not names | exact lookup instead of fuzzy string matching, and roughly half the output tokens; the largest ordering is 167 items |
| **A3** | **no `temperature` is sent** | Claude Haiku 5.5 rejects any temperature with a 400, so the paper's temperature-0 greedy decoding cannot be reproduced. Whether the five repetitions then differ at all is **measured by the pilot** and reported. |

Descriptions come from authored sources, none invented for this run: the metric
dictionary built from `METRIC_UNIVERSE_INVENTORY.md` (81 approved metrics), the
shared raw input specification (21 contextual columns), and each generated
feature's own `interpretation` and `formula` from the run provenance.

### Section 10.2 enforcement

Two independent guards, both of which must pass before a prompt can leave the
process:

1. **Structural** — a prompt is assembled only from the task/population
   constants plus `feature` and `description`. `assert_descriptions_data_free`
   refuses to proceed if the description table carries any column named for an
   evaluation quantity (`gain`, `auc`, `rmse`, `score`, a target name…).
   `build_descriptions.py` never reads `gain` at all.
2. **Textual** — `assert_data_free` scans each assembled prompt for
   target-conditioned patterns (target column names, a gain value, a model
   metric, a correlation with the outcome). It is deliberately narrow: a first
   version matched the bare word "accuracy" and rejected 22 of 124 legitimate
   descriptions, because passing accuracy is what the feature *measures*.

No observation, target value, gain, or correlation reaches any prompt.

## 2. Candidate pool

The candidate vector is **Configuration B originals + materialised MALMAS
features**. The raw S2–S5 slot columns were generation source material and are
not candidates — which is what MALMAS's own evaluation baseline already did
(`runner.configuration_b_columns`, "static columns plus slot 1 only"), so the
selection pool and the baseline every gain was measured against are the same
object by construction.

**1,764 original + 1,126 generated = 2,890 candidates**, after removing 263
duplicates from a combined 3,153.

### Duplicate removal — rescalings only

Removal is for genuine duplication from the generation stage, not statistical
selection. The test is **affine equivalence**, not correlation: a feature is
removed only when it is an exact rescaling of a feature that is kept, i.e. the
residual of `a ~ α·b + β` is below 1e-6 of `a`'s standard deviation. Across all
263 removals the **largest residual is 8.6e-07**.

High correlation alone is never sufficient. An earlier pass grouped candidates
into connected components at |r| > 0.999 and kept one per component, which
discarded 22 professionally distinct features — within-tier z-scores, "completed
passes" volumes, tier-relative rates — that merely correlated with a raw metric.
Those are **retained**: `interceptions_z_within_tier` answers "is this player
above their tier's norm?", which is not the question `Interceptions per 90`
answers, and it carries 1.7% independent residual variance.

| | removals |
|---|---:|
| bit-identical | 134 |
| exact rescaling of the kept feature | 129 |
| gen–gen groups / orig–gen / orig–orig | 255 / 8 / 0 |

The 8 orig–gen removals are all at r = 1.0000: six volume-gated percentages
(`through_pass_accuracy_gated` equals `Accurate through passes, %` where
defined, but is 75.0% missing against 6.6% — strictly dominated),
`height_plausible_cm` against `height`, and `back_pass_error_share`, which is
100 minus `Accurate back passes, %`.

Keeper preference within an equivalence class: an **original** over a generated
feature, then the **lowest missingness**, then the name.

## 3. Datasets

`outputs/selection/llm_select/data/<obj>/<POS>_<setting>/`

| file | contents |
|---|---|
| `candidates.parquet` | identity keys + candidate features, **fully materialised values** |
| `targets.parquet` | identity keys + ground truth, **a separate file** |
| `descriptions.csv` | the description given to the LLM, with its source |
| `candidates.csv` | group, missingness, dtype |
| `duplicates_removed.csv` | every removal with its affine residual and r |

**All 24 units verified**: row counts match the registry; identity columns align
between candidates and targets; no target column appears among the candidates;
keys unique; no feature constant or all-null; descriptions cover every candidate
with none null. Value fill rate 97.5%–99.8%. A smoke test trains a model on a
classification unit and a regression unit, so the matrices are known to be
trainable, not merely well-formed.

**Original MALMAS artefacts are untouched**: 26 of 26 completed run directories
pass the SHA-256 digest recheck after all of this work. Nothing in `runs/` or
`outputs/malmas/` was written.

## 4. Offline validation, before any paid call

The whole pipeline was executed against a mock responder:

- **14,570 calls** — exactly 2,890 × 5 score + 24 × 5 rank
- **0 parse failures**; every ranking a complete permutation
- aggregation produced 2,890 rows over 24 units, with the variance and
  rank-correlation paths exercised
- the **pilot gate** and the pilot → full transition were both run end to end

Three defects were found and fixed this way, none of which would have been
visible without it: the over-broad §10.2 guard; offline results occupying the
filenames a real run writes, which would have made the full run skip every unit
as already done; and a mock seeded so that every repetition returned an
identical score, hiding the aggregation's variance path.

## 5. Cost and runtime

Measured from the real prompt bytes at 3.7 characters per token. Haiku 5.5 at
$0.10 / $0.50 per MTok — the rates that reproduce our measured $3.8240 over
1,516 MALMAS calls to the cent.

| component | calls | input tok | output tok | cost |
|---|---:|---:|---:|---:|
| LLM-Score ×5 | 14,450 | 5,658,090 | 1,589,500 | **$1.36** |
| LLM-Rank ×5 | 120 | 1,011,378 | 46,240 | **$0.12** |
| **total** | **14,570** | **6,669,468** | **1,635,740** | **$1.48** |

Largest ranking prompt: `market_value/MID/multi`, 167 candidates, ~13,111 input
tokens, expected output ~534 tokens against a `max_tokens` of 8,000.

**Runtime** is the one figure not yet measured. LLM-Score emits ~110 output
tokens per call against MALMAS's ~2,551, so on the implied throughput a call
should take about 1.5 s, giving **roughly 45–60 minutes at 8 concurrent
workers**. If calls instead run at the full MALMAS latency of 11.5 s it is
5.8 h. **The pilot measures this and the figure is reported before the full run
proceeds.**

Budget ceilings are hard and terminate the run: pilot $0.50 / 400 calls, full
$6.00 / 20,000 calls.

## 6. Credential handling

Delegated entirely to `malmas_adapter.llm`, unchanged from the MALMAS run:

- the key is read from **`MALMAS_ANTHROPIC_API_KEY`** or a hidden `getpass`
  prompt, and passed **explicitly** to one Anthropic client
- **`ANTHROPIC_API_KEY` is never read, written or set**, so Claude Code's own
  authentication and billing are untouched
- the key is scrubbed from `os.environ` once read, so no child process inherits
  it; `__repr__` is overridden; only a non-reversible SHA-256 fingerprint is
  recorded, which proves two runs used the same key without the key being
  recoverable
- it appears in no source file, configuration, log, manifest or artefact

## 7. Reproduction

```
python -X utf8 -I -W ignore build_candidate_datasets.py   # pools + matrices
python -X utf8 -I -W ignore build_descriptions.py         # descriptions
python -X utf8 -I -W ignore llm_select_run.py --mode offline   # no API, no spend
python -X utf8 -I -W ignore llm_select_run.py --mode pilot --then-full
python -X utf8 -I -W ignore llm_select_aggregate.py
```

`--dry` forces the mock in any mode, so the pilot gate and the phase transition
can be rehearsed without a key and with no possibility of spend. Every result
file is written per unit per repetition and the runner skips what already
exists, so an interrupted run resumes without re-billing completed work.

## 8. Not yet decided

The selection threshold and the final feature count. They are deliberately left
open until the Score and Rank results have been reviewed.

---

## 9. Live pilot, 2026-12-22 — failure and correction

**51 calls, $0.010124, 42 s.** LLM-Score passed every check on both units:
24 of 24 features scored, no call errors, every score parsed inside [0, 1],
reasoning present, 6 to 9 distinct values of 12.

**LLM-Rank failed on the largest unit.** `market_value/MID/multi` returned
**165 of 167** candidates, omitting `Third assists per 90_s1` (input index 67)
and `chance_entry_accuracy_observed_mean` (index 107).

### Diagnosis

Not truncation. The response ended with plausible least-useful features
(`pos_primary_s1`, `progression_share_s1`), used about 1,400 of 8,000 permitted
output tokens, and the two omitted features' neighbours in the input list landed
at ranks 21, 28, 49 and 107 — no positional pattern. **The model simply dropped
two indices while enumerating 167 of them.**

**The retry was the real defect.** It re-sent a byte-identical prompt, so the
second attempt was the same coin tossed again; it also came back short. A retry
that carries no information about the failure cannot be expected to correct it.

### The correction — three stages, never an append

| stage | what it does |
|---|---|
| 1. ranking | the ordering prompt as before |
| 2. **informed retry** | the same task, but stating that the previous attempt was rejected, naming the omitted indices, and requiring they be placed "where they genuinely belong on merit, not grouped together and not pushed to the end" |
| 3. **constrained repair** | the model is shown the ranking it produced and asked, for each omitted feature with its description, which position it should occupy; the feature is inserted there |

The repair asks for a judgement of the same kind the model made for every other
feature. **Nothing is appended to the bottom and nothing is treated as less
important by default.** A feature the model declines to place is reported as
unplaced, never inserted silently.

**Acceptance is a permutation test**: `sorted(order) == [1..n]`. A ranking that
fails it is recorded as incomplete and the gate fails on it. The aggregator
independently **refuses to award Borda points from an incomplete ranking**,
since the omitted features would otherwise be penalised for an enumeration slip
rather than on merit. `parse_rank` now also reports duplicate and out-of-range
indices instead of silently absorbing them.

Validated offline with a mock that reproduces the live failure deliberately —
dropping two indices on stage 1 and one on stage 2 — so a single offline run
exercises all three stages and the permutation test.

Two further fixes: preserved results are now re-validated by the gate rather
than skipped past, and the pilot records per-call wall time by method.

### Repetition agreement — the five repetitions are justified

Measured on the live pilot: mean within-feature SD across repetitions **0.0229**
(`classification_A/GK/single`) and **0.0192** (`market_value/MID/multi`), with
**6 of 12** and **5 of 12** features returning an identical score both times.

So decoding is **not** deterministic despite adaptation A3, but the variation is
modest. Averaging five samples is worth doing and is what the original
prescribes; it is not merely averaging noise, and it is not a no-op.

### Revised runtime

The pilot's headline 0.86 s/call is throughput over a deliberately rank-heavy
mix (3 of 51 calls were rankings, against 120 of 14,570 in the full study) and
over 12-call batches that leave 8 workers idle half the time. Decomposed, the
three rankings account for roughly 24 s of the 42 s and the 48 score calls for
about 18 s, implying **about 2.2 s per score call** at 8 workers.

| | projection |
|---|---|
| 14,450 score calls at 2.2 s, 8 workers | **~1.1 h** |
| 120 rankings, allowing retries and repair | **~0.4 h** |
| **expected total** | **~1.5 h** |
| conservative bound (pilot throughput applied flat) | ~3.5 h |

This is derived from the pilot, not measured directly. The re-run now records
per-method latency and prints a projection, so the next pilot reports the figure
rather than inferring it.

Cost is unchanged at **$1.48**; the pilot's $0.010124 over 51 calls is
consistent with it.
