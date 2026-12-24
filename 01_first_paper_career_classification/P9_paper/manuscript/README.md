# Final Paper Writing Evidence Package

> **Scientific execution is complete through E19/H3. This directory is a read-only writing
> package assembled from the final authoritative article masters. No scientific analysis should
> be performed from or written back into this directory.**

Assembled **2026-10-21**, after the post-E19 closeout: the E19 documentation amendment was
sealed, both arms' masters were synchronised to the current post-E19 status, and all three
evidence branches were re-verified. The three masters below are byte-identical copies of the
final authoritative files, made **after** that verification passed.

Together they contain the complete Methods, Results, numerical evidence, limitations and
interpretation needed to write the final joint paper **without reopening the analysis**.

---

## The documents in this package

Four documents plus this index, five Markdown files in all and nothing else: the **three article masters**, which are byte-identical copies of the final authoritative files, and one **navigational map** authored for this package.

### 1. RAW arm

| | |
|:---|:---|
| File | `RAW_EXPERIMENT_ARTICLE_MASTER.md` |
| Role | the complete RAW-arm evidence: Methods for the shared pipeline and the unadjusted representation, the 16 datasets, CV and sealed-TEST Results, **H1**, **H2**, **H2B**, SHAP and the family landscape, misclassification analysis, the Friedman/Holm/Nemenyi statistics, limitations and full provenance |
| Authoritative source | `research/academic_research/RAW_EXPERIMENT_ARTICLE_MASTER.md` |
| Current frozen root | `01075d5141587b274587cbe5fc5ebe3c87b9e6cb1a545c69fea7f6307960b4a5` (E18 freeze version 2, 249 artefacts) |
| SHA-256 of this copy | `4ac8f81ade98b2f46bae8c741ff186a4b535b33e25bf8d0510aafaa4760d78b0` |
| Size | 421,956 bytes |
| Status | **final / current** |

### 2. NORMALIZED arm

| | |
|:---|:---|
| File | `SAGI_NORMALIZED_EXPERIMENT_ARTICLE_MASTER.md` |
| Role | the complete NORMALIZED-arm evidence: the **normalization methodology** (the same-position, same-season reference population pooled across the eight universe competitions, with no league-specific parameters), the 16 datasets, CV and sealed-TEST Results, **H1**, **H2**, **H2B**, SHAP, misclassification analysis, statistics, limitations and provenance |
| Authoritative source | `sagi_pool/SAGI_NORMALIZED_EXPERIMENT_ARTICLE_MASTER.md` |
| Current frozen root | `5b236cb66fb2f9d13eada19f9e6028d5bb938279d042494176e5fd65e071e10f` (E18 freeze, 168 artefacts) |
| SHA-256 of this copy | `b51d3d72ac0aa22433d657058f682f1aa73a78adaef0e7f733d3bda7e70f9b43` |
| Size | 333,815 bytes |
| Status | **final / current** |

### 3. Joint comparison (E19 / H3)

| | |
|:---|:---|
| File | `E19_ARTICLE_MASTER.md` |
| Role | the complete joint RAW-versus-NORMALIZED comparison: the paired design, the 33-mapping harmonization methodology, E19 methods, the full primary results and H3 evidence, Table J and its interpretation, CV-versus-TEST robustness, secondary and per-class comparisons, comparative feature selection, comparative explainability (SHAP), comparative misclassification, E17 context, limitations L1-L8, what can and cannot be claimed, and the complete numerical appendices |
| Authoritative source | `research/academic_research/E19_RAW_VS_NORMALIZED/E19_ARTICLE_MASTER.md` |
| Final sealed E19 root | `1a88227d3c1448276a398bb9e2e034fbc4eaa0549b894d084590c9b662d19d41` (97 artefacts) |
| Superseded E19 root | `b0c07bee4939a78813a01e08ad24832ad3c9d64c9982a1f97aec9fd8fe2e53a4` (replaced by the 2026-10-21 documentation-only amendment; retained in `supersedes_root`) |
| SHA-256 of this copy | `b009e03de6f1ada761349f8ddfb0015021e8c99ec822e06f64c1b2cfa621dde6` |
| Size | 131,736 bytes |
| **H3 verdict** | **`mixed / partial evidence`** (PLAN §19.4 pre-specified label) |
| Status | **executed, validated and sealed** |

### 4. Research plan and NBA translation map

| | |
|:---|:---|
| File | `RESEARCH_PLAN_AND_NBA_TRANSLATION_MAP.md` |
| Role | a **side-by-side translation map** between the source NBA essay and this football study: section by section through the essay, what the NBA authors did, what we did instead, the **A / B / C** provenance label for each choice, where it is implemented, and what it produced. Also carries the executed stage ladder E00-E19, the hypothesis crosswalk with every final verdict, the five paper-versus-code discrepancies, what we added beyond the essay, what we deliberately did not do, and the standing manuscript prohibitions |
| Authoritative source | **none - authored for this package on 2026-10-22.** It is a map over the three masters beside it and introduces no new analysis, no new number and no new claim. The methodology of record remains `research/academic_research/COMPLETE_RESEARCH_PLAN.md`; every figure in the map is reproduced from one of the three masters |
| Source essay | `research/academic_research/nba-player-career-trajectories-with-machine-learning.pdf` - Milosevic et al., *Journal of Sports Analytics* 12(0): 1-21, DOI `10.1177/22150218261484000` |
| SHA-256 | `4d70830f00d608c3ea34050d1aed2a9b87267c3f9592102949cf2c79ae829245` |
| Size | 71,623 bytes |
| Status | **current.** If it ever disagrees with a master, **the master prevails** |

---

## How to use the documents when writing

### Where to start
- **`RESEARCH_PLAN_AND_NBA_TRANSLATION_MAP.md`** - read this first, beside the essay. It tells you which master answers which part of the paper, and which choices must be labelled as ours rather than the NBA authors'.

### Methods
- **RAW master** - the shared football-study pipeline: population and the Research-Season clock, positions and cohorts, the candidate pools, the train/test split and the shared random structure, feature selection, preprocessing, class-imbalance handling, the four model families and their grids, tuning and the single sealed-TEST evaluation, and the metric hierarchy with its routes. Also the RAW (unadjusted) representation itself.
- **NORMALIZED master** - everything normalization-specific: the reference population `R(p, s)`, the per-position transform selection, where normalization sits relative to the split, and which variable blocks are deliberately left unnormalized.
- **E19 master** - the paired-comparison methodology: what had to be identical across arms, the metric harmonization and its 33 mappings, the fixed delta direction, and the pre-registered H3 comparison levels.

### Results
- **RAW master** - RAW-specific findings, per cell and per overall horizon.
- **NORMALIZED master** - NORMALIZED-specific findings, same structure.
- **E19 master** - every comparative and H3 finding: the 64 matched cells, the 16 overall-horizon cells, both co-primary metrics, the paired deltas and the H3 verdict.

### Discussion
Use all three, and especially:
- the E19 master's **stable-versus-representation-sensitive** findings - which results hold under both representations and which depend on the representation;
- the E19 master's **limitations L1-L8**;
- each arm's own **H1 / H2 / H2B** interpretation sections, which carry the frozen verdict labels and their qualifications.

### Tables and figures
**The absence of CSV, JSON and figure files from this folder is intentional.** This is a writing
snapshot, not a data branch. Each master names the authoritative path and filename of every
table and figure it reports, so the manuscript's final tables and figures are assembled by
following those paths into the project - principally
`research/academic_research/E19_RAW_VS_NORMALIZED/tables/` and `.../figures/` for the joint
results, and each arm's `e18_freeze/results/` tree for its own. The E19 master additionally
carries a provenance map, a candidate main-text table list (T1-T5), a candidate supplementary
list (S1-S9) and a figure inventory with suggested main-text selections.

---

## Authoritative status

| Evidence branch | Scientific stage | Final root | Master | Status |
|:---|:---|:---|:---|:---|
| RAW | E00-E18 + H1/H2/H2B | `01075d5141587b274587cbe5fc5ebe3c87b9e6cb1a545c69fea7f6307960b4a5` | `RAW_EXPERIMENT_ARTICLE_MASTER.md` | **VERIFIED** |
| NORMALIZED | E00-E18 + H1/H2/H2B | `5b236cb66fb2f9d13eada19f9e6028d5bb938279d042494176e5fd65e071e10f` | `SAGI_NORMALIZED_EXPERIMENT_ARTICLE_MASTER.md` | **VERIFIED** |
| JOINT | E19 / H3 | `1a88227d3c1448276a398bb9e2e034fbc4eaa0549b894d084590c9b662d19d41` | `E19_ARTICLE_MASTER.md` | **VERIFIED / SEALED** |

- **No E20 exists.** The registered stage sequence is E00-E19; `EXECUTION_FROM_POOLS.md` states of E19, under **Next**: *"None. The study is complete."* There is no stage, hypothesis or analysis after E19/H3 in the plan, the execution document, the stage tables, the article masters or the execution-state files.
- **No scientific computation remains.** Nothing has to be modelled, tuned, re-evaluated, re-tested, re-SHAPed or re-compared before the paper can be written.
- **H1, H2, H2B and H3 are all resolved** to the extent the study design defines, each under its own pre-specified interpretation rule.
- **The remaining work is manuscript preparation** - writing Methods, Results and Discussion, selecting main-text versus supplementary material, and assembling the final tables and figures.
- **Future and optional analyses are outside the frozen study** and must not be folded into the primary paper results. PLAN §23 lists them, and closes: *"Any of these, if wanted later, is a clearly labelled extension, executed and reported after this NBA-parallel study is frozen, and never folded into the primary results."*

---

## Claims guardrail

**Do not claim:**

| | Why |
|:---|:---|
| **causality** of any kind | the design is observational; no causal suppression, mediation or mechanism decomposition is available anywhere |
| **incremental value of any feature family** | no ablation was run in either arm, by design. A high SHAP rank means a fitted model used a feature heavily, not that removing it would hurt performance |
| **representation-level statistical significance** | no inferential H3 test exists and none was added. PLAN §19.4: *"No inferential H3 test will be added after the results are seen."* The Friedman/Holm/Nemenyi tests compare **algorithms**, not representations |
| **independent predictive value for market valuation** | `MARKET_VALUATION` partially overlaps the target construct |
| **overall superiority of NORMALIZED over RAW** | the H3 verdict is **`mixed / partial evidence`**: the two co-primary metrics carry opposite mean signs, and positions, horizons and algorithms disagree |

**Carry these limitations into the Discussion:**

- the **outcome-window-length** confounder - it affects the absolute levels and applies identically to both arms, so it cannot explain any RAW-versus-NORMALIZED difference;
- the **moving forecast origin** - RS1 and RS1-5 are not forecasts made at the same career time;
- the **fold-nonspecific NORMALIZED reference** - it is not training-fold-specific, and is described exactly as implemented rather than labelled supervised leakage;
- **low Superstar support** - the per-class Superstar figures rest on very few positive cases per cell;
- the **market-value target overlap** - this must stay beside the H2B verdict wherever it appears.

The exact, citable wording for each of these is in the masters: E19 limitations L1-L8 and the
"what can and cannot be claimed" section, plus each arm's own limitations section. Use their
wording rather than paraphrasing from this README.

---

## Provenance and precedence

This directory contains **ordinary files**, not links or shortcuts, so it can be copied elsewhere
and remain self-contained for manuscript writing. Three of the four are copies; the translation
map is original to this package. The authoritative originals were not moved or modified in
assembling it, and remain:

- `research/academic_research/RAW_EXPERIMENT_ARTICLE_MASTER.md`
- `sagi_pool/SAGI_NORMALIZED_EXPERIMENT_ARTICLE_MASTER.md`
- `research/academic_research/E19_RAW_VS_NORMALIZED/E19_ARTICLE_MASTER.md`

> **If a provenance or integrity question arises, the authoritative project locations and their
> freeze/seal manifests prevail. This directory is the final clean writing snapshot.**

It is a **snapshot for writing, not a second authoritative research branch.** No scientific
update should ever be made directly inside this package: correct the authoritative master, re-run
the relevant verification, and refresh the copy here.

**Integrity of this snapshot.** Each master's SHA-256 above was computed from the authoritative
source and from the copy in this directory, and the two matched for all three. The translation
map has no authoritative counterpart - it was authored here - so its digest is recorded for
change detection only.

---

**SCIENTIFIC EXECUTION COMPLETE - E00-E19/H3 complete. No E20 exists. Next phase: manuscript
preparation.**
