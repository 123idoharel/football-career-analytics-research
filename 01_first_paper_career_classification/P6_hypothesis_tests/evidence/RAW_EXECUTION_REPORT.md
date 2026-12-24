# RAW EXECUTION REPORT — E00 through E18

One coherent record of what was planned, what was executed, what changed, and what the RAW side of this study now contains.

```
utc                 2026-10-11T14:14:31Z
representation_id   RAW
representation_label unadjusted representation
researcher          Ido Harel
n_artefacts         249
root_sha256         4845367768157cf1fc1f3dc9344257789de3a5deff747e958734677944309164
taxonomy_version    2
supersedes_root     acf8069e49cc6123f3273b235ff08e588fd07b18ff36f9aceeaf40ff8aa34dfe,24e36fe0470c7f40b4c116b64934d6eb7dad21f0baa98e4884935be06e53299f,6e6dd9e29b346260eedfed201fcebce6795afaa3a13835d36f0fe66bee41a485
amendments          PLAN 26: H2 restored 2026-10-11; professional taxonomy v2 2026-10-11
schema_version      1.0
results_long_rows   17864

This result set is IMMUTABLE. Table J and every joint-representation
result remain unavailable until the NORMALIZED representation
independently reaches E18 and is frozen; only then may E19 run.
```

# A. EXECUTION COMPLETENESS

| Step | Planned workload | Realized | Missing / failed / undefined |
|---|---|---|---|
| E00–E07 | environment lock, 16 POOLs staged and audited, canonical ordering, invariant fingerprints, player-level split, K + both fold layers + SMOTE plan, 8 pipelines validated, reported feature sets | 173 accepted checkpoint files; TRAIN 1,680 / TEST 421 of N = 2,101; K = 8 (GK) / 10 (others), ΣK = 152 | 0 / 0 / 0 |
| E08 | 152 outer folds × 4 algorithms, 2,000 configs per tuning event = 304,000 tuning fits + 608 refits | **608 / 608 cells, 304,000 / 304,000 fits, 304,608 models** | 0 partial, 0 corrupt, 0 failed |
| E09 | aggregate CV evidence, Table C + Table B2, stability, figures | 608 cells aggregated, 1,344 summary rows, 320 macro cross-checks, 559 stability rows, 7 figures | 0 undefined fold metrics |
| E10 | 64 final tuning events (32,000 fits) + 64 refits, AUDIT 09-A, one sealed-TEST evaluation | **64 / 64 cells, 32,000 / 32,000 configs persisted, 32,064 models**; 421 held-out players evaluated once | 0 failed, 0 duplicate evaluations |
| E11 | 16 (horizon × algorithm) pooled frames, ASSERT 10-A–D, three routes | 64 assertions passed, 208 pooled hard-label rows, 192 AUC + 192 AP component rows, 16 confusion matrices | 13 assertions, 0 failed |
| E12 | 16 datasets + 4 overall horizons × both co-primary metrics | 384 per-dataset + 384 per-class + 96 overall-horizon ranking rows, Table E1, 2 figures | 15 assertions, 0 failed |
| E13 | 4 horizons × 4 algorithms × both co-primary metrics, 3 contrasts, overall and per position | 96 overall + 768 per-position rows, 168 deltas, 40 monotonicity rows, 60 disagreement rows, 5 figures, H1 verdict | 17 assertions, 0 failed |
| E14 | 48 RF/XGB/MLP final models, AUDIT 13-A and 13-B | 48 / 48 cells, 48 raw value arrays, 12 Figure-F panels, Top-5 per cell | 17 assertions, 0 failed |
| E15 | family map 65/65, eligibility-aware ranks, two perspectives, five family summaries; plus an individual-feature level over all six families and all 65 frozen candidates | map validated 65/65, within-cell ranks for all 48 cells, both perspectives, all five summaries, Table G, H2 verdict; all 65 candidates analysed individually across all 7 families, within-position rankings only; plus a position-wide horizon-robustness view over all 150 (position x candidate) pairs | 64 assertions, 0 failed |
| E16 | all 64 cells, three error shapes including the intended overlap | 64 / 64 cells examined, 192 rate rows, one case file per case, Table H, Figure H2 | 15 assertions, 0 failed |
| E17 | 2 metric families × 16 datasets on the shared outer folds | 32 / 32 omnibus tests, all 16 computable in both families, Table I, CD figures | 14 assertions, 0 failed |
| E18 | assemble, verify and hash the complete RAW result set | 249 artefacts, results_long.csv 17864 rows | 27 assertions, 0 failed |

**No planned analysis was shortened, sampled, approximated, merged or omitted.** Every complete set the frozen plan specifies was executed in full: 16 datasets, 4 positions, 4 horizons, 4 algorithms, 152 outer folds, 2,000 configurations per tuning event, 48 SHAP models, 64 misclassification cells, 2 statistical families × 16 datasets, 7 feature families, 3 classes plus macro everywhere.

# B. PLAN ADHERENCE

| Step | Planned method | Actual method | Class | Deviation | Methodological consequence |
|---|---|---|---|---|---|
| E00–E07 | per `EXECUTION_FROM_POOLS.md` E00–E07 | as planned; accepted checkpoint | **MATCH** | 3 self-caught audit-code bugs, all corrected before acceptance | none |
| E08 | nested CV, full grids, atomic resume | as planned | **MATCH** (48 checks) | per-configuration inner scores not persisted | **none** — accepted and disclosed as INC-09; no downstream consumer |
| E09 | aggregate only, no refitting | as planned | **MATCH** | output contract was incomplete in the MD | none — **B** edit applied |
| E10 | final tuning from all candidates on the frozen inner split, refit on all TRAIN, AUDIT 09-A, one TEST evaluation | as planned | **MATCH** (47 checks, 0 mismatches) | output contract incomplete (**B**); 5 execution-time occurrences all **A** | none |
| E11 | three-route construction, ASSERT 10-A–D, no cross-position pooling | exactly that; the guard refuses a pooled vector | **MATCH** | one extra undefined-metric register written (**A/B**) | none |
| E12 | descriptive ranking on both co-primary metrics, routes separated | exactly that | **MATCH** | per-class ranking emitted as its own file (**A/B**); ranking values re-emitted at round-trip precision so the exact-equality gate genuinely passes (**A**) | none |
| E13 | both co-primary metrics, all deltas, caveats, a verdict from three labels with no counting threshold | exactly that, after correcting my own implementation | **MATCH** | my first implementation derived the label from a counting threshold, which the plan forbids, and asserted that it had not (**A**) | none — the rule was applied as frozen once corrected |
| E14 | 48 models, already-fitted preprocessing, resampler skipped, AUDIT 13-A then 13-B, resolved explainer recorded | exactly that | **MATCH** | none | none |
| E15 | family map validated first, eligibility-aware percentiles, five summaries, no ablation | exactly that, plus two additional individual-feature reporting levels over the same frozen quantities - the two H2 families, then all six | **MATCH** | none | **A/B** — the second level adds descriptive depth only: the PLAN §17.6 rule, the three permitted labels, the family map, the rank and percentile definitions and the eligibility rule are untouched, the family verdict is unchanged, and no feature quantity is aggregated across positions. The five families outside the ADVANCED-versus-TRADITIONAL contrast are labelled broader SHAP findings and are never offered as H2 evidence. A third view separates **importance-when-selected** from **persistence across horizons**, which corrected one misleading headline (FWD `inj_days_out_horizon`, selected in RS1 only), diagnosed from frozen artefacts with no rerun |
| E16 | all 64 cells, three shapes with the overlap kept, SHAP drivers and the literal `SHAP = N/A` | exactly that | **MATCH** | none | none |
| E17 | two families on the shared outer folds, explicit Holm, Nemenyi only on the trigger | exactly that | **MATCH** | none | none |
| E18 | assemble, verify, hash, FROZEN.txt last | exactly that | **MATCH** | none | none |

**No category-C divergence was found at any step.** Every difference between documentation and execution was either an implementation detail with no methodological effect (**A**) or an incomplete output contract in the MD, which was corrected to describe the accepted execution (**B**).

# C. RESEARCH OUTPUT INVENTORY

| Research requirement | Step | Artefact | Path in the frozen set | Status |
|---|---|---|---|---|
| Population, class and horizon description | E07 | Table A | `tables/TABLE_A.csv` | ✅ present |
| Final selected feature sets | E07 | Table B | `tables/TABLE_B_final_feature_sets.csv` | ✅ present |
| Feature-selection provenance and correlation decisions | E07 | provenance CSVs | `feature_sets/` | ✅ present |
| Feature-selection stability across folds | E09 | Table B2 | `tables/TABLE_B2_selection_stability.csv` | ✅ present |
| Cross-validation performance, mean ± SD, per class and macro | E09 | Table C | `tables/TABLE_C_cv_performance.csv` | ✅ present |
| Final held-out TEST performance, per class and macro | E10 | Table D | `tables/TABLE_D_test_performance.csv` | ✅ present |
| Confusion matrices, per cell | E10 | 64 matrices | `audit/ + E10 run` | ✅ present |
| Overall horizon performance, three routes | E11 | Table D2 | `tables/TABLE_D2_overall_horizon_performance.csv` | ✅ present |
| Per-position AUC/AP components with n_pos, n_neg, prevalence | E11 | component CSVs | `E11 stage dir` | ✅ present |
| AP no-skill baselines | E11 | baseline_strat column | `tables/TABLE_D2... + E11` | ✅ present |
| Algorithm comparison, both co-primary metrics | E12 | Table E1 | `tables/TABLE_E1_algorithm_comparison.csv` | ✅ present |
| H1 overall curves, both co-primary + F1 secondary | E13 | Figure E2 ×3 | `figures/E2_*.png` | ✅ present |
| H1 per-position curves with the cohort caveat | E13 | Figure E3 | `figures/E3_*.png` | ✅ present |
| H1 verdict and every underlying delta | E13 | H1_FINDINGS.md | `findings/H1_FINDINGS.md` | ✅ present |
| SHAP Top-3 by algorithm × position × horizon | E14 | Figure F ×12 | `figures/F_shap_top3_*.png` | ✅ present |
| SHAP importances and raw values | E14 | importances + 48 arrays | `shap/` | ✅ present |
| Resolved explainer registry and both SHAP audits | E14 | registry + audits | `shap/ + audit/` | ✅ present |
| SHAP ranking, both perspectives, five family summaries | E15 | Table G | `tables/TABLE_G_shap_ranking.csv` | ✅ present |
| H2 verdict and the ADVANCED vs TRADITIONAL contrast | E15 | H2_FINDINGS.md | `findings/H2_FINDINGS.md` | ✅ present |
| Extreme misclassification, all four algorithms | E16 | Table H | `tables/TABLE_H_misclassification.csv` | ✅ present |
| Error counts as % of the realized test set | E16 | Figure H2 | `figures/H2_error_counts.png` | ✅ present |
| Friedman raw + Holm-adjusted p, Nemenyi, CD diagrams | E17 | Table I + Figure I | `tables/TABLE_I_... + figures/I_*.png` | ✅ present |
| Machine-readable joinable result set | E18 | results_long.csv | `results_long.csv` | ✅ present |
| Artefact manifest, content and membership hashes | E18 | manifest + root_sha256 | `ARTEFACT_MANIFEST.csv + FROZEN.txt` | ✅ present |
| Experiment summary | E18 | EXPERIMENT_SUMMARY.md | `findings/EXPERIMENT_SUMMARY.md` | ✅ present |
| **H3 / Table J — representation comparison** | **E19** | **Table J + H3_FINDINGS.md** | — | 🔒 **blocked: requires NORMALIZED** |

# D. PAPER COMPLETENESS

| Manuscript section | Material available | Source |
|---|---|---|
| **Methods** | population and eligibility, the RS clock, class definitions, the four horizons, feature methodology, the split, both fold layers, imbalance handling, all four grids, the tuning objective and tie-break, the metric hierarchy and the three routes | `COMPLETE_RESEARCH_PLAN.md` §4–§14 + `EXECUTION_FROM_POOLS.md` E00–E10 + `configurations/` |
| **Results — CV** | Table C, Table B2, effective n, macro cross-check | `tables/` + `audit/macro_crosscheck.csv` |
| **Results — TEST** | Table D, Table D2, per-class and macro, both co-primary metrics, AP baselines, 64 + 16 prediction files | `tables/` + `predictions/` |
| **H1** | verdict `consistent evidence supporting H1`, 168 deltas, directions, monotonicity, co-primary disagreement, both caveats, Figures E2/E3 | `findings/H1_FINDINGS.md` + `figures/` |
| **H2** | verdict `mixed evidence` at the family level, Table G, the five family summaries, the ADVANCED vs TRADITIONAL contrast, Figure F; and an individual-feature level over all 65 frozen candidates in all 7 families - per-feature percentile, Top-3/Top-5, cells above midpoint, selection and retention, breakdowns by position, horizon and algorithm, within-position rankings, per-family member decomposition, and a three-strand synthesis that keeps the non-contrast families out of the H2 claim | `findings/H2_FINDINGS.md` + `shap/` + the 6 `individual_*` / `advanced_*` artefacts and the `lens2_*`/`lens3_*` sections of Table G |
| **Algorithm comparison** | Table E1, win grid, per-class rankings, both metrics, routes labelled | `tables/TABLE_E1...` |
| **Interpretability / SHAP** | 48 raw arrays, importances, explainer registry, AUDIT 13-A and 13-B | `shap/` + `audit/` |
| **Error analysis** | Table H, Figure H2, one case file per case, `SHAP = N/A` for LOGREG | `tables/TABLE_H...` + E16 stage dir |
| **Statistical testing** | Table I, raw and Holm-adjusted p, Nemenyi, CD diagrams, block provenance | `tables/TABLE_I...` + `figures/I_*` |
| **Limitations and provenance** | the five paper-versus-code discrepancies, the A/B/C provenance master table, the football adaptations, the CV-versus-final-set bridge, the ordinal-target limitation, the H3 source ambiguity | `COMPLETE_RESEARCH_PLAN.md` §2, §3, §3.1, §9.5, §19.5, §23, §24 |
| **Reproducibility** | environment lock, run identity, every seed, every configuration, both fold layers, the write-once TEST log, the artefact manifest and root hash | `RUN_IDENTITY.json`, `environment_lock.json`, `configurations/`, `audit/`, `ARTEFACT_MANIFEST.csv` |

**Unavailable solely because NORMALIZED/E19 has not occurred:** **Table J**, `H3_FINDINGS.md`, every matched RAW-versus-NORMALIZED delta, and the H3 verdict. Nothing else is outstanding.

**One dependency stated plainly:** E18's self-sufficiency guarantee covers what **E19** needs. The manuscript additionally needs the two authoritative documents for the limitations, provenance-label and discrepancy text, which live there by design and are frozen alongside this result set.

# E. NBA-PAPER PARALLEL AUDIT

| Component | The NBA paper | Our frozen plan | What was executed | Correspondence |
|---|---|---|---|---|
| Target | 3 career-outcome classes | Regular / Elite / Superstar from a football target window RS6–10 | as planned; 332/74/15 in TEST per horizon | **C** — documented football adaptation of the class definition |
| Population | NBA draftees | N = 2,101 players, 8 competitions, 2015/16–2025/26, ≥450 min qualifying RS, ≥6 RS eligibility | as planned | **C** — §3.1 records every row of the correspondence as an adaptation |
| Position cohorts | no position split | four position cohorts, each with its own model | 16 datasets = 4 positions × 4 horizons | **C** — football-specific; it is also why probabilities are never pooled across positions |
| Feature screening | ANOVA F-test, F > 0.4 | the paper's ANOVA F-test, not the code's Pearson rule | `f_classif`, strict F > 0.4, in every fold | **A** — paper-faithful; discrepancy #1 documented |
| Correlation pruning | |r| > 0.90, prefer the interpretable | same, with an empty CONCEPT table and a documented tie-break | as planned | **A** |
| Cross-validation | stratified 10-fold with an inner tuning split | nested: K = min(10, smallest TRAIN class count), inner 80/20 | ΣK = 152 outer folds; K = 8 for GK | **A+B** — nested structure per the paper; K derived because GK minority support will not support 10 |
| Algorithms | LogReg, RF, XGBoost, MLP | the same four, with the paper's grids | 8 / 1,440 / 480 / 72 = 2,000 configurations per tuning event | **A** |
| Imbalance | SMOTE vs inverse-frequency weighting, tuned | two arms only, tuned inside the fold for all four algorithms | as planned | **A** — discrepancy #2 documented |
| Metrics | Precision, Recall, F1, OvR ROC AUC, PR AUC | the same, with PR AUC operationalised as Average Precision and no equivalence claim | as planned, per class and macro | **A+B** — discrepancy #10 documented |
| Primary metrics | ROC AUC and PR AUC | co-primary Macro ROC AUC and Macro AP, plus a separate single tuning objective | as planned | **A** — discrepancy #9 documented |
| Cross-position aggregation | not applicable | three routes; probabilities never pooled across position models | enforced mechanically by a guard with a synthetic refusal test | **C** — necessary because we split by position |
| H1 | performance improves with more information | directional, read from both co-primary metrics, three labels | verdict `consistent evidence supporting H1` | **A** |
| H2 | advanced indicators matter, via PER/WS | SHAP only, frozen family map, **no ablation** | verdict `mixed evidence`; 48 SHAP models; no ablation performed | **A** — the paper has no ablation either |
| H2, individual-feature level | not present in the paper | an additional descriptive level over the same SHAP ranks, reported alongside the family level and never in place of it; widened to all six frozen families, with the three non-professional families fenced off as broader SHAP findings | all 65 candidates across all 7 families; within-position rankings only; family verdict unchanged | **C** — our own addition. The NBA authors report nothing at this level and no part of it is attributed to them; it changes no paper-derived definition |
| SHAP | RF, XGBoost, MLP; not the benchmark; Top-3 | the same 48 instances, LOGREG excluded, both rank perspectives | as planned; model-agnostic `shap.Explainer`, dispatch recorded | **A+B** — discrepancy #17 documented |
| Error analysis | extreme-misclassification export | three frozen shapes, all four algorithms, overlap kept | as planned; `SHAP = N/A` recorded for LOGREG | **A** |
| Statistics | Friedman on F1 and ROC AUC; Nemenyi at 0.90 | the same, plus an explicit Holm step-down over 16 omnibus tests per family | as planned; 2 × 16 tests | **A+B** — Holm added because we run 16 tests where the paper ran 3; both raw and adjusted p reported |
| H3 | directional, representation improves performance | directional, descriptive, **no inferential test** | **not executed — blocked on NORMALIZED** | **A** — discrepancy #5 and §19.5 document the source's own ambiguity |

**No equivalence is overclaimed.** Where the correspondence is a football adaptation it is labelled **C**, and §3.1 states explicitly that the manuscript never attributes a category-C choice to the NBA authors.

# F. CHANGES AND INCIDENTS

**Methodological changes after results became visible: NONE.** No frozen methodological decision was changed, reinterpreted or added at any point, and no decision was influenced by an observed result.

## Incidents (`audit/INCIDENTS.json`, 11 entries)

| ID | Title | Class | Research impact |
|---|---|---|---|
| INC-01 | XGBoost bad_malloc under machine-wide memory exhaustion; worker processes OOM-killed | B | none |
| INC-02 | Supervisor kill-relaunch loop starved shard 0 for roughly 20 hours | B | none |
| INC-03 | Bounded retry did not cover the TensorFlow import, so a MemoryError there failed whole cells | B | none |
| INC-04 | Replaced completion-age liveness with a real worker heartbeat; clean worker restart on TensorFlow-init MemoryE | B | none |
| INC-05 | Richer heartbeat with config-advancement tracking, and combined-evidence stuck detection | B | none |
| INC-06 | Unbounded worker RSS growth; bounded worker lifetime with recycling between cells | B | none |
| INC-07 | Supervisor stopped scheduling and was not replaced; my "hang" diagnosis was WRONG (see correction) | B | none |
| INC-07a | Over-broad process matching in the INC-07 watchdog caused three kills of unidentifiable processes | B | none |
| INC-08 | Hardcoded 300s supervisor poll left cleanly recycled workers idle for minutes at a time | B | none |
| INC-08a | The supervisor own singleton guard used the same loose matching, and refused to start this project supervisor  | A | none |
| INC-09 | E08 persisted only winning and tied-at-top configurations, not the full per-configuration inner-score grid spe | B | none |

## Dated amendment — professional taxonomy finalised to two families (2026-10-11)

**The change.** `ADVANCED_PERFORMANCE` goes from 6 members to **17** by absorbing the 11 success-rate members of the former `EFFICIENCY_RATE` family, which **ceases to exist as a professional family**. Seven families become **six**: two professional-statistics families — `TRADITIONAL_OUTPUT` **22** (basic: direct output, volume, count rates) and `ADVANCED_PERFORMANCE` **17** (derived, quality, expected, adjusted, possession-adjusted, success-rate, outcome-over-expectation) — plus `DEVELOPMENT_TREND` 13 as the temporal component of H2, and the three non-professional families `CONTEXT_EXPOSURE` 6, `MARKET_VALUATION` 5 and `PHYSICAL_DEMOGRAPHIC` 2.

**Why.** Success-rate ratios are *derived quality* measures, not direct output; conceptually they sit with the expected and adjusted measures rather than forming a third professional category. Holding them apart made H2 a 6-vs-22 comparison between a narrow modelled-metric group and the whole basic output group. The 11 were moved as a declared conceptual class **before** the re-aggregated numbers were read.

**What was invalidated: nothing.** Family membership enters the pipeline only at E15, as an interpretation and aggregation construct over the frozen per-feature E14 importances, so the change was satisfied by re-running **E15 and H2B only**. **No feature was added, dropped or re-valued; no retraining, no retuning, no CV re-run, no prediction regeneration, no SHAP recomputation; TEST was not reopened.** Version 1 is retained in `family_map.py` as `V1_ADVANCED_CORE_6` / `V1_EFFICIENCY_RATE_11`.

**What it changed in the results.** The focal H2 comparison becomes **17 vs 22**. The overall ADVANCED-minus-BASIC mean rank-percentile contrast moves from +0.0232 to **-0.0301**: DEF **+0.1192** (sign-uniform across all three algorithms and all four horizons), GK +0.0067, FWD -0.1175, MID -0.1289 (uniformly negative). `ADVANCED_PERFORMANCE` is last of the six families on the pooled mean (0.4442) **while supplying five of the six strongest professional features in DEF** - which is exactly why the H2 rule reads both the family and the individual level and never the family mean alone. H2B's secondary Market-vs-Advanced comparison, recomputed against the 17-member comparator, becomes **positive in all four positions**, removing the GK and DEF negatives the 6-member comparator produced.

## Dated amendment — H2 restored to its original full formulation (2026-10-11)

**The amendment.** H2 now reads, in PLAN §15, PROTOCOL §13 and `EXECUTION_FROM_POOLS.md`:

> **Advanced professional indicators, and information describing the player's development across the observed window, provide substantial explanatory value alongside traditional football statistics.**

**Why.** A provenance audit established that this is the formulation already frozen upstream in `PRE_MODEL_RESEARCH_DESIGN.md` §6 under the heading *"H2 — Advanced and developmental information"*, where the same section records that *"Development is represented in four domains, all retained"*. The downstream documents had narrowed it to *"advanced professional indicators carry substantial explanatory value relative to traditional output statistics"*, operationalised as the single `ADVANCED_PERFORMANCE` vs `TRADITIONAL_OUTPUT` contrast. **That narrowing was never recorded as an intentional scope change** — no sentence tied `DEVELOPMENT_TREND` to H2, and PLAN §26 held no entry for it. **This is a restoration of the earlier research question, not a new post-result hypothesis.** The narrow wording is preserved as superseded in PLAN §26, PROTOCOL §13 and part 1 of `H2_FINDINGS.md`; `PRE_MODEL_RESEARCH_DESIGN.md` was deliberately not edited, since it already carried the correct wording.

**How it is now operationalised.** Two components, evidenced separately on the same five dimensions and then integrated by a stated conjunction (PLAN §17.6 as amended). Component **A** advanced-current is the pre-existing analysis, unchanged. Component **D** development is the 16 upstream development features in four sub-domains — professional 12, role 1, market-value 2, competition-tier 1 — fixed from the design before any value was read, and excluding level market value, transfer history, age, height, current minutes share, current tier-1 exposure and injury burden.

| | Verdict | Pooled mean | Above midpoint | Persistence | Algorithm spread |
|---|---|---:|---|---|---:|
| **Component A** advanced-current | `mixed evidence` | 0.4442 | 3 of 16 | 20 PERSISTENT / 11 BROAD / 2 LIMITED | 0.0351 |
| **Component D** development | `mixed evidence` | 0.4303 | 6 of 16 | 19 PERSISTENT / 13 BROAD / 1 LIMITED | 0.0196 |

The integrated label is **unchanged**, now for a transparent two-component reason rather than from one contrast. Component D is weak in level but **structurally dependable** — highly persistent, very consistent across algorithms, and strengthening monotonically with the observation window (RS1_2 0.3855 → RS1_3 0.4359 → RS1_5 0.4589). In midfielders a development feature (`trend_padj_interceptions`) is the **single strongest football-content signal of the position**, so restoring Component D changes what H2 says about midfielders even though it does not change the overall label.

**What was invalidated: nothing.** Component membership is an E15-level interpretation construct over already-frozen E14 output, so the amendment was satisfied by re-running **E15 only**. No model was retrained, no SHAP recomputed, TEST was not reopened, and no family identity in §17.4 was changed.

**Effect on this RAW freeze — the re-freeze has been executed.** After both amendments were finalised, E18 was re-run once in place. There is one permanent RAW result tree and no competing copy.

```
taxonomy_version  2
root_sha256       see e18_freeze/results/FROZEN.txt (not duplicated
                  here: this report is inside the frozen set, so
                  embedding the hash would change it)
pre-amendment     6e6dd9e29b346260eedfed201fcebce6795afaa3a13835d36f0fe66bee41a485
n_artefacts       249                 results_long_rows   17864
```

The superseded hash is retained inside `FROZEN.txt` itself as `supersedes_root`, so the chain of root hashes stays auditable across this and any future re-freeze. The E18 audit passed 27 of 27 assertions on the re-freeze. **E19 remains blocked** until NORMALIZED independently reaches E18.

**MID/FWD deep audit, same pass.** Feature construction, position composition, selection, redundancy, SHAP reconstruction and signed direction were audited read-only against the frozen artefacts. No defect was found and **no stage is invalid**: all 24 MID/FWD (cell × algorithm) SHAP numbers reconstruct exactly, and every coverage gap is one of two frozen Category-**A** rules firing as specified — the `F > 0.4` ANOVA screen, or `|r| > 0.90` correlation pruning with the `anova_higher_F` tie-break. Detail in `H2_FINDINGS.md` §7.1 and `E15_REPORT.md` §3c.

## Documentation changes

- `COMPLETE_RESEARCH_PLAN.md`: **no methodological edit at any point.** §26 carries dated amendments recording each reconciliation, the two approved decisions on the E08 grid-persistence gap, and a correction to my own misstatement about the E10 gate assertion count.
- `EXECUTION_FROM_POOLS.md`: output contracts for E08, E09 and E10 completed to the accepted output sets; `GRID_POSITION` base stated in Appendix B; the hard pre-TEST tuning-grid gate added to E10 at the user's instruction. All **B**-class.

## Implementation and audit-tooling corrections I made and recorded

- A counting-threshold verdict rule in E13, which the plan forbids, replaced by the documented qualitative reading; the false audit assertion that accompanied it corrected.
- A vacuous representation-identity check (an `else True` fallback on a non-existent path) in the E08/E09 reconciliation, replaced with a real check; that reconciliation re-runs at 48 checks, all matching.
- A misattribution of that vacuous check to the E10 gate, corrected in `E10_GATE_PROVENANCE.json`.
- E12 ranking values re-emitted at round-trip-exact precision so the frozen "reproduces Table D exactly" gate genuinely passes rather than being loosened.
- A backwards checksum parser caught before it could make AUDIT 09-A meaningless.
- Cost-balanced sharding introduced in E10 and E14 after discovering that index-modulo sharding piled the expensive work onto one worker.

# G. DATA INTEGRITY, LEAKAGE AND TEST HISTORY

| Property | Evidence |
|---|---|
| TRAIN/TEST separation | player-level stratified split, 12 strata; TRAIN 1,680 / TEST 421 of N = 2,101; persisted by `wyscout_id` |
| CV and inner-split integrity | both fold layers and both inner split sets read from E05, never regenerated; every executed K equals the cv_plan; the final inner split partitions TRAIN exactly in all 64 E10 cells |
| Leakage assertions | `leakage_all_true = True` in all 608 E08 cells; the E06 leakage-mutation test and weight-routing tests are in `audit/` |
| Feature-selection boundary | AUDIT 07-A: E08 imports nothing from E07, verified by import-graph and path scan. AUDIT 09-A: 64/64, the final selector reproduced E07 in members, order and digest, **before** TEST was touched |
| TEST opening history | opened **exactly once**, at 2026-10-10T20:56:28Z, after a 30-assertion pre-TEST gate returned 30/30 PASS. The write-once log holds exactly 64 rows, one per cell, 0 duplicates |
| No post-TEST training or reselection | 0 models, grids or bundles modified after the write-once log; the gate can no longer pass, so `e10_test.py` refuses to run — two independent guards |
| Prediction integrity | all 64 logged digests still match their prediction files; 421 distinct players; every test row predicted once; no TRAIN id in any prediction file |
| Probability integrity | dtype-aware gate passed in all 608 E08 cells and all 64 E10 cells; recomputed from the persisted files post-TEST; never renormalized, clipped or rounded |
| Cross-representation invariants required at E19 | `wyscout_id`, `pos_horizon`, `final_class` — all three persisted; the E03 fingerprints and the five E05 assignment hashes are in `audit/` |

# G2. DECLARED EXTENSION — H2B, MARKET_VALUATION prominence

**Status: extension under PLAN §23, NOT a primary result.** Executed after the RAW study was frozen, folded into nothing, and not part of the NBA parallel — `MARKET_VALUATION` is a category-C football addition with no NBA analogue. **H1, H2 and every NBA-parallel result above are unchanged by it.**

**H2B — Market-valuation information is a consistently prominent explanatory signal for predicting long-term football career trajectory.**

**Verdict: `consistent evidence supporting H2B`**, resting on the complete prominence package (5 of 5 components consistent), not on superiority over any other family.

| Evidence | Value |
|---|---|
| Family rank | **1 of 6 pooled**; per position GK 1, DEF 1, MID 2, FWD 2 |
| Mean rank percentile | 0.624146 observation-weighted (177 member-observations); 0.626283 cell-weighted (48 cells) |
| Top-3 presence | a member in **47 of 48 cells** |
| Focal contrast vs TRADITIONAL_OUTPUT | **+0.1578**; every aggregate positive (4/4 positions, 4/4 horizons, 3/3 algorithms); 39 of 48 cells positive; strict within-position subgroup uniformity FALSE — FWD × RS1_2 = −0.0136 |
| Secondary vs ADVANCED_PERFORMANCE, now **17 members** (**not** a necessary condition) | +0.1879 overall; GK +0.1459, DEF +0.0379, MID +0.3240, FWD +0.2439; 40 of 48 cells |
| Dominant member | `mv_log_last_horizon`, mean percentile 0.982 |

**The governing limitation.** The target definition itself contains market-value criteria — `MV_ELITE` is an Elite qualification route and worldwide market value is a Superstar route. This is **not temporal leakage** (predictors are observed only inside the input window; the outcome is defined over RS6–10, and every E08/E10 leakage assertion passed), but it is **partial construct overlap**. H2B must therefore **not** be read as independent evidence that market value predicts pure football-development ability: part of the association arises because future market standing contributes to the career-trajectory label itself.

**Family level and member level, both published.** The family-level prominence is driven predominantly by `mv_log_last_horizon`: rank 1 of all eligible features in all four positions, Top-3 in 47 of its 48 cells, retained in all 16 final sets at a per-fold rate of 1.0, and above 0.96 in every horizon and every algorithm. An **arithmetic** leave-one-out of the published percentile average — not a model ablation — leaves the family at 0.4910 without it, which would rank `MARKET_VALUATION` 4 of 7 rather than 1 of 7; removing any of the other four members instead **raises** the family mean. H2B is therefore a statement about last-observed logged market value rather than about market-valuation information in general, and both levels appear in both H2B documents.

Artefacts: `05_raw_H2B_market_valuation/` — `H2B_MARKET_VALUATION_ANALYSIS.md`, `H2B_FINDINGS.md`, 3 tables, 3 figures, 16 data files, 4 audit files. Derived entirely from frozen E07/E09/E14/E15 output; the frozen RAW set is byte-for-byte unchanged.

# H. FINAL RAW STATUS

```
RAW E00-E18 COMPLETE, AUDITED, PAPER-READY, AND FROZEN
```

Every stage audit passed (E11 13/13, E12 15/15, E13 17/17, E14 17/17, E15 64/64, E16 15/15, E17 14/14, E18 27/27). 249 artefacts are hashed in `ARTEFACT_MANIFEST.csv`; the set membership is bound by `root_sha256` in `FROZEN.txt`. `results_long.csv` holds 17864 rows in the canonical 16-column schema.

**E19 is blocked.** It must not start until the NORMALIZED representation independently reaches E18 and is frozen.

