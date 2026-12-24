# `final/` — the frozen career-classification feature selection

**Frozen 2026-12-22** under the approved methodology: η² ≥ 0.0085 · |Spearman ρ| ≥ 0.085 ·
max|Cliff δ| ≥ 0.12495, **pass 2 of 3**; unordered categoricals pooled at 10 distinct players then
selected on group ω² ≥ 0.010 and one-hot encoded; redundancy at |Pearson r| ≥ 0.90 with the
five-step retention rule on each pair's common rows.

**1,692 candidate variables → 925 relevant → 129 removed → 796 selected (47.0%), served as 838
feature columns** (787 numeric + 51 indicators). 12 parked at the validity gate. 133 encoded-column
removals. Per-dataset range 22–82 columns.

Every selection decision was fitted on **development rows only**. Every dataset here carries **all
rows of all splits**, with identifiers, target and split assignment unchanged, so the test split
remains available and untouched for later use.

---

## What is here

| path | what it holds |
|---|---|
| `METHODOLOGY.md` | **the authoritative methodology** — byte-identical to `../PROPOSAL.md`, asserted by `select/verify.py` |
| `REPORT.md` | the closure report: what was built, what was verified, what is left open |
| `VALIDATION.txt` | the verifier's full output, check by check |
| `BUILD.txt` | the freeze log: per-dataset counts as written |
| `data/<key>.parquet` | **the 16 final datasets** — metadata columns + the selected feature columns |
| `inputs/IN_<key>.txt` | **the exact selected input list**, one column per line, in dataset order |
| `reg/REG_<key>.csv` | **the feature registry** for each final dataset, including one row per indicator |
| `decide/relevance.csv` | **every candidate**, its statistics, its three criteria, and its fate |
| `decide/redundancy.csv` | **every removal**: the retained counterpart, \|r\|, common rows, and the reason |
| `decide/categorical.csv` | **pooling and encoding specification** for all 28 categorical variable-cells |
| `decide/parked.csv` | the 12 validity-gate parks, with the reason for each |
| `decide/dims.csv` | per-dataset dimensions in both counting units |
| `decide/spec.json` | the machine-readable fitted specification, per dataset |
| `select/clsfs.py` | **the reusable implementation** of the approved procedure |
| `select/apply.py` | the freeze script that produced everything above |
| `select/verify.py` | the independent verifier |
| `ev/` | the sensitivity-analysis and investigation evidence, carried over unchanged |

`<key>` is one of the 16 `cls{A,B}_{GK,DEF,MID,FWD}_{single,multi}` datasets.

## Two counting units — never mixed

- **Candidate variables (1,692)** = 1,664 numeric features + 28 unordered categorical *variables*.
  A categorical variable is one candidate however many levels it has.
- **Feature columns (838)** = what a model receives: numeric features + one-hot *indicators*.
  The 9 selected categorical variables expand to 55 indicators, of which 51 survive redundancy.

A retention percentage is quoted within one unit only. Redundancy makes **133 encoded-column
removals = 129 candidate-variable removals**; the difference is the 4 pruned `foot` indicators,
whose variable stays selected through its remaining levels.

## Using the selection

Read a frozen dataset and its input list:

```python
import pandas as pd
key = 'clsB_MID_multi'
d = pd.read_parquet('final/data/%s.parquet' % key)
X = [c.strip() for c in open('final/inputs/IN_%s.txt' % key, encoding='utf-8')]
dev = d[d.split.str.lower() == 'development']      # the test split is right there; leave it alone
```

Refit the procedure inside a cross-validation fold — which is how it must be used for any
performance estimate, since the figures in `METHODOLOGY.md` are fitted on the full development
population and describe the methodology's behaviour, not out-of-sample performance:

```python
import sys; sys.path.insert(0, 'final/select')
import clsfs

sel = clsfs.fit(frame.iloc[train_idx], candidates, unordered=['foot', 'pos_primary'])
Xtr = clsfs.transform(frame.iloc[train_idx], sel)
Xva = clsfs.transform(frame.iloc[valid_idx], sel)   # the fold's own pooling and levels, reused
```

`clsfs.fit` looks only at the rows handed to it. `clsfs.transform` applies the fitted pooling map
and level list, so a level the fold never saw becomes `__other__` where that level exists and an
all-zero indicator row otherwise — unambiguous, because no reference level is dropped.

## Reusing it on a different candidate pool

`clsfs` takes a frame and a list of candidate column names; it knows nothing about this study's
feature engineering. For a MALMAS-generated or hybrid pool, pass that pool as `candidates` and the
same `Config()`:

```python
sel = clsfs.fit(dev_rows, malmas_candidates + classical_candidates,
                unordered=[...], config=clsfs.APPROVED)
```

Two things to keep in mind when doing so. First, the permutation null that calibrates the
thresholds is specific to a candidate pool and its populations, so a new pool needs its own null
measured — `clsfs.restricted_permutation` is provided for exactly that, and the pass rates in
`METHODOLOGY.md` do **not** transfer. Second, the correlation stage is O(n²) in pool size; for a
pool in the thousands, compute `clsfs.pair_matrix` once and reuse it, as `apply.py` does.

## Regenerating

```bash
F=research/.../career_classification/feature_selection
python -X utf8 -W ignore -I $F/final/select/apply.py    # rebuild the freeze
python -X utf8 -W ignore -I $F/final/select/verify.py   # verify it independently
```

Both scripts are deterministic and read-only with respect to
`career_classification/historical/data/`, which they never modify.

## What this is not

No model is fitted here, no cross-validation is run, no hyperparameter is tuned, nothing is
imputed, resampled or scaled, and no selection decision ever saw a test row. A feature's presence
in these datasets means it showed measured marginal association with the target above a stated
threshold — **not** that it contributes to a model. A feature's absence means its measured marginal
association fell below that threshold — **not** that it is uninformative. A univariate filter cannot
settle either question. See `METHODOLOGY.md` §3.3 and §8.
