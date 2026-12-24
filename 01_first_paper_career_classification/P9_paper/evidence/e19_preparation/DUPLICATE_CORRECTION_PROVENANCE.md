# Duplicate-correction provenance reference

This is the provenance pointer for the **E18 serialization amendment** that the
harmonization package validates against. The authoritative record lives at
`../E18_SERIALIZATION_CORRECTION_BACKUP/AMENDMENT_RECORD.md`; this file exists
so that anyone reading the crosswalk understands why RAW's E11 row count is
256 rather than 320.

| | |
|---|---|
| Amendment ID | `E18-SER-001` |
| Applied (UTC) | 2026-10-20T16:33:33Z |
| Class | **serialization only** — no scientific value, model, method or conclusion changed |
| Authoritative record | `../E18_SERIALIZATION_CORRECTION_BACKUP/AMENDMENT_RECORD.md` |
| Versioned ledger | `../E18_SERIALIZATION_CORRECTION_BACKUP/AMENDMENT_LEDGER.csv` |
| Immutable archive | `../E18_SERIALIZATION_CORRECTION_BACKUP/ORIGINAL_FREEZE_SNAPSHOT/` (256 files) |
| 64-key evidence | `../E18_SERIALIZATION_CORRECTION_BACKUP/evidence/DUPLICATE_KEY_EVIDENCE.csv` |

## The freeze version chain

| version | root_sha256 | status | `results_long.csv` rows |
|---|---|---|---|
| 1 | `59d366a55effe077fc9441e9a3496d74609354ea195ca740006a2aa2919bcbf7` | **SUPERSEDED**, archived and independently verified | 17,864 |
| 2 | `01075d5141587b274587cbe5fc5ebe3c87b9e6cb1a545c69fea7f6307960b4a5` | **AUTHORITATIVE** | 17,800 |

The predecessor root is retained in `supersedes_root` inside the corrected
`FROZEN.txt`, together with all four earlier historical roots. The corrected
root is never presented as the original, and the original is never presented as
the checksum of the corrected tree.

## What was removed, and why it was not a measurement

RAW's `e18_freeze.py` emitted the four overall-horizon **pooled macro**
quantities twice — once from `pooled_hardlabel_metrics.csv` (which carries
`n_support`) and once from `overall_horizon_metrics_macro.csv` (which has no
`n_support` column). That produced 64 redundant rows:

```
step E11 · scope OVERALL · class macro · metric_route 13.2.1
metric ∈ {accuracy, precision, recall, f1}   ×   4 horizons   ×   4 algorithms
```

Each duplicated coordinate had **exactly two** rows with **byte-identical
`value` strings**, differing only in `n_support` (`421` vs empty). The row
carrying the source-supported `n_support=421` was retained; the support-less
re-serialization was removed. `421` is the verified pooled TEST population.

So the second row was a re-serialization of the same measurement, not an
independent observation. **No model was fitted twice and no data were collected
twice.**

## Effect on this harmonization package

| | before | after |
|---|---|---|
| RAW rows governed by the 33 mappings | 1,064 | **1,000** |
| of which duplicated | 64 | **0** |
| distinct scientific coordinates | 1,000 | **1,000** |
| mapping cardinality on the affected keys | 2→1 (fan-out) | **1→1** |

The **distinct measurement population never changed**. Before the amendment a
full-key left join from RAW would have fanned out 2× on 64 E11 keys — one of
which, pooled Macro F1, is the pre-registered E19 secondary metric. After the
amendment every mapping is one-to-one and the fan-out is gone; the validator
checks this explicitly (`fan-out 0` on all four E19 mappings).

All 33 mappings were **re-validated against the corrected RAW**, not against
the pre-amendment data.

## NORMALIZED is unaffected

`code/p2_e18.py` filters that second source to
`metric.startswith(("macro_roc", "macro_average"))`, so the NORMALIZED spine
never had duplicates: 19,612 rows, 19,612 distinct coordinates. Its freeze root
`5b236cb66fb2f9d13eada19f9e6028d5bb938279d042494176e5fd65e071e10f` is
**unchanged** and was re-verified as part of this package's validation.

The defect was RAW-side only.

## Historical records deliberately left intact

The E18 run audits, `E18_OUTPUT_INVENTORY.csv`, the paper-completeness audits,
and **all H2B outputs and freeze-integrity evidence** still describe freeze
version 1. They were not rewritten, because they are historical facts.

In particular, `05_raw_H2B_market_valuation/scripts/h2b_self_audit.py` pins a
`BASELINE_ROOT` and asserts the root is unchanged since H2B ran. **Re-running it
after the amendment will report a changed root. That is expected and is not an
H2B defect.** H2B genuinely ran against version 1; it read no E11 pooled-macro
row, refitted no model and read no TEST row, so removing 64 redundant
serialized rows cannot affect any H2B result.
