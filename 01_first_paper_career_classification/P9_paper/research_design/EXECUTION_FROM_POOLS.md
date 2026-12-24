# Execution From POOLs

### The exact step-by-step procedure, from the 16 canonical POOL files to the finished study

**Your starting point, and the only thing assumed:**

> I currently have the 16 canonical POOL files for my representation.

No PRE pipeline. No earlier data-construction workflow. Nothing else.

| | |
|---|---|
| Status | **FROZEN.** |
| Companion document | `COMPLETE_RESEARCH_PLAN.md` — the frozen methodology. This document says *exactly how*; that document says *what and why*. Every methodological rule here cites it as `PLAN §N`. |
| Authority | Where this document and `COMPLETE_RESEARCH_PLAN.md` appear to disagree, **the plan governs** and the disagreement is a defect in this document to be fixed. |
| Who reads it | Both researchers, independently. |

---

# 0. The paired design, and how to read this document

## 0.1 Two researchers, one procedure

```
Researcher A        representation = RAW
                    input = 16 RAW POOLs  (unadjusted statistics)

Researcher B        representation = NORMALIZED
                    input = 16 NORMALIZED POOLs  (context-adjusted statistics)
```

**Everything else in this document is identical for both.** Follow it top to bottom. Each step's inputs come only from steps already completed.

**What the study is testing** — the three hypotheses are stated in full in **PLAN §15**, and each has a pre-specified interpretation rule that this document reaches at a fixed step:

```
H1  performance improves as more early-career information becomes available
    -> evaluated at E13, interpreted by PLAN §16.3
H2  advanced professional indicators (17), AND information describing the
    player's development across the observed window (16), provide substantial
    explanatory value RELATIVE TO traditional/basic professional statistics (22)
    -> two components, A advanced-current and D development
    -> evaluated at E15 from SHAP ONLY, interpreted by PLAN §17.6
    -> amended 2026-10-11 to restore the upstream formulation; see PLAN §26
H3  the context-adjusted representation IMPROVES predictive performance
    relative to the unadjusted representation
    -> evaluated at E19, interpreted by PLAN §19.4
```

Each verdict is chosen from exactly three pre-specified labels. **No counting threshold and no significance test is introduced for any hypothesis**, and no metric's status changes after a result is seen.

## 0.2 The three fields that must be identical across the two representations

```
CROSS_REPRESENTATION_INVARIANTS       (PLAN §7.2)
   wyscout_id        player identity        INTEGER, MAY BE NEGATIVE
   pos_horizon       the position cohort
   final_class       the target
```

**Where they matter:** the train/test split (E04), the outer folds and both inner split sets (E05), the SMOTE neighbourhood plan (E05), which of the 16 datasets a player belongs to (E01), and every paired comparison in H3 (E19). Nothing else in the study reads a shared decision from any other column.

**What is NOT required to be byte-identical** (PLAN §7.3): the other nine audit-block columns — `player`, `pos_dominant_share`, `pos_label_mismatch`, `mv_observed_horizon`, `rs1_calendar_year` … `rs5_calendar_year`. They must satisfy the same schema. `mv_observed_horizon` is derived from market values, which your normalization may legitimately change.

**What is expected to differ** (PLAN §7.4): every candidate feature value, and therefore every result.

## 0.3 Step map and provenance

Execution steps are numbered `E00`–`E19` and run strictly in order. The right-hand column maps each to the frozen plan section and to the original audit identifiers, which are **retained unchanged** for provenance.

| Step | Name | Plan § | Audit IDs |
|---|---|---|---|
| **E00** | Declare your representation and lock the environment | §21.2 | — |
| **E01** | Stage and audit the 16 POOLs | §4, §5, §6 | — |
| **E02** | Canonical ordering and the X / y / keys partition | §6, §7 | — |
| **E03** | Invariant fingerprints and the cross-check | §7.2 | — |
| **E04** | The player-level train/test split | §8.1 | — |
| **E05** | K, outer folds, both inner split sets, SMOTE plan | §8.2, §8.3, §11.1 | — |
| **E06** | Build the eight pipelines and validate the machinery | §10, §11.3 | `WR-1`…`WR-6` |
| **E07** | The reported feature sets | §9.3, §9.4 | — |
| **E08** | Outer CV with inner tuning | §9.4, §13.1, §13.2 | `AUDIT 07-A` |
| **E09** | CV results | §9.5, §14.2 | — |
| **E10** | Final models and the sealed test evaluation | §13.3, §13.4 | `AUDIT 09-A` |
| **E11** | Overall horizon results | §14.3, §16.1 | `ASSERT 10-A`…`10-D` |
| **E12** | Algorithm comparison | §13.5, §14.1 | — |
| **E13** | H1 | §16 | — |
| **E14** | SHAP | §17.1, §17.2, §17.7 | `AUDIT 13-A`, `AUDIT 13-B` |
| **E15** | H2 | §17.3–17.6 | — |
| **E16** | Misclassification analysis | §18.1 | — |
| **E17** | Friedman / Holm / Nemenyi | §18.2 | — |
| **E18** | Freeze your result set | §21.1 | — |
| **E19** | H3 — the joint comparison | §19 | — |

## 0.4 The frozen tokens — used in every filename and every column

```
POSITION     GK | DEF | MID | FWD
HORIZON      RS1 | RS1_2 | RS1_3 | RS1_5
DATASET_ID   <POSITION>_<HORIZON>                e.g.  DEF_RS1_3
ALGO         LOGREG | RF | XGB | MLP
CLASS        Regular | Elite | Superstar   encoded   0 | 1 | 2
REPR_ID      RAW | NORMALIZED
```

**The frozen dataset order**, used wherever 16 datasets are enumerated, serialized or hashed — position outer, horizon inner:

```
 1 GK_RS1     2 GK_RS1_2     3 GK_RS1_3     4 GK_RS1_5
 5 DEF_RS1    6 DEF_RS1_2    7 DEF_RS1_3    8 DEF_RS1_5
 9 MID_RS1   10 MID_RS1_2   11 MID_RS1_3   12 MID_RS1_5
13 FWD_RS1   14 FWD_RS1_2   15 FWD_RS1_3   16 FWD_RS1_5
```

**The frozen algorithm order**, used wherever four algorithms are enumerated or form matrix columns:

```
1 LOGREG     2 RF     3 XGB     4 MLP
```

## 0.5 Determinism — why this document is written the way it is

The two runs are not sharing code. Therefore **every point at which two plausible implementations could diverge is frozen here as a rule, not left to judgement.** Where a step says "exactly", it means there is no acceptable alternative.

The single most important of these is the **canonical row ordering** of step E02. `train_test_split` and `StratifiedKFold` consume the *order* of the array handed to them, so a different row order produces a different — equally valid, but different — split. This was verified empirically: identical sorted input reproduces the split bit-for-bit, and a reordered input does not.

## 0.6 Universal rules, in force at every step

```
1.  NEVER modify a POOL file.
2.  NEVER look at the TEST set, or any quantity computed from it, before E10.
3.  NEVER call a pipeline's fit() directly. Use fit_pipeline() (E06).
4.  NEVER let the other researcher's results influence your run (PLAN §19.6).
5.  NEVER change a threshold, grid, metric, seed, horizon or interpretation rule
    because of a result you have seen.
6.  A weak, negative or unexpected RESULT is never a reason to stop (PLAN §22.2).
    A broken ASSUMPTION always is (PLAN §22.1).
7.  Record the realized numbers. Assert no expected count in advance.
8.  Every output file carries your REPR_ID in its run metadata, never in its filename.
9.  NEVER add an analysis that is not a step in this document. PLAN §23 lists what is
    excluded from the primary study - no calibration, no ablation, no extra model
    family, no ordinal classifier, no threshold search, no feature engineering, no
    inferential H3 test, no additional family of Friedman tests. Anything wanted
    later is a clearly labelled EXTENSION, run after this study is frozen.
```

## 0.7 Environment — recorded, not matched

**You do NOT need the same library versions as the other researcher.** Record what you used; that is all (PLAN §21.2).

```
RECORD (E00)    Python and the version of every library you use:
                numpy - pandas - scikit-learn - scipy - imbalanced-learn - xgboost
                tensorflow - keras - scikeras - shap - scikit-posthocs
                plus OS build, CPU model, core count, thread settings

FIX WITHIN YOUR OWN RUN, so your own work is reproducible:
                every seed = 42 - PYTHONHASHSEED = 42
                tf.keras.utils.set_random_seed(42) before each MLP fit
                enable_op_determinism() attempted, outcome recorded
                TF intra/inter-op threads: use your own local setting, record the
                values actually in force, keep them unchanged for the whole run
                CPU-only

DO NOT REQUIRE   that the other researcher's versions equal yours.
                 A version difference is NOT a stop condition.
```

**What actually keeps the two runs aligned** is the deterministic procedure plus two hash comparisons: **E03** proves you both hold the same population, cohorts and labels, and **E05** proves you both independently generated the same split, folds, inner splits, K plan and SMOTE plan. Those hashes check the **assignments themselves**, not a proxy for them, and they are compared **before any research model is fitted**. If E03 and E05 match, continue. If they do not, stop and diagnose.

**Reference behaviour**, for information: on `scikit-learn 1.8.0` / `numpy 2.4.2` the split, outer folds and inner splits were confirmed bit-reproducible from identical sorted input, and confirmed to change under a different input order. That is why E02's ordering rule is frozen and why E05's hashes are the check that matters.

---

# E00 — Declare your representation and lock the environment

**1. Step** E00 · **2. Purpose** Establish an unambiguous run identity and a recorded, reproducible environment before any data is read.

**3. Exact inputs** None.

**4. Exact fields used** None.

**5. Exact operation**

Create the working tree:

```
<run>/
├── RUN_IDENTITY.json
├── environment_lock.json
├── RUN_LOG.csv
├── data/pool/            the 16 staged POOLs (E01)
├── e01_pool_audit/  ...  e18_freeze/     one directory per step
└── results/              the frozen result set (E18)
```

Write `RUN_IDENTITY.json`:

```json
{
  "representation_id": "RAW",
  "representation_label": "unadjusted representation",
  "researcher": "<your name>",
  "pool_source": "<how your 16 POOLs were produced>",
  "created_utc": "<ISO-8601>"
}
```

`representation_id` is exactly `RAW` or exactly `NORMALIZED`. **No other value is legal.** This file is the *only* place your representation is declared; it is never inferred from a filename or a directory name.

Set the determinism environment before importing TensorFlow:

```
PYTHONHASHSEED=42                      fixed value, both runs
CPU-only execution (no GPU visible)    required

TensorFlow intra-op / inter-op threads
    Use YOUR OWN local setting. There is NO required numeric value and NO
    cross-researcher match (PLAN §21.2).
    The two rules are:
      1. RECORD the intra-op and inter-op values ACTUALLY in force for your run.
      2. KEEP THEM UNCHANGED for the whole of your run, E00 through E18.
    If you apply no explicit thread setting at all, that is a legitimate choice:
    record it explicitly as
        tf_num_intraop_threads = "not set (TensorFlow default)"
        tf_num_interop_threads = "not set (TensorFlow default)"
    and, if TensorFlow exposes the resolved values on your build, record those
    beside it. Never leave the field blank or unrecorded.
```

Record into `environment_lock.json`: the Python version; the version of every library in §0.7; OS build; CPU model; core count; the intra-op and inter-op thread values actually in force (or the explicit "not set" marker above); the outcome of `tf.config.experimental.enable_op_determinism()` (success or the exception); and the global seed `42`.

**6. Sorting / order** n/a. **7. Seed** `GLOBAL_SEED = 42`; `PYTHONHASHSEED = 42`.

**8. Function behaviour** `enable_op_determinism()` may raise or be unavailable on some builds — **catch it and record the outcome**. It is not a stop condition (PLAN §22.3).

**9–11. Preprocessing / feature selection / model** n/a — no data is read at this step.

**12–13. Output** `RUN_IDENTITY.json`, `environment_lock.json`, `RUN_LOG.csv` (header: `utc, step, action, detail, wall_seconds`).

**14. PASS** Every library in §0.7 imports; every version is **recorded**; `representation_id` is one of the two legal values.

**15. STOP** A library is missing or fails to import · `representation_id` is empty or any other string · GPU execution cannot be disabled.

**16. Allowed to differ** **Every library version**, Python version, OS build, CPU model, core count, RAM and timings — all recorded and later disclosed, **none required to match the other researcher** (PLAN §21.2). **17. Must be identical** Only the values fixed *within* a run: every seed at `42`, `PYTHONHASHSEED=42`, CPU-only execution, and the fact that the environment was recorded at all.

**18. Must NOT be inspected yet** Nothing — no data has been read.

**19. Next** E01.

---

# E01 — Stage and audit the 16 POOLs

**1. Step** E01 · **2. Purpose** Verify that your 16 POOLs are the expected population with the expected schema, and record their descriptive state. **No feature is removed here.**

**3. Exact inputs** Your 16 POOL files, read-only.

Stage them at exactly these 16 paths, under **neutral** names:

```
<run>/data/pool/GK_RS1.csv    GK_RS1_2.csv    GK_RS1_3.csv    GK_RS1_5.csv
<run>/data/pool/DEF_RS1.csv   DEF_RS1_2.csv   DEF_RS1_3.csv   DEF_RS1_5.csv
<run>/data/pool/MID_RS1.csv   MID_RS1_2.csv   MID_RS1_3.csv   MID_RS1_5.csv
<run>/data/pool/FWD_RS1.csv   FWD_RS1_2.csv   FWD_RS1_3.csv   FWD_RS1_5.csv
```

If your source files carry a suffix such as `_RAW`, **drop it when staging.** The filename encodes position and horizon only — never the representation (§0.6 rule 8). Copy; do not rename in place, re-sort or re-derive.

**4. Exact fields used** Every column. Classified against the POOL contract (PLAN §6): the audit block, `final_class`, and the candidate `MODEL_FEATURE` columns.

**5. Exact operation**

Read each file as UTF-8, tolerating a BOM, **with a real CSV parser**.

```
MANY FEATURE NAMES CONTAIN A COMMA, for example:
    Accurate passes, %        Aerial duels won, %       Average long pass length, m
Splitting a header line on "," therefore SHATTERS those names into fragments and
silently changes the candidate count. Use csv.reader / pandas.read_csv, never a
manual split. The E01 candidate-count gate below is what catches this if you do.
```

Then, **per dataset**, record:

```
position, horizon, N
class counts and proportions for Regular / Elite / Superstar
candidate feature count
per feature:  missing rate, min, max, mean, median, SD
constant features        (zero variance)
near-constant features   (>= 99% of non-missing rows share one value)
audit-block width
SHA-256 of the staged file
```

And **globally**:

```
the union of the four RS1 id sets                  -> the player population
the union of the four id sets at each horizon
per player, the set of distinct final_class values across all 16 files
per player, the set of (horizon, pos_horizon) pairs -> the cohort-switcher register
```

**6. Sorting / order** Report rows in the frozen dataset order of §0.4. No file is re-sorted at this step.

**7. Seed** n/a. **8. Function behaviour** Compute SD with the sample convention (`ddof=1`) and record that choice. Missing values are excluded from each feature's descriptive statistics, and the excluded count is printed.

**9–11. Preprocessing / feature selection / model** n/a — **no imputation, no selection, no fitting occurs at this step.**

**12–13. Output** in `e01_pool_audit/`:

```
pool_inventory.csv           dataset_id, position, horizon, n, n_regular, n_elite,
                             n_superstar, pct_regular, pct_elite, pct_superstar,
                             n_candidates, audit_block_width, sha256
feature_descriptives.csv     dataset_id, feature, n_nonmissing, missing_rate,
                             min, max, mean, median, sd
missingness.csv              dataset_id, feature, missing_rate
constant_features.csv        dataset_id, feature, reason
near_constant_features.csv   dataset_id, feature, modal_share
class_distribution.csv       dataset_id, class, n, proportion
cohort_switchers.csv         wyscout_id, pos_RS1, pos_RS1_2, pos_RS1_3, pos_RS1_5,
                             n_distinct_cohorts
cohort_change_counts.csv     horizon, n_players_differing_from_RS1_cohort
pool_checksums.txt           one "sha256  path" line per staged file
POOL_AUDIT.md               the narrative audit, with every realized figure
TABLE_A_partial.csv          Table A: N, class counts and %, candidate count
                             (the selected-feature column is filled at E07)
```

**14. PASS** — all of:

```
exactly 16 files present and readable
the RS1 id union is exactly 2,101 players
every horizon's id union is exactly 2,101 and equals the RS1 union
class totals at EVERY horizon are exactly 1,653 / 374 / 74
every wyscout_id is unique within its file
every wyscout_id parses as a signed integer
each player has exactly ONE distinct final_class across all 16 files
within one horizon the four position files are DISJOINT and partition the 2,101
audit-block width is exactly 7 / 8 / 9 / 11 at RS1 / RS1-2 / RS1-3 / RS1-5
the three CROSS_REPRESENTATION_INVARIANTS are present by exact name in every file
final_class is present and never null
the candidate count equals EXACTLY the per-dataset figure for that (position, horizon):
                 RS1   RS1_2   RS1_3   RS1_5
    GK            21      29      30      30
    DEF           30      39      40      40
    MID           32      40      41      41
    FWD           30      38      39      39
  -> assert the EXACT expected count for THIS dataset, not merely "<= the position pool"
the per-position UNION over the four horizons equals the position pool
    GK 30 - DEF 40 - MID 41 - FWD 39
the candidate sets are monotonically nested across horizons, within each position
no unexpected column, no missing column
no feature is 100% missing
```

**15. STOP** Any PASS condition fails.

**NOT a stop, and expected:** high missingness on some feature; a near-constant feature; unusual descriptives; descriptives that differ markedly from the other representation. These are recorded and carried forward — **no feature is removed here, and no threshold is adjusted** (PLAN §22.2).

**16. Allowed to differ between RAW and NORMALIZED** Every descriptive statistic — mean, median, SD, min, max; the near-constant list; the missing rates if the normalization introduces or removes missingness. **This is expected and is the point of the study.**

**17. Must be identical** `N`; the class totals; the id set at every horizon; `pos_horizon` for every player in every dataset; `final_class` for every player; the four-way disjointness; the audit-block widths; the candidate counts.

**18. Must NOT be inspected yet** No TRAIN/TEST distinction exists yet, so nothing is held out. Do not look for structure linking features to `final_class` — that belongs to E07 and later.

**19. Next** E02.

---

# E02 — Canonical ordering and the X / y / keys partition

**1. Step** E02 · **2. Purpose** Impose the canonical row order that makes every later seeded operation reproducible, and separate predictors from target from provenance so that no later step can use an audit column as a feature.

> **This is the step that makes the two independent runs produce identical assignments.** `train_test_split` and `StratifiedKFold` consume the *order* of the array they are given. Verified empirically: identical sorted input reproduces the split bit-for-bit; a reordered input produces a different split.

**3. Exact inputs** The 16 staged POOLs; the E01 audit (must have PASSed).

**4. Exact fields used** All columns, partitioned as below.

**5. Exact operation**

**(a) The canonical row order — applied to every one of the 16 datasets.**

```
Sort rows ASCENDING by wyscout_id, interpreted as a SIGNED INTEGER.
Use a stable sort. Write the sorted order to disk and use it from here on.

CRITICAL: wyscout_id MAY BE NEGATIVE (e.g. -161508).
  integer order :  -161508 < -145466 < ... < 1000 < 2000
  string  order :  "-145466" < "-161508" < "1000" < "2000"
These differ. NEVER sort wyscout_id as text. NEVER rely on the file's
existing order without re-sorting, even though the delivered POOLs
already satisfy this rule - re-sorting is what makes it verifiable.
```

**(b) The canonical player order — the population-level order used by the split.**

```
players = the union of the four RS1 POOL id sets          # exactly 2,101
order   = ASCENDING by signed integer wyscout_id
```

**(c) The column partition — per dataset.**

```
y      = final_class, encoded   Regular -> 0   Elite -> 1   Superstar -> 2
         The encoding is frozen, identical in all 16 datasets, and never re-derived
         from the data's observed order.

X      = the candidate MODEL_FEATURE columns defined for THAT (position, horizon)
         dataset, and only those, in their ORIGINAL POOL column order.
         The width is the per-dataset figure of PLAN 6.1(b), NOT the per-position
         pool of PLAN 6.1(a):
                 RS1   RS1_2   RS1_3   RS1_5
         GK       21      29      30      30
         DEF      30      39      40      40
         MID      32      40      41      41
         FWD      30      38      39      39

keys   = the full audit block for that horizon (7 / 8 / 9 / 11 columns),
         which contains the three invariants plus the nine provenance fields.
```

Write all three in the canonical row order, with `wyscout_id` as the first column of each so the three files can be rejoined positionally **and** by key.

**6. Sorting / order** As in (a) and (b). This order is now fixed for the remainder of the study and is never recomputed differently.

**7. Seed** n/a — nothing random happens here. **8. Function behaviour** Use a stable sort so that the order is a pure function of `wyscout_id`.

**9–11. Preprocessing / feature selection / model** **None.** No imputation, no scaling, no selection, no fitting. `X` is written with its missing values intact.

**12–13. Output** in `e02_modeling_data/`:

```
modeling/<DATASET_ID>_X.csv         wyscout_id + the candidate columns, canonical order
modeling/<DATASET_ID>_y.csv         wyscout_id, final_class, final_class_encoded
modeling/<DATASET_ID>_keys.csv      wyscout_id + the full audit block
player_order.csv                    rank, wyscout_id, pos_horizon_RS1, final_class
                                    the 2,101 players in canonical order
label_encoding.json                 {"Regular": 0, "Elite": 1, "Superstar": 2}
column_partition_audit.csv          dataset_id, n_X, n_keys, n_target, n_pool,
                                    sum_matches_pool
row_order_checksums.txt             dataset_id, sha256 of the ordered id sequence
```

**14. PASS** — for all 16 datasets:

```
n_X + n_keys + 1 == n_POOL                     (the +1 is final_class)
X and keys share NO column
final_class appears in NEITHER X NOR keys
every row count and every id set is unchanged from E01
the row order equals ascending signed-integer wyscout_id, re-verified after writing
the label encoding is identical across all 16 datasets
the three invariants are present in keys by exact name
player_order.csv has exactly 2,101 rows, strictly increasing wyscout_id
```

**15. STOP** Any PASS condition fails · any `wyscout_id` fails to parse as a signed integer · the partition sum does not reconcile.

**16. Allowed to differ** The **values** in `X`. **17. Must be identical** `y` for every player; the three invariant columns of `keys`; the row order of every dataset; `player_order.csv` in full; `label_encoding.json`. **The other nine audit-block columns of `keys` must satisfy the same schema but are not required to be byte-identical** (PLAN §7.3).

**18. Must NOT be inspected yet** Do not compute any feature-target association. Do not split.

**19. Next** E03.

---

# E03 — Invariant fingerprints and the cross-check

**1. Step** E03 · **2. Purpose** Prove, before any random structure is generated, that both researchers hold the same population with the same cohorts and the same labels — so that the independently generated split and folds are guaranteed to be the same assignments.

**3. Exact inputs** `modeling/<DATASET_ID>_y.csv` and `_keys.csv` for all 16 datasets; `player_order.csv`.

**4. Exact fields used** Exactly three: `wyscout_id`, `pos_horizon`, `final_class`. **No other column is read.**

**5. Exact operation**

**(a) Per-dataset fingerprint.** For each of the 16 datasets, in canonical row order:

```
line(i)      = "{wyscout_id}|{pos_horizon}|{final_class}"
               wyscout_id as its decimal signed-integer string, no padding, no plus sign
               final_class as the LABEL STRING (Regular / Elite / Superstar), not the code
payload      = the lines joined by "\n", with NO trailing newline
FP(dataset)  = sha256( payload encoded UTF-8 ).hexdigest()
```

**(b) Package fingerprint.** Over the 16 datasets in the frozen order of §0.4:

```
line(d)      = "{dataset_id}:{FP(dataset)}"
payload      = the 16 lines joined by "\n", with NO trailing newline
FP_PACKAGE   = sha256( payload encoded UTF-8 ).hexdigest()
```

**(c) The cross-check.** Send the other researcher **one message** containing `FP_PACKAGE` and the 16 per-dataset fingerprints. Compare.

This is the entire exchange. **No data file is exchanged.** A fingerprint is a hash of identity, cohort and label only; it reveals no feature value and no result.

**6. Sorting / order** Canonical row order within a dataset (E02a); frozen dataset order across datasets (§0.4). **Both are load-bearing** — a different order produces a different hash for identical content.

**7. Seed** n/a. **8. Function behaviour** SHA-256, UTF-8, `\n` separators, no trailing newline. Any deviation changes the digest, so the serialization above is exact and not merely illustrative.

**9–11. Preprocessing / feature selection / model** n/a.

**12–13. Output** in `e03_fingerprints/`:

```
cohort_target_fingerprints.csv    dataset_id, n_rows, fingerprint_sha256
package_fingerprint.txt           FP_PACKAGE = <hex>
fingerprint_exchange.md           the hashes sent, the hashes received, the verdict,
                                  and the UTC timestamp of the exchange
```

**14. PASS** All 16 per-dataset fingerprints match, **and** `FP_PACKAGE` matches.

**15. STOP** Any fingerprint differs.

```
STOP. Do not regenerate anything. Do not "fix" the population.
Do not proceed to E04.
```

A mismatch means the two POOL sets are **not the same population**, which is a data problem upstream of this study. Diagnose by comparing, per dataset: the id sets (symmetric difference), then `pos_horizon` for the shared ids, then `final_class` for the shared ids. Resolve the source discrepancy and re-run E01–E03. **A difference in any of the other nine audit-block fields is not a fingerprint mismatch and stops nothing** (PLAN §7.3).

**16. Allowed to differ** Nothing in this step's output. **17. Must be identical** All 17 hashes.

**18. Must NOT be inspected yet** Nothing is held out yet, but note that from E04 onward the test set exists and rule §0.6(2) applies.

**19. Next** E04.

---

# E04 — The player-level train/test split

**1. Step** E04 · **2. Purpose** Create the single canonical held-out split, once, at player level, and measure it. **From the moment this step completes, the TEST players are sealed until E10.**

**3. Exact inputs** `player_order.csv` (E02); the four RS1 `keys` files for `pos_horizon`; the 16 `y` files.

**4. Exact fields used** `wyscout_id`; `pos_horizon` **of the RS1 dataset only**; `final_class`.

**5. Exact operation**

```
players  = player_order.csv, in canonical order          # exactly 2,101, ascending int id

stratum(player) = pos_horizon_RS1 + "|" + final_class
                  pos_horizon_RS1 is the player's cohort in the RS1 datasets:
                  GK | DEF | MID | FWD
                  final_class is the LABEL STRING
                  -> 4 x 3 = 12 strata

train_ids, test_ids = train_test_split(
        players,                 # the canonically ordered id list
        test_size   = 0.20,      # FLOAT, never an integer
        random_state= 42,
        stratify    = stratum)   # aligned element-wise with `players`
```

`train_test_split` returns **(train, test) in that order**. The second return value is TEST.

Then **project** the player-level label onto all 16 datasets: a player labelled TEST is TEST in every dataset containing them, at every horizon. **The split is created exactly once and is never regenerated for another horizon, another position or the other representation.**

Then **measure**, for all 16 datasets: realized `N`, train `N`, test `N`; realized per-class counts and proportions in train and in test; the deviation of each dataset's test class proportions from its full-dataset proportions; and the count of players whose cohort at that horizon differs from their RS1 cohort.

**6. Sorting / order** `players` **must** be in the E02b canonical order, and `stratum` **must** be aligned element-wise with it. This is the single most order-sensitive operation in the study.

**7. Seed** `random_state = 42`. Nothing else.

**8. Function behaviour** With a float `test_size`, scikit-learn allocates `n_test = ceil(0.20 × n)` and then distributes it across the 12 strata, so neither the total nor the composition follows from simple rounding. **Report the realized figures; assert nothing in advance** (PLAN §8.1).

**9–11. Preprocessing / feature selection / model** **None.** No feature value is read at this step.

**12–13. Output** in `e04_split/`:

```
SPLIT_MANIFEST.csv            wyscout_id, horizon, dataset_id, pos_horizon,
                              final_class, split   (split in {TRAIN, TEST})
                              one row per player per horizon -> 8,404 rows
split_player_level.csv        wyscout_id, pos_horizon_RS1, final_class, stratum, split
                              2,101 rows, canonical order
realized_split_composition.csv  dataset_id, n, n_train, n_test, and per class:
                              n_train_c, n_test_c, pct_train_c, pct_test_c,
                              pct_deviation_from_full
cohort_change_by_dataset.csv  dataset_id, n_differing_from_RS1_cohort
SPLIT_README.md               the realized split described in prose. DESCRIPTIVE ONLY -
                              it restates no rule; PLAN §8.1 is the authority.
H_SPLIT.txt                   the cross-check hash, defined in E05 step (e)
```

**14. PASS** — for all 16 datasets:

```
every class has >= 1 TEST member
every class has >= 1 TRAIN member
no player appears on both sides within a dataset
manifest coverage is exactly every player at every horizon exactly once (8,404 rows)
the TEST player set is IDENTICAL across all four horizons
the union of TRAIN and TEST equals the 2,101 population
```

**15. STOP** Any dataset has **zero** TEST members of a class — per-class test metrics would be undefined · any dataset has **zero** TRAIN members of a class · a player is on both sides within a dataset · coverage is not exact.

**Small-but-nonzero minority support is reported, not fixed.** Never resample, never regenerate, never generate a second split for a weaker horizon (PLAN §8.1).

**16. Allowed to differ** Nothing. **17. Must be identical** `SPLIT_MANIFEST.csv` and `split_player_level.csv` must be identical between the two runs, because they are a pure deterministic function of the three invariants verified in E03.

**18. Must NOT be inspected yet** **The TEST rows are now sealed.** From here until E10, no step may read a TEST feature value, a TEST label for any training decision, or any statistic computed over TEST rows. Every later step states this explicitly.

**19. Next** E05.

---

# E05 — K, outer folds, both inner split sets, and the SMOTE plan

**1. Step** E05 · **2. Purpose** Generate the complete shared random structure, persisted by `wyscout_id`, so that all four algorithms and both representations are genuinely paired.

**3. Exact inputs** `SPLIT_MANIFEST.csv` (E04); the 16 `y` files (E02).

**4. Exact fields used** `wyscout_id`; `final_class`; `split`; `dataset_id`.

**5. Exact operation**

**(a) K per dataset.**

```
for each of the 16 datasets D:
    rows_D   = D's TRAIN players
    m_D      = the SMALLEST class count among rows_D
    K_D      = min(10, m_D)
    reason   = "paper default" if K_D == 10 else "reduced to the maximum valid K"
```

`StratifiedKFold` requires `n_splits <= ` the smallest class count, so `min(10, m_D)` is exactly "10 where valid, otherwise the maximum mathematically valid value" (PLAN §8.2). **Never set K above this. Never set it below it. Never duplicate an observation to reach 10.**

**(b) Outer folds.**

```
for each dataset D:
    ids = D's TRAIN players, ASCENDING by signed integer wyscout_id
    y   = final_class_encoded for those ids, aligned element-wise
    skf = StratifiedKFold(n_splits=K_D, shuffle=True, random_state=42)
    for fold_index, (tr_pos, va_pos) in enumerate(skf.split(zeros(len(ids),1), y)):
        # fold_index is 0-BASED: 0 .. K_D-1
        ids[tr_pos] -> OUTER_TRAIN      ids[va_pos] -> OUTER_VAL
```

**`fold_index` is 0-based** — it is stored 0-based and used 0-based in the seed of (c). The human-readable label is `fold_{fold_index+1:02d}`, i.e. `fold_01 … fold_10`. **Both conventions are stated so neither is guessed.**

**(c) Inner CV splits** — one per `(dataset, fold)`:

```
otr  = that fold's OUTER_TRAIN ids, ASCENDING by signed integer wyscout_id
y_o  = final_class_encoded for otr, aligned
itr, iva = train_test_split(otr, test_size=0.20,
                            random_state = 42 + fold_index,    # 0-based -> 42..51
                            stratify = y_o)
```

**(d) The final inner split** — one per dataset, used only by E10:

```
tr   = D's TRAIN players, ASCENDING by signed integer wyscout_id
y_t  = final_class_encoded for tr, aligned
itr_final, iva_final = train_test_split(tr, test_size=0.20,
                                        random_state = 42,
                                        stratify = y_t)
```

**(e) The SMOTE neighbourhood plan.**

```
for each dataset D:
    S_D = every INNER_TRAIN set of D - the K_D CV inner-training sets AND the final one
    m_D_inner = the SMALLEST class count observed across all sets in S_D
    k_D = min(5, m_D_inner - 1)
    if k_D < 1 -> STOP
```

SMOTE requires `k_neighbors <= n_minority - 1` in the set it resamples. Taking the minimum over **all** inner-training sets of that dataset makes one `k_D` valid everywhere in that dataset, which is what "per dataset" means (PLAN §11.1). **One value per dataset, never per fold.** **No observation is ever duplicated to keep `k_D = 5`.**

**(f) The five cross-check hashes.** Each is `sha256` of a canonical serialization: rows joined by `\n`, no trailing newline, UTF-8, `wyscout_id` as a decimal signed-integer string.

```
H_SPLIT        rows "{dataset_id}|{wyscout_id}|{split}"
               ordered by the frozen dataset order, then ascending int wyscout_id

H_OUTER        rows "{dataset_id}|{fold_index}|{wyscout_id}|{role}"
               role in {OUTER_TRAIN, OUTER_VAL}
               ordered by dataset order, then fold_index, then ascending int id

H_INNERCV      rows "{dataset_id}|{fold_index}|{wyscout_id}|{role}"
               role in {INNER_TRAIN, INNER_VAL}
               ordered by dataset order, then fold_index, then ascending int id

H_INNERFINAL   rows "{dataset_id}|{wyscout_id}|{role}"
               ordered by dataset order, then ascending int id

H_PLAN         rows "{dataset_id}|{K_D}|{k_D}"
               ordered by the frozen dataset order
```

Send the other researcher **one message with these five hex strings.** Compare. This is the only other exchange in the entire study.

**6. Sorting / order** Every `ids` array handed to `StratifiedKFold` or `train_test_split` **must** be ascending by signed-integer `wyscout_id`, with `y` aligned element-wise. Order sensitivity was verified empirically for both functions.

**7. Seeds** outer folds `42` · inner CV split `42 + fold_index` with `fold_index` 0-based · final inner split `42` · SMOTE `random_state=42` (used later, at fit time).

**8. Function behaviour** `StratifiedKFold(shuffle=True, random_state=42)` is deterministic for a fixed input order — verified. `train_test_split` returns **(train, test)**; the second value is the validation side.

**9–11. Preprocessing / feature selection / model** **None.** No feature value is read; no pipeline is built; nothing is fitted or resampled at this step.

**12–13. Output** in `e05_folds/`:

```
cv_plan.csv              dataset_id, n_train, min_class_count, K, reason
OUTER_FOLDS.csv          dataset_id, fold_index, fold_label, wyscout_id, role
INNER_SPLITS_CV.csv      dataset_id, fold_index, fold_label, wyscout_id, role
INNER_SPLIT_FINAL.csv    dataset_id, wyscout_id, role
smote_neighborhood.csv   dataset_id, min_inner_train_minority, k_neighbors, reason
assignment_hashes.txt    H_SPLIT / H_OUTER / H_INNERCV / H_INNERFINAL / H_PLAN
hash_exchange.md         sent, received, verdict, UTC timestamp
```

**14. PASS** — all of:

```
K_D <= the smallest TRAIN class count, for every dataset
every outer fold has >= 1 member of EVERY class in both OUTER_TRAIN and OUTER_VAL
every inner split has >= 1 member of EVERY class in both INNER_TRAIN and INNER_VAL
INNER_TRAIN union INNER_VAL == OUTER_TRAIN exactly, for every (dataset, fold)
the K_D OUTER_VAL sets of a dataset PARTITION its TRAIN players exactly
k_D >= 1 and k_D < the minority count of EVERY inner-training set of that dataset
no TEST player appears anywhere in this step's output
regenerating this step reproduces all five hashes
all five hashes match the other researcher's
```

**15. STOP** Any PASS condition fails · a class is absent from any fold or inner split · `k_D < 1` · any hash mismatch.

A reduced `K_D` or a reduced `k_D` is **not** a stop — it is recorded with its reason and reported as a football-specific necessity (PLAN §22.2).

**16. Allowed to differ** Nothing. **17. Must be identical** All five hashes, and therefore every assignment file. They are a pure deterministic function of the E03-verified invariants and the canonical ordering rule of E02. **This step is where a library difference would reveal itself, which is exactly why the hashes are compared here rather than versions being matched in advance.**

**18. Must NOT be inspected yet** No TEST row appears in any output here; assert it mechanically. Do not fit anything.

**19. Next** E06.

---

# E06 — Build the eight pipelines and validate the machinery

**1. Step** E06 · **2. Purpose** Prove that the pipelines, the weight routing and the leakage barrier behave as specified **on your installed libraries** before any research model is fitted. **This step selects no feature and produces no research result.**

**3. Exact inputs** The E02 `X` / `y`; the E05 assignments; synthetic fixtures constructed in this step.

**4. Exact fields used** `X` and `y` of TRAIN rows only, plus synthetic data.

**5. Exact operation**

**(a) Build the eight pipelines** exactly as PLAN §10, as `imblearn.pipeline.Pipeline` objects with these step names:

```
LOGREG  smote   impute -> select -> smote -> scale -> model
LOGREG  weight  impute -> select ->          scale -> model(class_weight='balanced')
RF      smote   impute -> select -> smote ->          model
RF      weight  impute -> select ->                   model(class_weight='balanced')
XGB     smote   impute -> select -> smote ->          model
XGB     weight  impute -> select ->                   model      + sample_weight at fit
MLP     smote   impute -> select -> smote -> scale -> model
MLP     weight  impute -> select ->          scale -> model(class_weight='balanced')

impute = SimpleImputer(strategy='median', keep_empty_features=True)
select = AnovaCorrSelector(f_threshold=0.4, corr_threshold=0.90)   # E07
smote  = SMOTE(random_state=42, k_neighbors=k_D)
scale  = StandardScaler()
model  = the estimator of PLAN §12, with that cell's fixed defaults
```

Tree models are **not** scaled. The step name `model` is frozen, because the XGB routing key `model__sample_weight` depends on it.

**The imputer setting that must not be left to the default** (PLAN §9.1):

```
SimpleImputer(strategy='median', keep_empty_features=True)

keep_empty_features defaults to FALSE, and with the default a column that is
ALL-MISSING within the current fit rows is SILENTLY DROPPED. The matrix then
has fewer columns than the candidate list, the selector's selected_ names
desynchronise from the input columns, and AUDIT 09-A / AUDIT 13-A either fail
or - worse - compare two different feature spaces between the two runs.

With keep_empty_features=True the column is kept at width and filled with 0,
f_classif returns a non-finite F for it, and the already-frozen rule excludes
it with reason `unscoreable_nonfinite`. Verified on scikit-learn 1.8.0:
default -> 3 columns in, 2 out;  keep_empty_features=True -> 3 in, 3 out.
```

**Two routing details that must not be guessed** (PLAN §11.3):

```
MLP weighting arm
    class_weight='balanced' is a CONSTRUCTOR argument of KerasClassifier.
    It is NOT passed to fit(). SciKeras removes class_weight from its fit kwargs
    and re-processes it internally as
        sample_weight *= compute_sample_weight(class_weight=self.class_weight, y=y)
    on the y of that fit, so the weights are recomputed per fit scope automatically.
    Passing class_weight to fit() instead is WRONG and WR-2 is what catches it.

XGB weighting arm
    XGBClassifier has NO class_weight. The weights are injected at fit time through
    the pipeline routing key  model__sample_weight  (see fit_pipeline below).
    Setting scale_pos_weight, or any other surrogate, is NOT the frozen mechanism.
```

**(b) Freeze the one fit entry point** (PLAN §11.3):

```
def fit_pipeline(pipe, X_fit, y_fit, cfg):
    if cfg.imbalance == 'smote':
        return pipe.fit(X_fit, y_fit)
    if cfg.algorithm == 'XGB':
        w = compute_sample_weight('balanced', y_fit)
        return pipe.fit(X_fit, y_fit, model__sample_weight=w)
    return pipe.fit(X_fit, y_fit)
```

**`pipe.fit(...)` is never called anywhere else in the study.**

**(c) The leakage mutation test.**

```
pick any dataset D and any fold f
fit each of the eight pipelines on D's INNER_TRAIN rows of fold f, via fit_pipeline
record: the imputer's statistics_, the scaler's mean_ and scale_ (where present),
        the selector's selected_, and the resampled row count
now PERTURB an INNER_VAL row and a TEST row - multiply every feature by 1e6
         and flip the stored label
re-fit the same eight pipelines on the SAME INNER_TRAIN rows
ASSERT every recorded quantity is bit-identical
```

**(d) The six weight-routing tests**, on a three-class imbalanced synthetic fixture:

```
WR-1  the XGB weighting arm receives NON-UNIFORM sample weights
      capture what the final XGB estimator is fitted with; assert len == len(y_fit)
      and that at least two distinct weight values occur

WR-2  the MLP weighting arm receives the expected class weighting
      assert the KerasClassifier carries class_weight='balanced' and that the
      sample weights SciKeras derives equal compute_sample_weight('balanced', y_fit)

WR-3  weights are RECOMPUTED when y_fit changes
      fit the same pipeline on two subsets with different class balance;
      assert the realized weight vectors differ

WR-4  validation and test labels are NEVER used to compute weights
      perturb the held-out labels; assert every realized weight vector is unchanged

WR-5  SMOTE and weighting are MUTUALLY EXCLUSIVE
      assert no pipeline contains a resampler AND a weighting mechanism;
      assert no SMOTE-arm fit passes any sample_weight or class_weight

WR-6  the tuned imbalance ARM is preserved at refit
      assert the arm recorded by tuning is the arm fit_pipeline uses at both refits
```

**(e) Measure MLP determinism once.** Fit one MLP configuration twice on the same inner-training set and record the maximum absolute difference in `predict_proba`.

**(f) Verify the resampler is inactive at transform time.** Assert that `pipe.transform` / `pipe.predict` on a fixed matrix returns identical output before and after the resampler has been fitted, and that row counts are unchanged.

**6. Sorting / order** Use the canonical order throughout. **7. Seeds** `42` everywhere; SMOTE `random_state=42`.

**8. Function behaviour** `imblearn.Pipeline` applies a resampler during `fit` only. The `model__sample_weight` routing relies on `enable_metadata_routing=False`, which is the scikit-learn default — **assert that it is false** rather than assuming it.

**9. Preprocessing** As built in (a); every step fitted only on the rows passed. **10. Feature selection** The selector is instantiated and unit-tested in E07; here it is only wired in. **11. Model/grid** One arbitrary configuration per cell, for mechanical testing only. **No grid is searched and no result is recorded as research output.**

**12–13. Output** in `e06_machinery/`:

```
pipelines_built.json            the eight step lists, as actually constructed
leakage_mutation_test.log       every recorded quantity, before and after, with the verdict
weight_routing_tests.log        WR-1..WR-6, each with PASS/FAIL and the observed values
mlp_determinism_check.json      max_abs_proba_delta, enable_op_determinism outcome
transform_invariance.log        the (f) assertions
MACHINERY_REPORT.md             the summary, ending with the single line
                                MACHINERY_VALIDATION = PASS
```

**14. PASS** All eight pipelines build · the leakage mutation test shows **zero** change in every recorded quantity · **all six** of WR-1…WR-6 pass · the resampler is inactive at transform time · `enable_metadata_routing` is false · the report ends `MACHINERY_VALIDATION = PASS`.

**15. STOP** Any pipeline fails to build · any recorded quantity changes under the mutation test · **any** of WR-1…WR-6 fails · the resampler alters a `transform` result · metadata routing is enabled and the XGB route does not deliver non-uniform weights.

Residual MLP nondeterminism is **not** a stop — it is measured and reported (PLAN §22.3).

**16. Allowed to differ** The measured MLP delta; the arbitrary test configuration's scores; **your library versions**. **17. Must be identical** The eight step lists; the `fit_pipeline` logic; the frozen imputer setting; and the fact that all six WR tests and the mutation test pass.

**18. Must NOT be inspected yet** The mutation test deliberately touches a TEST row **only to perturb it** and assert nothing changes. **No TEST value is read into any statistic, and no TEST prediction is produced.**

**19. Next** E07.

---

# E07 — The reported feature sets

**1. Step** E07 · **2. Purpose** Produce the one reported feature set per dataset (Table B) and report how selective `F > 0.4` actually is. **These sets are reporting and provenance only — they are NEVER an input to tuning** (PLAN §9.4).

**3. Exact inputs** The E02 `X` / `y`; `SPLIT_MANIFEST.csv` (E04).

**4. Exact fields used** The candidate columns of `X`, **TRAIN rows only**; `final_class_encoded`, TRAIN rows only.

**5. Exact operation**

**(a) Unit-test the selector first**, on synthetic data:

```
the median is computed ONLY over the rows passed to fit
imputation happens BEFORE f_classif
no surviving pair has |r| > 0.90
a constant column is excluded and logged
a column producing non-finite F is excluded and logged
transform() applies the STORED medians, never recomputed ones
selected_ is returned in ORIGINAL POOL column order
```

**(b) Then, for each of the 16 datasets, fit the selector once on the full 80 %:**

```
rows = D's TRAIN players, canonical order
Ximp = SimpleImputer(strategy='median',
                     keep_empty_features=True).fit_transform(X[rows])
                                                    # medians stored;
                                                    # keep_empty_features=True is
                                                    # REQUIRED - see E06

F, p = sklearn.feature_selection.f_classif(Ximp, y[rows])

exclude j if the column is constant in rows        -> unscoreable_constant
exclude j if F_j is not finite                     -> unscoreable_nonfinite
retained_1 = { j : F_j > 0.4 }                     # STRICT inequality
                                                   # p-values stored, NEVER used to select

# correlation pruning, on Ximp[:, retained_1]
R = absolute Pearson correlation matrix
loop:
    find the surviving pair (a,b) with the LARGEST |r|
    if |r| <= 0.90 (i.e. NOT > 0.90): break
    resolve:
      1. CONCEPT  - only if the pre-registered table names the pair.
                    THE TABLE IS EMPTY. This branch never fires.
      2. ANOVA    - keep the member with the higher F; drop the other
      3. TIE      - if F is exactly equal, keep the LEXICOGRAPHICALLY EARLIER
                    column name; drop the other
    log the decision; RECOMPUTE R over the survivors; repeat

FINAL_SET[D]  = the survivors, in ORIGINAL POOL column order
checksum[D]   = sha256( "\n".join(sorted(FINAL_SET[D])) encoded UTF-8 ).hexdigest()
```

**Pair-walk determinism.** Candidate pairs are enumerated over the upper triangle in `(column_index_a, column_index_b)` order and sorted by `(-abs_r, column_index_a, column_index_b)`; the first element is the pair to resolve. This makes the walk a pure function of the matrix even when two pairs share an identical `|r|`.

**6. Sorting / order** Canonical row order; original POOL column order for `X`, for `selected_` and for pair enumeration. The checksum uses the **sorted** name list, which is order-independent by design.

**7. Seed** n/a — the selector is deterministic.

**8. Function behaviour** `f_classif` returns `(F, p)`. A zero-variance column yields `F = nan` with a runtime warning — **catch the warning, exclude the column, log the reason**; do not let it propagate as an error and do not silently keep the column. Pearson `r` is undefined for a constant column, but no constant column survives step (b)'s exclusion, so the correlation matrix is well-defined.

**9. Preprocessing** Median imputation, fitted on TRAIN rows only, **before** ANOVA. **No scaling** — scaling plays no part in ANOVA or in Pearson correlation.

**10. Feature selection** Exactly as above. **Strict `F > 0.4`. Strict `|r| > 0.90`.**

**11. Model/grid** **None.** No model is fitted at this step.

**12–13. Output** in `e07_feature_sets/`:

```
selector_unit_tests.log          the (a) assertions
anova_scores.csv                 dataset_id, feature, F, p, rank_by_F, passed_anova
unscoreable_features.csv         dataset_id, feature, reason
correlation_decisions.csv        dataset_id, feature_a, feature_b, abs_r,
                                 retained, removed, reason_code, step_number
feature_selection_provenance.csv dataset_id, feature, is_candidate,
                                 dropped_by_anova, dropped_by_correlation, retained
final_feature_sets.json          { dataset_id: [feature names in POOL order] }
final_feature_sets.csv           dataset_id, feature, position_in_set
feature_set_checksums.txt        dataset_id, n_selected, checksum
anova_selectivity_summary.csv    dataset_id, n_candidates, n_passed_anova,
                                 pct_passed, n_after_correlation, pct_retained,
                                 F_min, F_p25, F_median, F_p75, F_max
TABLE_A.csv                      Table A completed - the E01 columns plus n_selected
TABLE_B_final_feature_sets.csv   the 16 sets with full provenance and checksums
figures/f_distribution_<DATASET_ID>.png
figures/corr_heatmap_<DATASET_ID>.png
ANOVA_SELECTIVITY_REPORT.md
```

**14. PASS** All selector unit tests pass · every set is non-empty · every member exists in that dataset's POOL as a `MODEL_FEATURE` column · no audit-block column and no `final_class` appears in any set · every checksum is recorded · the provenance table reconciles (`n_candidates = dropped_by_anova + dropped_by_correlation + retained + unscoreable`) · **no TEST identifier is reachable from any artefact of this step** (mechanical intersection against `SPLIT_MANIFEST.csv`).

**15. STOP** A dataset retains **zero** features after ANOVA, or **zero** after correlation pruning · `f_classif` raises, or returns non-finite F for a column that is **not** constant · the median imputer produces non-finite output · a POOL checksum or schema mismatch against E01 · any TEST identifier reachable · an audit-block column or `final_class` among the candidates.

**`F > 0.4` proving permissive or near-non-selective is NOT a stop.** High retention is anticipated — under the null `P(F > 0.4) = 0.67` — and the real reduction is expected from correlation pruning. **Record the realized selectivity and continue with the published threshold** (PLAN §9.1, §22.2).

**16. Allowed to differ** Every F-score, every p-value, every correlation, every pruning decision, every selected set, every count and every figure. **RAW and NORMALIZED feature sets are expected to differ — this is one of the H3 comparison levels.**

**17. Must be identical** The selector's logic; both thresholds; the resolution order; the pair-walk rule; the checksum construction.

**18. Must NOT be inspected yet** **TEST rows are sealed.** The selector is fitted on TRAIN rows only; `transform` is not applied to TEST at this step. Do not evaluate anything.

**19. Next** E08.

---

# E08 — Outer CV with inner tuning

**1. Step** E08 · **2. Purpose** The nested experiment. For each dataset × algorithm × outer fold: select features inside the fold, tune over the full grid on the inner validation split, refit the winner on the whole outer-training portion, and evaluate the outer-validation fold once.

**3. Exact inputs** The E02 `X` (**all candidate columns**) and `y`; `SPLIT_MANIFEST.csv`; `OUTER_FOLDS.csv`; `INNER_SPLITS_CV.csv`; `cv_plan.csv`; `smote_neighborhood.csv`; the E06 pipelines and `fit_pipeline`.

**It does NOT read `final_feature_sets.json`, `TABLE_B`, or anything else from E07.**

**4. Exact fields used** All candidate columns of `X`; `final_class_encoded`; the fold and inner-split role columns.

**5. Exact operation**

```
for each dataset D in the frozen dataset order:
    K = cv_plan[D].K          k = smote_neighborhood[D].k_neighbors

    for each algorithm M in (LOGREG, RF, XGB, MLP):
        for fold_index = 0 .. K-1:

            otr = OUTER_TRAIN ids of (D, fold_index)      # the outer-val fold is now sealed
            ova = OUTER_VAL   ids of (D, fold_index)
            itr = INNER_TRAIN ids of (D, fold_index)
            iva = INNER_VAL   ids of (D, fold_index)       # itr + iva == otr

            # ---- tune: the FULL grid x BOTH arms, scored on the inner split only
            scored = []
            for cfg in GRID[M] in the FROZEN ORDER below:
                pipe = build_pipeline(M, cfg, k)
                fit_pipeline(pipe, X[itr], y[itr], cfg)    # imputer, selector, scaler,
                                                           # SMOTE all fitted on itr ONLY;
                                                           # weights, where used, from y[itr]
                s = macro_roc_auc_ovr(y[iva], pipe.predict_proba(X[iva]))
                scored.append((s, tie_break_key(M, cfg), grid_position, cfg))

            best = the element minimising  (-s, tie_break_key, grid_position)

            # ---- refit the winner on the COMPLETE outer-training portion
            final_pipe = build_pipeline(M, best.cfg, k)
            fit_pipeline(final_pipe, X[otr], y[otr], best.cfg)   # selector REFITS on otr;
                                                                 # weights from y[otr];
                                                                 # the tuned ARM is preserved

            # ---- ONE evaluation of the outer-validation fold
            record_fold_metrics(D, M, fold_index,
                                y[ova],
                                final_pipe.predict(X[ova]),
                                final_pipe.predict_proba(X[ova]),
                                best.cfg,
                                final_pipe.named_steps['select'].selected_)
```

**The frozen grid order.** The literal nesting below **is** the iteration order, and `grid_position` is the 0-based index in it.

```
LOGREG                                           8 configurations
  for C in [0.01, 0.1, 1, 10]:
    for imb in ['smote', 'weight']:

RF                                           1,440 configurations
  for n_estimators in [100, 200, 300, 400, 500]:
    for max_depth in [None, 10, 20, 50]:
      for min_samples_split in [2, 5, 10]:
        for min_samples_leaf in [1, 2, 5]:
          for max_leaf_nodes in [10, 20, 25, 30]:
            for imb in ['smote', 'weight']:

XGB                                            480 configurations
  for n_estimators in [100, 200, 300, 400, 500]:
    for learning_rate in [0.01, 0.1, 0.3, 0.4]:
      for max_depth in [3, 4, 5, 6]:
        for subsample in [0.8, 0.9, 1.0]:
          for imb in ['smote', 'weight']:

MLP                                             72 configurations
  for hidden_layers in [[64],[128],[300],[128,64],[300,128],[300,128,64]]:
    for activation in ['relu', 'tanh']:
      for batch_size in [16, 32, 64]:
        for imb in ['smote', 'weight']:
```

**The tie-break keys**, as explicit tuples — smaller sorts first, and the whole tuple is a total order so the winner is never ambiguous (PLAN §13.2):

```
imb_rank          = 0 for 'smote', 1 for 'weight'
depth_rank(RF)    = 0 for 10, 1 for 20, 2 for 50, 3 for None      # None ranks LAST
units(MLP)        = sum(hidden_layers)
                    [64]=64 [128]=128 [128,64]=192
                    [300]=300 [300,128]=428 [300,128,64]=492

LOGREG  ( C,              imb_rank, grid_position )
RF      ( n_estimators, max_leaf_nodes, depth_rank,
          -min_samples_leaf, -min_samples_split, imb_rank, grid_position )
XGB     ( n_estimators, max_depth, imb_rank, grid_position )
MLP     ( units, len(hidden_layers), imb_rank, grid_position )
```

Selection is `min` over `(-score, tie_break_key, grid_position)` across **all** scored configurations — not a sequential "replace if better" loop, which could depend on traversal details. **The tie-break applies only to exact score equality**, since any real difference in `-score` dominates the tuple.

**Resumability.** Checkpoint after each completed `(dataset, algorithm)`. A resumed run must reproduce the already-written rows exactly.

**6. Sorting / order** Datasets in the frozen order; algorithms in the frozen order; folds by ascending `fold_index`; every id array ascending by signed-integer `wyscout_id`; the grid in the frozen order above.

**7. Seeds** Estimators `random_state=42` · SMOTE `random_state=42` · MLP re-seeded to `42` before each fit (PLAN §12.4). **The fold and inner-split assignments are read from E05; no split is regenerated here.**

**8. Function behaviour** `macro_roc_auc_ovr(y_true, y_proba)` is `roc_auc_score(y_true, y_proba, multi_class='ovr', average='macro', labels=[0,1,2])`. If it is undefined on an inner-validation split — a class absent from `iva` — that cannot occur, because E05's PASS requires every class present in every inner split.

**9. Preprocessing** Inside the pipeline only, fitted on the rows passed to `fit_pipeline`. **SMOTE before scaling**, per PLAN §10.

**10. Feature selection** **Inside the pipeline, re-fitted in every fold and in every configuration's inner fit, starting from ALL candidate columns.** Never the E07 set.

**11. Model/grid** The complete grid × both arms for all four algorithms — 2,000 configurations per dataset per fold. **Nothing is trimmed, sub-sampled, randomised or early-stopped.**

**12–13. Output** in `e08_outer_cv/`:

```
fold_winners.csv            ONE consolidated file, 608 rows - one per
                            (dataset, algorithm, outer_fold)
      dataset_id, algorithm, fold_index, config_id, grid_position, imbalance,
      hyperparameters, inner_macro_roc_auc_ovr, n_tied_at_top, tie_break_needed,
      n_configs_evaluated, grid_size, smote_k_neighbors, n_candidates,
      n_inner_selected, n_outer_selected, inner_selected_checksum,
      outer_selected_checksum, wall_seconds
cell_provenance.csv         ONE consolidated file, 608 rows - the full per-cell
                            provenance record, including K, all four split sizes,
                            n_candidates, grid_size, n_configs_evaluated,
                            smote_k_neighbors, the winner, n_tied_at_top,
                            tie_break_needed, n_inner_selected, n_outer_selected,
                            probability_dtype, probability_integrity_pass,
                            leakage_all_true, selector_invariant_across_grid,
                            wall_seconds, seed
outer_fold_metrics.csv
      dataset_id, algorithm, fold_index, metric, class, value, n_support
      metrics: precision, recall, f1, roc_auc, average_precision  (per class and macro)
               accuracy  (macro row only)
fold_feature_sets.csv
      dataset_id, algorithm, fold_index, feature, position_in_set
probability_integrity.csv   the per-cell gate record, including the dtype and the
                            realized tolerance
undefined_metric_folds_e08.csv   the undefined-metric register of this step
fold_predictions/<DATASET_ID>__<ALGO>__f<NN>.csv     608 files: wyscout_id, y_true, y_pred
fold_confusion_matrices/<DATASET_ID>__<ALGO>__f<NN>.csv  608 files
                            header: true_class, pred_Regular, pred_Elite, pred_Superstar
checkpoints/<DATASET_ID>__<ALGO>__f<NN>.json        608 completion bundles, each
                            re-read and re-validated from disk before its `.done`
                            marker is written; this is the atomic resume unit
checkpoints/<DATASET_ID>__<ALGO>__f<NN>.done        608 markers
                            NOTE the DOUBLE underscore separators. A DATASET_ID itself
                            contains underscores (e.g. DEF_RS1_2), so a single-underscore
                            join is not uniquely parseable; `__` is the convention the
                            accepted run used at E08 and E10. <NN> is the 0-based
                            fold_index, zero-padded to two digits.
logs/                       progress, heartbeat and failure logs of the run
```

`config_id` and `grid_position` are **0-based** (see Appendix B), so the first
configuration of each grid is `{ALGO}:00000` at `grid_position` 0.

**Output-contract divergence, recorded 2026-10-10.** An earlier generation of this
block specified two further artefacts that the accepted run did **not** produce:
`tuning/<DATASET_ID>_<ALGO>_grid_results.csv`, one row per evaluated configuration,
and `run_log.csv`. The per-configuration inner scores were held in memory, asserted
complete (`len(scored) == grid_size` for all 608 cells) and used to select the
winner, but only the winner and the tied-at-top set were persisted; the
`run_log.csv` content is carried by `cell_provenance.csv` (`wall_seconds` per cell)
and by `logs/`. **No methodological decision changed:** every grid was walked in
full, which is independently verified three ways - `n_configs_evaluated ==
grid_size` in all 608 cells, the in-code assertion, and a deterministic
re-execution of a 10-cell sample reproducing every winner and metric. **No
downstream step consumes the per-configuration grid** (E09 reads
`outer_fold_metrics.csv` and `fold_feature_sets.csv`; E17 reads
`outer_fold_metrics.csv` and `cv_plan.csv`). The consequence is narrower
retrospective auditability of the inner-score landscape, not an altered result.
**E10 still owes its own `final_tuning_grid/<DATASET_ID>_<ALGO>_grid_results.csv`,
and that output is mandatory there.**

`config_id` is the string `"{ALGO}:{grid_position:05d}"` — stable, and identical in both runs for the same configuration.

**14. PASS** — all of:

```
AUDIT 07-A   this step imports NOTHING from E07.
             Verified two ways: an import-graph scan of the executing module, and a
             path scan proving no e07_feature_sets/ file was opened during the run.
no TEST identifier appears in ANY artefact of this step
             (mechanical intersection against SPLIT_MANIFEST.csv)
every (dataset, algorithm, fold) has exactly ONE stored winner
every (dataset, algorithm, fold) has exactly ONE row per (metric, class)
the number of scored configurations per (dataset, algorithm, fold) equals the grid size
the fold assignments used reproduce OUTER_FOLDS.csv and INNER_SPLITS_CV.csv exactly
re-running a completed (dataset, algorithm) reproduces its rows exactly
```

**15. STOP** Any PASS condition fails — in particular any AUDIT 07-A failure, or any TEST identifier found.

Weak fold scores and frequent tie-breaks are **not** stops (PLAN §8.5, §22.2).

**16. Allowed to differ** Every score, every fold winner, every per-fold feature set, every metric. **17. Must be identical** The grid contents and order; the tie-break keys; the tuning objective; the fold and inner-split assignments; `config_id` numbering.

**18. Must NOT be inspected yet** **The TEST set is sealed.** Only `OUTER_VAL` rows are evaluated, and each exactly once per `(dataset, algorithm, fold)`. Do not compute any test metric, and do not use any outer-validation result to choose a configuration — the winner comes from the **inner** split only.

**19. Next** E09.

---

# E09 — CV results

**1. Step** E09 · **2. Purpose** Aggregate the cross-validation evidence (Table C) and report feature-selection stability (Table B2). **No model is fitted and no second CV is run.**

**3. Exact inputs** `outer_fold_metrics.csv`; `fold_feature_sets.csv`; `anova_scores.csv`; `cv_plan.csv`.

**4. Exact fields used** Only the recorded E08 metrics and per-fold feature sets.

**5. Exact operation**

```
for each (dataset, algorithm, metric, class):
    values = the per-fold values from E08
    n_defined = count of non-NaN values
    mean = arithmetic mean over the DEFINED values
    sd   = sample standard deviation (ddof=1) over the DEFINED values;
           NaN when n_defined < 2
    record mean, sd, n_defined, n_folds, and n_undefined = n_folds - n_defined
```

**Undefined-metric handling, frozen** (PLAN §14.2): a NaN is **excluded from the mean, counted, and the effective n is printed beside the value**. **No fold is ever silently dropped.** Every aggregated cell carries `n_defined` in the output and a footnote in the table whenever `n_undefined > 0`.

**Independent macro cross-check.** Recompute each macro value as the unweighted mean of the three per-class values of that same fold, then average over folds, and assert agreement with the macro recorded in E08 to within `1e-12`. A mismatch means the two paths disagree and is a stop.

**Selection stability**, per dataset and per candidate feature:

```
n_folds_eligible    = the folds of that dataset in which the feature was a candidate
n_survived_anova    = folds in which it passed F > 0.4
n_survived_corr     = folds in which it survived correlation pruning
n_retained          = folds in which it reached the fold's final set
frac_retained       = n_retained / n_folds_eligible
mean_F              = mean F across the folds where F was finite
mean_rank_by_F      = mean rank of its F within that fold, 1 = highest
```

Aggregated over the **four algorithms' shared folds**, since the fold assignment is identical for all four; report the per-algorithm breakdown as well.

**6. Sorting / order** Frozen dataset order, then frozen algorithm order, then metric, then class in the order `Regular, Elite, Superstar, macro`.

**7. Seed** n/a. **8. Function behaviour** `ddof=1`. Means over defined values only. **9–11. Preprocessing / selection / model** n/a — nothing is fitted.

**12–13. Output** in `e09_cv_results/`:

```
cv_summary.csv                  dataset_id, algorithm, metric, class, mean, sd,
                                n_defined, n_folds, n_undefined, effective_n,
                                mean_support
                                `effective_n` is the count PLAN 14.2 requires to be
                                printed beside every aggregate; it equals `n_defined`
cv_by_class.csv                 the per-class view of the same
undefined_metric_folds.csv      dataset_id, algorithm, metric, class, n_undefined,
                                n_folds, effective_n
                                the PER-CELL AGGREGATE register. The per-FOLD detail,
                                with its reason string, is E08's own
                                `undefined_metric_folds_e08.csv`; nothing is lost and
                                both files are required
macro_crosscheck.csv            dataset_id, algorithm, metric, macro_from_e08,
                                macro_recomputed, abs_diff, agrees_1e-12
feature_selection_stability.csv  dataset_id, feature, n_folds_eligible,
                                n_survived_anova, n_survived_corr, n_retained,
                                frac_retained, mean_F, n_folds_F_finite,
                                mean_rank_by_F
                                `n_folds_F_finite` is the denominator of `mean_F` - the
                                folds in which F was finite - and is required so the
                                mean is auditable
feature_selection_stability_by_algorithm.csv
                                dataset_id, algorithm, feature, n_folds_retained,
                                n_folds, frac_retained
                                the per-algorithm retention breakdown this step requires
                                alongside the shared-fold aggregate. Retention only: the
                                ANOVA and correlation stages are algorithm-independent
                                within a fold, so they are reported once, in
                                feature_selection_stability.csv
TABLE_C_cv_performance.csv      F1 and ROC AUC mean +/- SD per class and macro;
                                AP, Precision, Recall
TABLE_B2_selection_stability.csv
figures/cv_stability_<POSITION>.png                 4 figures, one per position
figures/cv_roc_auc_by_dataset.png                   macro ROC AUC, all 16 datasets
figures/cv_average_precision_by_dataset.png         macro AP, all 16 datasets
figures/cv_f1_by_dataset.png                        macro F1, all 16 datasets
```

The three by-dataset figures plot the mean with its SD as an error bar for each of
the four algorithms, and therefore require complete coverage of all 16 datasets;
they are the reason E09 cannot be run against a partially complete E08.

**14. PASS** Fold counts match `cv_plan.csv` for every `(dataset, algorithm)` · no NaN is silently dropped — every exclusion appears in `undefined_metric_folds.csv` · the macro cross-check agrees to `1e-12` for every cell · every stability row's counts satisfy `n_retained <= n_survived_corr <= n_survived_anova <= n_folds_eligible`.

**15. STOP** Any PASS condition fails.

Undefined per-class values in some folds are **not** a stop — they are counted and reported with the effective n (PLAN §22.2).

**16. Allowed to differ** Every mean, SD and stability figure. **17. Must be identical** The aggregation rule; the undefined-metric rule; the `ddof=1` convention; the stability definitions.

**18. Must NOT be inspected yet** **The TEST set is still sealed.** These are outer-validation results only. **Nothing here may influence E10** — the final model's configuration comes from its own inner split, not from any CV result.

**19. Next** E10.

---

# E10 — Final models and the sealed test evaluation

**1. Step** E10 · **2. Purpose** Fit the final model per dataset × algorithm and evaluate it on the held-out test set **exactly once**. This is the step that breaks the seal.

**3. Exact inputs** The E02 `X` (**all candidate columns**) and `y`; `SPLIT_MANIFEST.csv`; `INNER_SPLIT_FINAL.csv`; `smote_neighborhood.csv`; the E06 pipelines and `fit_pipeline`; and — **only for the audit in (d)** — `final_feature_sets.json` and `feature_set_checksums.txt` from E07.

**4. Exact fields used** All candidate columns; `final_class_encoded`; the `split` and final-inner-split role columns.

**5. Exact operation**

```
for each dataset D, for each algorithm M:

  (a) X_cand = ALL candidate MODEL_FEATURE columns, TRAIN rows only   # NOT Table B
      itr, iva = INNER_SPLIT_FINAL.csv roles for D                    # 80/20, seed 42

  (b) tune - the IDENTICAL grid in the IDENTICAL frozen order as E08,
      scored the same way, with the same tie-break tuple:
          for cfg in GRID[M]:
              pipe = build_pipeline(M, cfg, k_D)
              fit_pipeline(pipe, X_cand[itr], y[itr], cfg)
              s = macro_roc_auc_ovr(y[iva], pipe.predict_proba(X_cand[iva]))
          final_cfg = min over (-s, tie_break_key, grid_position)

  (c) final_pipe = build_pipeline(M, final_cfg, k_D)
      fit_pipeline(final_pipe, X_cand[TRAIN], y[TRAIN], final_cfg)
                                          # the selector REFITS on all 80% here

  (d) AUDIT 09-A  (hard, 64 checks - 16 datasets x 4 algorithms):
          final_pipe.named_steps['select'].selected_  ==  FINAL_SET[D]
                                                       (same members, same order)
          sha256("\n".join(sorted(selected_)))        ==  checksum[D]
      This must pass BEFORE the test set is touched.

  (e) y_pred  = final_pipe.predict(X_cand[TEST])
      y_proba = final_pipe.predict_proba(X_cand[TEST])      # ONE evaluation, ever

  (f) compute every PLAN §14.2 metric and the confusion matrix;
      persist the fitted pipeline, the predictions and the probabilities;
      append ONE row to test_evaluation_log.csv
```

**Why AUDIT 09-A is not circular.** E07's set was produced by the same deterministic selector on the same 80 % TRAIN rows, so the final pipeline's own selector **must** reproduce it. The audit therefore proves that Table B is the set the final model actually used, **without** Table B having influenced tuning in (b), which started from all candidates. A mismatch means the selector is not deterministic or the fit scope was wrong — a defect, not a result.

**6. Sorting / order** Frozen dataset and algorithm order; id arrays ascending by signed-integer `wyscout_id`; the grid in the E08 frozen order.

**7. Seeds** Estimators `42`; SMOTE `42`; MLP re-seeded to `42` before each fit. The final inner split is **read** from E05, not regenerated.

**8. Function behaviour** As E08. `predict_proba` columns are in the order `[0, 1, 2]` = `[Regular, Elite, Superstar]`; assert `classes_ == [0,1,2]` on every fitted estimator rather than assuming it.

**9. Preprocessing** Inside the pipeline, fitted on the rows passed. **10. Feature selection** Inside the pipeline; in (b) fitted on `itr`, in (c) refitted on all TRAIN rows; **never read from E07 except for the (d) audit**. **11. Model/grid** The full grid × both arms, identical to E08.

**12–13. Output** in `e10_final_models/`:

```
models/<DATASET_ID>_<ALGO>.joblib
predictions/<DATASET_ID>_<ALGO>_test_pred.csv
      wyscout_id, position, horizon, algorithm, y_true, y_pred,
      p_Regular, p_Elite, p_Superstar
final_configurations.csv
      dataset_id, algorithm, config_id, imbalance, <hyperparameters>,
      inner_score, n_tied_at_top, tie_break_applied, n_selected, feature_set_sha
final_tuning_grid/<DATASET_ID>_<ALGO>_grid_results.csv
test_metrics_by_class.csv    dataset_id, algorithm, metric, class, value, n_support
test_metrics_macro.csv       dataset_id, algorithm, metric, value
confusion_matrices/<DATASET_ID>_<ALGO>.csv
audit_09A.csv                dataset_id, algorithm, n_selected_final, n_selected_e07,
                             members_match, checksum_match, final_sha256,
                             e07_sha256, verdict
test_evaluation_log.csv      WRITE-ONCE. utc, dataset_id, algorithm, config_id,
                             n_test_rows, sha256_of_predictions
TABLE_D_test_performance.csv dataset_id, algorithm, class, precision, recall, f1,
                             roc_auc, average_precision, n_support
undefined_metric_folds_e10.csv   the undefined-metric register of this step;
                             empty is the expected result on TEST, and an empty
                             register is still written
checkpoints/<DATASET_ID>_<ALGO>.json   64 pre-TEST completion bundles
checkpoints/<DATASET_ID>_<ALGO>.done   64 markers - the atomic acceptance unit of
                             this step is one (dataset_id, algorithm) PAIR, and
                             its marker is written LAST, after the bundle has been
                             re-read and re-validated from disk
logs/                        per-shard progress, heartbeat and failure logs
```

Three audit records sit beside the step, in `audit/`:

```
E10_PRETEST_GATE.json            the hard pre-TEST gate. The gate that authorised
                                 breaking the seal held 30 assertions and returned
                                 30/30 PASS. The file is REGENERATED on every run,
                                 so after the seal is broken it shows 31 - a 31st
                                 representation-identity assertion was added as a
                                 post-E10 reconciliation verification - and 2
                                 failures, which are the two seal-state assertions
                                 correctly flipping. The historical pre-TEST value
                                 is preserved in E10_DOC_RECONCILIATION.json and in
                                 E10_GATE_PROVENANCE.json
E10_GATE_PROVENANCE.json         the assertion-count provenance of that gate
E10_POSTTEST_VERIFICATION.json   22 assertions recomputed from the PERSISTED
                                 predictions, including the probability-integrity
                                 record; it is the authoritative integrity
                                 artefact of this step
E10_DOC_RECONCILIATION.json      47 checks of this step against PLAN 9.4, 13.3,
                                 13.4, 13.5, 14.2 and Appendix B
```

**Two phases, two modules, by construction.** Steps (a)-(d) run in a module that
cannot reach the sealed test set: every id list it resolves passes through a guard
that raises on a TEST id, so a leak is a crash rather than a silent contamination.
Steps (e)-(f) live in a separate module that re-runs the pre-TEST gate itself and
refuses to proceed on anything but a fresh PASS. This is an execution arrangement,
not a methodological one - the frozen procedure is unchanged - but it is what makes
"AUDIT 09-A must pass BEFORE the test set is touched" structurally true rather than
merely intended.

**14. PASS** — all of:

```
PRE-TEST GATES - all of these must pass BEFORE the seal is broken:

  AUDIT 09-A passes for ALL 64 cells
  COMPLETE TUNING-GRID PERSISTENCE passes for ALL 64 cells:
      final_tuning_grid/<DATASET_ID>_<ALGO>_grid_results.csv exists, and holds
      EXACTLY ONE row for EVERY configuration evaluated during final tuning -
      row count == grid_size of that algorithm, grid_position values exactly
      0 .. grid_size-1 with no gap and no duplicate, every row carrying its
      config_id, imbalance arm, hyperparameters and inner score.
      This gate is HARD and is checked before any TEST row is read.

POST-TEST GATES:

  the evaluated id set equals the TEST id set of that dataset in SPLIT_MANIFEST.csv
  every test row is predicted exactly once
  the NUMERICAL INTEGRITY gate below passes for every probability matrix
  every estimator reports classes_ == [0, 1, 2]
  per-class support is recorded beside every per-class metric
  test_evaluation_log.csv holds EXACTLY ONE row per (dataset, algorithm) - 64 rows
```

**Why the tuning-grid gate is hard here.** E08 evaluated all 304,000 of its inner
configurations and selected its winners from them, but persisted only the winner and
the tied-at-top set; the per-configuration landscape was not written to disk. That
gap was accepted and disclosed rather than repaired, because re-running 304,000
inner fits to reconstruct an artefact no downstream step consumes is not justified
and the completeness of every grid was already established independently. **E10 must
not repeat it.** Every configuration actually evaluated during final tuning is
persisted in full, and that persistence is verified before the sealed test is
opened.

### The frozen numerical-integrity gate, dtype-aware

```python
tol = max(1e-9, 10 * np.finfo(y_proba.dtype).eps)

# (i) row sums
for every row of y_proba:
    abs(row.sum() - 1.0) <= tol

# (ii) independent assertions, all required
np.all(np.isfinite(y_proba))
np.all(y_proba >= -tol)
np.all(y_proba <= 1.0 + tol)
list(final_estimator.classes_) == [0, 1, 2]
```

**Why the tolerance is dtype-aware.** An absolute `1e-9` is **unattainable** for a native
float32 probability matrix, and both XGBoost and Keras return float32. Measured on real
data during the RAW E00-E07 checkpoint:

```
LOGREG   float64   max|row sum - 1| = 2.220e-16
RF       float64   max|row sum - 1| = 1.332e-15
XGB      float32   max|row sum - 1| = 1.192e-07
MLP      float32   max|row sum - 1| = 1.192e-07
```

`1.192e-07` is exactly `2**-23`, i.e. float32 machine epsilon. It is a hard floor of the
output dtype - not an accumulation error, and not something a correct implementation can
reduce. `10 * eps` gives `1e-9` for float64 (so the float64 arms are held to the original
strictness) and `~1.19e-06` for float32 (so the float32 arms are held to the tightest
bound their dtype admits).

**The gate checks estimator-output integrity. It must NEVER alter a prediction.**
Do **not** renormalize, clip or round `y_proba` to make the gate pass. If the gate fails,
something is genuinely wrong with the estimator output and that is the finding.

**15. STOP** Any AUDIT 09-A mismatch · any incomplete or missing final tuning grid · the evaluated id set differs from the manifest TEST set · a duplicate prediction · any part of the numerical-integrity gate above failing · a second log row for the same cell.

The first two are **pre-TEST** stops: they halt the step with the seal still intact.

Weak test performance is **not** a stop (PLAN §22.2).

**16. Allowed to differ** Every chosen configuration, every selected set, every prediction, every probability and every metric. **17. Must be identical** The procedure; the grid and its order; the tie-break tuple; the final inner split; the audit definition; the write-once rule.

**18. Must NOT be inspected yet** The seal is now broken **once, for this one evaluation**. From here on: **no model is retrained, altered, re-tuned or re-evaluated.** Any later step reads these stored predictions; none refits. A second evaluation is structurally detectable by `test_evaluation_log.csv` (PLAN §13.4).

**19. Next** E11.

---

# E11 — Overall horizon results

**1. Step** E11 · **2. Purpose** Build the complete-player-level result at each horizon — the primary H1 evidence — using the two-route metric split, so that no probability is ever ranked across position models.

**3. Exact inputs** `predictions/<DATASET_ID>_<ALGO>_test_pred.csv` (all 64); `SPLIT_MANIFEST.csv`.

**4. Exact fields used** `wyscout_id`, `position`, `y_true`, `y_pred`, `p_Regular`, `p_Elite`, `p_Superstar`.

**5. Exact operation**

```
for horizon H in [RS1, RS1_2, RS1_3, RS1_5]:
  for algorithm M in [LOGREG, RF, XGB, MLP]:

    parts  = [ predictions of (GK,H,M), (DEF,H,M), (MID,H,M), (FWD,H,M) ]
    pooled = concat(parts), then sorted ASCENDING by signed integer wyscout_id

    ASSERT 10-A   pooled wyscout_id is unique
    ASSERT 10-B   set(pooled wyscout_id) == the TEST id set in SPLIT_MANIFEST
    ASSERT 10-C   len(pooled) == the number of unique TEST player ids
    ASSERT 10-D   pooled class totals == the TEST class totals in SPLIT_MANIFEST

    # ---------- ROUTE 1: hard labels, pooled directly
    precision, recall, f1 = precision_recall_fscore_support(
                              pooled.y_true, pooled.y_pred,
                              labels=[0,1,2], average=None | 'macro',
                              zero_division=0)
    accuracy          (descriptive only)
    confusion_matrix(pooled.y_true, pooled.y_pred, labels=[0,1,2])
    -> every output column is labelled route = 13.2.1 and the word "pooled"

    # ---------- ROUTES 2 and 3: probabilities, WITHIN position only
    for p in [GK, DEF, MID, FWD]:
      for c in [0, 1, 2]:
        yb       = 1[ parts[p].y_true == c ]
        score    = parts[p]'s own probability column for class c
        n_pos    = sum(yb)          n_neg = len(yb) - n_pos
        AUC(p,c) = roc_auc_score(yb, score)          if n_pos>=1 and n_neg>=1 else NaN
        AP(p,c)  = average_precision_score(yb, score) if n_pos>=1 and n_neg>=1 else NaN
        prev(p,c)= n_pos / len(parts[p])
        w(p,c)   = n_pos * n_neg

    AUC_strat(c)      = sum over p with w>0 of  w(p,c)*AUC(p,c)   /  sum of w(p,c)
    AP_strat(c)       = sum over p with n_pos>=1 and n_neg>=1 of
                          n_pos(p,c)*AP(p,c)  /  sum of n_pos(p,c)
    baseline_strat(c) = sum of n_pos(p,c)*prev(p,c)  /  sum of n_pos(p,c)
                        over the SAME positions used for AP_strat(c)
    lift_strat(c)     = AP_strat(c) / baseline_strat(c)      # OPTIONAL, descriptive only

    Macro_ROC_AUC_strat = mean of AUC_strat over c = 0,1,2       # UNWEIGHTED
    Macro_AP_strat      = mean of AP_strat  over c = 0,1,2       # UNWEIGHTED
```

**The prohibition, enforced mechanically.** Build each `score` vector by slicing `parts[p]` **before** any metric call, and assert that the vector's source position is a single value. No concatenated probability vector is ever passed to `roc_auc_score` or `average_precision_score`. Add a synthetic unit test that constructs a two-position probability vector and asserts the code path refuses it.

**Predictions are never mixed across algorithms** — an overall result for `M` uses only `M`'s four position models.

**6. Sorting / order** Horizons in the order `RS1, RS1_2, RS1_3, RS1_5`; algorithms in the frozen order; positions in the order `GK, DEF, MID, FWD`; pooled rows ascending by signed-integer `wyscout_id`.

**7. Seed** n/a — nothing random. **8. Function behaviour** `zero_division=0` for Precision/Recall/F1. An undefined AUC or AP is `NaN`, excluded from its aggregation, and the exclusion recorded. E04's PASS makes `n_pos = 0` unreachable, but the guard is implemented anyway and its firing would be reported.

**9–11. Preprocessing / selection / model** **None.** No model is refitted; stored predictions only.

**12–13. Output** in `e11_overall_horizon/`:

```
pooled_predictions/<HORIZON>_<ALGO>.csv
      wyscout_id, position, y_true, y_pred, p_Regular, p_Elite, p_Superstar
pooled_hardlabel_metrics.csv
      horizon, algorithm, metric, class, value, n_support, route  (route = 13.2.1)
position_stratified_auc.csv
      horizon, algorithm, class, position, n_pos, n_neg, w, AUC, included,
      AUC_strat, route  (route = 13.2.2)
position_stratified_ap.csv
      horizon, algorithm, class, position, n_pos, n_neg, prevalence, AP, included,
      AP_strat, baseline_strat, lift_strat, route  (route = 13.2.3)
overall_horizon_metrics_macro.csv
      horizon, algorithm, metric, value, route
overall_confusion_matrices/<HORIZON>_<ALGO>.csv
assert_10A_10D.csv            horizon, algorithm, assertion, verdict, observed, expected
cross_position_guard_test.log the synthetic refusal test
TABLE_D2_overall_horizon_performance.csv
```

**14. PASS** All of `ASSERT 10-A`…`10-D`, for all 16 `(horizon, algorithm)` combinations · every metric column carries its `route` · **no AUC or AP was computed from a probability vector spanning more than one position model**, asserted by construction and by the synthetic test · every `AP_strat(c)` row carries its `baseline_strat(c)` · the per-position `AUC`, `AP`, `n_pos`, `n_neg` and prevalence are all published.

**15. STOP** Any assertion fails · a route label is missing · routes are mixed inside one column · any AP appears without its baseline · the cross-position guard test does not refuse.

**16. Allowed to differ** Every value. **17. Must be identical** The assertions; both weighting formulas; the mandatory baseline; the route labelling; the unweighted macro over three classes.

**18. Must NOT be inspected yet** Nothing further is held out. **No model may be refitted on the basis of anything seen here** (PLAN §13.5).

**19. Next** E12.

---

# E12 — Algorithm comparison

**1. Step** E12 · **2. Purpose** Compare the four algorithms descriptively, per dataset and per overall horizon, on **both** co-primary metrics.

**3. Exact inputs** `test_metrics_by_class.csv`, `test_metrics_macro.csv` (E10); `overall_horizon_metrics_macro.csv`, `position_stratified_auc.csv`, `position_stratified_ap.csv` (E11).

**4. Exact fields used** The recorded metrics only.

**5. Exact operation**

```
PER DATASET (route 13.1, from E10):
  for each dataset D, for each co-primary metric in [Macro ROC AUC, Macro AP]:
      rank the four algorithms, 1 = best (largest value)
      ties -> share the mean rank, and record n_tied
  record the per-cell leader on each metric separately

PER OVERALL HORIZON (routes 13.2.2 / 13.2.3, from E11):
  for each horizon H, for each co-primary metric:
      rank the four algorithms the same way

WIN SUMMARY:
  count, per algorithm: cells led on Macro ROC AUC; cells led on Macro AP;
                        cells led on BOTH; broken down by position and by horizon
```

Also report the per-class breakdown of each co-primary metric, and the secondary metrics, with the same ranking rule.

**Routes are never mixed inside a single column or ranking.** A per-dataset ranking uses route 13.1 only; an overall-horizon ranking uses routes 13.2.2/13.2.3 only.

**6. Sorting / order** Frozen dataset order; horizons `RS1, RS1_2, RS1_3, RS1_5`; algorithms in the frozen order within each ranking. **7. Seed** n/a.

**8. Function behaviour** Ranking is descending by value, 1 = best. Exact ties share the mean rank; `n_tied` is recorded. **9–11.** n/a — **no model is retrained or re-selected.**

**12–13. Output** in `e12_algorithm_comparison/`:

```
algorithm_ranking_by_dataset.csv        dataset_id, metric, route, algorithm, value,
                                        rank, n_tied
algorithm_ranking_overall_horizon.csv   horizon, metric, route, algorithm, value,
                                        rank, n_tied
best_algorithm_grid.csv                 dataset_id, leader_roc_auc, leader_ap,
                                        agree
win_summary.csv                         algorithm, n_led_roc_auc, n_led_ap,
                                        n_led_both, by_position, by_horizon
TABLE_E1_algorithm_comparison.csv
figures/algo_comparison_roc_auc.png
figures/algo_comparison_ap.png
```

**14. PASS** Every ranking reproduces Tables D and D2 exactly · every metric column states its route · routes are never mixed within a column or ranking · **no model was retrained or re-selected**.

**15. STOP** A ranking disagrees with its source table · a route label is missing or mixed.

One algorithm performing badly — including the benchmark beating the complex models — is a **finding**, not a stop (PLAN §22.2).

**16. Allowed to differ** Every ranking and every leader. **17. Must be identical** The ranking rule; the tie handling; the route separation.

**18. Must NOT be inspected yet** n/a. Note PLAN §13.5: "best-performing model" is a **post-hoc descriptive label on already-frozen test results**, never a further selection step.

**19. Next** E13.

---

# E13 — H1

**1. Step** E13 · **2. Purpose** The H1 horizon analysis, at the overall and per-position levels, on **both** co-primary metrics, with the two standing caveats.

**3. Exact inputs** E11 overall-horizon outputs; E10 per-dataset test metrics; `cohort_change_by_dataset.csv` (E04).

**4. Exact fields used** The recorded metrics; the per-horizon cohort-change counts.

**5. Exact operation**

```
OVERALL (the primary H1 evidence):
  for each co-primary metric in [position-stratified Macro ROC AUC,
                                 position-stratified Macro AP (with baseline)]:
    for each algorithm M:
       value at RS1, RS1_2, RS1_3, RS1_5
       delta_RS1_to_RS1_2 = v(RS1_2) - v(RS1)
       delta_RS1_to_RS1_3 = v(RS1_3) - v(RS1)
       delta_RS1_to_RS1_5 = v(RS1_5) - v(RS1)
       direction of each delta:  + / - / 0   (exact 0 only on exact equality)
       monotonic_nondecreasing = v(RS1) <= v(RS1_2) <= v(RS1_3) <= v(RS1_5)
                                 DESCRIPTIVE ONLY - never required, never a filter
  co-primary disagreement: for each (algorithm, contrast), flag where the ROC AUC
       direction and the AP direction differ

SECONDARY: the same items for pooled Macro F1, Precision, Recall, per-class values,
       and accuracy descriptively.

PER POSITION: the same horizon progression separately for GK, DEF, MID, FWD,
       computed under route 13.1 because each is a single-model result.
```

**The two standing caveats, attached mechanically** (PLAN §16.2):

- **Every per-position panel** carries: *players whose position cohort changes between horizons mean this comparison involves changing cohort composition.*
- **Every overall table and figure** carries: *the held-out player population is identical across all four horizons, but a player who changes position cohort may be evaluated by a different position-specific model at a later horizon — the same individuals are compared, while the position/model strata are not necessarily fixed*, together with the per-horizon cohort-change count from E04.

**6. Sorting / order** Horizons in the sequence `RS1 → RS1_2 → RS1_3 → RS1_5`; algorithms in the frozen order. **7. Seed** n/a. **8. Function behaviour** Arithmetic on recorded values only; an exact zero direction is reported only on exact equality. **9–11. Preprocessing / feature selection / model** n/a — **no model is fitted, refitted or re-selected at this step.**

**12–13. Output** in `e13_h1/`:

```
horizon_performance_overall.csv      horizon, algorithm, metric, route, value,
                                     baseline (AP rows only)
horizon_performance_by_position.csv  position, horizon, algorithm, metric, route, value
horizon_deltas.csv                   level, algorithm, metric, contrast, delta, direction
direction_consistency.csv            metric, contrast, n_positive, n_negative, n_zero,
                                     all_agree
monotonicity_observed.csv            algorithm, metric, monotonic_nondecreasing,
                                     the four values
coprimary_disagreement.csv           level, algorithm, contrast, dir_roc_auc, dir_ap,
                                     disagree
figures/E2_overall_h1_roc_auc.png    with the strata caveat printed on the figure
figures/E2_overall_h1_ap.png         with its baseline drawn, and the strata caveat
figures/E2_overall_h1_f1.png         the secondary panel
figures/E3_position_h1_<METRIC>.png  four panels, each with the cohort caveat
H1_FINDINGS.md                       the pre-specified interpretation, see below
```

**The interpretation, pre-specified, chosen from exactly these three labels** (PLAN §16.3) — read from **both** co-primary metrics together, with **no counting threshold and no significance test**:

```
consistent evidence supporting H1   both co-primary metrics show a broadly consistent
                                    improvement at later horizons across the algorithms
mixed evidence                      the two co-primary metrics materially disagree,
                                    or the algorithms materially disagree
no evidence supporting H1           the expected directional improvement is not observed
```

**14. PASS** All 16 datasets and all four overall horizons present · **both** co-primary metrics reported for **every** contrast, neither omitted nor substituted · routes never mixed · every AP figure and row shows its baseline · the cohort caveat on every per-position panel · the strata caveat on every overall table and figure · the chosen interpretation label is one of the three · every delta and direction published.

**15. STOP** A co-primary metric is missing from any contrast · a caveat is absent · a route is mixed · an AP appears without its baseline · the verdict uses language outside the three frozen labels.

**H1 not supported, a non-monotonic progression, or ROC AUC and AP disagreeing are all FINDINGS** (PLAN §22.2). Report them in the frozen language and continue.

**16. Allowed to differ** Every value, delta, direction and the H1 verdict itself. **17. Must be identical** The contrast set; the direction rule; the caveat text; the three interpretation labels.

**18. Must NOT be inspected yet** n/a. **19. Next** E14.

---

# E14 — SHAP

**1. Step** E14 · **2. Purpose** Compute SHAP values for the 48 RF / XGB / MLP final models, explaining **the final estimator in its final selected feature space**.

**3. Exact inputs** `models/<DATASET_ID>_<ALGO>.joblib` for `ALGO in {RF, XGB, MLP}` — 48 models; the E02 `X`; `SPLIT_MANIFEST.csv`; `final_feature_sets.json` and `feature_set_checksums.txt` (E07) for AUDIT 13-A.

**Logistic Regression is excluded** from the primary SHAP comparison (PLAN §17.2) and is **not** added in order to populate E16's files.

**4. Exact fields used** All candidate columns of `X` for TRAIN and TEST rows; the stored pipeline steps.

**5. Exact operation**

```
for each of the 48 final models (dataset D, algorithm M in {RF, XGB, MLP}):

  1. X_train_cand = X[TRAIN rows of D], all candidates, canonical order
     X_test_cand  = X[TEST  rows of D], all candidates, canonical order

  2. push both through the ALREADY-FITTED deterministic steps of that pipeline,
     IN PIPELINE ORDER, SKIPPING THE RESAMPLER:

         imputer -> selector -> scaler        # scaler present for MLP, absent for RF/XGB

     SMOTE is NEVER applied at transform time.
     In a SMOTE arm the scaler is the one fitted on resampled data, applied to raw
     rows - which is exactly the pipeline's own predict-time behaviour.
     Nothing is preprocessed twice: do NOT call pipeline.transform and then also
     apply a step by hand.

     THE ONE GENERIC RULE, for ALL EIGHT ARMS:

         Apply the already-fitted deterministic preprocessing steps in their
         fitted pipeline order, while SKIPPING every resampler. Never refit
         anything, and never call fit_resample during SHAP transformation.

     Use a dedicated helper, transform_preprocessing(final_pipe, X), which:

         starts from X
         uses the ALREADY-FITTED steps only - no clone, no refit
         applies the imputer
         applies the selector
         SKIPS SMOTE / any sampler            (detected by: hasattr(step,
                                               'fit_resample'))
         applies the scaler where present
         stops BEFORE the estimator
         returns exactly ONE transformed row per input row

     WHY NOT A LITERAL SLICE. `final_pipe[:-1].transform(X)` is NOT legal for every
     pipeline shape. imblearn inactivates resamplers inside `Pipeline.transform`,
     but a slice is itself a Pipeline whose LAST step decides whether `transform`
     is exposed at all; where that last step is the sampler, the attribute is
     absent and the call raises
         AttributeError: This 'Pipeline' has no attribute 'transform'

     Measured on the eight built arms during the RAW E00-E07 checkpoint:

         slice ENDS in the sampler  -> ILLEGAL
             RF|smote      impute -> select -> smote
             XGB|smote     impute -> select -> smote
         slice ends in a transformer -> legal
             LOGREG|smote  impute -> select -> smote -> scale
             MLP|smote     impute -> select -> smote -> scale
             LOGREG|weight RF|weight  XGB|weight  MLP|weight

     So the defect is a property of the pipeline SHAPE - specifically, of the two
     shapes whose slice ends in the sampler - and NOT of "the SMOTE arms" as a
     group: two of the four SMOTE arms slice legally because a scaler follows the
     sampler.

     VALIDATION REQUIRED. The helper must be checked against
     `final_pipe[:-1].transform(X)` for every arm where that literal call IS legal,
     and must return bit-identical transformed values there. Confirmed identical on
     all six legal arms during the RAW checkpoint.

     Do not clone or refit preprocessing steps. Do not resample SHAP observations.

  3. X_train_finalspace, X_test_finalspace = DataFrames whose columns are the
     explicit final feature NAMES in the selector's output order

  4. AUDIT 13-A (hard):
         list(X_train_finalspace.columns)
      == list(X_test_finalspace.columns)
      == FINAL_SET[D]                                     (members AND order)
      and sha256("\n".join(sorted(columns))) == checksum[D]
     NO ranking, table or figure may be produced before this passes.

  5. explainer   = shap.Explainer(final_estimator.predict_proba, X_train_finalspace)
         final_estimator = final_pipe.named_steps['model']   - the classifier ITSELF,
                           never the pipeline
     shap_values = explainer(X_test_finalspace)

  6. record the RESOLVED explainer class, masker.shape, background row count,
     max_evals and the derived npermutations

  7. per-class importance:  np.mean(np.abs(values), axis=0)  -> shape (features, 3)

  8. AUDIT 13-B (additivity):
         reconstructed[i,c] = base_values[i,c] + sum_j shap_values[i,j,c]
         reference[i,c]     = final_estimator.predict_proba(X_test_finalspace)[i,c]
         HARD GATE        np.allclose(reconstructed, reference, atol=1e-2, rtol=1e-2)
         DIAGNOSTIC BAND  np.allclose(reconstructed, reference, atol=1e-6, rtol=1e-5)
```

**The explainer is not forced.** `shap.Explainer` with a callable model and an `Independent` masker dispatches on the feature count: `<= 10` → `ExactExplainer`; `> 10` → `PermutationExplainer` with `max_evals=500`. Our cells differ in width, so **narrow cells may receive Exact and wide cells Permutation.** This is the source-resolved behaviour; **record it, never override it** (PLAN §17.7). The background is SHAP's own 100-row auto-subsample of the 80 % training rows (`max_samples=100`).

**Additivity is expected to be exact in both branches** (PLAN §17.7). A hard-gate breach therefore indicates a real defect — a mis-shaped matrix, the wrong estimator, or double preprocessing.

**6. Sorting / order** Frozen dataset order, then `RF, XGB, MLP`; rows in canonical order; columns in the selector's output order. **7. Seed** `42` where the explainer accepts one; the dispatch and the 100-row subsample are recorded as resolved.

**8. Function behaviour** As above. **9. Preprocessing** The already-fitted steps only, resampler skipped. **Nothing is re-fitted.** **10. Feature selection** The already-fitted selector's `transform`. **11. Model** The already-fitted final estimators. **No model is refitted.**

**12–13. Output** in `e14_shap/`:

```
shap_values/<DATASET_ID>_<ALGO>.npz    values, base_values, feature_names, row ids
shap_importance.csv                    dataset_id, algorithm, feature,
                                       mean_abs_Regular, mean_abs_Elite,
                                       mean_abs_Superstar, importance_sum
shap_feature_name_audit.csv            dataset_id, algorithm, n_cols, names_match_e07,
                                       order_match_e07, checksum_match, verdict
shap_explainer_registry.csv            dataset_id, algorithm, resolved_explainer_class,
                                       masker_shape, background_rows, max_evals,
                                       npermutations
shap_additivity_audit.csv              dataset_id, algorithm, max_abs_diff,
                                       max_rel_diff, worst_row, worst_class,
                                       hard_gate_pass, diagnostic_band_pass
figures/F_shap_top3_<ALGO>_<POSITION>.png
                                       stacked horizontal bar, Top-3 per cell,
                                       panelled by position across the four horizons
```

**14. PASS** `AUDIT 13-A` passes for **all 48** instances, **before** any ranking or figure · `AUDIT 13-B` hard gate passes for all 48 · the registry records the resolved class for all 48 · `importance_sum` equals the sum of the three class columns.

**15. STOP** Any `AUDIT 13-A` failure · any `AUDIT 13-B` **hard-gate** failure — report the worst row, class, cell and difference · the explainer raises because `npermutations == 0`, which needs more than 249 features and is unreachable here.

A **diagnostic-band** breach is **not** a stop — warn and record (PLAN §22.2). If the model-agnostic explainer proves computationally infeasible, **report the evidence and stop**; make no substitution without one replacement rule approved for both representations (PLAN §22.3).

**16. Allowed to differ** Every SHAP value, every importance, and which explainer each cell resolves to — because the resolved class depends on the selected-set width, which is a result. **17. Must be identical** The input contract; the explainer call; the background rule; the global ranking rule; both audit definitions and both tolerances.

**18. Must NOT be inspected yet** n/a — TEST rows are legitimately the explained observations. **No model is refitted and SHAP never informs feature or model selection** (PLAN §17.2).

**19. Next** E15.

---

# E15 — H2

**1. Step** E15 · **2. Purpose** The H2 evidence: eligibility-aware SHAP ranks and the five pre-specified family summaries. **No ablation is performed.**

**3. Exact inputs** `shap_importance.csv` (E14); `final_feature_sets.json` (E07); `feature_selection_stability.csv` (E09); the frozen feature-family map (PLAN §17.4).

**4. Exact fields used** Per-cell importances; per-cell selected sets; the family assignment of each of the 65 candidates.

**5. Exact operation**

**(a) Validate the family map first.** Assert that all 65 distinct candidates are mapped, each to exactly one family; that no map entry is absent from the POOL headers; and that the per-position eligible counts match PLAN §17.4. **The map is frozen before any SHAP value exists, so no feature can be classified after its rank is known.**

**(b) Within-cell rank.** A **cell** is one `(position, horizon, algorithm)` triple — 48 of them.

```
importance = importance_sum                      # the cross-class sum, PLAN §17.2
rank       = 1 for the largest importance, ascending
n_cell     = the number of selected features in that cell
percentile = 1 - (rank - 1) / (n_cell - 1)       in [0,1]; 1.0 = most important
             defined as 1.0 when n_cell == 1

ties in importance -> broken by the cross-class sum at FULL precision,
                      then LEXICOGRAPHICALLY by column name
```

**All cross-cell aggregation uses the percentile, never the raw rank**, because rank 3 of 12 and rank 3 of 30 are different statements.

**(c) The eligibility rule.** A feature is *eligible* in a cell only if it is in that position's candidate pool **and** survived into that cell's final feature set. A feature is **never** given a rank, a percentile or a worst-case value in a cell where it was not eligible. **Non-eligibility is never treated as low importance.**

**(d) The two rank perspectives**, eligibility-aware:

```
Perspective 1 - across horizons, WITHIN a position, per algorithm
    for each position and each of RF / XGB / MLP:
        mean percentile of a feature over the horizons where it was ELIGIBLE,
        with n_eligible_cells recorded beside every mean
    NO raw column rank is averaged across positions.

Perspective 2 - across algorithms, WITHIN a dataset
    for each (position, horizon) cell:
        mean percentile of a feature over the three algorithms where eligible
```

**Cross-position statements are made ONLY through the family map.** No column-level quantity is ever aggregated across positions.

**(e) The five frozen family summaries** (PLAN §17.5):

```
1. Top-3 and Top-5 appearance frequency by family
     n_cells_with_a_member_in_topk, over cells where the family has >=1 eligible member
     AND the per-ELIGIBLE-MEMBER appearance rate
2. Rank-percentile distribution by family
     mean, median, IQR of the eligible members' percentiles,
     per position and pooled at family level
3. The ADVANCED_PERFORMANCE vs TRADITIONAL_OUTPUT contrast
     difference in MEAN and in MEDIAN percentile between the two families,
     computed ONLY over cells where BOTH families have >=1 eligible feature,
     reported per position, per horizon, per algorithm, and overall
4. Consistency
     whether the SIGN of that contrast is stable across the three algorithms
     and across the four horizons, within each position
5. Selection frequency by family
     the fraction of eligible candidates per family that reached the final set,
     and the per-fold retention rate from E09
```

**Every family comparison uses per-member statistics, never raw counts** — `TRADITIONAL_OUTPUT` has 2–4× as many eligible members as `ADVANCED_PERFORMANCE` in every position, so counts would favour the larger family by construction.

**6. Sorting / order** Frozen dataset order, then `RF, XGB, MLP`; families in the PLAN §17.4 table order. **7. Seed** n/a. **8. Function behaviour** Spearman is not used here; ranks come from E14's recorded importances. IQR is the 25th and 75th percentiles with linear interpolation. **9–11. Preprocessing / feature selection / model** n/a — **nothing is fitted; no ablation is performed.**

**12–13. Output** in `e15_h2/`:

```
family_map_validation.log           the (a) assertions, 65/65
shap_rank_within_cell.csv           position, horizon, algorithm, feature, family,
                                    importance_sum, rank, n_cell, percentile
shap_rank_within_position.csv       Perspective 1: position, algorithm, feature, family,
                                    mean_percentile, n_eligible_cells
shap_rank_within_dataset.csv        Perspective 2: position, horizon, feature, family,
                                    mean_percentile, n_eligible_algorithms
family_topk_frequency.csv           family, k, position, n_cells_eligible,
                                    n_cells_with_member_in_topk, rate_per_eligible_member
family_rank_percentile_summary.csv  family, position, mean, median, q25, q75,
                                    n_eligible_members
advanced_vs_traditional_contrast.csv
                                    level, position, horizon, algorithm,
                                    mean_diff, median_diff, sign, n_cells_used
contrast_consistency.csv            position, dimension, all_same_sign, n_positive,
                                    n_negative
family_selection_frequency.csv      family, position, frac_eligible_retained,
                                    per_fold_retention_rate
TABLE_G_shap_ranking.csv            Top-5 per cell, both perspectives, the five summaries
H2_FINDINGS.md
```

**The interpretation, pre-specified, chosen from exactly these three labels** (PLAN §17.6):

```
consistent evidence supporting H2   advanced indicators are consistently prominent in the
                                    SHAP rankings - the contrast favours
                                    ADVANCED_PERFORMANCE and holds in direction across
                                    positions, algorithms and horizons
mixed evidence                      the direction varies materially across positions,
                                    algorithms or horizons
no evidence supporting H2           advanced indicators are not prominent and the contrast
                                    does not favour ADVANCED_PERFORMANCE
```

**14. PASS** The family map validates 65/65 · **no raw column rank is averaged across positions** · **no feature is ranked in a cell where it was ineligible** · every candidate carries exactly one family · ties broken by the documented rule · **no Logistic Regression row appears in the primary comparison** · every family statistic is per-member, never a raw count · magnitudes, per-position contrasts, per-member rates and eligible-member counts are all published beside the verdict · the verdict is one of the three labels.

**15. STOP** Any PASS condition fails — in particular a raw rank averaged across positions, a feature ranked where ineligible, an unmapped candidate, or a raw-count family comparison.

**H2 not supported, or the contrast favouring `TRADITIONAL_OUTPUT`, is a FINDING** (PLAN §22.2). A family systematically dropped before SHAP is also a finding — that is what summary 5 exists to reveal.

**16. Allowed to differ** Every rank, percentile, contrast and the H2 verdict. **17. Must be identical** The family map; the eligibility rule; the percentile formula; the tie rule; both perspectives; the five summaries; the three labels.

**18. Must NOT be inspected yet** n/a. **No ablation is performed, and SHAP never informs feature or model selection.**

**19. Next** E16.

---

# E16 — Misclassification analysis

**1. Step** E16 · **2. Purpose** Export and describe the extreme errors, for **all four** algorithms. Strictly post-hoc and descriptive.

**3. Exact inputs** `predictions/<DATASET_ID>_<ALGO>_test_pred.csv` (all 64, including LOGREG); `final_feature_sets.json`; the E02 `X` and `keys`; `shap_importance.csv` and `shap_values/` (E14).

**4. Exact fields used** `wyscout_id`, `player`, position, horizon, algorithm, `y_true`, `y_pred`, the three probabilities, and the player's values for the features in that dataset's final set.

**5. Exact operation**

```
for each of the 64 (dataset, algorithm) cells:
  select the test rows matching any of the three frozen error shapes:

    A  y_true == Superstar  AND  y_pred == Regular
    B  y_true == Regular    AND  y_pred == Superstar
    C  y_true == Superstar  AND  y_pred != Superstar        # includes shape A

  Shape C overlaps A by construction, exactly as the source's three export files do.
  Label every row with its shape; never de-duplicate across shapes.

for each selected case, save:
    wyscout_id, player, position, horizon, algorithm,
    true_class, predicted_class,
    p_Regular, p_Elite, p_Superstar,
    the player's value for EVERY feature in that dataset's final feature set,
    shap_drivers

shap_drivers:
    RF / XGB / MLP        that player's top SHAP drivers from E14, as
                          "feature(signed_shap_for_the_true_class)" joined by "; ",
                          the top 3 by absolute value, in descending absolute value
    LOGREG                the literal string   SHAP = N/A

error counts and rates:
    per algorithm x dataset: the count of each shape, and that count as a percentage
    of that dataset's REALIZED test set size
```

**Logistic Regression is not added to the SHAP experiment to fill this column.** It remains the benchmark and stays outside the SHAP comparison, exactly as in the paper; its cases carry probabilities and feature values but no attribution, and the absence is recorded explicitly rather than left blank (PLAN §18.1).

**The qualitative reading** is written as descriptive interpretation only, examining why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

**6. Sorting / order** Frozen dataset order, then frozen algorithm order, then shape `A, B, C`, then ascending signed-integer `wyscout_id`. **7. Seed** n/a. **8. Function behaviour** Percentages use the realized test size of that dataset as the denominator. Shape C overlaps shape A by construction and is never de-duplicated. **9–11. Preprocessing / feature selection / model** n/a — **no model is refitted, altered, re-tuned or re-evaluated.**

**12–13. Output** in `e16_misclassification/`:

```
extreme_errors.csv             the full case table described above, with a `shape` column
error_rates.csv                dataset_id, algorithm, shape, n_cases, n_test,
                               pct_of_test
error_case_files/<WYSCOUT_ID>_<DATASET_ID>_<ALGO>.md
                               one readable case file per case
TABLE_H_misclassification.csv
figures/H2_error_counts.png    counts and % of the realized test set,
                               per algorithm x dataset
MISCLASSIFICATION_NOTES.md     the qualitative reading, every paragraph marked
                               "descriptive only"
```

**14. PASS** Every case traces to an existing E10 prediction row · **no model was refitted, altered or re-evaluated** · every interpretation carries a "descriptive only" marker · `shap_drivers` is exactly `SHAP = N/A` for every LOGREG row and non-empty for every RF/XGB/MLP row · percentages are computed against the **realized** test size of that dataset.

**15. STOP** A case does not trace to a prediction row · any model was touched · a LOGREG row carries a fabricated SHAP attribution · an interpretation is presented as causal or inferential.

**Very few or zero extreme errors is a FINDING** (PLAN §22.2). Because the realized per-dataset held-out minority counts are small, state in the manuscript that this is a **case-study section, not a statistical one**.

**16. Allowed to differ** Which players appear, and every value. **This is one of the H3 comparison levels.** **17. Must be identical** The three error shapes; the saved field list; the `SHAP = N/A` convention; the rate denominator.

**18. Must NOT be inspected yet** n/a. **Error cases never feed back into feature selection, model selection or reporting choices.**

**19. Next** E17.

---

# E17 — Friedman / Holm / Nemenyi

**1. Step** E17 · **2. Purpose** The statistical comparison of the four **algorithms**, on the shared outer folds.

**3. Exact inputs** `outer_fold_metrics.csv` (E08); `cv_plan.csv` (E05).

**4. Exact fields used** The per-fold `macro` values of `f1` and `roc_auc` only.

**5. Exact operation**

```
for metric in [Macro F1, Macro ROC AUC]:          # TWO INDEPENDENT families

  for each of the 16 datasets D in the frozen order:
      matrix = K_D rows x 4 columns
          rows = D's PERSISTED OUTER VALIDATION folds, ascending by fold_index
          cols = LOGREG, RF, XGB, MLP  in the frozen algorithm order
          cell = that algorithm's macro metric on that fold

      # frozen NaN rule
      drop any ROW containing a NaN in any of the four columns; record n_dropped
      if usable rows < 3 -> omnibus NOT COMPUTABLE for D; record the reason; p_D = NaN

      p_D = scipy.stats.friedmanchisquare(*[matrix[:, j] for j in range(4)])

  # frozen Holm step-down, over the computable datasets of THIS family only
  m      = the number of computable datasets
  order  = the computable datasets sorted ascending by (p, dataset_order_index)
  for i = 1..m:
      raw_i  = min( (m - i + 1) * p_(i), 1.0 )
  adj_(i)    = max( raw_1 .. raw_i )               # enforce monotonicity
  map adj back to each dataset

  for each dataset with p_adj < 0.05:
      nemenyi = scikit_posthocs.posthoc_nemenyi_friedman(matrix as a DataFrame
                     with the four algorithm columns in the frozen order)
      alpha   = 0.10                               # the paper's 90% confidence
      + a critical-difference diagram
```

**Why the blocks are valid.** One fold assignment is shared by all four algorithms (E05), so each row is a genuinely paired block (PLAN §18.2).

**Why Holm.** The paper ran this over 3 datasets; we produce 16 omnibus tests per metric family, so uncorrected testing would be expected to yield roughly one false positive per family. Holm is the minimal, uniformly-more-powerful-than-Bonferroni correction, and **both raw and adjusted p-values are reported** (PLAN §18.2). The step-down is implemented explicitly above so no library-specific variant can change the numbers.

**6. Sorting / order** Metrics in the order `Macro F1, Macro ROC AUC`; datasets in the frozen order; folds ascending by `fold_index`; algorithm columns in the frozen order. Ties in `p` are ordered by the dataset's frozen index, making the Holm sort total.

**7. Seed** n/a. **8. Function behaviour** `friedmanchisquare` requires at least 3 blocks; the frozen NaN rule above is what guarantees it, and a dataset that cannot reach 3 usable blocks is reported as *not computable* rather than silently omitted.

**9–11.** n/a — nothing is fitted.

**12–13. Output** in `e17_statistics/`:

```
friedman_input/<METRIC>_<DATASET_ID>.csv   the K x 4 block matrix actually used
friedman_results.csv      metric, dataset_id, n_blocks_used, n_rows_dropped,
                          statistic, p_raw, p_holm_adjusted, computable,
                          significant_at_0_05
nemenyi_matrices/<METRIC>_<DATASET_ID>.csv
TABLE_I_statistical_comparison.csv
figures/I_critical_difference_<METRIC>_<DATASET_ID>.png
```

**14. PASS** The blocks are the persisted outer validation folds · the **same** fold rows are used for all four algorithms in every matrix · **both** raw and adjusted p-values are reported · the two metric families are corrected **separately** · **no additional primary family of tests is introduced** · every dropped row and every non-computable dataset is recorded with its reason.

**15. STOP** The blocks are not the persisted folds · the four columns use different fold rows · an adjusted p-value is reported without its raw value · a third family of primary tests appears.

**No significant difference anywhere is a FINDING** (PLAN §22.2). Cross-dataset or cross-horizon omnibus tests are **not** part of the primary study; if ever wanted they are labelled exploratory extensions.

**16. Allowed to differ** Every statistic, p-value and Nemenyi matrix. **17. Must be identical** The block construction; the NaN rule; the two families; the Holm step-down; `α = 0.05` for the omnibus and `α = 0.10` for Nemenyi.

**18. Must NOT be inspected yet** n/a. **19. Next** E18.

---

# E18 — Freeze your result set

**1. Step** E18 · **2. Purpose** Assemble, verify and **freeze** your representation's complete result set. After this step your run is immutable.

**3. Exact inputs** Every output of E01–E17.

**4. Exact fields used** All of them.

**5. Exact operation**

**(a) Assemble `results/` with exactly this content:**

```
results/
├── FROZEN.txt                  utc, representation_id, researcher,
│                               n_artefacts, root_sha256
├── ARTEFACT_MANIFEST.csv       path, size_bytes, sha256, producing_step
├── RUN_IDENTITY.json           copied from E00
├── environment_lock.json       copied from E00
├── results_long.csv            every metric, the canonical schema below
├── tables/        TABLE_A  TABLE_B  TABLE_B2  TABLE_C  TABLE_D  TABLE_D2
│                  TABLE_E1  TABLE_G  TABLE_H  TABLE_I
├── figures/       E2 (x3)  E3  F  H2  I
├── predictions/   the 64 per-cell test predictions
│                  + the 16 pooled horizon predictions
├── shap/          shap_importance  shap_explainer_registry
│                  shap_additivity_audit  shap_rank_within_cell
│                  shap_rank_within_position  shap_rank_within_dataset
│                  the family summaries
├── feature_sets/  final_feature_sets  feature_selection_provenance
│                  correlation_decisions  feature_set_checksums
│                  feature_selection_stability  anova_selectivity_summary
├── configurations/ final_configurations  the fold winners  cv_plan
│                  smote_neighborhood  OUTER_FOLDS  INNER_SPLITS_CV
│                  INNER_SPLIT_FINAL  SPLIT_MANIFEST
├── audit/         assert_10A_10D  audit_09A  shap_feature_name_audit
│                  macro_crosscheck  undefined_metric_folds
│                  leakage_mutation_test  weight_routing_tests
│                  test_evaluation_log  the five E05 hashes  the E03 fingerprints
└── findings/      H1_FINDINGS.md  H2_FINDINGS.md  EXPERIMENT_SUMMARY.md
```

**(b) `results_long.csv` — the canonical schema**, 16 columns, fixed order. This is what makes the two result sets joinable in E19:

```
representation_id   RAW | NORMALIZED            from RUN_IDENTITY.json, never a path
step                E09 | E10 | E11 | E12 | E13 | E17
dataset_id          <POSITION>_<HORIZON>, or empty for an overall-horizon row
position            GK | DEF | MID | FWD, or empty for an overall-horizon row
horizon             RS1 | RS1_2 | RS1_3 | RS1_5
algorithm           LOGREG | RF | XGB | MLP
scope               fold_01 .. fold_10   one outer-fold measurement     (E09 source)
                    CV_AGGREGATE         a mean or SD over outer folds  (E09, E17)
                    FINAL                the one sealed test evaluation
                                         of a dataset x algorithm       (E10, E12)
                    OVERALL              a complete-player-level
                                         horizon result                 (E11, E12, E13)
metric              the metric or test-statistic name
class               Regular | Elite | Superstar | macro
value               numeric; NaN where the metric is undefined
n_support           class support; for CV_AGGREGATE rows, the effective fold count
metric_route        13.1 | 13.2.1 | 13.2.2 | 13.2.3
config_id           the configuration this row came from, or empty
feature_set_sha     the E07 feature-set checksum, or empty
seed                the seed in force
schema_version      "1.0"
```

E17 rows carry `scope = CV_AGGREGATE`, `class = macro`, `metric_route = 13.1`.

**(c) Compute the manifest and the root hash.**

```
ARTEFACT_MANIFEST.csv   one row per file under results/, EXCLUDING FROZEN.txt and
                        ARTEFACT_MANIFEST.csv itself
                        columns: path, size_bytes, sha256, producing_step
                        rows sorted byte-wise on the UTF-8 of `path`
                        paths relative to results/, forward slashes, no leading "./"

root_sha256 = sha256 over the concatenation, in manifest row order, of
                  path + "\0" + size_bytes + "\0" + sha256 + "\n"

FROZEN.txt is written LAST and contributes to neither hash.
```

Two distinct, non-circular quantities: the manifest binds each file's content; the root binds the set's membership.

**(d) Verify E19 self-sufficiency.** Assert, item by item, that every input E19 reads (E19 field 3) exists in `results/`. **No file from anywhere else in your workspace may be needed.**

**6. Sorting / order** `results_long.csv` sorted by `(step, dataset_id, algorithm, scope, metric, class)`; the manifest sorted byte-wise on `path`. **7. Seed** n/a. **8. Function behaviour** SHA-256 over exact file bytes; the root hash over the `path size sha256
` concatenation in manifest row order. **9–11. Preprocessing / feature selection / model** n/a — **nothing is fitted; artefacts are only collected, verified and hashed.**

**12–13. Output** `results/` as above. The directory name is `results/`; its `RUN_IDENTITY.json` — not its name — identifies the representation.

**14. PASS** All 16 datasets present in every record type · every table and figure of PLAN §20 present except Table J · every checksum recorded · no output stale relative to its inputs · `results_long.csv` validates against the schema, with every `scope`, `class`, `metric_route` and `step` value drawn from the frozen vocabularies · the E19 self-sufficiency assertion passes · `FROZEN.txt` written last.

**15. STOP** Any PASS condition fails.

**16. Allowed to differ** The entire content. **17. Must be identical** The directory structure; the 16-column schema and its vocabularies; the manifest and root-hash construction; `schema_version`.

**18. Must NOT be inspected yet** **Do not look at the other representation's results before `FROZEN.txt` exists.** After this step: **no rerun, no re-tune, no re-report** — and specifically not after seeing the other representation (PLAN §19.6).

**19. Next** E19, once **both** researchers have completed E18.

---

# E19 — H3, the joint comparison

**1. Step** E19 · **2. Purpose** The pre-specified representation comparison. Run **once**, by one researcher, on the two frozen result sets. That single run is the canonical output; the other researcher may reproduce it for confidence, but there is one official result.

**3. Exact inputs** The two frozen result sets, **and nothing else**:

```
RESULT_SET_RAW/          = Researcher A's results/        (representation_id = RAW)
RESULT_SET_NORMALIZED/   = Researcher B's results/        (representation_id = NORMALIZED)
```

Read from each: `FROZEN.txt`; `ARTEFACT_MANIFEST.csv`; `RUN_IDENTITY.json`; `environment_lock.json`; `results_long.csv`; `feature_sets/`; `configurations/final_configurations.csv`; `shap/`; `predictions/`; `tables/`; `findings/`.

**4. Exact fields used** The `results_long.csv` columns; the per-cell feature sets; the final configurations; the SHAP rank percentiles; the extreme-error case tables.

**5. Exact operation**

**(a) The pre-read gate — all six pass BEFORE any result value is read.**

```
1  FROZEN.txt is present in BOTH sets
2  BOTH ARTEFACT_MANIFEST.csv verify - every listed file present, every hash matching,
   and the recomputed root hash equals the one in FROZEN.txt
3  BOTH RUN_IDENTITY.json carry a legal representation_id, and the two DIFFER
4  BOTH results_long.csv declare the same schema_version and validate against it
5  BOTH environment_lock.json are PRESENT and readable, so each run's environment can
   be DISCLOSED in Table J.  Their CONTENTS NEED NOT AGREE: a library-version
   difference is recorded as a study condition, NEVER a gate failure (PLAN §21.2).
   What had to agree was already checked at E03 and E05, before any model was fitted.
6  the matched-cell key set is the full 16 datasets x 4 algorithms in BOTH sets,
   and the overall-horizon key set is the full 4 horizons x 4 algorithms in both
```

If any gate fails, **nothing is read.** Record the failure in `H3_INPUT_VERIFICATION.json` and stop.

**(b) The pre-registered comparisons** (PLAN §19.3). Throughout, `delta = NORMALIZED − RAW`.

```
CO-PRIMARY, overall horizon   the 16 (horizon x algorithm) cells:
                              paired delta on position-stratified Macro ROC AUC
                              and on position-stratified Macro AP (with baseline)
CO-PRIMARY, matched cells     all 64 (position x horizon x algorithm) cells:
                              paired delta on Macro ROC AUC and on Macro AP
Secondary, overall horizon    the same 16 cells on pooled Macro F1
Secondary, matched cells      the 64 cells on Precision, Recall and F1,
                              per class and macro
Per position                  the same comparison within each position,
                              per horizon and per algorithm
CV                            mean +/- SD per cell, with delta and sign
Selected features             Jaccard overlap per cell; features unique to each side;
                              selection-stability differences;
                              family composition of each final set
Configurations                best hyperparameters and chosen imbalance arm per cell,
                              with an agreement rate
SHAP                          Top-3 and Top-5 overlap per cell;
                              SPEARMAN correlation of the within-cell rank percentiles
                              over the features eligible in BOTH sides;
                              family-level contrast differences
Extreme errors                the three error-shape sets; players misclassified
                              under one representation only
```

**(c) The eight frozen descriptive summaries**, computed for **each co-primary metric separately** and then for the secondary metrics (PLAN §19.4):

```
1  paired delta for every one of the 64 matched cells
2  paired delta for every one of the 16 overall-horizon cells
3  mean and median paired delta, reported SEPARATELY for the 64 and for the 16
4  number and proportion of POSITIVE deltas, for each of those two sets
5  overall-horizon delta at each horizon, per algorithm
6  direction consistency across algorithms - whether the sign of the overall-horizon
   delta agrees across all four algorithms, at each horizon
7  items 1-6 for each co-primary metric separately, plus the secondary metrics
8  an explicit statement wherever the two co-primary metrics DISAGREE in direction,
   for a given cell, horizon or algorithm
```

**No inferential test is computed.** The NBA study supports none for the representation comparison, and none is registered (PLAN §19.4, §19.5).

**6. Sorting / order** Horizons `RS1, RS1_2, RS1_3, RS1_5`; frozen dataset order; frozen algorithm order. Matched cells are joined on `(dataset_id, algorithm, scope, metric, class, metric_route)` — never on row position.

**7. Seed** n/a. **8. Function behaviour** Spearman via `scipy.stats.spearmanr` over the features eligible in both sides, with the overlap count recorded; a cell with fewer than 3 commonly-eligible features reports `NaN` with the reason. **9–11.** n/a — **no model is refitted and no modeling step is rerun** (PLAN §19.6).

**12–13. Output** in `H3_OUTPUT/`:

```
H3_INPUT_VERIFICATION.json       the six gates, each with its verdict and observed values
matched_cells.csv                dataset_id, algorithm, metric, route, value_raw,
                                 value_normalized, delta, sign
overall_horizon_comparison.csv   horizon, algorithm, metric, route, value_raw,
                                 value_normalized, baseline_raw, baseline_normalized,
                                 delta, sign
coprimary_disagreement.csv       level, key, dir_roc_auc, dir_ap, disagree
position_comparison.csv          position, horizon, algorithm, metric, delta, sign
cv_comparison.csv                dataset_id, algorithm, metric, class, mean_raw, sd_raw,
                                 mean_normalized, sd_normalized, delta, sign
feature_set_overlap.csv          dataset_id, n_raw, n_normalized, n_intersection,
                                 jaccard, unique_to_raw, unique_to_normalized,
                                 family_composition_raw, family_composition_normalized
configuration_agreement.csv      dataset_id, algorithm, config_raw, config_normalized,
                                 hyperparams_agree, imbalance_arm_agree
shap_rank_correlation.csv        position, horizon, algorithm, n_common_eligible,
                                 spearman_rho, p_value, top3_overlap, top5_overlap
error_pattern_comparison.csv     dataset_id, algorithm, shape, n_raw, n_normalized,
                                 n_both, only_raw, only_normalized
h3_descriptive_summary.csv       metric, set (64_cells | 16_overall), mean_delta,
                                 median_delta, n_positive, prop_positive,
                                 direction_consistent_across_algorithms
tables/TABLE_J_representation_comparison.csv
H3_FINDINGS.md
```

**The interpretation, pre-specified, chosen from exactly these three labels** (PLAN §19.4) — read from **both** co-primary metrics together, with **no counting threshold and no inferential test**:

```
consistent evidence supporting H3   the context-adjusted representation shows a broadly
                                    consistent positive change in BOTH position-stratified
                                    Macro ROC AUC and position-stratified Macro AP
mixed / partial evidence            the two co-primary metrics, the algorithms, the
                                    horizons or the positions disagree materially
no evidence supporting H3           the expected positive representation effect is not
                                    observed
```

**14. PASS** All six pre-read gates · every matched cell joined on keys, with the 64 and the 16 both complete · **both** co-primary metrics present for every comparison level · every AP comparison carries both baselines · **every underlying paired delta is published** — all 64 and all 16, for both co-primary metrics and the secondaries · the verdict is one of the three labels · **no inferential H3 test appears anywhere in the output.**

**15. STOP** Any pre-read gate fails — **nothing is read** · a co-primary metric is missing from any level · a cell is joined by position rather than by key · an inferential H3 test has been computed.

**H3 not supported, or the context-adjusted representation performing worse, or the two metrics disagreeing, are all FINDINGS** (PLAN §22.2). Report in the frozen language; publish every delta; change nothing.

**16. Allowed to differ** n/a — this step has one canonical output. **17. Must be identical** If both researchers run it, every number must agree, since both read the same two frozen sets with the same procedure.

**18. Must NOT be inspected yet** n/a — this is the final step. **Neither run is rerun, re-tuned or re-reported after alignment** (PLAN §19.6).

**19. Next** None. The study is complete. Table J and `H3_FINDINGS.md` are the final outputs.

---

# Appendix A — The complete step sequence, as one checklist

```
E00  declare representation, lock environment            ->  RUN_IDENTITY.json
E01  stage and audit the 16 POOLs                        ->  Table A (partial)
E02  canonical ordering, X / y / keys                    ->  modeling matrices
E03  invariant fingerprints                              ->  EXCHANGE 17 hashes
E04  the player-level train/test split                   ->  SPLIT_MANIFEST.csv
E05  K, outer folds, inner splits, SMOTE plan            ->  EXCHANGE 5 hashes
E06  pipelines, fit routing, leakage test                ->  MACHINERY_VALIDATION = PASS
E07  the reported feature sets                           ->  Tables A, B
E08  outer CV with inner tuning                          ->  per-fold metrics
E09  CV results                                          ->  Tables C, B2
E10  final models, ONE sealed test evaluation            ->  Table D
E11  overall horizon results                             ->  Table D2
E12  algorithm comparison                                ->  Table E1
E13  H1                                                  ->  Figures E2, E3
E14  SHAP                                                ->  Figure F
E15  H2                                                  ->  Table G
E16  misclassification analysis                          ->  Table H, Figure H2
E17  Friedman / Holm / Nemenyi                           ->  Table I
E18  freeze the result set                               ->  results/ + FROZEN.txt
---- both researchers must reach E18 before E19 ----
E19  H3, the joint comparison                            ->  Table J, H3_FINDINGS.md
```

**The only two exchanges in the entire study** are the hash comparisons in E03 and E05 — 17 hex strings and 5 hex strings, sent in a message. No data file, no code and no result is exchanged before E19.

---

# Appendix B — Every frozen constant, in one place

```
GLOBAL_SEED                 42
PYTHONHASHSEED              42
TEST_FRACTION               0.20   (float)
INNER_VAL_FRACTION          0.20
SPLIT_STRATUM               RS1 pos_horizon + "|" + final_class      (12 strata)
ROW_ORDER                   ascending SIGNED INTEGER wyscout_id, stable sort
CLASS_ENCODING              Regular=0  Elite=1  Superstar=2
CANDIDATES per POSITION     GK 30 - DEF 40 - MID 41 - FWD 39   (union over horizons)
CANDIDATES per DATASET                   RS1  RS1_2  RS1_3  RS1_5
                            GK            21     29     30     30
                            DEF           30     39     40     40
                            MID           32     40     41     41
                            FWD           30     38     39     39
                            monotonically nested; the per-DATASET row governs X width
K                           min(10, smallest TRAIN class count of that dataset)
OUTER_FOLDS                 StratifiedKFold(K, shuffle=True, random_state=42)
FOLD_INDEX                  0-based for storage AND for the seed; label = index+1
GRID_POSITION               0-based, 0 .. grid_size-1, in the frozen enumeration
                            order; config_id = "{ALGO}:{grid_position:05d}", so the
                            first configuration of every grid is {ALGO}:00000. The
                            base is notation only - the WINNER rule takes the
                            MINIMUM grid_position among tied configurations, and
                            relative order is identical under either base
INNER_CV_SEED               42 + fold_index
INNER_FINAL_SEED            42
SMOTE                       SMOTE(random_state=42, k_neighbors=k_D)
k_D                         min(5, smallest inner-training minority count of D  -  1)
IMPUTATION                  SimpleImputer(strategy='median', keep_empty_features=True)
                            fitted on fit rows ONLY; keep_empty_features=True is required
ANOVA                       f_classif on the IMPUTED matrix;  F > 0.4  STRICT
CORRELATION                 absolute Pearson;  |r| > 0.90  STRICT; descending walk,
                            recompute after each removal; CONCEPT table EMPTY;
                            then higher F; then lexicographically earlier name
PREPROCESSING ORDER         SMOTE then scale; trees unscaled
IMBALANCE ARMS              exactly two: smote | weight     (no `none` arm)
WEIGHT FORMULA              weight_c = n_fit / (3 * n_c_fit)   i.e. sklearn 'balanced'
XGB WEIGHT ROUTING          pipe.fit(..., model__sample_weight=...)
MLP WEIGHT ROUTING          class_weight='balanced' on the KerasClassifier CONSTRUCTOR
GRID SIZES                  LOGREG 8 - RF 1,440 - XGB 480 - MLP 72  = 2,000
TUNING OBJECTIVE            Macro ROC AUC OvR, labels=[0,1,2]  - one criterion, all cells
WINNER                      min over (-score, tie_break_key, grid_position)
CO-PRIMARY METRICS          Macro ROC AUC (OvR)  AND  Macro AP
AP IMPLEMENTATION           average_precision_score, one-vs-rest
AP BASELINE                 MANDATORY beside every AP_strat(c)
AUC_strat WEIGHT            w(p,c) = n_pos(p,c) * n_neg(p,c)
AP_strat WEIGHT             n_pos(p,c)
PROBABILITY INTEGRITY       tol = max(1e-9, 10 * np.finfo(y_proba.dtype).eps)
                            |row sum - 1| <= tol ; all finite ; >= -tol ; <= 1+tol ;
                            classes_ == [0,1,2].  NEVER renormalize to pass the gate.
SHAP PREPROCESSING          transform_preprocessing(final_pipe, X): already-fitted
                            steps in order, skipping every resampler; never a literal
                            final_pipe[:-1].transform, which is illegal where the
                            slice ends in the sampler (RF|smote, XGB|smote)
UNDEFINED METRIC            NaN, counted, excluded from the mean, effective n printed
SHAP MODELS                 RF, XGB, MLP - 48 instances; LOGREG excluded
SHAP EXPLAINER              shap.Explainer(final_estimator.predict_proba, X_train_final)
SHAP BACKGROUND             the 80% training rows; SHAP's own 100-row auto-subsample
SHAP GLOBAL RANKING         the sum of the three class-specific mean|SHAP| values
SHAP ADDITIVITY HARD        atol=1e-2, rtol=1e-2        (SHAP's own tolerance)
SHAP ADDITIVITY DIAGNOSTIC  atol=1e-6, rtol=1e-5        (warn only)
FEATURE FAMILIES            7 families over 65 candidates, frozen before any SHAP value
FRIEDMAN                    on Macro F1 and Macro ROC AUC, separately; blocks = the
                            shared outer validation folds; alpha = 0.05 on Holm-adjusted
HOLM                        explicit step-down over the 16 omnibus p of that family
NEMENYI                     scikit-posthocs, alpha = 0.10
H3 DELTA                    NORMALIZED - RAW
INVARIANTS                  wyscout_id - pos_horizon - final_class
SCHEMA_VERSION              1.0
```
