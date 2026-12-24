# Supporting research data — index and provenance

Every table and appendix in this directory is **generated from the authoritative research artefacts
by a script in [`scripts/`](scripts/)**, not transcribed. Each entry below names the script that
produces it, the artefacts it reads, and the sections of
[`FEATURE_ENGINEERING_RESEARCH.md`](FEATURE_ENGINEERING_RESEARCH.md) that cite it.

To regenerate everything:

```
python -X utf8 -I -W ignore scripts/a01_audit.py
python -X utf8 -I -W ignore scripts/a02_malmas.py
python -X utf8 -I -W ignore scripts/a03_compare.py
python -X utf8 -I -W ignore scripts/a04_nesting.py
python -X utf8 -I -W ignore scripts/a05_taxonomy.py
python -X utf8 -I -W ignore scripts/a06_classical_blocks.py
python -X utf8 -I -W ignore scripts/a07_appendices.py
python -X utf8 -I -W ignore scripts/a08_verify.py
```

`a08_verify.py` re-checks **67 headline quantities** from the research document against the tables,
and the tables against each other; it exits non-zero if any disagree. **Current status: 67 checks,
67 passed, 0 failed.**

`a03` reads `T01`, `a05` and `a07` read the taxonomy, and `a07` reads `T04`, so run them in order.
Each script resolves its own paths from its location; `-I` isolates `sys.path`, so each entry point
inserts its own directory.

---

## Tables

| file | rows | contents | script | cited in |
|---|---:|---|---|---|
| [`T01_completion_audit.csv`](tables/T01_completion_audit.csv) | 32 | the completion and integrity audit: per unit, each arm's candidate / relevant / selected / column counts, artefact presence, and development and test row counts | `a01_audit.py` | §1 audit, A.7, H.3.4 |
| [`T02_malmas_production.csv`](tables/T02_malmas_production.csv) | 32 | MALMAS production per cell: candidates, accepted, features, definitions, API calls, spend, tokens, rounds, targets | `a02_malmas.py` | D.5, D.5.1 |
| [`T03_llmselect_stability.csv`](tables/T03_llmselect_stability.csv) | 32 | LLM SELECT per unit: candidates, repetitions, mean within-feature SD across repetitions, score range, Spearman(Score, Rank) | `a03_compare.py` | E.4.4 |
| [`T04_three_approaches.csv`](tables/T04_three_approaches.csv) | 32 | the three arms side by side per unit, with retention rates | `a03_compare.py` | G.2, E.7 |
| [`T05_retention_by_cell.csv`](tables/T05_retention_by_cell.csv) | 8 | retention by position × history setting, all three arms | `a03_compare.py` | G.3, G.7 |
| [`T06_selector_overlap.csv`](tables/T06_selector_overlap.csv) | 32 | the two selectors' joint verdict per unit on the shared pool: both / LLM only / hybrid only / neither, Jaccard, raw agreement | `a03_compare.py` | F.2, G.6 |
| [`T07_pool_nesting.csv`](tables/T07_pool_nesting.csv) | 32 | classical vs hybrid pool overlap per unit, **raw and slot-normalised**, with each side's exclusive count | `a04_nesting.py` | F.4 |
| [`T08_nature_origin_retention.csv`](tables/T08_nature_origin_retention.csv) | 5 | retention by nature × origin for both selectors on the identical pool | `a05_taxonomy.py` | G.4, G.5 |
| [`T09_category_retention.csv`](tables/T09_category_retention.csv) | 22 | retention by professional/contextual category for both selectors, with the gap | `a05_taxonomy.py` | G.4.1 |
| [`T10_objective_nature_retention.csv`](tables/T10_objective_nature_retention.csv) | 9 | nature retention by objective for both selectors | `a05_taxonomy.py` | G.4, and supplementary 4.1 §3.2 |
| [`T11_disagreement_by_nature.csv`](tables/T11_disagreement_by_nature.csv) | 5 | the both / LLM only / hybrid only / neither partition by nature and origin | `a05_taxonomy.py` | G.6 |
| [`T12_classical_block_retention.csv`](tables/T12_classical_block_retention.csv) | 19 | classical candidates → selected by objective and structural block | `a06_classical_blocks.py` | G.8, and supplementary 4.1 §3.3 |

## Appendices

| file | rows | contents | script |
|---|---:|---|---|
| [`APP_A1_selected_inventory.csv`](appendices/APP_A1_selected_inventory.csv) | **6,378** | **the complete selected-feature inventory** — one row per (approach, objective, position, setting, feature), with origin, nature, category and taxonomy basis where the shared-pool taxonomy covers it (81.3%; the classical arm is a different pool) | `a07_appendices.py` |
| [`APP_A2_shared_pool_record.csv`](appendices/APP_A2_shared_pool_record.csv) | **3,857** | **the complete shared-pool record** — every candidate with its taxonomy, its description, its evidence basis, and both selectors' verdicts plus the joint outcome | `a07_appendices.py` |
| [`APP_A3_unit_dimensions.csv`](appendices/APP_A3_unit_dimensions.csv) | 32 | per-unit dimensions for all three arms, flat | `a07_appendices.py` |

### Inventory totals, for checking

| approach | cls A | cls B | dest. perf. | market value | total |
|---|---:|---:|---:|---:|---:|
| classical | 386 | 410 | 791 | 452 | **2,039** |
| hybrid | 444 | 482 | 726 | 441 | **2,093** |
| innovative (LLM SELECT) | 540 | 588 | 627 | 491 | **2,246** |
| | | | | | **6,378** |

`APP_A2`: both **1,344** · LLM only **902** · hybrid only **749** · neither **862** = **3,857**.

---

## Independent reconciliations

The classical totals reconcile **three ways**, from three different artefact families:

| route | source | result |
|---|---|---|
| dimension tables | `decide/dims.csv` + the two `SELECTION_SUMMARY.csv` | 3,568 → **2,039** |
| block decomposition | `decide/relevance.csv`, `SELREG_mv_*.csv`, `*_selected.txt` | 3,568 → **2,039** |
| selected inventory | per-unit selected lists (`APP_A1`) | **2,039** |

The shared pool reconciles **two ways**: `candidate_summary*.csv` gives 2,368 + 1,893 − 404 =
**3,857**, and the per-unit relevance records of both arms give **3,857 = 3,857**, set-identical in
32 of 32 units.

---

## Two reading hazards, recorded so they are not repeated

1. **`reg/REG_*.csv` is not the candidate pool.** In the classification arm it is the registry of the
   **final dataset's columns**; its `role == 'candidate'` rows are the **838 selected columns**. The
   candidate pool is `decide/relevance.csv` (**1,692 rows**). Counting registry rows understates
   cA + cB candidates as 838 instead of 1,692.
2. **Pool comparisons must normalise the slot-1 marker first.** The classical classification and
   market-value arms name the cutoff season with the metric's **bare name**; the destination-performance
   arm and all three innovative-pool arms use a **`_s1` suffix**. On raw names the classical/hybrid
   shared count is **1,426**; normalised it is **2,224**, and classification's apparent Jaccard rises
   from **0.001 to 0.351**. `a04_nesting.py` reports both.
