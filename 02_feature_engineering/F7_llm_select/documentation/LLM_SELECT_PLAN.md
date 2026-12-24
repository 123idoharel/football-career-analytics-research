# LLM SELECT — execution plan, revision 4

Revised 2026-12-22. **Nothing has been run; no paid call has been made.**

Revision 3 operated on the MALMAS-generated features alone. **That was wrong,
and the correction is the substance of this revision.**

---

## 1. The candidate pool was wrong — verified and corrected

`accepted_features_development.parquet` contains **only** MALMAS's generated
features. Measured across the 24 units: **zero overlap** between those matrices
and `cell.predictive_inputs`. Selection as specified in rev 3 would have thrown
away the entire original feature set.

| | total across 24 units |
|---|---:|
| original predictive inputs | **5,340** |
| MALMAS-generated | 1,389 |
| combined | **6,729** |
| duplicates removed | 297 |
| **candidates** | **6,432** |

Per unit: min 37 (`cA/GK/single`), median 184, max 519 (`mv/MID/multi`).

### Which originals are eligible

`cell.predictive_inputs` is the authoritative permitted set and is already clean:
inspected, it contains **no availability flags, no identifiers, no targets, no
split column**. Composition:

- **multi**: 88 metrics x 5 history slots = 440 columns, plus `height`, `foot`
  (442; FWD 427, GK 187 on their smaller metric sets)
- **single**: 84 bare metrics (FWD 81, GK 33), including `height`, `foot`

`foot` is categorical, as are 19 generated features.

### Duplicates, within and between the two groups

| scope | groups |
|---|---:|
| within originals | 13 |
| within generated | 183 |
| **spanning both** | **19** |

The 19 cross-group groups are cases where **MALMAS regenerated a quantity that
already existed as a raw input**. Retention rule: when a group contains an
original, the original is kept and the generated copy dropped — it is simpler and
already interpretable. Otherwise the earlier rule applies.

All removals are written to
`outputs/selection/llm_select/_pool/<unit>/duplicates_removed.csv` with the
evidence. **`runs/` and `outputs/malmas/` are never written to.** The script
re-derives the evidence and halts rather than removing on trust.

---

## 2. Missingness across the complete pools

| group | features | zero-missing | median | p90 | max |
|---|---:|---:|---:|---:|---:|
| **original** | 5,340 | 1,731 (32%) | **23.1%** | 82.2% | 95.1% |
| **generated** | 1,389 | 850 (61%) | 0.0% | 5.5% | 86.9% |

| above | >0% | >5% | >20% | >50% | >80% |
|---|---:|---:|---:|---:|---:|
| original | 3,609 | 2,839 | **2,761** | **1,609** | **628** |
| generated | 539 | 157 | 69 | 34 | 4 |

The generated features are far cleaner because MALMAS rejected all-null
candidates — its outputs were selected for computability. The raw inputs were not.

### Cause 1 — unavailable history (dominant, structural)

Missingness in multi cells tracks the slot index almost exactly:

| slot | mean missing | max |
|---|---:|---:|
| `_s1` | 1.8% | 74.8% |
| `_s2` | 2.1% | 77.9% |
| `_s3` | **36.3%** | 83.5% |
| `_s4` | **65.2%** | 93.2% |
| `_s5` | **70.5%** | 95.1% |

This is the depth distribution, not a defect: `s1`/`s2` are near-complete because
multi cells require two observed seasons, and most players have no fifth. It is
why every worst-affected cell is a multi cell — 52–57% of features above 20%
missing in `cA/DEF/multi`, `cB/MID/multi`, `cB/DEF/multi`, `mv/FWD/multi`.

### Cause 2 — rate statistics with no denominator

`Penalty conversion, %`: 81.7% missing in `mv/FWD/single` — a player who took no
penalties has no conversion rate. `Accurate crosses from left flank, %`: 38.7%.
This is the metric section 10.5 already records at 0.246 coverage. Single-season
originals are otherwise clean: 846 features, only 284 with any missing, mean 1.1%.

### Cause 3 — sparse-event and deliberately gated generated features

`average_injury_spell_days` 86.9%, `injury_severity_per_spell` 83.8% — only
players with a recorded injury have a spell length. `*_gated` features at 75%
where the agent imposed a volume threshold.

### Input missingness is not target availability

Kept separate throughout. The above is input-side. Market-value **targets** are
available for `y_1` 93.6% / `y_2` 72.8% / `y_3` 55.2% of rows
(`mv/DEF/multi`); those rows are **dropped per horizon**, never imputed.

### Verdict on median imputation: do not adopt it as a blanket policy

Median-imputing **1,609 features that are more than half absent, 628 more than
80% absent**, would replace them with a near-constant and then have LLM-Seq judge
them on that stand-in. The `_s4`/`_s5` blocks would become almost pure constants —
and those are exactly the features whose value is the question.

MALMAS never met this problem: XGBoost splits on NaN natively. A **linear**
downstream model is what forces imputation. **Decision D1:** use a NaN-native
learner for LLM-Seq (`HistGradientBoosting*` — no imputation, but commits
LLM-Seq to a tree family), or keep the reference's linear family with median
imputation restricted to the buffered subset of section 4, where high-missingness
features are largely absent anyway. Recommendation: **NaN-native learner**, since
it removes the distortion rather than hiding it.

---

## 3. LLM-Seq at full depth is infeasible — measured

Benchmarked on the real combined pools, single core:

| ridge, `mv/MID/multi` (46,083 rows) | 73 | 150 | 300 | 519 |
|---|---:|---:|---:|---:|
| | 29.97 s | 93.57 s | 255.43 s | **387.25 s** |

| logistic, `cA/MID/multi` (1,604 rows) | 68 | 200 | 510 |
|---|---:|---:|---:|
| | 10.21 s | 31.99 s | **86.64 s** |

Fitted cost: ridge scales as **d^1.30**, logistic as **d^1.06**. Integrating over
every step of every unit:

| LLM-Seq variant | total single-core | critical path | wall, 10 lanes | API turns |
|---|---:|---:|---:|---:|
| **full depth** | **203.5 h** | **70.2 h** | **70.2 h** | 6,432 |
| top 100 by LLM-Score | 7.4 h | 1.6 h | **1.6 h** | 2,264 |
| top 50 by LLM-Score | 1.6 h | 0.3 h | **0.3 h** | 1,187 |

Full depth costs **70 hours on the critical path** (`mv/DEF/multi`) and cannot be
shortened by parallelism, because steps within a unit are strictly sequential —
step *t* needs step *t−1*'s score. Rev 3's 1.6 h estimate was computed on the
generated-only pool and is void.

**The fix is in the reference implementation.** `linear_compare.py` supports
`buffer_concepts` with `concept_buffer_size`: LLM-Seq runs over the **top-N
candidates by LLM-Score** rather than the whole pool. Using it is faithful, not a
deviation. **Decision D2:** buffer at 100 (1.6 h) or 50 (0.3 h). Recommendation:
**100** — it keeps roughly twice any plausible final selection size while staying
inside two hours.

These timings were measured while the MALMAS production run was using most of the
machine; an identical earlier benchmark ran 1.77x faster unloaded, so they are
conservative by roughly that factor.

---

## 4. Cost and runtime, corrected

Haiku 5.5 only. Descriptions: originals ~55 tokens (the metric name is already
meaningful, plus which season slot), generated ~127 tokens.

| component | calls | input tok | output tok | cost |
|---|---:|---:|---:|---:|
| LLM-Score x5 | 32,160 | 15,097,294 | 3,859,200 | **$3.44** |
| LLM-Rank x5 | 120 | 2,398,515 | 385,920 | **$0.43** |
| LLM-Seq x1, top 100 | 2,264 | 8,590,478 | 33,960 | **$0.88** |
| LLM-Seq x1, top 50 | 1,187 | 2,409,457 | 17,805 | $0.25 |

**Recommended configuration: Score x5 + Rank x5 + Seq x1 buffered at 100.**

- **API: $4.75**, 34,544 calls
- **Model fitting: 7.4 h single-core, 1.6 h wall** on 10 lanes
- **Wall overall: about 3.5 h** — Score/Rank at 8 concurrent workers is ~2 h,
  LLM-Seq ~1.6 h, and the two can overlap once LLM-Score has produced the buffer

Five LLM-Seq repetitions are **not** proposed: at buffer 100 they would add
~$3.52 and ~6 h of fitting for a variant that is already the labelled wrapper,
which matches your own reading that five is excessive.

### A risk worth naming

The largest LLM-Rank prompt is **35,867 input tokens and asks for ~6,228 output
tokens** — a 519-name ordering emitted in one response, with the original's
instruction "Do not exclude any features". Omission or truncation is a real
failure mode at that length. The reference's fuzzy matching recovers partial
rankings, and any feature absent from a returned ranking will be recorded as
unranked rather than silently dropped. Splitting the list would deviate from the
method, so it is not proposed.

---

## 5. Decisions outstanding

| | decision | recommendation |
|---|---|---|
| **D1** | missing values under LLM-Seq's downstream model | NaN-native learner, no imputation |
| **D2** | LLM-Seq candidate buffer | top 100 by LLM-Score (1.6 h vs 70.2 h at full depth) |
| **D3** | score originals at slot level or variable level | see below |
| **D4** | LLM-Seq contradicts section 10.2's data-free requirement | run it, report separately and labelled; headline B from Score+Rank |
| **D5** | horizon aggregation for LLM-Seq feedback | skill score against each horizon's own median baseline, unweighted mean |
| **D6** | the final selection rule | decide after the diagnostics; LLM-Score threshold expected |

**D3 is new and material.** In multi cells, 440 of 442 originals are the same 88
metrics repeated across five history slots. Scoring them individually means
asking the model to rate `Accurate passes, %_s1` through `_s5` as five separate
candidates — 5x the calls, and five near-identical descriptions differing only in
recency. Scoring at **variable level** (88 metrics + 2, then expanding a selected
variable to its slots) would cut the pool from 6,432 to roughly 1,800 and the
LLM-Score bill from $3.44 to under $1.

Against that: recency is exactly what the multi setting exists to exploit, and a
variable-level decision cannot express "the most recent season matters, the
fourth does not". The plan's position is **slot level**, accepting the cost,
because the alternative discards the distinction the history setting was created
to study — but this should be checked against how the classical arm treated its
own slot columns, so that A and B remain comparable.

Settled: the complete pool of originals plus generated features; duplicate removal
only, verified, confined to the LLM SELECT directory; A and B separate; history
settings separate; one vector per objective across horizons; all three methods;
CV on development only; no cross-method aggregation; Haiku only; no ablation.

**Credential handling** unchanged from MALMAS: process-scoped variable via a
hidden prompt, passed explicitly to the client, never written to source,
configuration, logs, manifests or artefacts; Claude Code's authentication
untouched; explicit spend and call ceilings; the key requested only after all
offline preparation and testing is complete.

## Appendix — corrected candidate counts, all 24 units

| unit | rows | tg | orig | gen | combined | dupes | candidates |
|---|---:|---:|---:|---:|---:|---:|---:|
| classification_A/DEF/multi | 1,981 | 1 | 442 | 39 | 481 | 5 | 476 |
| classification_A/DEF/single | 653 | 1 | 84 | 41 | 125 | 14 | 111 |
| classification_A/FWD/multi | 1,227 | 1 | 427 | 60 | 487 | 8 | 479 |
| classification_A/FWD/single | 398 | 1 | 81 | 84 | 165 | 17 | 148 |
| classification_A/GK/multi | 330 | 1 | 187 | 62 | 249 | 14 | 235 |
| classification_A/GK/single | 110 | 1 | 33 | 9 | 42 | 5 | 37 |
| classification_A/MID/multi | 1,604 | 1 | 442 | 76 | 518 | 8 | 510 |
| classification_A/MID/single | 553 | 1 | 84 | 56 | 140 | 9 | 131 |
| classification_B/DEF/multi | 1,880 | 1 | 442 | 54 | 496 | 6 | 490 |
| classification_B/DEF/single | 1,154 | 1 | 84 | 79 | 163 | 20 | 143 |
| classification_B/FWD/multi | 1,172 | 1 | 427 | 63 | 490 | 19 | 471 |
| classification_B/FWD/single | 733 | 1 | 81 | 58 | 139 | 16 | 123 |
| classification_B/GK/multi | 319 | 1 | 187 | 72 | 259 | 27 | 232 |
| classification_B/GK/single | 211 | 1 | 33 | 49 | 82 | 14 | 68 |
| classification_B/MID/multi | 1,480 | 1 | 442 | 33 | 475 | 2 | 473 |
| classification_B/MID/single | 938 | 1 | 84 | 24 | 108 | 2 | 106 |
| market_value/DEF/multi | 61,241 | 3 | 442 | 91 | 533 | 18 | 515 |
| market_value/DEF/single | 16,420 | 3 | 84 | 58 | 142 | 14 | 128 |
| market_value/FWD/multi | 40,442 | 3 | 427 | 60 | 487 | 9 | 478 |
| market_value/FWD/single | 12,249 | 3 | 81 | 97 | 178 | 30 | 148 |
| market_value/GK/multi | 12,264 | 3 | 187 | 41 | 228 | 8 | 220 |
| market_value/GK/single | 3,993 | 3 | 33 | 38 | 71 | 12 | 59 |
| market_value/MID/multi | 49,067 | 3 | 442 | 91 | 533 | 14 | 519 |
| market_value/MID/single | 13,815 | 3 | 84 | 54 | 138 | 6 | 132 |
