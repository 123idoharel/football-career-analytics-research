# Depth-separation measurement chain

Scripts behind `DEPTH_SEPARATION_REVIEW.md`. Descriptive measurement only — no model is fitted and no
API is called.

| script | establishes |
|---|---|
| `d01_depth.py` | depth structure of both objectives; asserts the 427,558 / 111,935 base, reproduces 240,019 / 190,232 / 148,987 and 105,855 / 49,468 |
| `d02_profile.py` | composition of the depth-1 stratum, left censoring, terminal vs transitional, structural missingness, 80/20 cell sizes |
| `d03_conditional.py` | market-value gaps conditioned on age band and tier band; η² decomposition |
| `d04_dest_targets.py` | the two depth definitions reconciled; the 36 destination targets by stratum |
| `d05_conditional_targets.py` | the 36 targets conditioned on destination season × destination tier |
| `d06_finalvector.py` | computability of depth-adaptive history features at depths 2–5; genuine versus structural gaps; transition history (output kept as `d06.out`) |
| `d07_vector_shape.py` | the history-only share of the preliminary final vectors, and the single-season MALMAS schema size against §7.13's multi-season measurement |

## Inputs

Each script reads its inputs from **its own directory**. They are intermediates, not committed here
because of size:

| input | size | produced by |
|---|---|---|
| `p01_scoreable.parquet` | 3.6 MB | `../revision9/p01_pop.py` — the 427,558 eligible player-seasons with resolved position |
| `p03_panel.parquet` | 109 MB | `../revision9/p03_panel.py` — the metric panel on that population |
| `y01_mv.pkl` | 58 MB | the market-value population chain (anchors and targets per horizon) |
| `w05_dest_final.parquet` | 2.4 MB | the destination arrival population after the gap rule |
| `x02_mv.pkl` | 46 MB | carries the final 131-competition scope list |
| `p04_sets.json` | 9.6 KB | the approved metric sets (committed here — `d07` needs it) |

`d07_vector_shape.py` additionally reads `research/academic_research/data/pre_model_raw/` (the
preliminary modelling datasets and `FEATURE_MANIFEST.csv`) by absolute path; those files are durable and
unchanged.

`p01_scoreable.parquet` and `p03_panel.parquet` rebuild from Combined Data by running the `revision9`
chain. The two objective-population artifacts come from the market-value and destination chains of the
same session; **re-keying those populations to the §2.1 identification rule is still the open
prerequisite recorded in §16** — these measurements quantify the residue at 0.023–0.032% of anchors and
one arrival.

To re-run, place the five inputs in this directory and execute `d01` → `d07` in order under
`python -X utf8 -I`.

> **`d06.out` is the output of the pre-fix run and ends in a traceback.** The final block joined the
> qualifying-season `depth` onto an arrival frame that already carries a `depth` column of its own, which
> raised `ValueError: columns overlap but no suffix specified`. Everything above the traceback is
> complete and is what the reviews quote. The script now drops the incoming column first; the figures
> that block produced on the corrected re-run — previous transitions present for **66.1%** of depth-2–5
> arrivals and **5.2%** of depth-1 arrivals, 53.3% overall — are quoted in
> `DEPTH_SEPARATION_REVIEW.md` §3 but **not** in `FEATURE_ENGINEERING_REVIEW.md`, so no figure in the
> authoritative methodology depends on re-running it. `d06.out` is left unedited rather than hand-patched.
