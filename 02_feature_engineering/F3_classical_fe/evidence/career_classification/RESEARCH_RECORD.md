# Career classification — the complete research record

**Status: CLOSED 2026-12-22.** Classical feature engineering and statistical feature selection for
the career-classification objective are approved, implemented, frozen and verified. This document is
the authoritative account of how the research got from the raw information base to the final
selected representations, and of why each methodological decision was taken.

It is written for the paper. Every quantity quoted here is re-derived from the artefacts by
[`evidence/p13_record_integrity.py`](evidence/p13_record_integrity.py); the result is in
[`evidence/RECORD_INTEGRITY.txt`](evidence/RECORD_INTEGRITY.txt). Nothing below is transcribed by
hand without a check behind it.

> **This document does not reopen anything.** The approved representations, their datasets and the
> frozen selection are unchanged. Where an earlier document in the chain was superseded, it is
> retained with its status marked, because the paper needs the path and not only the destination.

---

## 1. The chain, end to end

```
   SOURCE DATA (operational collection, outside this tree)
        │
   ┌────▼──────────────────────────────────────────────────────────────────────┐
   │ 1. STAGE 1 — data construction                                            │
   │    ../../stage_01_data_construction/                                      │
   │    s01..s11: spells → player-seasons → valuations → the two class         │
   │    definitions → club history → metric panels → assembly → the split      │
   │    OUT: data/_core/*.parquet, reference/split_assignment.csv              │
   └────┬──────────────────────────────────────────────────────────────────────┘
        │
   ┌────▼──────────────────────────────────────────────────────────────────────┐
   │ 2. SHARED ENRICHED RAW LAYER v3.1 — one base for all three objectives     │
   │    ../../stage_01_data_construction/enriched/                             │
   │    32 datasets · 7,136 raw candidate inputs · 577 checks, 0 failed        │
   │    The five information classes; prohibited columns asserted unreachable   │
   └────┬──────────────────────────────────────────────────────────────────────┘
        │
   ┌────▼──────────────────────────────────────────────────────────────────────┐
   │ 3. PREPARATORY STUDY — what may enter, and why                            │
   │    RAW_INFORMATION_BASE_AND_PRINCIPLES · RAW_INPUT_QUALITY_REVIEW         │
   │    RAW_INPUT_SPECIFICATION · PRELIMINARY_METHODOLOGY_INVESTIGATION        │
   │    evidence/p01..p12 → AUTHORITATIVE_FINAL_SPECIFICATION.md              │
   │    OUT: the 16 classification datasets, 147 checks, 0 failed              │
   └────┬──────────────────────────────────────────────────────────────────────┘
        │
   ┌────▼──────────────────────────────────────────────────────────────────────┐
   │ 4. SINGLE-SEASON EDA — five parts, each asking a different question        │
   │    eda_single_season/  scripts f·g·h·j·k · 201 evidence files · 27 figures │
   │    I   marginal description          REPORT.md                            │
   │    II  conditional / incremental     REPORT_PART_II.md                    │
   │    III construction (105 candidates) FEATURE_INVENTORY.md                 │
   │    IV  review against ALL components PROPOSAL_44.md                       │
   │    V   narrowing + duplication test  PROPOSAL_FINAL.md                    │
   │    OUT: SPEC_SINGLE_SEASON.md — 15 engineered definitions, CLOSED         │
   └────┬──────────────────────────────────────────────────────────────────────┘
        │
   ┌────▼──────────────────────────────────────────────────────────────────────┐
   │ 5. HISTORICAL EXTENSION — the multi-season representation                 │
   │    historical/  h01..h05 · SPEC_HISTORICAL.md · 314 checks, 0 failed      │
   │    the same current-season base at each window's cutoff + history A..E    │
   │    OUT: the 16 candidate datasets, registries and input lists             │
   │         single 36/95/95/95 · multi 68/151/153/153                         │
   └────┬──────────────────────────────────────────────────────────────────────┘
        │
   ┌────▼──────────────────────────────────────────────────────────────────────┐
   │ 6. STATISTICAL FEATURE SELECTION — methodology, then application           │
   │    feature_selection/  s01..s21 · PROPOSAL.md · 172 checks, 0 failed      │
   │    OUT: final/ — 1,692 → 925 → 796 variables = 838 columns                │
   │         79 checks, 0 failed                                               │
   └───────────────────────────────────────────────────────────────────────────┘
```

Binding specification above all of it: [`../../FEATURE_ENGINEERING_REVIEW.md`](../../FEATURE_ENGINEERING_REVIEW.md)
(revision 10). Where a stage document and that document differ, it governs.

---

## 2. Stage by stage

### 2.1 Stage 1 — data construction

**Question.** What is an observation, what is its class, and who is in the population?

| decision | why | evidence |
|---|---|---|
| **131-league common scope** | adopted exactly from the Professional Level Index: 194 senior competitions → −4 development competitions → 190 → data screen (metrics ≥ 60 at 95%, player-seasons ≥ 1,500, seasons ≥ 5) → 131, 425,849 scoreable player-seasons | `PROFESSIONAL_LEVEL_INDEX_METHODOLOGY.md` |
| **Two class definitions, A and B** | A is the frozen replication of the preliminary study's protocol (RS1–RS5 inputs, RS6–RS10 outcome window); B re-poses the question at four input depths. Keeping both is what makes the depth result interpretable | `scripts/s05_classification_a.py`, `s08_classification_b.py` |
| **One shared 80/20 split, player-grouped** | drawn once over the 3,755-player population and applied to **both** versions, so cross-version leakage is structurally zero rather than merely tested | `reference/split_assignment.csv`, `scripts/s11_split.py` |
| **Development does everything; test is read once, at the end** | a single holdout avoids spending data on a separate feature-engineering population | `FEATURE_ENGINEERING_REVIEW.md` §4 |

### 2.2 The shared enriched raw layer

**Question.** Can all three objectives read one raw base without each inventing its own?

The answer is the five information classes. A column is a **direct raw candidate input**, **raw
information for feature engineering**, **supporting information**, a **prediction target**, or
**prohibited**. Validation asserts that no prohibited column appears in any `predictive_inputs`
list, in any of the 32 cells.

| decision | why |
|---|---|
| **Inputs come from `INPUT_SPECIFICATION.json`, never from `df.columns`** | the schema also carries availability indicators, reference keys, outcome-period columns and the excluded fields; reading `df.columns` would silently admit them |
| **League and club identity stay reference information** | 272 registry rows, none an input, on both sides and in every historical slot |
| **The panel is newest-first — `_s1` is the cutoff season** | a reported inconsistency was investigated against source records and did not exist: 295,061 rows strictly newest-first, 0 violations |
| **Club Tier is a candidate input but carries its retrospective limitation everywhere it is used** | the window is centred on the season being described, so for destination performance that season is inside it. Documented, not resolved |

### 2.3 The preparatory study

**Question.** Of everything available, what is admissible as a candidate, and what is excluded —
each for a measured reason, not a preference?

Seven fields were excluded, and the reason for each is a measurement, recorded in
[`RAW_INPUT_QUALITY_REVIEW.md`](RAW_INPUT_QUALITY_REVIEW.md) and the `evidence/p08`–`p10` probes:

| excluded | the measured reason |
|---|---|
| `inj_games_missed` | fails the cutoff audit — the field's own window extends past the prediction cutoff |
| `birth_country` | redundant against `passport_country` on the tested population |
| `weight` | not contemporaneous with the observation — it is a current attribute attached to a historical row |
| `tm_prior_paid_sale`, `tm_identity_present`, `contract_expires`, `on_loan` | coverage or semantics measured insufficient for a candidate input |

Two fields that might have been dropped were **kept and reclassified** instead:
`passport_country` and `pos_list` became *structured sources* — raw information to build from, not
inputs as they stand. **No player was excluded for want of non-professional information.**

### 2.4 The single-season EDA — the five parts, and why there are five

This is the methodological core, and the reason it is worth describing in the paper is that **the
five parts disagree with each other**, systematically, and the disagreement is a result.

| | Part I | Part II | Part III | Part IV | Part V |
|---|---|---|---|---|---|
| stage | marginal description | conditional / incremental | construction | review | narrowing |
| pool | 10 proposals | 10 tested | **105 constructions** | 44 reviewed, 278 cells | 15 agreed |
| the comparison | none | against a block | against the best component | against **all** components | duplication against the source volume |
| rejects for weak signal? | no | **yes — the error** | no, by rule | no — validity only | no |
| raw inputs dropped | none | none | none | none | none |
| verifier | `f07`, 35 claims | `g09`, 176 | `h16`, 156 | `j08` | `k10` |

**Part II's error, kept in the record because it is instructive.** Part II rejected candidates on
ΔAUC. Those verdicts were later **demoted to recorded measurements** rather than deleted, because a
construction stage must not reject on effect size: `progression_share`, the one Part II candidate
that *improved* the model, has a marginal association **0.227 worse** than its best component. A pool
curated on effect size would have deleted the one thing that worked.

**The findings that shaped every later decision:**

1. **Marginal strength does not predict conditional contribution.** `AGE` is the weakest marginal
   block (AUC 0.569) and the largest contributor entered last (+0.0364); `PERFORMANCE` is third
   strongest alone (0.748) and −0.0077 last.
2. **The largest axis of variation is role, not quality** — η²(sub-position) on PC1 is 0.551–0.845
   in all six outfield cells. Raw per-90 volumes largely measure what job a player is given.
3. **Most metrics are ELITE-STEP** (98 of 462): they separate Regular from Elite and then go flat.
   The vocabulary finds a good professional and is largely blind to a great one.
4. **Club Tier is orthogonal to League Tier** (ρ −0.078 to +0.029) and has twice the spread; League
   Tier is near-binary in this objective.
5. **Age × club strength is the clearest conditional relationship** — club strength separates
   outcomes 6.79× for players aged ≥ 26 against 1.98× for those ≤ 21, in 8 of 8 cells.

**The four negative results that constrained construction** — each is a family *not* built:

| not supported | evidence |
|---|---|
| binned / threshold / top-band features | the quartile form predicts worse in **58 of 64** metric-cells |
| raw `metric × context` products | helps in **2 of 8** cells, mean ΔAUC −0.0013 |
| player-type clusters, profile distinctiveness | silhouette 0.195–0.281; **0 of 24** established |
| `performance / age` — Part I's own top candidate | improves on its ingredients in **0 of 8** cells |

**Part V's duplication result**, which decided the final 15: six of eleven successful-action
constructions are close to being the volume they were built from — `F036` disagrees with
`Passes per 90` about **6.1%** of player pairs against `F029`'s 18.7%. Multiplying a volume by a
success rate reorders players only insofar as the rate varies, and passing accuracy barely does
(CV 0.075).

**Outcome:** [`eda_single_season/SPEC_SINGLE_SEASON.md`](eda_single_season/SPEC_SINGLE_SEASON.md) —
**15 engineered definitions** (GK 3 · DEF 11 · MID 11 · FWD 14), all approved raw inputs preserved
beside them, no raw metric removed.

### 2.5 The historical extension

**Question.** What does a second, third and fifth observed season add, and how is it expressed so
that a player with two seasons and a player with five are described by one column set?

| decision | why | check |
|---|---|---|
| **Adaptive, NaN-aware reduction over available slots** | written adaptively a 2–5 history feature is computable for 99.93–99.95% of that stratum, against 32.5–41.8% for a fixed five-slot expression | §3 of the depth investigation |
| **One column set at every depth** | a depth-specific schema would make candidates incomparable across the same cell | group B |
| **The multi-season current-season base equals the single-season base, column for column** | the historical representation extends the approved foundation; it does not replace it | check O4 |
| **`x / 0` is undefined, never zero** | a ratio with no denominator is not a zero ratio; conflating them fabricates a measurement | group I |
| **Market-value peak ties resolve to the most recent occurrence** | `numpy.nanargmax` returns the earliest; a player who reached a valuation, dipped and returned is at his peak *now*. A tie occurs in 1,805 of 12,261 rows and the rule changes **every** one; it moved `A4`'s association from −0.164 to −0.146 | checks P1–P2 |
| **Fee dates validated against each season's own transfer cutoff, not calendar years** | the upstream cutoff guard covers market value and destination only, so classification was never guarded; this check establishes directly that it did not need to be — all 8,821 dated fees fall at or before their cutoff, 0 violations | checks P3–P4 |

**Outcome:** 16 datasets with three disjoint column roles (`candidate` / `supporting` / `metadata`),
**314 checks, 0 failed**, candidate dimensions single **36/95/95/95** and multi **68/151/153/153**.

### 2.6 Statistical feature selection

**Question.** Which candidates show measured association with the class outcome, at a *stated and
quantified* rate of chance passage?

The full argument is [`feature_selection/PROPOSAL.md`](feature_selection/PROPOSAL.md); the closure
report is [`feature_selection/final/REPORT.md`](feature_selection/final/REPORT.md). The decisions
that matter for the paper:

| decision | why | evidence |
|---|---|---|
| **The F-statistic screen was abandoned** | `F > 0.4` passes **71.3%** of pure noise — a ratio of 1.25 observed to null. It does not discriminate | `evidence/s01_*` |
| **Three effect sizes, pass 2 of 3** | η², \|Spearman ρ\| and max\|Cliff δ\| measure different things; requiring all three is too strict and any one too lax. The 2-of-3 rule was compared against alternatives, not assumed | `evidence/s14_rules.csv` |
| **A documented literature starting point, then a measured ladder** | the benchmarks 0.010 / 0.10 / 0.147 come from the literature; the four-rung sensitivity ladder (0 / 15 / 30 / 50% relaxation) measures the consequence of relaxing them | `evidence/s18_sensitivity.csv` |
| **The 15% rung was adopted** | the return on relaxation turns after it: the pass-rate gap is +2.7 / +0.8 / −2.5 points across the rungs, so beyond 15% each further relaxation admits more chance passage than measured association | §2.4 of the methodology |
| **The null is a restricted player-block permutation** | shuffling rows would break the repeated-player structure and understate chance passage; permuting each player's whole label block among players with the same row count preserves the class multiset, the within-player pattern and the cluster sizes | `clsfs.restricted_permutation` |
| **Redundancy at \|r\| ≥ 0.90, resolved on each pair's common rows** | removing one of a near-identical pair is a representation decision, not a relevance one, so it runs after relevance and on the rows where both are observed | `final/decide/redundancy.csv` |
| **Categoricals decided at the variable level, then one-hot with no dropped reference level** | a categorical variable is one candidate however many levels it has; dropping a reference level would make the retained indicators mean "difference from an arbitrary baseline" | `final/decide/categorical.csv` |
| **League Tier and Club Tier stay ordinal** | they are ordered; one-hot encoding would discard the order and multiply the candidate count | §5 |

**Outcome:** **1,692 candidate variables → 925 relevant → 129 removed → 796 selected (47.0%)**,
served as **838 feature columns** (787 numeric + 51 indicators), 12 parked at the validity gate.

---

## 3. The rejected-alternatives register

A paper needs what was *not* done and why. Everything here was investigated and declined on
evidence, not on preference.

| rejected | in favour of | the measurement that decided it |
|---|---|---|
| F-statistic / p-value screening | three effect sizes, 2-of-3 | 71.3% of pure noise passes `F > 0.4` |
| Kruskal–Wallis ε² in place of η² | η² | rank correlation 0.9351, 92.1% agreement, but 61 selections (3.69%) move — adopting it would change the answer without a reason to prefer it |
| mutual information | the three effect sizes | rank correlation only 0.6808; it ranks features differently. **Recorded as a limitation**: the features it would favour are never examined |
| Somers' D / Stuart τ-c for the ordinal class | Spearman ρ | D(Y\|X) rank correlation with \|ρ\| is 0.9707; the simpler, already-computed statistic loses nothing measurable |
| ω² in place of η² | η², with the bias recorded | the gap is ≈ 2/n and so largest where n is smallest — median **0.0182** in `clsA_GK_single`, more than twice the adopted threshold. Substituting it would move 35 of 1,652 selections. Procedure unchanged; limitation 6 |
| a bootstrap-stability requirement | none | would have required refitting the selection hundreds of times with no stated decision rule attached to the result |
| a 500-observation floor | keeping all 16 cells | five cells fall below it; excluding them would have deleted the goalkeeper evidence entirely. They are retained and declared under-powered, with their error rates measured separately |
| a feature budget or per-position quota | no budget anywhere | a budget makes retention a function of the budget, not of the data; measured retention ranges 22–82 columns and that range is a finding |
| ΔAUC-based rejection in the construction stage | reject only for validity | `progression_share` — the one candidate that improved the model — is 0.227 *worse* than its best component marginally |
| binned / threshold features | continuous forms | the quartile form predicts worse in 58 of 64 metric-cells |
| raw `metric × context` products | no interaction features | helps in 2 of 8 cells; and all four interaction products are dominated by whichever factor varies more in relative terms, in 32 of 32 cells |
| player-type clusters | no cluster features | silhouette 0.195–0.281, 0 of 24 established |
| chronological evaluation as the primary protocol | player-grouped CV + one chronological test partition | chronological is not harder (0.1977 against random CV 0.1863) and its test partition drifts 10× more |
| a unified single/multi representation | separate representations | 4.3–7.8% of all delivered cells would be structurally undefined; a unified DEF cell would screen candidates on 100% / 79.9% / 34.4% of rows and then rank them against each other for one budget |

---

## 4. What the record does not establish

Carried forward verbatim for the paper's limitations section:

1. **Retention is not predictive performance.** A feature's presence means measured marginal
   association above a stated threshold, admitted at a measured chance-passage rate (8.2% after the
   complete procedure against 47.6% observed — a ratio of 5.84). It does not mean the feature
   contributes to a model. No predictive evaluation has been run, so **nothing here shows the
   adopted configuration is a predictive optimum.**
2. **Absence is not uninformativeness**, particularly in combination with other features.
3. **Every false-discovery-proportion estimate is assumption-dependent** (Storey π₀, and a
   permutation null that is specific to this pool and these populations).
4. **Goalkeeper cells are small.** 110–211 distinct players; 32.4% null pass rate against 4.9%
   outside; 1.90 observed passes per null pass against 9.41; 29.9% estimated FDP.
5. **η² is biased upward in small populations**, most where it matters most (see §3).
6. **Club Tier is retrospective.** Every finding resting on it describes standing, not a forecast.
7. **The diagnostic models in Parts II and IV are instruments, not model development** — fixed
   C = 1.0, never tuned, development only, every number out of fold.
8. **Version agreement is not replication.** Every Version A player is in Version B; the only
   genuine replication axis is position.
9. **The Elite\|Superstar power floor is 0.305–0.693.** Absence of a result on that contrast is
   mostly a statement about sample size.

---

## 5. Reproduction

Run from the repository root (`Final Data`). The Hebrew path requires `-X utf8`; `-I` isolates the
interpreter, which is why each script re-inserts its own directory on `sys.path`.

```bash
B=research/academic_research/full_research/feature_engineering
C=$B/stage_02_classical/career_classification

# 2 — the shared enriched raw layer (already built; rebuild only to re-verify)
python -X utf8 -W ignore -I $B/stage_01_data_construction/enriched/scripts/e02_validate.py

# 3 — the preparatory probes and the final specification artefacts
python -X utf8 -W ignore -I $C/evidence/p08_quality_stage1_fields.py      # p01..p12
python -X utf8 -W ignore -I $C/evidence/p11_final_specification_artifacts.py

# 4 — the single-season EDA, in order within each part
python -X utf8 -W ignore -I $C/eda_single_season/scripts/f01_population_and_structure.py   # f01..f07
python -X utf8 -W ignore -I $C/eda_single_season/scripts/g01_foundation.py                 # g01..g09
python -X utf8 -W ignore -I $C/eda_single_season/scripts/h01_distributions.py              # h01..h16
python -X utf8 -W ignore -I $C/eda_single_season/scripts/j01_validity.py                   # j01..j08
python -X utf8 -W ignore -I $C/eda_single_season/scripts/k01_evidence_core.py              # k01..k13

# 5 — the historical representation
python -X utf8 -W ignore -I $C/historical/scripts/h02_build.py
python -X utf8 -W ignore -I $C/historical/scripts/h03_validate.py          # 314 checks

# 6 — feature selection: the investigation, then the freeze
python -X utf8 -W ignore -I $C/feature_selection/scripts/s18_sensitivity.py
python -X utf8 -W ignore -I $C/feature_selection/scripts/s20_verify.py     # 172 checks
python -X utf8 -W ignore -I $C/feature_selection/final/select/apply.py     # rebuild final/
python -X utf8 -W ignore -I $C/feature_selection/final/select/verify.py    # 79 checks

# this record
python -X utf8 -W ignore -I $C/evidence/p13_record_integrity.py
```

**Reproducibility notes that cost something to learn:**

- **Never seed from `hash()`.** Python salts string hashing per process, so `abs(hash(key))` drew
  different nulls on every run. It was caught by a verifier when "positive in 6 of 8 cells" became
  5 of 8 on a re-run. All affected scripts now use `zlib.crc32`, and two separate processes produce
  bit-identical output.
- Bootstraps are seeded (`numpy.random.default_rng(20261220)`), so intervals reproduce exactly.
- `h03`/`h04` in Part III are the slow steps (~5,000 bootstrap Cliff's deltas between them). Both
  write full output to `evidence/`, so later scripts read CSVs rather than re-measuring.
- **File and directory names are deliberately short.** This tree sits 215 characters deep under a
  Hebrew path against the Windows 260-character limit, which is why `final/`, `ev/`, `reg/` and
  `REG_clsA_GK_single.csv` are spelled the way they are. The longest path in the tree is checked.

## 6. Artefact inventory

| stage | documents | scripts | evidence | data |
|---|---|---|---|---|
| preparatory | 5 + the authoritative specification | `evidence/p01..p13` | 20 files + `specification/FINAL_FIELDS_*` (7,176 rows) | 16 datasets, 147 checks |
| single-season EDA | 9 (3 reports, 4 proposals/inventories, 2 specs) | 58 `.py` | 201 files, 27 figures | — |
| historical | 2 | `h01..h05` | `evidence/`, `VALIDATION.txt` | 16 datasets + registries + input lists, 314 checks |
| feature selection | `PROPOSAL.md` + `final/REPORT.md` + `final/README.md` | `s01..s21` + `final/select/{clsfs,apply,verify}.py` | 73 files + `final/ev/` 60 | 16 final datasets, 79 checks |

**Status of each document in the chain** — superseded material is retained, never deleted:

| document | status |
|---|---|
| `AUTHORITATIVE_FINAL_SPECIFICATION.md` | authoritative for the raw base |
| `RAW_INPUT_QUALITY_REVIEW.md` | supporting — verdicts adopted |
| `RAW_INPUT_SPECIFICATION.md` | supporting — field counts superseded |
| `RAW_INFORMATION_BASE_AND_PRINCIPLES.md` | supporting — partly superseded |
| `PRELIMINARY_METHODOLOGY_INVESTIGATION.md` | supporting — the preliminary study's method, from its executed code |
| `eda_single_season/SPEC_SINGLE_SEASON.md` | **authoritative** — the 15 agreed constructions |
| `eda_single_season/REPORT.md` | Part I — valid except where Part II §8 corrects it |
| `eda_single_season/REPORT_PART_II.md` | Part II — **ΔAUC REJECT verdicts demoted** to measurements |
| `eda_single_season/REPORT_PART_III.md` | Part III — the argument and the eight reviewer items |
| `eda_single_season/FEATURE_INVENTORY.md`, `PROPOSAL_44.md`, `PROPOSAL_FINAL.md` | provenance — the 105 → 44 → 15 path |
| `eda_single_season/PROPOSAL_HISTORICAL.md`, `eda_single_season/SPEC_HISTORICAL.md` | **withdrawn** in favour of `historical/` |
| `historical/SPEC_HISTORICAL.md` | **authoritative** — the multi-season representation |
| `feature_selection/PROPOSAL.md` | **authoritative** — the selection methodology (= `final/METHODOLOGY.md`, byte-identical) |
| `feature_selection/final/REPORT.md` | the closure report |

---

## 7. Integrity

[`evidence/p13_record_integrity.py`](evidence/p13_record_integrity.py) re-derives the quantities
quoted here from the artefacts and checks that every relative link in this document and in
[`README.md`](README.md) resolves. It is the guard against this record drifting away from what the
files actually say. Result: [`evidence/RECORD_INTEGRITY.txt`](evidence/RECORD_INTEGRITY.txt).
